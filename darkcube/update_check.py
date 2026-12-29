#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""update_check.py — проверка обновлений по спекам DarkCube (только чтение, ничего не меняет).

Что делает:
  1) обходит все *.spec в darkcube-packages/;
  2) извлекает Name, Version, Release, URL, Source0..N;
  3) для ссылок на github/gitlab — угадывает репозиторий (owner/repo), спрашивает последний тег
     через `git ls-remote --tags` (без скачивания!) и сравнивает версии (версии из тегов);
  4) выводит таблицу: пакет | версия в спеке | последняя у апстрима | отставание | репо.

Запуск:
    python3 update_check.py                 # весь отчёт
    python3 update_check.py --limit 50      # первые 50 пакетов
    python3 update_check.py --json out.json # сохранить машинный отчёт
    python3 update_check.py --only git      # только пакеты с git-ссылками
    python3 update_check.py --since 1.2.0   # показать только отстающие (все, у кого есть новее)

Замечания:
  - «версия» может быть записана через %{...} (макросы) — такие пакеты помечаются и в сравнение не идут;
  - сравнение версий — грубое (числовые сегменты); для точности — rpmdev-vercmp, если он есть;
  - сетевые запросы (git ls-remote) идут с таймаутом; кэш ответов на 6 часов в /tmp/update_check_cache.json;
  - скрипт НИЧЕГО не меняет: только читает спеки и спрашивает апстрим.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DEFAULT_ROOT = "/home/user/PycharmProjects/DarkCube/darkcube-packages"
CACHE_FILE = "/tmp/update_check_cache.json"
CACHE_TTL = 6 * 3600  # 6 часов

RE_NAME = re.compile(r"^Name:\s*(\S+)", re.M)
RE_VER = re.compile(r"^Version:\s*(\S+)", re.M)
RE_REL = re.compile(r"^Release:\s*(\S+)", re.M)
RE_URL = re.compile(r"^URL:\s*(\S+)", re.M)
RE_SOURCE = re.compile(r"^Source\s*(\d*)\s*:\s*(\S+)", re.M)
RE_MACRO = re.compile(r"%\{[^}]*\}|%[A-Za-z_][A-Za-z0-9_]*")

GIT_HOSTS = ("github.com", "gitlab.com", "gitlab.gnome.org", "git.sr.ht", "codeberg.org",
             "invent.kde.org", "git.freedesktop.org", "gitlab.freedesktop.org")


def load_cache():
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        now = time.time()
        return {k: v for k, v in data.items() if now - v.get("ts", 0) < CACHE_TTL}
    except Exception:
        return {}


def save_cache(cache):
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def read_spec(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    m = RE_NAME.search(text)
    name = m.group(1) if m else os.path.basename(path)[:-5]
    if RE_MACRO.search(name):
        parts = path.replace("\\", "/").split("/")
        name = parts[-2] if len(parts) >= 2 else name
    m = RE_VER.search(text)
    version = m.group(1) if m else ""
    m = RE_REL.search(text)
    release = m.group(1) if m else ""
    m = RE_URL.search(text)
    url = m.group(1) if m else ""
    sources = [s[1] for s in RE_SOURCE.findall(text)]
    return {"path": path, "name": name, "version": version, "release": release,
            "url": url, "sources": sources}


def guess_repo(spec):
    """Пытается найти github/gitlab owner/repo в URL/Source."""
    for s in [spec["url"]] + spec["sources"]:
        if not s:
            continue
        for host in GIT_HOSTS:
            if host in s:
                # .../<owner>/<repo>...
                after = s.split(host, 1)[1].lstrip("/")
                parts = after.split("/")
                if len(parts) >= 2:
                    owner = parts[0]
                    repo = parts[1].replace(".git", "")
                    # github release/archive URLs: owner/repo/...
                    return host, owner, repo, s
    return None


def norm_version(v):
    """Грубое сравнение: берём числовые сегменты."""
    v = re.sub(r"^[vV]", "", v.strip())
    parts = re.findall(r"\d+", v)
    return tuple(int(p) for p in parts[:4]) if parts else (0,)


def latest_tag(host, owner, repo, cache, timeout=20):
    key = "%s/%s/%s" % (host, owner, repo)
    if key in cache:
        return cache[key].get("tag")
    url = "https://%s/%s/%s.git" % (host, owner, repo)
    try:
        p = subprocess.run(["git", "ls-remote", "--tags", url],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=timeout, text=True)
        tags = []
        for line in (p.stdout or "").splitlines():
            if "refs/tags/" in line:
                t = line.split("refs/tags/", 1)[1]
                if not t.endswith("^{}"):
                    tags.append(t)
        def _is_prerelease(t):
            tl = t.lower()
            return any(x in tl for x in ("rc", "alpha", "beta", "dev", "pre", "snapshot", "nightly"))
        tags = [t for t in tags if not _is_prerelease(t)]
        tag = max(tags, key=norm_version) if tags else None
    except Exception:
        tag = None
    cache[key] = {"tag": tag, "ts": time.time()}
    return tag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", default="/home/user/PycharmProjects/DarkCube/storage/build/update_report.json")
    ap.add_argument("--only", choices=["all", "git"], default="all")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    specs = []
    for dirpath, _, files in os.walk(args.root):
        for fn in files:
            if fn.endswith(".spec"):
                specs.append(os.path.join(dirpath, fn))
    specs.sort()
    if args.limit:
        specs = specs[:args.limit]

    cache = load_cache()
    rows = []
    for path in specs:
        spec = read_spec(path)
        if not spec:
            continue
        repo = guess_repo(spec)
        macro = bool(RE_MACRO.search(spec["version"]))
        row = {
            "name": spec["name"], "version": spec["version"], "release": spec["release"],
            "macro": macro, "repo": None, "latest": None, "outdated": None,
            "path": os.path.relpath(path, args.root),
        }
        if repo:
            host, owner, reponame, src = repo
            row["repo"] = "%s/%s/%s" % (host, owner, reponame)
        rows.append(row)

    if args.only == "git":
        rows = [r for r in rows if r["repo"]]

    # сетевые запросы параллельно
    to_check = [r for r in rows if r["repo"] and not r["macro"]]
    print("Проверяю %d пакетов (из %d; с git-ссылкой: %d)..." %
          (len(to_check), len(rows), sum(1 for r in rows if r["repo"])), file=sys.stderr)
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        fut = {}
        for r in to_check:
            host, owner, reponame = r["repo"].split("/", 2)
            fut[ex.submit(latest_tag, host, owner, reponame, cache)] = r
        for f in as_completed(fut):
            r = fut[f]
            tag = f.result()
            if not tag:
                continue
            r["latest"] = tag
            if norm_version(tag) > norm_version(r["version"]):
                r["outdated"] = True
            else:
                r["outdated"] = False
    save_cache(cache)

    out = [r for r in rows if r["outdated"] is True]
    seen = set(); dedup = []
    for r in out:
        if r["name"] in seen:
            continue
        seen.add(r["name"]); dedup.append(r)
    out = dedup
    # таблица
    w = max([len(r["name"]) for r in out] + [4])
    print("%-*s  %-16s  %-16s  %s" % (w, "пакет", "в спеке", "у апстрима", "репозиторий"))
    print("-" * (w + 2 + 16 + 2 + 16 + 2 + 40))
    for r in sorted(out, key=lambda x: x["name"].lower()):
        print("%-*s  %-16s  %-16s  %s" % (w, r["name"], r["version"], r["latest"] or "-", r["repo"] or "-"))
    print("\nИтого: проверено %d, отстают %d, с git-ссылкой %d, версия через макрос %d" % (
        len(to_check), len(out), sum(1 for r in rows if r["repo"]),
        sum(1 for r in rows if r["macro"])))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        print("JSON: " + args.json)


if __name__ == "__main__":
    main()
