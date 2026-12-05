# -*- coding: utf-8 -*-
"""Распаковка SRPM в структуру пакетов.

SRPM → darkcube-packages/<Компонент>/<имя>/
        ├── <имя>.spec
        ├── sources/      архивы исходников
        └── patches/      патчи

Только *.spec и patches/ идут в Git. sources/ — в .gitignore.
"""
import os
import re
import shutil
import subprocess
import tempfile

SOURCE_EXT = (".tar.gz", ".tar.xz", ".tar.bz2", ".tar.zst", ".tar.lz",
              ".tgz", ".tbz2", ".txz", ".zip", ".jar", ".tar", ".gz",
              ".xz", ".bz2", ".zst", ".lz", ".7z")
PATCH_EXT = (".patch", ".diff")

# служебные файлы, которые не нужны в структуре
SKIP_NAMES = {"README.Fedora", "README.epel", "README.el", "sources",
              "sources.md5", "sources.sha256"}


def parse_srpm_name(filename):
    """Достаёт имя пакета из имени SRPM.

    bash-5.2.26-1.el10.src.rpm  →  bash
    acpica-tools-20240322-1.el10.src.rpm  →  acpica-tools
    """
    base = os.path.basename(filename)
    if base.endswith(".src.rpm"):
        base = base[:-len(".src.rpm")]
    elif base.endswith(".rpm"):
        base = base[:-len(".rpm")]

    # отрезаем версию и релиз: два последних сегмента,
    # но только если они похожи на версию (начинаются с цифры)
    parts = base.rsplit("-", 2)
    if len(parts) == 3 and parts[1][:1].isdigit():
        return parts[0]

    # запасной вариант: ищем первый сегмент, начинающийся с цифры
    chunks = base.split("-")
    for idx in range(len(chunks) - 1, 0, -1):
        if chunks[idx][:1].isdigit():
            return "-".join(chunks[:idx])

    return base


def parse_spec_name(spec_text):
    """Берёт имя пакета из директивы Name: в spec.

    Возвращает None, если имя содержит макрос (%{...}) или
    подстановку (%{?dist}) — такое имя нельзя использовать как каталог.
    """
    for line in spec_text.splitlines():
        m = re.match(r"^\s*Name\s*:\s*(\S+)", line, re.I)
        if m:
            name = m.group(1).strip()
            # макросы и подстановки не разворачиваем — берём из имени файла
            if "%" in name or "{" in name:
                return None
            return name
    return None


def is_source(name):
    low = name.lower()
    return any(low.endswith(ext) for ext in SOURCE_EXT)


def is_patch(name):
    low = name.lower()
    return any(low.endswith(ext) for ext in PATCH_EXT)


def unpack_srpm(srpm_path, dest_root, component, log=print):
    """Распаковывает один SRPM в dest_root/<component>/<name>/.

    Возвращает (name, распаковано: bool, причина отказа или None).
    """
    if not os.path.isfile(srpm_path):
        return None, False, "файл не найден"

    tmpdir = tempfile.mkdtemp(prefix="dcsrpm-")
    try:
        # 1. распаковываем SRPM во временный каталог
        p1 = subprocess.Popen(["rpm2cpio", srpm_path],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p2 = subprocess.Popen(["cpio", "-idm", "--quiet", "--no-absolute-filenames"],
                              stdin=p1.stdout, cwd=tmpdir,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p1.stdout.close()
        _out, err2 = p2.communicate(timeout=600)
        p1.wait(timeout=60)

        if p2.returncode != 0:
            return None, False, f"cpio: {err2.decode('utf-8', 'replace')[:120]}"

        files = [f for f in os.listdir(tmpdir)
                 if os.path.isfile(os.path.join(tmpdir, f))]
        if not files:
            return None, False, "SRPM пуст"

        # 2. имя: сначала из spec, иначе из имени файла
        name = None
        specs = [f for f in files if f.endswith(".spec")]
        if specs:
            try:
                with open(os.path.join(tmpdir, specs[0]),
                          encoding="utf-8", errors="replace") as f:
                    name = parse_spec_name(f.read())
            except OSError:
                pass
        if not name:
            name = parse_srpm_name(srpm_path)

        if not name or not re.match(r"^[A-Za-z0-9._+-]+$", name):
            return None, False, f"некорректное имя: {name}"

        # 3. создаём структуру
        pkg_dir = os.path.join(dest_root, component, name)
        src_dir = os.path.join(pkg_dir, "sources")
        pat_dir = os.path.join(pkg_dir, "patches")
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(pat_dir, exist_ok=True)

        spec_done = False
        for f in files:
            if f in SKIP_NAMES:
                continue
            s = os.path.join(tmpdir, f)
            low = f.lower()

            if low.endswith(".spec"):
                dst = os.path.join(pkg_dir, name + ".spec")
                shutil.copy2(s, dst)
                spec_done = True
            elif is_patch(f):
                shutil.copy2(s, os.path.join(pat_dir, f))
            elif is_source(f):
                shutil.copy2(s, os.path.join(src_dir, f))
            else:
                # документация, лицензии — в корень пакета
                shutil.copy2(s, os.path.join(pkg_dir, f))

        if not spec_done:
            return name, False, "нет .spec"

        return name, True, None

    except subprocess.TimeoutExpired:
        return None, False, "таймаут распаковки"
    except OSError as e:
        return None, False, str(e)[:120]
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
