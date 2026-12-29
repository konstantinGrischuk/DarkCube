# -*- coding: utf-8 -*-
"""Обновления пакетов из git-апстрима (для панели).

Определяет git-репозиторий по URL/Source спека, спрашивает последний тег через
`git ls-remote --tags` (без скачивания), сравнивает с Version в спеке.

Применение обновления: правит Version в спеке и скачивает новый исходник
по Source-ссылке (если это архив), кладёт в sources/, ставит сборку в очередь.
"""
import os
import re
import subprocess
import urllib.request

PACKAGES_ROOT = "/home/user/PycharmProjects/DarkCube/darkcube-packages"

RE_NAME = re.compile(r"^Name:\s*(\S+)", re.M)
RE_VER = re.compile(r"^Version:\s*(\S+)", re.M)
RE_REL = re.compile(r"^Release:\s*(\S+)", re.M)
RE_URL = re.compile(r"^URL:\s*(\S+)", re.M)
RE_SOURCE = re.compile(r"^Source\s*(\d*)\s*:\s*(\S+)", re.M)
RE_MACRO = re.compile(r"%\{[^}]*\}|%[A-Za-z_][A-Za-z0-9_]*")

GIT_HOSTS = ("github.com", "gitlab.com", "gitlab.gnome.org", "git.sr.ht",
             "codeberg.org", "invent.kde.org", "git.freedesktop.org",
             "gitlab.freedesktop.org")

_cache = {}


def spec_path(component, package):
    """Путь к спеке пакета: darkcube-packages/<comp>/<pkg>/<pkg>.spec"""
    d = os.path.join(PACKAGES_ROOT, component or "", package or "")
    if not os.path.isdir(d):
        return None
    for f in sorted(os.listdir(d)):
        if f.endswith(".spec"):
            return os.path.join(d, f)
    return None


def read_spec(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    m = RE_NAME.search(text)
    name = m.group(1) if m else os.path.basename(path)[:-5]
    m = RE_VER.search(text)
    version = m.group(1) if m else ""
    m = RE_URL.search(text)
    url = m.group(1) if m else ""
    sources = [s[1] for s in RE_SOURCE.findall(text)]
    return {"path": path, "text": text, "name": name, "version": version,
            "url": url, "sources": sources, "macro": bool(RE_MACRO.search(version))}


def guess_repo(spec):
    for s in [spec.get("url", "")] + spec.get("sources", []):
        if not s:
            continue
        for host in GIT_HOSTS:
            if host in s:
                after = s.split(host, 1)[1].lstrip("/")
                parts = after.split("/")
                if len(parts) >= 2:
                    return host, parts[0], parts[1].replace(".git", "")
    return None


def norm_version(v):
    v = re.sub(r"^[vV]", "", (v or "").strip())
    parts = re.findall(r"\d+", v)
    return tuple(int(p) for p in parts[:4]) if parts else (0,)


def _is_prerelease(t):
    tl = t.lower()
    return any(x in tl for x in ("rc", "alpha", "beta", "dev", "pre",
                                 "snapshot", "nightly"))


def latest_tag(host, owner, repo, timeout=20):
    key = "%s/%s/%s" % (host, owner, repo)
    if key in _cache:
        return _cache[key]
    url = "https://%s/%s/%s.git" % (host, owner, repo)
    try:
        p = subprocess.run(["git", "ls-remote", "--tags", url],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=timeout, text=True)
        tags = []
        for line in (p.stdout or "").splitlines():
            if "refs/tags/" in line:
                t = line.split("refs/tags/", 1)[1]
                if not t.endswith("^{}") and not _is_prerelease(t):
                    tags.append(t)
        tag = max(tags, key=norm_version) if tags else None
    except Exception:
        tag = None
    _cache[key] = tag
    return tag


def check(component, package):
    """Проверяет пакет: возвращает dict с latest/outdated или None."""
    path = spec_path(component, package)
    if not path:
        return None
    spec = read_spec(path)
    if not spec:
        return None
    repo = guess_repo(spec)
    res = {"name": spec["name"], "version": spec["version"], "path": path,
           "repo": None, "latest": None, "outdated": None,
           "macro": spec["macro"]}
    if repo and not spec["macro"]:
        host, owner, reponame = repo
        res["repo"] = "%s/%s/%s" % (host, owner, reponame)
        tag = latest_tag(host, owner, reponame)
        res["latest"] = tag
        if tag:
            res["outdated"] = norm_version(tag) > norm_version(spec["version"])
    return res


def _version_from_tag(tag):
    """'v1.2.3' -> '1.2.3'; 'RELEASE_1_4' -> '1.4' (грубо)."""
    t = re.sub(r"^[vV]", "", tag.strip())
    if re.match(r"^RELEASE[_-]", t):
        t = t.split("_", 1)[1].replace("_", ".")
    return t


def apply_update(component, package):
    """Безопасное обновление пакета: бэкап -> скачать во временный -> проверить -> подменить -> Release=1.

    Возвращает (ok, message). Если исходник не скачался или что-то пошло не так —
    спек НЕ меняется, старые файлы остаются.
    """
    import shutil
    import tempfile

    path = spec_path(component, package)
    if not path:
        return False, "спека не найдена"
    info = check(component, package)
    if not info:
        return False, "не удалось проверить"
    if info["macro"]:
        return False, "версия задана макросом — обновите вручную"
    if not info["outdated"]:
        return False, "обновление не требуется (latest=%s)" % (info["latest"],)

    spec = read_spec(path)
    if not spec:
        return False, "не удалось прочитать спеку"
    new_ver = _version_from_tag(info["latest"])
    src_dir = os.path.join(os.path.dirname(path), "sources")
    os.makedirs(src_dir, exist_ok=True)

    # 1) какие исходники нужны (с %{version}) и какие имена
    need = []
    for s in spec["sources"]:
        u = s.replace("%{version}", new_ver).replace("%{name}", spec["name"])
        if not u.startswith("http"):
            continue
        fname = u.split("#")[-1] if "#/" in u else u.split("/")[-1]
        if fname.endswith((".tar.gz", ".tar.xz", ".tar.bz2", ".tgz", ".zip")):
            need.append((u, fname))

    # 2) скачать во временный каталог и проверить
    tmpdir = tempfile.mkdtemp(prefix="dc_update_", dir=src_dir)
    downloaded = []
    failed = []
    try:
        for u, fname in need:
            dst = os.path.join(tmpdir, fname)
            try:
                urllib.request.urlretrieve(u, dst)
                if os.path.getsize(dst) > 0:
                    downloaded.append((dst, fname))
                else:
                    failed.append(fname)
            except Exception:
                failed.append(fname)

        # если есть исходники, требующие скачивания, и хотя бы один не скачался -> отказываемся
        if need and failed:
            return False, "исходник не скачан (%s) — спек не изменён" % ", ".join(failed)

        # 3) бэкап спека и подмена
        bak = path + ".bak"
        shutil.copyfile(path, bak)
        try:
            for dst, fname in downloaded:
                target = os.path.join(src_dir, fname)
                if os.path.exists(target):
                    os.replace(target, target + ".old")
                os.replace(dst, target)

            text = spec["text"]
            text2 = re.sub(r"(^Version:\s*)\S+", r"\g<1>" + new_ver, text,
                           count=1, flags=re.M)
            # Release -> 1%{?dist} (новая версия = новый релиз)
            text2 = re.sub(r"(^Release:\s*)\S+", r"\g<1>1%{?dist}", text2,
                           count=1, flags=re.M)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text2)
        except Exception as ex:
            shutil.copyfile(bak, path)
            return False, "ошибка записи: %s — спек восстановлен из бэкапа" % ex
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    return True, "обновлено до %s (исходники: %s)" % (
        new_ver, ", ".join(f for _d, f in downloaded) or "нет")
