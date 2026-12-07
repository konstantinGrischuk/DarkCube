# -*- coding: utf-8 -*-
"""Хранилище: дедупликация по SHA256 и деревья на жёстких ссылках.

Логика перенесена из dcrepo (store.py), но работает через Django ORM.
Один и тот же файл хранится на диске ОДИН раз; деревья ссылаются на него
жёсткими ссылками — место не дублируется.
"""
import hashlib
import os
import shutil

from .models import Blob, Repository, TreeFile, store_root

CHUNK = 1024 * 1024


def hash_file(path):
    """Возвращает (sha256, размер)."""
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
            size += len(b)
    return h.hexdigest(), size


def blob_path(sha):
    from .models import store_root
    return os.path.join(store_root(), "blobs", sha[:2], sha[2:4], sha)


def put_blob(path):
    """Кладёт файл в хранилище. Возвращает (blob, was_new)."""
    sha, size = hash_file(path)
    dst = blob_path(sha)

    if os.path.exists(dst):
        blob, _ = Blob.objects.get_or_create(sha256=sha,
                                             defaults={"size": size})
        return blob, False

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        os.link(path, dst)              # жёсткая ссылка — без копирования
    except OSError:
        shutil.copy2(path, dst)         # если разные ФС

    blob, created = Blob.objects.get_or_create(sha256=sha,
                                               defaults={"size": size})
    return blob, created


def link_blob(blob, dst_path):
    """Ставит жёсткую ссылку из блоба в дерево."""
    src = blob_path(blob.sha256)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)

    if os.path.exists(dst_path):
        try:
            if os.path.samefile(src, dst_path):
                return False
        except OSError:
            pass
        os.unlink(dst_path)

    try:
        os.link(src, dst_path)
    except OSError:
        shutil.copy2(src, dst_path)
    return True


def add_path(repo, src_path, filename=None):
    """Добавляет один файл в репозиторий.

    Возвращает (TreeFile, added: bool, reused: bool).
    """
    name = filename or os.path.basename(src_path)
    blob, was_new = put_blob(src_path)
    dst = os.path.join(repo.tree_dir, name)
    link_blob(blob, dst)

    tf, created = TreeFile.objects.update_or_create(
        repo=repo, filename=name, defaults={"blob": blob})
    return tf, was_new, not was_new


def add_directory(repo, src_dir, flat=False):
    """Добавляет каталог целиком. Возвращает (added, reused)."""
    added = reused = 0
    seen = set()

    for dirpath, _dirs, files in os.walk(src_dir):
        for f in files:
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, src_dir) if not flat else f
            tf, was_new, was_reused = add_path(repo, path, rel)
            seen.add(rel)
            if was_new:
                added += 1
            else:
                reused += 1

    # убираем записи о файлах, которых больше нет
    for tf in repo.treefile_set.all():
        if tf.filename not in seen:
            disk = os.path.join(repo.tree_dir, tf.filename)
            try:
                os.unlink(disk)
            except OSError:
                pass
            tf.delete()

    repo.refresh_counts()
    return added, reused


def stats():
    """Сводка по хранилищу — с реальным местом на диске."""
    from django.db.models import Count, Sum

    blob_agg = Blob.objects.aggregate(n=Count("id"), s=Sum("size"))
    tree_agg = TreeFile.objects.aggregate(n=Count("id"), s=Sum("blob__size"))

    blob_bytes = blob_agg["s"] or 0
    tree_bytes = tree_agg["s"] or 0
    saved = max(0, tree_bytes - blob_bytes)

    # ОДИН обход всего хранилища: жёсткие ссылки считаются один раз
    disk = _du_tree(store_root())

    return {
        "blobs": blob_agg["n"] or 0,
        "blob_bytes": blob_bytes,
        "tree_files": tree_agg["n"] or 0,
        "tree_bytes": tree_bytes,
        "repos": Repository.objects.filter(removed=False).count(),
        "saved_bytes": saved,
        "saved_pct": round(100.0 * saved / tree_bytes, 1) if tree_bytes else 0.0,
        "disk_blobs": disk.get("blobs", 0),
        "disk_trees": disk.get("trees", 0),
        "disk_total": disk.get("total", 0),
        "disk_inodes": disk.get("inodes", 0),
        "disk_files": disk.get("files", 0),
    }


def _du_tree(root):
    """Реальный размер хранилища с учётом жёстких ссылок.

    Обходит корень ОДИН раз и запоминает inode — поэтому файл,
    на который ссылаются несколько деревьев, считается только раз.
    """
    seen = set()
    res = {"blobs": 0, "trees": 0, "total": 0, "inodes": 0, "files": 0}

    if not os.path.isdir(root):
        return res

    blobs_dir = os.path.join(root, "blobs")
    trees_dir = os.path.join(root, "trees")

    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            fp = os.path.join(dirpath, f)
            try:
                st = os.lstat(fp)
            except OSError:
                continue

            res["files"] += 1
            key = (st.st_dev, st.st_ino)
            if key in seen:
                continue
            seen.add(key)
            res["inodes"] += 1
            res["total"] += st.st_size

            if dirpath.startswith(blobs_dir):
                res["blobs"] += st.st_size
            elif dirpath.startswith(trees_dir):
                res["trees"] += st.st_size

    return res
def _du(path):
    """Реальный размер каталога с учётом жёстких ссылок (как du)."""
    seen = set()
    total = 0
    if not os.path.isdir(path):
        return 0
    for dirpath, _dirs, files in os.walk(path):
        for f in files:
            fp = os.path.join(dirpath, f)
            try:
                st = os.lstat(fp)
            except OSError:
                continue
            key = (st.st_dev, st.st_ino)
            if key in seen:
                continue
            seen.add(key)
            total += st.st_size
    return total
def gc(dry_run=False):
    """Сборка мусора в хранилище.

    Убирает три вида мусора:
      1. блобы, на которые не ссылается ни одно дерево;
      2. файлы в trees, которых нет в базе (остатки сбоев);
      3. деревья удалённых репозиториев.

    Возвращает отчёт словарём.
    """
    import shutil

    report = {
        "blobs": 0, "blob_bytes": 0,
        "files": 0, "file_bytes": 0,
        "trees": 0, "tree_bytes": 0,
        "freed": 0,
    }

    root = store_root()
    trees_root = os.path.join(root, "trees")
    blobs_root = os.path.join(root, "blobs")

    # ── 1. блобы без ссылок ──────────────────────────────────────────
    orphans = Blob.objects.filter(treefile__isnull=True)
    for b in orphans:
        report["blobs"] += 1
        report["blob_bytes"] += b.size
        if not dry_run:
            try:
                os.unlink(b.path)
            except OSError:
                pass
            b.delete()

    # ── 2. файлы в trees без записи в базе ───────────────────────────
    known = set()
    for repo in Repository.objects.filter(removed=False):
        base = repo.url_path.strip("/")
        for fn in TreeFile.objects.filter(repo=repo).values_list("filename", flat=True):
            known.add(f"{base}/{fn}")

    if os.path.isdir(trees_root):
        for dirpath, _dirs, files in os.walk(trees_root):
            rel_dir = os.path.relpath(dirpath, trees_root).replace(os.sep, "/")
            if rel_dir == ".":
                rel_dir = ""
            for f in files:
                rel = f"{rel_dir}/{f}" if rel_dir else f
                if rel in known:
                    continue
                fp = os.path.join(dirpath, f)
                try:
                    size = os.path.getsize(fp)
                except OSError:
                    continue
                report["files"] += 1
                report["file_bytes"] += size
                if not dry_run:
                    try:
                        os.unlink(fp)
                    except OSError:
                        pass

    # ── 3. деревья удалённых репозиториев ────────────────────────────
    for repo in Repository.objects.filter(removed=True):
        d = repo.tree_dir
        if not os.path.isdir(d):
            continue
        try:
            size = sum(os.path.getsize(os.path.join(dp, f))
                       for dp, _ds, fs in os.walk(d) for f in fs)
        except OSError:
            size = 0
        report["trees"] += 1
        report["tree_bytes"] += size
        if not dry_run:
            shutil.rmtree(d, ignore_errors=True)

    # ── 4. пустые каталоги ───────────────────────────────────────────
    if not dry_run and os.path.isdir(trees_root):
        for dirpath, dirs, files in os.walk(trees_root, topdown=False):
            if dirpath == trees_root:
                continue
            try:
                if not os.listdir(dirpath):
                    os.rmdir(dirpath)
            except OSError:
                pass

    report["freed"] = (report["blob_bytes"] + report["file_bytes"]
                       + report["tree_bytes"])
    return report
def reindex(repo, log=print):
    """Пересчитывает дерево по файлам на диске и заносит их в базу.

    Нужно, когда файлы скачаны, но записи в базе отсутствуют
    (например, после сбоя при синхронизации).
    """
    import os as _os

    tree = repo.tree_dir
    if not _os.path.isdir(tree):
        log(f"каталога нет: {tree}")
        return 0, 0

    added = 0
    existed = 0
    for name in sorted(_os.listdir(tree)):
        path = _os.path.join(tree, name)
        if not _os.path.isfile(path) or name.endswith(".part"):
            continue
        try:
            blob, was_new = put_blob(path)
        except OSError as e:
            log(f"  пропуск {name}: {e}")
            continue

        link_blob(blob, path)
        _, created = TreeFile.objects.update_or_create(
            repo=repo, filename=name, defaults={"blob": blob})
        if created:
            added += 1
        else:
            existed += 1

    repo.refresh_counts()
    return added, existed

def update_counts(repo):
    """Пересчитывает files и size_total прямо из TreeFile.

    Используется при каждом тике прогресса, чтобы страница
    показывала живые цифры, не дожидаясь конца синхронизации.
    """
    from django.db.models import Count, Sum

    agg = TreeFile.objects.filter(repo=repo).aggregate(
        n=Count("id"), s=Sum("blob__size"))
    files = agg["n"] or 0
    size = agg["s"] or 0
    if repo.files != files or repo.size_total != size:
        Repository.objects.filter(pk=repo.pk).update(
            files=files, size_total=size)
        repo.files = files
        repo.size_total = size
    return files, size

def safe_gc(dry_run=False, log=print):
    """Безопасная сборка мусора — НЕ трогает repodata и .git.

    Убирает только:
      1. blobs без ссылок в TreeFile;
      2. пустые файлы (0 байт) в blobs.

    НЕ трогает:
      - repodata (createrepo пересоздаёт);
      - файлы в trees, даже если их нет в БД (могут быть repodata);
      - .git.
    """
    report = {"blobs": 0, "blob_bytes": 0, "empty": 0, "freed": 0}

    root = store_root()
    blobs_root = os.path.join(root, "blobs")

    # 1. blobs без ссылок
    orphans = Blob.objects.filter(treefile__isnull=True)
    for b in orphans:
        report["blobs"] += 1
        report["blob_bytes"] += b.size
        if not dry_run:
            try:
                os.unlink(b.path)
            except OSError:
                pass
            b.delete()

    # 2. пустые файлы в blobs
    if os.path.isdir(blobs_root):
        for dirpath, _dirs, files in os.walk(blobs_root):
            for f in files:
                fp = os.path.join(dirpath, f)
                try:
                    if os.path.getsize(fp) != 0:
                        continue
                except OSError:
                    continue
                report["empty"] += 1
                if not dry_run:
                    try:
                        os.unlink(fp)
                    except OSError:
                        pass

    report["freed"] = report["blob_bytes"]
    log("gc: blobs без ссылок %d (%.1f МБ), пустых %d"
        % (report["blobs"], report["blob_bytes"] / 2**20, report["empty"]))
    return report


def verify_repos(log=print):
    """Проверяет целостность репозиториев.

    Возвращает список проблем: пустые repomd.xml, битые RPM.
    """
    import subprocess

    root = store_root()
    trees = os.path.join(root, "trees")
    problems = []

    if not os.path.isdir(trees):
        return problems

    for dirpath, _dirs, files in os.walk(trees):
        # пустой repomd.xml
        if os.path.basename(dirpath) == "repodata":
            rp = os.path.join(dirpath, "repomd.xml")
            if os.path.isfile(rp):
                try:
                    if os.path.getsize(rp) == 0:
                        problems.append(("repomd", rp, "0 байт"))
                except OSError:
                    pass
            continue

        # битые RPM
        for f in files:
            if not f.endswith(".rpm"):
                continue
            fp = os.path.join(dirpath, f)
            try:
                if os.path.getsize(fp) == 0:
                    problems.append(("rpm", fp, "0 байт"))
                    continue
                p = subprocess.run(["rpm", "-qp", fp],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.PIPE,
                                   text=True, timeout=30)
                if p.returncode != 0:
                    problems.append(("rpm", fp, (p.stderr or "").strip()[:80]))
            except (subprocess.TimeoutExpired, OSError):
                pass

    if problems:
        log("найдено проблем: " + str(len(problems)))
        for kind, path, why in problems[:10]:
            log("  %s: %s — %s" % (kind, path, why))
    else:
        log("репозитории в порядке")

    return problems


def repair_repos(log=print):
    """Удаляет битые файлы и пересоздаёт repodata."""
    import shutil
    import subprocess

    problems = verify_repos(log=log)
    if not problems:
        return {"ok": True, "removed": 0, "repos": 0}

    removed = 0
    touched = set()

    for kind, path, _why in problems:
        try:
            if kind == "rpm":
                os.unlink(path)
                removed += 1
                touched.add(os.path.dirname(path))
            elif kind == "repomd":
                touched.add(os.path.dirname(os.path.dirname(path)))
        except OSError:
            pass

    # пересоздаём repodata
    repos = 0
    for d in touched:
        try:
            shutil.rmtree(os.path.join(d, "repodata"), ignore_errors=True)
            p = subprocess.run(["createrepo_c", "--quiet", "--database", d],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT,
                               text=True, timeout=1800)
            if p.returncode == 0:
                repos += 1
                log("repodata пересоздана: " + d)
            else:
                log("ошибка createrepo: " + d + " — " + (p.stdout or "")[:100])
        except (subprocess.TimeoutExpired, OSError) as e:
            log("ошибка: " + str(e)[:100])

    return {"ok": True, "removed": removed, "repos": repos}
