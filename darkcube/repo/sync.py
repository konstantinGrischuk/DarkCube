# -*- coding: utf-8 -*-
"""Синхронизация дерева из удалённого репозитория (http/https/file).

Логика перенесена из dcrepo (sync.py): разбор repomd.xml и primary.xml,
скачивание пакетов с проверкой sha256, дедупликация через хранилище.
"""
import gzip
import hashlib
import io
import json
import lzma
import os
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import store
from .models import Blob, Repository, Run, TreeFile, store_root

NS = "{http://linux.duke.edu/metadata/common}"
REPO_NS = "{http://linux.duke.edu/metadata/repo}"
UA = "DarkCube-repo/1.0"

class SyncCancelled(Exception):
    pass


def _stop_flag_path():
    """Файл-флаг остановки. Живёт на диске, чтобы его видел
    процесс синхронизации, запущенный отдельно от веб-сервера."""
    return os.path.join(store_root(), "stop.flag")


def cancel():
    """Просит остановить синхронизацию — создаёт флаг на диске."""
    try:
        with open(_stop_flag_path(), "w") as f:
            f.write(str(int(time.time())))
    except OSError:
        pass


def reset_cancel():
    """Снимает флаг остановки перед новой синхронизацией."""
    try:
        os.unlink(_stop_flag_path())
    except OSError:
        pass


def aborted():
    """Проверяет, не просили ли остановиться."""
    return os.path.isfile(_stop_flag_path())


def progress_path():
    return os.path.join(store_root(), "progress.json")


def progress_write(key, data):
    """Пишет прогресс операции в progress.json."""
    path = progress_path()
    try:
        cur = {}
        if os.path.isfile(path):
            try:
                with open(path) as f:
                    cur = json.load(f)
            except Exception:
                cur = {}
        cur[key] = data
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(cur, f, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        pass


def progress_done(key):
    path = progress_path()
    try:
        cur = {}
        if os.path.isfile(path):
            with open(path) as f:
                cur = json.load(f)
        cur.pop(key, None)
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(cur, f, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        pass


def read_progress():
    path = progress_path()
    if not os.path.isfile(path):
        return {}
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return {}


def _open_url(url, timeout=60):
    """Открывает URL. Принимает и строку, и готовый Request."""
    if isinstance(url, urllib.request.Request):
        req = url
    else:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=timeout)


def fetch(url, timeout=60):
    chunks = []
    with _open_url(url, timeout=timeout) as r:
        while True:
            if aborted():
                raise SyncCancelled()
            b = r.read(262144)
            if not b:
                break
            chunks.append(b)
    return b"".join(chunks)


def download(url, dest, timeout=60, attempts=6):
    """Скачивает файл с докачкой через Range и повторами.

    При обрыве не начинает заново: продолжает с того места,
    где остановился (заголовок Range).
    """
    last = None
    for attempt in range(max(1, attempts)):
        if aborted():
            raise SyncCancelled()

        have = os.path.getsize(dest) if os.path.isfile(dest) else 0

        req = urllib.request.Request(url, headers={"User-Agent": UA})
        if have:
            req.add_header("Range", f"bytes={have}-")

        try:
            with _open_url(req, timeout=timeout) as r:
                # сервер может не поддержать докачку — тогда начинаем заново
                code = getattr(r, "status", 200)
                if have and code != 206:
                    have = 0
                    mode = "wb"
                else:
                    mode = "ab" if have else "wb"

                with open(dest, mode) as f:
                    while True:
                        if aborted():
                            raise SyncCancelled()
                        b = r.read(1024 * 1024)
                        if not b:
                            break
                        f.write(b)
            return dest

        except SyncCancelled:
            raise
        except Exception as e:
            last = e
            # пауза растёт: 2, 4, 8, 16, 32 секунды
            pause = min(2 ** (attempt + 1), 32)
            time.sleep(pause)

    raise last

def decompress(data, href):
    """Распаковывает primary.xml по расширению."""
    if href.endswith(".gz"):
        return gzip.decompress(data)
    if href.endswith(".xz"):
        return lzma.decompress(data)
    if href.endswith(".zst"):
        try:
            import zstandard
            return zstandard.ZstdDecompressor().decompress(data)
        except ImportError:
            raise RuntimeError("нужен модуль zstandard для .zst")
    return data


def resolve_repo_url(url, log=print):
    """Подбирает рабочий адрес: .../x86_64, .../x86_64/os и т.п."""
    base = url.rstrip("/")
    for c in (base, base + "/os"):
        try:
            fetch(c.rstrip("/") + "/repodata/repomd.xml", timeout=20)
            if c != url:
                log(f"  адрес уточнён: {c}")
            return c
        except Exception:
            continue
    raise RuntimeError(
        "не найден repodata/repomd.xml ни по одному адресу: "
        f"{base}, {base}/os")


def parse_repomd(url):
    xml = fetch(url.rstrip("/") + "/repodata/repomd.xml")
    root = ET.fromstring(xml)
    out = []
    for data in root.findall(REPO_NS + "data"):
        loc = data.find(REPO_NS + "location")
        csum = data.find(REPO_NS + "checksum")
        out.append({
            "type": data.get("type"),
            "href": loc.get("href") if loc is not None else "",
            "checksum": (csum.text or "").strip() if csum is not None else "",
            "checksum_type": csum.get("type") if csum is not None else "",
        })
    return out


def parse_primary(url, entry):
    data = decompress(fetch(url.rstrip("/") + "/" + entry["href"]),
                      entry["href"])
    root = ET.fromstring(data)
    out = []
    for idx, pkg in enumerate(root.findall(NS + "package")):
        if idx % 500 == 0 and aborted():
            raise SyncCancelled()
        loc = pkg.find(NS + "location")
        csum = pkg.find(NS + "checksum")
        size_el = pkg.find(NS + "size")
        name_el = pkg.find(NS + "name")
        if loc is None or csum is None:
            continue
        if (csum.get("type") or "") != "sha256":
            continue
        out.append({
            "href": loc.get("href"),
            "sha256": (csum.text or "").strip(),
            "size": int(size_el.get("package") or 0) if size_el is not None else 0,
            "name": (name_el.text or "").strip() if name_el is not None else "",
        })
    return out


def sync_repo(repo, url, limit=0, workers=6, log=print):
    """Синхронизирует дерево repo из удалённого репозитория url."""
    reset_cancel()
    started = time.time()

    try:
        url = resolve_repo_url(url, log).rstrip("/")
    except Exception as e:
        log(f"ОШИБКА: {e}")
        Run.objects.create(repo=repo, action="sync-failed",
                           note=f"{url} — {e}")
        return 1, 0, 0

    log(f"источник: {url}")
    log(f"дерево:   {repo.url_path}")

    repo.upstream = url
    repo.save(update_fields=["upstream"])

    try:
        entries = parse_repomd(url)
    except Exception as e:
        log(f"repomd не разобран: {e}")
        Run.objects.create(repo=repo, action="sync-failed",
                           note=f"repomd: {e}")
        return 1, 0, 0

    primary = next((e for e in entries if e["type"] == "primary"), None)
    if not primary:
        log("в repomd нет primary")
        return 1, 0, 0

    try:
        pkgs = parse_primary(url, primary)
    except SyncCancelled:
        Run.objects.create(repo=repo, action="sync-cancelled",
                           note="отменено при разборе метаданных")
        return 2, 0, 0
    except Exception as e:
        log(f"primary не разобран: {e}")
        Run.objects.create(repo=repo, action="sync-failed",
                           note=f"primary: {e}")
        return 1, 0, 0

    if limit:
        pkgs = pkgs[:limit]

    total = len(pkgs)
    log(f"пакетов в репозитории: {total}")

    os.makedirs(repo.tree_dir, exist_ok=True)
    progress_write(repo.url_path, {"action": "sync", "done": 0,
                                   "total": total, "ok": 0, "fail": 0,
                                   "started": started, "pid": os.getpid()})

    done = ok = fail = 0
    added = reused = 0

    def work(pkg):
        """Скачивает один пакет и кладёт в хранилище."""
        if aborted():
            raise SyncCancelled()
        href = pkg["href"]
        name = os.path.basename(href)
        dst_disk = os.path.join(repo.tree_dir, name)

        # уже есть и размер совпадает — пропускаем
        if os.path.isfile(dst_disk) and os.path.getsize(dst_disk) == pkg["size"]:
            return name, pkg, True, None

        tmp = dst_disk + ".part"
        try:
            download(url + "/" + href, tmp)
            sha, size = store.hash_file(tmp)
            if pkg["sha256"] and sha != pkg["sha256"]:
                os.unlink(tmp)
                return name, pkg, False, "sha256 не совпал"
            blob, was_new = store.put_blob(tmp)
            store.link_blob(blob, dst_disk)
            os.unlink(tmp)
            return name, pkg, was_new, None
        except SyncCancelled:
            if os.path.isfile(tmp):
                os.unlink(tmp)
            raise
        except Exception as e:
            if os.path.isfile(tmp):
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
            return name, pkg, False, str(e)[:120]

    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(work, p) for p in pkgs]
            for fut in as_completed(futures):
                done += 1
                try:
                    name, pkg, was_new, err = fut.result()
                except SyncCancelled:
                    raise
                except Exception as e:
                    fail += 1
                    continue

                if err:
                    fail += 1
                else:
                    ok += 1
                    if was_new:
                        added += 1
                    else:
                        reused += 1
                    blob = Blob.objects.filter(sha256=pkg["sha256"]).first()
                    if blob is None:
                        blob = Blob.objects.filter(
                            size=pkg["size"]).first()
                    if blob:
                        TreeFile.objects.update_or_create(
                            repo=repo, filename=name,
                            defaults={"blob": blob})

                n_files, n_size = store.update_counts(repo)

                if done % 25 == 0 or done == total:
                    progress_write(repo.url_path, {
                        "action": "sync", "done": done, "total": total,
                        "ok": ok, "fail": fail, "started": started,
                        "pid": os.getpid(),
                        "files": n_files, "bytes": n_size})
                    log(f"  {done}/{total} · ок {ok} · ошибок {fail}")
    except SyncCancelled:
        progress_done(repo.url_path)
        repo.refresh_counts()
        Run.objects.create(repo=repo, action="sync-cancelled",
                           note=f"остановлено на {done}/{total}")
        return 2, added, reused

    repo.refresh_counts()
    progress_done(repo.url_path)

    note = f"{url} · ок {ok} из {total}"
    if fail:
        note += f", ошибок {fail}"
    Run.objects.create(repo=repo, action="sync", added=added,
                       reused=reused, note=note)
    log(f"готово: {ok} из {total}, новых {added}, повтор {reused}")
    return 0, added, reused


# ── синхронизация SRPM из каталога Vault ─────────────────────────────────
def _list_srpm_dir(url):
    """Читает HTML-листинг каталога и достаёт имена .src.rpm."""
    import re
    html = fetch(url, timeout=60).decode("utf-8", "replace")
    names = re.findall(r'href="([^"]*?\.src\.rpm)"', html)
    # только имена файлов без путей
    out = []
    for n in names:
        base = n.rsplit("/", 1)[-1]
        if base and base not in out:
            out.append(base)
    return out


def _srpm_name_evr(filename):
    """Разбирает имя SRPM на (имя_пакета, version, release).

    kernel-6.12.0-264.24.1.el10_3.src.rpm
      -> ("kernel", "6.12.0", "264.24.1.el10_3")
    lshw-B.02.20-9.el10.src.rpm
      -> ("lshw", "B.02.20", "9.el10")
    """
    if not filename.endswith(".src.rpm"):
        return None
    base = filename[:-8]
    parts = base.rsplit("-", 2)
    if len(parts) != 3:
        return None
    return parts[0], parts[1], parts[2]


def _newest_only(names, log=print):
    """Из списка SRPM оставляет только САМЫЕ НОВЫЕ версии каждого пакета.

    Vault хранит все версии за всю историю (kernel × 9, grafana × 5),
    из-за чего в хранилище копился мусор (305 файлов, 14 ГБ).

    Возвращает (оставшиеся_имена, сколько_отброшено).
    """
    import rpm as _rpm

    groups = {}
    unknown = []

    for name in names:
        parsed = _srpm_name_evr(name)
        if not parsed:
            unknown.append(name)
            continue
        pkg, ver, rel = parsed
        groups.setdefault(pkg, []).append((name, ver, rel))

    keep = list(unknown)
    dropped = 0

    for pkg, items in groups.items():
        if len(items) == 1:
            keep.append(items[0][0])
            continue

        newest = items[0]
        for cand in items[1:]:
            if _rpm.labelCompare(("", cand[1], cand[2]),
                                 ("", newest[1], newest[2])) > 0:
                newest = cand

        keep.append(newest[0])
        dropped += len(items) - 1

    if dropped:
        log(f"только последние версии: отброшено старых {dropped} "
            f"из {len(names)}")

    return keep, dropped


def sync_srpm_dir(repo, url, workers=6, log=print, skip_existing=True,
                  newest_only=True):
    """Скачивает SRPM из каталога Vault, которых ещё нет в хранилище.

    У Vault нет repodata — только HTML-листинг каталога Source/Packages.

    newest_only=True: качаем ТОЛЬКО последнюю версию каждого пакета.
    Vault хранит всю историю (kernel × 9 версий), без фильтра
    хранилище распухает на десятки ГБ мусора.
    """
    reset_cancel()
    started = time.time()

    url = url.rstrip("/") + "/"
    log(f"каталог: {url}")

    repo.upstream = url
    repo.save(update_fields=["upstream"])

    try:
        names = _list_srpm_dir(url)
    except Exception as e:
        log(f"листинг не прочитан: {e}")
        Run.objects.create(repo=repo, action="sync-failed",
                           note=f"листинг: {e}")
        return 1, 0, 0

    if not names:
        log("в каталоге нет .src.rpm")
        return 1, 0, 0

    log(f"в каталоге SRPM: {len(names)}")

    # Vault хранит ВСЕ версии — берём только последние
    if newest_only:
        names, dropped = _newest_only(names, log=log)
        if dropped:
            log(f"к скачиванию (последние версии): {len(names)}")

    # что уже есть в дереве — пропускаем
    existing = set()
    if skip_existing:
        existing = set(TreeFile.objects.filter(repo=repo)
                       .values_list("filename", flat=True))
        log(f"уже в хранилище: {len(existing)}")

    todo = [n for n in names if n not in existing]
    total = len(todo)
    log(f"к скачиванию: {total}")

    if not total:
        Run.objects.create(repo=repo, action="sync",
                           note=f"все {len(names)} SRPM уже есть")
        progress_done(repo.url_path)
        return 0, 0, 0

    os.makedirs(repo.tree_dir, exist_ok=True)
    progress_write(repo.url_path, {
        "action": "srpm", "done": 0, "total": total, "ok": 0, "fail": 0,
        "started": started, "pid": os.getpid()})

    done = ok = fail = added = reused = 0

    def work(name):
        if aborted():
            raise SyncCancelled()
        dst = os.path.join(repo.tree_dir, name)

        # если файл уже лежит на диске и не пустой — только учтём
        if os.path.isfile(dst) and os.path.getsize(dst) > 4096:
            blob, was_new = store.put_blob(dst)
            TreeFile.objects.update_or_create(
                repo=repo, filename=name, defaults={"blob": blob})
            return name, was_new, None

        tmp = dst + ".part"
        try:
            download(url + name, tmp, timeout=600, attempts=3)
            if os.path.getsize(tmp) < 4096:
                os.unlink(tmp)
                return name, False, "файл слишком мал"
            blob, was_new = store.put_blob(tmp)
            store.link_blob(blob, dst)
            os.unlink(tmp)
            TreeFile.objects.update_or_create(
                repo=repo, filename=name, defaults={"blob": blob})
            return name, was_new, None
        except SyncCancelled:
            if os.path.isfile(tmp):
                os.unlink(tmp)
            raise
        except Exception as e:
            if os.path.isfile(tmp):
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
            return name, False, str(e)[:120]

    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(work, n) for n in todo]
            for fut in as_completed(futures):
                done += 1
                try:
                    name, was_new, err = fut.result()
                except SyncCancelled:
                    raise
                except Exception:
                    fail += 1
                    continue
                if err:
                    fail += 1
                else:
                    ok += 1
                    if was_new:
                        added += 1
                    else:
                        reused += 1

                # счётчики обновляем на каждом шаге — цифры живые
                n_files, n_size = store.update_counts(repo)

                if done % 25 == 0 or done == total:
                    progress_write(repo.url_path, {
                        "action": "srpm", "done": done, "total": total,
                        "ok": ok, "fail": fail, "started": started,
                        "pid": os.getpid(),
                        "files": n_files, "bytes": n_size})
                    log(f"  {done}/{total} · ок {ok} · ошибок {fail}")
    except SyncCancelled:
        progress_done(repo.url_path)
        repo.refresh_counts()
        Run.objects.create(repo=repo, action="sync-cancelled",
                           note=f"остановлено на {done}/{total}")
        return 2, added, reused

    repo.refresh_counts()
    progress_done(repo.url_path)

    note = f"{url} · ок {ok} из {total}"
    if fail:
        note += f", ошибок {fail}"
    Run.objects.create(repo=repo, action="sync", added=added,
                       reused=reused, note=note)
    log(f"готово: {ok} из {total}, новых {added}, повтор {reused}")
    return 0, added, reused
