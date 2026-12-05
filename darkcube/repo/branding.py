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
]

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

    Возвращает список найденных вхождений:
    [(номер строки, строка, какое правило сработало)]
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
        for a, b in prof["rules"]:
            # ищем исходное слово, но не наше (DarkCube)
            if a in line and b not in line:
                found.append((i, line.rstrip()[:120], a))
                break
    return found


def scan_packages(root=None, limit=0):
    """Проверяет все spec-файлы в структуре пакетов.

    Возвращает отчёт: сколько проверено, сколько с остатками.
    """
    from .models import store_root
    from django.conf import settings

    root = root or getattr(settings, "PACKAGES_ROOT",
                           "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        return {"checked": 0, "clean": 0, "dirty": 0, "files": []}

    checked = clean = dirty = 0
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
                if len(dirty_files) < 50:
                    rel = os.path.relpath(path, root)
                    dirty_files.append({
                        "path": rel,
                        "hits": len(found),
                        "sample": found[0],
                    })
            else:
                clean += 1

    return {"checked": checked, "clean": clean, "dirty": dirty,
            "files": dirty_files}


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
