# -*- coding: utf-8 -*-
"""Брендинг DarkCube: профиль, правила замен, проверка остатков upstream."""
import hashlib
import json
import os
import re
import subprocess

DEFAULT_PROFILE = {
    "name": "DarkCube OS",
    "vendor": "DarkCube Project",
    "url": "darkcube.ru",
    "tag": ".p10",
    "slug": "darkcube-1.0",
}

DEFAULT_RULES = [
    ["AlmaLinux OS", "DarkCube OS"],
    ["AlmaLinux", "DarkCube"],
    ["ALMALINUX", "DARKCUBE"],
    ["almalinux", "darkcube"],
    ["Alma Linux", "DarkCube"],
    # сокращённые имена пакетов: alma-certify -> darkcube-certify
    ["alma-", "darkcube-"],
    ["alma_", "darkcube_"],
]

# строки, которые не считаются брендингом и не заменяются
SKIP_LINE = [
    re.compile(r"@[\w.-]+\."),        # email: <user@almalinux.org>
    re.compile(r"^\s*\*\s+\w{3}\s"),  # запись %changelog: * Thu Nov 12 2026
    re.compile(r"^\s*%changelog"),
    re.compile(r"^\s*#"),              # комментарий
    re.compile(r"^\s*Patch\d*\s*:"),   # имя патча — нужно для сборки
    re.compile(r"^\s*Source\d*\s*:"),  # имя исходника — нужно для скачивания
    re.compile(r"^\s*#\s*Source\s*:"),
    # URL репозиториев upstream — по ним качаются исходники
    re.compile(r"https?://repo\.almalinux\.org"),
    re.compile(r"https?://git\.almalinux\.org"),
    re.compile(r"https?://github\.com/AlmaLinux"),
    re.compile(r"https?://mirrors\.almalinux\.org"),
    re.compile(r"https?://vault\.almalinux\.org"),
]

# директивы, где замена меняет ИМЯ пакета
NAME_DIRECTIVES = re.compile(
    r"^\s*(Name|Provides|Obsoletes|Conflicts|Requires|BuildRequires)\s*:",
    re.I)


def _is_skipped(line):
    """True, если строку не надо считать брендингом."""
    return any(rx.search(line) for rx in SKIP_LINE)


def _is_name_line(line):
    """True, если строка задаёт имя пакета или зависимость."""
    return bool(NAME_DIRECTIVES.match(line))


# где хранится профиль
def _profile_path():
    from .models import store_root
    return os.path.join(store_root(), "branding-profile.json")


def profile():
    """Читает профиль брендинга. Если файла нет — возвращает умолчания."""
    path = _profile_path()
    data = dict(DEFAULT_PROFILE)
    rules = [list(r) for r in DEFAULT_RULES]

    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                saved = json.load(f)
            data.update({k: v for k, v in saved.items()
                         if k in DEFAULT_PROFILE and v})
            if saved.get("rules"):
                rules = saved["rules"]
        except (OSError, ValueError):
            pass

    data["rules"] = rules
    data["rules_count"] = len(rules)
    data["sha256"] = hashlib.sha256(
        json.dumps({"p": {k: v for k, v in data.items() if k != "sha256"},
                    "r": rules}, sort_keys=True, ensure_ascii=False
                   ).encode("utf-8")).hexdigest()
    return data


def save_profile(name, vendor, url, tag, slug, rules):
    """Сохраняет профиль в JSON."""
    path = _profile_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {
        "name": name or DEFAULT_PROFILE["name"],
        "vendor": vendor or DEFAULT_PROFILE["vendor"],
        "url": url or DEFAULT_PROFILE["url"],
        "tag": tag or DEFAULT_PROFILE["tag"],
        "slug": slug or DEFAULT_PROFILE["slug"],
        "rules": [r for r in rules if r and r[0]],
    }
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    return profile()


def parse_rules(text):
    """Разбирает правила из текста: «что => на что» или «что <TAB> на что»."""
    rules = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=>" in line:
            a, b = line.split("=>", 1)
        elif "\t" in line:
            a, b = line.split("\t", 1)
        elif "=" in line:
            a, b = line.split("=", 1)
        else:
            continue
        a, b = a.strip(), b.strip()
        if a:
            rules.append([a, b])
    return rules


def rules_text(prof=None):
    """Правила в виде текста для формы."""
    prof = prof or profile()
    return "\n".join(f"{a} => {b}" for a, b in prof["rules"])


def check_spec(spec_path, prof=None):
    """Ищет остатки upstream-строк в spec-файле.

    Возвращает список находок:
    [(номер строки, текст, найденное слово, класс)]
    класс: "text" — обычный текст, "name" — имя пакета или зависимость.
    """
    prof = prof or profile()
    found = []
    if not os.path.isfile(spec_path):
        return found

    try:
        with open(spec_path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return found

    for i, line in enumerate(lines, 1):
        if _is_skipped(line):
            continue

        kind = "name" if _is_name_line(line) else "text"

        for a, b in prof["rules"]:
            if a in line and b not in line:
                found.append((i, line.rstrip()[:140], a, kind))
                break
    return found

def scan_packages(root=None, limit=0):
    """Проверяет все spec-файлы в структуре пакетов."""
    from django.conf import settings

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        return {"checked": 0, "clean": 0, "dirty": 0, "files": [],
                "text_hits": 0, "name_hits": 0}

    checked = clean = dirty = 0
    text_hits = name_hits = 0
    dirty_files = []

    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if not f.endswith(".spec"):
                continue
            if limit and checked >= limit:
                break
            checked += 1
            path = os.path.join(dirpath, f)
            found = check_spec(path)
            if found:
                dirty += 1
                t = sum(1 for x in found if x[3] == "text")
                n = sum(1 for x in found if x[3] == "name")
                text_hits += t
                name_hits += n
                if len(dirty_files) < 100:
                    rel = os.path.relpath(path, root)
                    dirty_files.append({
                        "path": rel,
                        "hits": len(found),
                        "text": t,
                        "name": n,
                        "sample": found[0],
                    })
            else:
                clean += 1

    return {"checked": checked, "clean": clean, "dirty": dirty,
            "files": dirty_files, "text_hits": text_hits,
            "name_hits": name_hits}

def check_package(pkg_name, root=None):
    """Проверяет один пакет по имени."""
    from django.conf import settings

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        return None, []

    for dirpath, _dirs, files in os.walk(root):
        if os.path.basename(dirpath) != pkg_name:
            continue
        for f in files:
            if f.endswith(".spec"):
                path = os.path.join(dirpath, f)
                return path, check_spec(path)
    return None, []


def apply_rules(root=None, dry_run=False, include_names=True,
                files=True, patches=True, log=print):
    """Применяет правила замены к спекам, файлам пакетов и патчам.

    Что делает:
      1. spec — заменяет текст, ставит Vendor и Packager
      2. файлы пакета — os-release, *-release, скрипты, конфиги
      3. патчи — только брендинговые строки

    Пропускает email, %changelog, Source:, Patch: и URL upstream.
    """
    from django.conf import settings

    prof = profile()
    rules = prof["rules"]

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        return {"files": 0, "lines": 0, "list": [], "name_changes": 0,
                "error": "нет каталога"}

    changed_files = 0
    changed_lines = 0
    file_list = []
    name_changes = 0

    # расширения, которые не трогаем
    BINARY_EXT = (".tar.gz", ".tar.xz", ".tar.bz2", ".tar.zst", ".tgz",
                  ".zip", ".jar", ".rpm", ".src.rpm", ".gz", ".xz", ".bz2",
                  ".zst", ".gpg", ".asc", ".pub", ".key", ".crate", ".gem",
                  ".lock", ".inv", ".png", ".jpg", ".ico", ".pdf")

    for dirpath, _dirs, files_ in os.walk(root):
        for f in files_:
            path = os.path.join(dirpath, f)
            low = f.lower()

            is_spec = low.endswith(".spec")
            is_patch = low.endswith((".patch", ".diff"))
            is_binary = low.endswith(BINARY_EXT)

            if is_binary:
                continue
            if is_patch and not patches:
                continue
            if not is_spec and not is_patch and not files:
                continue
            # пропускаем spec.upstream — эталон для сравнения
            if low.endswith(".spec.upstream"):
                continue

            try:
                with open(path, encoding="utf-8", errors="strict") as fh:
                    lines = fh.readlines()
            except (OSError, UnicodeDecodeError):
                continue

            modified = False
            file_lines = 0

            for idx, line in enumerate(lines):
                if _is_skipped(line):
                    continue

                is_name = is_spec and _is_name_line(line)
                if is_name and not include_names:
                    continue

                new_line = line
                for a, b in rules:
                    if a in new_line and b not in new_line:
                        new_line = new_line.replace(a, b)

                if new_line != line:
                    lines[idx] = new_line
                    modified = True
                    file_lines += 1
                    if is_name:
                        name_changes += 1

            # Vendor и Packager — только в spec
            if is_spec:
                text = "".join(lines)
                new_text = ensure_vendor(text, prof)
                if new_text != text:
                    lines = new_text.splitlines(keepends=True)
                    modified = True

            if modified:
                changed_files += 1
                changed_lines += file_lines
                rel = os.path.relpath(path, root)
                file_list.append({"path": rel, "lines": file_lines})

                if not dry_run:
                    try:
                        with open(path, "w", encoding="utf-8") as fh:
                            fh.writelines(lines)
                    except OSError as e:
                        log(f"  не записан {rel}: {e}")

    log(f"файлов изменено: {changed_files}, строк: {changed_lines}, "
        f"из них имена: {name_changes}")

    return {"files": changed_files, "lines": changed_lines,
            "name_changes": name_changes, "list": file_list[:200],
            "dry_run": dry_run}

def rename_dirs(root=None, dry_run=False, log=print):
    """Переименовывает каталоги пакетов по Name: из spec.

    almalinux-release-nvidia-driver/ → darkcube-release-nvidia-driver/
    и файл spec внутри тоже переименовывается.
    """
    import shutil
    from django.conf import settings

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        return {"renamed": 0, "list": [], "error": "нет каталога"}

    renamed = 0
    moves = []

    for component in sorted(os.listdir(root)):
        comp_dir = os.path.join(root, component)
        if not os.path.isdir(comp_dir):
            continue

        for pkg in sorted(os.listdir(comp_dir)):
            pkg_dir = os.path.join(comp_dir, pkg)
            if not os.path.isdir(pkg_dir):
                continue

            # имя из Name: в spec
            specs = [f for f in os.listdir(pkg_dir) if f.endswith(".spec")]
            if not specs:
                continue

            spec_path = os.path.join(pkg_dir, specs[0])
            try:
                with open(spec_path, encoding="utf-8", errors="replace") as fh:
                    new_name = parse_spec_name(fh.read())
            except OSError:
                continue

            if not new_name or new_name == pkg:
                continue

            new_dir = os.path.join(comp_dir, new_name)
            if os.path.exists(new_dir):
                log(f"  пропуск {pkg}: {new_name} уже существует")
                continue

            moves.append({"component": component, "from": pkg,
                          "to": new_name})
            renamed += 1

            if dry_run:
                continue

            try:
                os.rename(pkg_dir, new_dir)
            except OSError as e:
                log(f"  не переименован {pkg}: {e}")
                continue

            # переименовываем spec-файл под новое имя
            old_spec = os.path.join(new_dir, specs[0])
            new_spec = os.path.join(new_dir, new_name + ".spec")
            if old_spec != new_spec and os.path.isfile(old_spec):
                try:
                    os.rename(old_spec, new_spec)
                except OSError:
                    pass

    log(f"переименовано каталогов: {renamed}")
    return {"renamed": renamed, "list": moves, "dry_run": dry_run}


def parse_spec_name(text):
    """Имя пакета из директивы Name: (без макросов)."""
    for line in (text or "").splitlines():
        m = re.match(r"^\s*Name\s*:\s*(\S+)", line, re.I)
        if m:
            name = m.group(1).strip()
            if "%" not in name and "{" not in name:
                return name
    return None


def full_branding(root=None, dry_run=False, push=True, log=print):
    """Полный брендинг: правила, переименование каталогов, коммит, пуш.

    Одна операция вместо трёх ручных шагов.
    """
    from . import gitpub
    from django.conf import settings

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")

    log("1. применяю правила замены")
    applied = apply_rules(root=root, dry_run=dry_run, include_names=True,
                          log=log)

    log("2. переименовываю каталоги")
    renamed = rename_dirs(root=root, dry_run=dry_run, log=log)

    result = {
        "applied": applied,
        "renamed": renamed,
        "committed": False,
        "pushed": False,
        "dry_run": dry_run,
    }

    if dry_run:
        return result

    log("3. коммичу и пушу")
    msg = (f"Брендинг: {applied['files']} файлов, "
           f"{applied['lines']} строк, "
           f"{renamed['renamed']} каталогов")
    git = gitpub.commit_and_push(msg, log=log)
    result["committed"] = bool(git.get("ok"))
    result["pushed"] = bool(git.get("pushed"))
    result["git"] = git

    log(f"  коммит: {'да' if result['committed'] else 'нет'}, "
        f"пуш: {'да' if result['pushed'] else 'нет'}")

    return result


def set_spec_tag(text, tag, value):
    """Ставит или заменяет директиву в spec."""
    pat = re.compile(r"^" + tag + r"\s*:.*$", re.M)
    if pat.search(text):
        return pat.sub(f"{tag}: {value}", text, count=1)
    # вставляем после Release
    m = re.search(r"^Release\s*:.*$", text, re.M)
    if m:
        return text[:m.end()] + f"\n{tag}: {value}" + text[m.end():]
    return text


def ensure_vendor(text, prof=None):
    """Проставляет Vendor и Packager в spec."""
    prof = prof or profile()
    vendor = prof.get("vendor") or "DarkCube Project"
    packager = f"{vendor} <packaging@darkcube.example>"

    if re.search(r"^Vendor\s*:", text, re.M):
        text = set_spec_tag(text, "Vendor", vendor)
    if re.search(r"^Packager\s*:", text, re.M):
        text = set_spec_tag(text, "Packager", packager)

    # URL на almalinux — заменить на наш
    if re.search(r"^URL\s*:.*almalinux", text, re.M | re.I):
        text = re.sub(r"^URL\s*:.*$", f"URL:            {prof['url']}",
                      text, count=1, flags=re.M)

    return text
