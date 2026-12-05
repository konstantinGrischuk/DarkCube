# -*- coding: utf-8 -*-
"""Сервер репозиториев: управление, раздача файлов, API."""
import json
import mimetypes
import os
import re
import shutil

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import (FileResponse, Http404, HttpResponse,
                         HttpResponseForbidden, HttpResponseNotModified,
                         JsonResponse, StreamingHttpResponse)
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import http_date
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from . import store
from .models import Blob, Repository, Run, TreeFile, store_root

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


# ── страница управления ──────────────────────────────────────────────────
@login_required
def repo_page(request):
    """Список репозиториев: публичные и приватные."""
    public = Repository.objects.filter(removed=False, visibility="public")
    private = Repository.objects.filter(removed=False, visibility="private")

    return render(request, "repo/repo.html", {
        "title": "Репозитории",
        "crumbs": [{"label": "Обзор", "url": "/"},
                   {"label": "Репозитории"}],
        "public": public,
        "private": private,
        "stats": store.stats(),
        "runs": Run.objects.all()[:20],
        "store_root": store_root(),
        "base_url": request.build_absolute_uri("/"),
    })


@login_required
@require_http_methods(["POST"])
def repo_add(request):
    """Добавляет каталог в репозиторий."""
    url_path = (request.POST.get("url_path") or "").strip("/")
    src = (request.POST.get("source") or "").strip()
    visibility = request.POST.get("visibility") or "public"

    if not url_path or not src:
        messages.error(request, "Укажите путь в URL и исходный каталог")
        return redirect("repo_page")

    if not os.path.isdir(src):
        messages.error(request, f"Нет каталога: {src}")
        return redirect("repo_page")

    parts = url_path.split("/")
    family = parts[0] if len(parts) > 0 else "darkcube"
    release = parts[1] if len(parts) > 1 else "10"
    component = parts[2] if len(parts) > 2 else "BaseOS"
    arch = parts[3] if len(parts) > 3 else "x86_64"

    repo, created = Repository.objects.get_or_create(
        url_path=url_path,
        defaults={"family": family, "release": release,
                  "component": component, "arch": arch,
                  "visibility": visibility})

    added, reused = store.add_directory(repo, src)
    Run.objects.create(repo=repo, action="add", added=added, reused=reused,
                       note=f"источник {src}")

    messages.success(
        request,
        f"{repo.url_path}: новых {added}, переиспользовано {reused}")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_delete(request, rid):
    """Удаляет репозиторий из хранилища."""
    repo = get_object_or_404(Repository, pk=rid)
    name = repo.url_path
    shutil.rmtree(repo.tree_dir, ignore_errors=True)
    repo.treefile_set.all().delete()
    repo.removed = True
    repo.files = 0
    repo.bytes_ = 0
    repo.save()
    Run.objects.create(repo=repo, action="remove", note=f"удалён {name}")
    messages.success(request, f"Репозиторий {name} удалён")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_toggle(request, rid):
    """Переносит репозиторий между открытым и приватным путём.

    Снимаем «приватный» → репозиторий переезжает в darkcube/...
    Ставим «приватный» → переезжает в private/...
    Файлы переносятся жёсткими ссылками, блобы не дублируются.
    """
    import shutil

    repo = get_object_or_404(Repository, pk=rid)
    old_path = repo.url_path

    # вычисляем новый путь
    if repo.visibility == "private":
        new_path = old_path[len("private/"):] if old_path.startswith("private/") \
            else old_path
        new_vis = "public"
    else:
        new_path = old_path if old_path.startswith("private/") \
            else "private/" + old_path
        new_vis = "private"

    new_path = new_path.strip("/")

    if Repository.objects.filter(url_path=new_path).exclude(pk=repo.pk).exists():
        messages.error(request, f"Путь {new_path} уже занят")
        return redirect("repo_page")

    old_dir = repo.tree_dir

    # временно меняем путь, чтобы получить новый tree_dir
    repo.url_path = new_path
    new_dir = repo.tree_dir

    # переносим файлы
    if os.path.isdir(old_dir) and old_dir != new_dir:
        os.makedirs(new_dir, exist_ok=True)
        for name in os.listdir(old_dir):
            src = os.path.join(old_dir, name)
            dst = os.path.join(new_dir, name)
            if not os.path.isfile(src):
                continue
            if os.path.exists(dst):
                os.unlink(dst)
            try:
                os.link(src, dst)        # жёсткая ссылка
            except OSError:
                shutil.copy2(src, dst)
            os.unlink(src)
        shutil.rmtree(old_dir, ignore_errors=True)

    repo.visibility = new_vis
    repo.save(update_fields=["url_path", "visibility"])

    Run.objects.create(repo=repo, action="move",
                       note=f"{old_path} → {new_path}")
    messages.success(
        request,
        f"Перенесён: {old_path} → {new_path} "
        f"({repo.get_visibility_display()})")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_gc(request):
    """Сборка мусора: блобы-сироты, лишние файлы, деревья удалённых."""
    rep = store.gc()

    parts = []
    if rep["blobs"]:
        parts.append(f"блобов {rep['blobs']}")
    if rep["files"]:
        parts.append(f"файлов {rep['files']}")
    if rep["trees"]:
        parts.append(f"деревьев {rep['trees']}")

    if parts:
        text = ("Удалено: " + ", ".join(parts) +
                f". Освобождено {rep['freed'] / 1048576:.1f} МБ")
    else:
        text = "Мусора нет — всё чисто"

    Run.objects.create(action="gc",
                       note=text[:200])
    messages.success(request, text)
    return redirect("repo_page")


# ── раздача файлов ───────────────────────────────────────────────────────
def _find_repo_for_path(path):
    """Ищет репозиторий, которому принадлежит путь."""
    clean = path.strip("/")
    best = None
    for repo in Repository.objects.filter(removed=False):
        up = repo.url_path.strip("/")
        if clean == up or clean.startswith(up + "/"):
            if best is None or len(up) > len(best.url_path.strip("/")):
                best = repo
    return best


def _can_read(request, repo):
    """Проверяет доступ к репозиторию."""
    if repo is None:
        return True                 # отдадим 404 дальше
    if repo.is_public:
        return True
    # приватный: только вошедший пользователь
    return request.user.is_authenticated


def serve_file(request, path):
    """Отдаёт файл или листинг каталога.

    Поддерживает Range (докачка RPM) и ETag (кэш dnf).
    """
    repo = _find_repo_for_path(path)

    if not _can_read(request, repo):
        return HttpResponseForbidden(
            "приватный репозиторий — требуется вход")

    root = os.path.join(store_root(), "trees")
    full = os.path.abspath(os.path.join(root, path.strip("/")))

    if not full.startswith(os.path.abspath(root) + os.sep) and \
            full != os.path.abspath(root):
        return HttpResponseForbidden("путь вне хранилища")

    if os.path.isdir(full):
        return _dir_listing(request, path, full)

    if not os.path.isfile(full):
        raise Http404("файл не найден")

    st = os.stat(full)
    etag = '"%x-%x"' % (int(st.st_mtime), st.st_size)

    if request.headers.get("If-None-Match") == etag:
        resp = HttpResponseNotModified()
        resp["ETag"] = etag
        return resp

    # диапазонная докачка
    rng = request.headers.get("Range")
    start, end = 0, st.st_size - 1
    partial = False

    if rng:
        m = RANGE_RE.match(rng.strip())
        if m:
            a, b = m.group(1), m.group(2)
            if a:
                start = int(a)
                end = int(b) if b else st.st_size - 1
            elif b:
                start = max(0, st.st_size - int(b))
            if start > end or start >= st.st_size:
                resp = HttpResponse(status=416)
                resp["Content-Range"] = f"bytes */{st.st_size}"
                return resp
            partial = True

    length = end - start + 1
    ctype, _ = mimetypes.guess_type(full)
    if full.endswith(".xml"):
        ctype = "text/xml; charset=utf-8"
    ctype = ctype or "application/octet-stream"

    def stream():
        with open(full, "rb") as f:
            f.seek(start)
            left = length
            while left > 0:
                chunk = f.read(min(256 * 1024, left))
                if not chunk:
                    break
                yield chunk
                left -= len(chunk)

    resp = StreamingHttpResponse(stream(), status=206 if partial else 200,
                                 content_type=ctype)
    resp["Content-Length"] = str(length)
    resp["ETag"] = etag
    resp["Accept-Ranges"] = "bytes"
    resp["Last-Modified"] = http_date(st.st_mtime)
    if partial:
        resp["Content-Range"] = f"bytes {start}-{end}/{st.st_size}"
    return resp


def _dir_listing(request, path, full):
    """HTML-список каталога."""
    root = os.path.join(store_root(), "trees")
    rel = os.path.relpath(full, root).replace(os.sep, "/")
    if rel == ".":
        rel = ""

    parts = [p for p in rel.split("/") if p]
    up = "/" + "/".join(parts[:-1]) + "/" if parts else "/"

    entries = []
    try:
        for name in sorted(os.listdir(full), key=lambda n: (
                not os.path.isdir(os.path.join(full, n)), n.lower())):
            fp = os.path.join(full, name)
            is_dir = os.path.isdir(fp)
            link = f"/{rel + '/' if rel else ''}{name}{'/' if is_dir else ''}"
            try:
                size = "—" if is_dir else f"{os.path.getsize(fp) / 1024:.1f} КБ"
            except OSError:
                size = "?"
            entries.append({"name": name, "dir": is_dir, "link": link,
                            "size": size})
    except OSError as e:
        return HttpResponseForbidden(f"не читается: {e}")

    return render(request, "repo/listing.html", {
        "title": f"/{rel}",
        "rel": rel,
        "parts": parts,
        "up": up,
        "entries": entries,
        "crumbs": [{"label": "Репозитории", "url": "/repo/"},
                   {"label": f"/{rel}"}],
    })


# ── API ──────────────────────────────────────────────────────────────────
@csrf_exempt
def api_status(request):
    st = store.stats()
    st["root"] = store_root()
    st["version"] = "1.0"
    return JsonResponse(st)


@csrf_exempt
def api_repos(request):
    rows = []
    for r in Repository.objects.filter(removed=False):
        rows.append({
            "id": r.id,
            "family": r.family,
            "release": r.release,
            "component": r.component,
            "arch": r.arch,
            "visibility": r.visibility,
            "url_path": r.url_path,
            "files": r.files,
            "bytes": r.bytes_,
            "updated": r.updated.strftime("%Y-%m-%d %H:%M:%S"),
            "upstream": r.upstream,
            "signed": 1 if r.signed else 0,
        })
    return JsonResponse({"repos": rows})


@csrf_exempt
def api_runs(request):
    rows = []
    for r in Run.objects.all()[:25]:
        rows.append({
            "id": r.id,
            "action": r.action,
            "ts": r.ts.strftime("%Y-%m-%d %H:%M:%S"),
            "added": r.added,
            "reused": r.reused,
            "note": r.note,
            "tree": r.repo.url_path if r.repo else "—",
        })
    return JsonResponse({"runs": rows})


# ── синхронизация по URL ─────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def repo_sync(request):
    """Добавляет/обновляет репозиторий из удалённого URL.

    Пример: https://vault.almalinux.org/10.3/BaseOS/x86_64/os
    """
    from . import sync as syncmod
    import subprocess
    import sys

    url = (request.POST.get("url") or "").strip()
    url_path = (request.POST.get("url_path") or "").strip("/")
    visibility = request.POST.get("visibility") or "private"
    limit = request.POST.get("limit") or "0"

    if not url:
        messages.error(request, "Укажите URL репозитория")
        return redirect("repo_page")

    # путь в URL: если не задан — выводим из адреса
    if not url_path:
        from urllib.parse import urlparse
        p = urlparse(url).path.strip("/")
        url_path = "private/" + p if visibility == "private" else p

    parts = url_path.split("/")
    base = parts[1:] if parts[0] in ("private", "darkcube") else parts
    family = base[0] if len(base) > 0 else "almalinux"
    release = base[1] if len(base) > 1 else "10"
    component = base[2] if len(base) > 2 else "BaseOS"
    arch = base[3] if len(base) > 3 else "x86_64"
    if arch == "os":
        arch = "x86_64"

    repo, _created = Repository.objects.get_or_create(
        url_path=url_path,
        defaults={"family": family, "release": release,
                  "component": component, "arch": arch,
                  "visibility": visibility,
                  "kind": "meta"})

    # запускаем отдельным процессом, чтобы не держать запрос
    script = (
        "import os, sys, django\n"
        f"sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'darkcube.settings')\n"
        "django.setup()\n"
        "from repo import sync\n"
        "from repo.models import Repository\n"
        f"r = Repository.objects.get(pk={repo.pk})\n"
        f"sync.sync_repo(r, {url!r}, limit={int(limit or 0)})\n"
    )

    log_file = os.path.join(store_root(), "sync.log")
    with open(log_file, "a") as lf:
        lf.write(f"\n=== {url} → {url_path} ===\n")
        lf.flush()
        subprocess.Popen(
            [sys.executable, "-c", script],
            stdout=lf, stderr=lf, start_new_session=True)

    Run.objects.create(repo=repo, action="sync-start", note=url)
    messages.success(request,
                     f"Синхронизация {url_path} запущена в фоне")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_cancel(request):
    """Останавливает синхронизацию.

    Ставит флаг на диске (его видит процесс синхронизации),
    затем добивает процесс по PID из progress.json.
    """
    import signal
    import time as _t
    from . import sync as syncmod

    # 1. флаг остановки — рабочие потоки проверяют его при каждой порции
    syncmod.cancel()

    # 2. добиваем процесс, если он не отреагировал
    killed = []
    jobs = syncmod.read_progress()
    for key, job in jobs.items():
        pid = job.get("pid")
        if not pid:
            continue
        try:
            os.kill(int(pid), signal.SIGTERM)
            killed.append(str(pid))
        except ProcessLookupError:
            pass
        except PermissionError:
            pass

    # 3. даём секунду и снимаем SIGKILL, если жив
    if killed:
        _t.sleep(1.5)
        for pid_str in killed:
            try:
                os.kill(int(pid_str), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    # 4. чистим прогресс и незавершённые файлы
    for key in jobs:
        syncmod.progress_done(key)

    Run.objects.create(
        action="sync-cancel",
        note="остановлено" + (f", процессы: {', '.join(killed)}" if killed else ""))
    messages.warning(
        request,
        "Синхронизация остановлена" +
        (f" (процессы: {', '.join(killed)})" if killed else ""))

    return redirect("repo_page")


@login_required
def repo_progress(request):
    """JSON с прогрессом синхронизации для страницы."""
    from . import sync as syncmod
    return JsonResponse({"jobs": syncmod.read_progress()})


@login_required
@require_http_methods(["POST"])
def repo_sync_srpm(request):
    """Скачивает все SRPM из каталога Vault, которых нет в хранилище."""
    import subprocess
    import sys

    url = (request.POST.get("url") or "").strip()
    url_path = (request.POST.get("url_path") or "").strip("/")
    visibility = request.POST.get("visibility") or "private"
    workers = request.POST.get("workers") or "6"

    if not url:
        messages.error(request, "Укажите адрес каталога SRPM")
        return redirect("repo_page")

    if not url_path:
        from urllib.parse import urlparse
        p = urlparse(url).path.strip("/").replace("Source/", "").replace("Packages", "")
        url_path = "private/srpm/" + "/".join(
            [x for x in p.split("/") if x])

    parts = url_path.split("/")
    base = parts[1:] if parts[0] in ("private", "darkcube") else parts
    family = base[0] if len(base) > 0 else "almalinux"
    release = base[1] if len(base) > 1 else "10.3"
    component = base[2] if len(base) > 2 else "BaseOS"

    repo, _ = Repository.objects.get_or_create(
        url_path=url_path,
        defaults={"family": family, "release": release,
                  "component": component, "arch": "src",
                  "visibility": visibility, "kind": "srpm"})

    # если репозиторий уже есть — обновим тип
    if repo.kind != "srpm":
        repo.kind = "srpm"
        repo.save(update_fields=["kind"])

    script = (
        "import os, sys, django\n"
        f"sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'darkcube.settings')\n"
        "django.setup()\n"
        "from repo import sync\n"
        "from repo.models import Repository\n"
        f"r = Repository.objects.get(pk={repo.pk})\n"
        f"sync.sync_srpm_dir(r, {url!r}, workers={int(workers)})\n"
    )

    log_file = os.path.join(store_root(), "sync.log")
    with open(log_file, "a") as lf:
        lf.write(f"\n=== SRPM: {url} → {url_path} ===\n")
        lf.flush()
        subprocess.Popen([sys.executable, "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True)

    Run.objects.create(repo=repo, action="sync-start",
                       note=f"SRPM: {url}")
    messages.success(request,
                     f"Скачивание SRPM из {url_path} запущено в фоне")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_force_sync(request, rid):
    """Принудительно перекачивает репозиторий из его upstream."""
    import subprocess
    import sys

    repo = get_object_or_404(Repository, pk=rid)
    url = repo.upstream

    if not url:
        messages.error(request, f"у {repo.url_path} не задан источник")
        return redirect("repo_page")

    script = (
        "import os, sys, django\n"
        f"sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'darkcube.settings')\n"
        "django.setup()\n"
        "from repo import sync\n"
        "from repo.models import Repository\n"
        f"r = Repository.objects.get(pk={repo.pk})\n"
        f"if r.kind == 'srpm':\n"
        f"    sync.sync_srpm_dir(r, {url!r}, workers=8, skip_existing=True)\n"
        f"else:\n"
        f"    sync.sync_repo(r, {url!r}, workers=8)\n"
    )

    log_file = os.path.join(store_root(), "sync.log")
    with open(log_file, "a") as lf:
        lf.write(f"\n=== ПРИНУДИТЕЛЬНО: {url} ===\n")
        lf.flush()
        subprocess.Popen([sys.executable, "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True)

    Run.objects.create(repo=repo, action="sync-force", note=url)
    messages.success(request, f"Перекачивание {repo.url_path} запущено")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_reindex(request, rid):
    """Пересчитывает дерево по файлам на диске."""
    repo = get_object_or_404(Repository, pk=rid)
    added, existed = store.reindex(repo)
    Run.objects.create(repo=repo, action="reindex",
                       note=f"новых записей {added}, уже было {existed}")
    messages.success(
        request,
        f"{repo.url_path}: в базу добавлено {added}, уже было {existed}")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_sync_all(request):
    """Скачивает недостающее во всех SRPM-компонентах параллельно.

    Каждый компонент идёт своим потоком, внутри — 4 загрузчика.
    Итого до 28 соединений, но компоненты не ждут друг друга.
    """
    import subprocess
    import sys

    workers = int(request.POST.get("workers") or "4")
    only = (request.POST.get("only") or "").strip()

    script = (
        "import os, sys, django\n"
        f"sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'darkcube.settings')\n"
        "django.setup()\n"
        "from concurrent.futures import ThreadPoolExecutor, as_completed\n"
        "from repo import sync\n"
        "from repo.models import Repository\n"
        "\n"
        "RELEASE = '10.3'\n"
        f"WORKERS = {workers}\n"
        f"ONLY = {only!r}\n"
        "COMPS = ['BaseOS', 'AppStream', 'CRB', 'HighAvailability',\n"
        "         'NFV', 'RT', 'SAP', 'SAPHANA', 'devel', 'extras']\n"
        "if ONLY:\n"
        "    COMPS = [c for c in COMPS if c == ONLY]\n"
        "\n"
        "def one(comp):\n"
        "    path = f'private/srpm/{RELEASE}/{comp}'\n"
        "    url = f'https://vault.almalinux.org/{RELEASE}/{comp}/Source/Packages/'\n"
        "    repo, _ = Repository.objects.get_or_create(\n"
        "        url_path=path,\n"
        "        defaults={'family': 'almalinux', 'release': RELEASE,\n"
        "                  'component': comp, 'arch': 'src',\n"
        "                  'visibility': 'private', 'kind': 'srpm'})\n"
        "    if repo.removed:\n"
        "        repo.removed = False\n"
        "        repo.save(update_fields=['removed'])\n"
        "    try:\n"
        "        rc, added, reused = sync.sync_srpm_dir(\n"
        "            repo, url, workers=WORKERS, skip_existing=True)\n"
        "        return comp, rc, added, reused\n"
        "    except Exception as e:\n"
        "        return comp, -1, 0, 0\n"
        "\n"
        "print('запуск всех компонентов, потоков на компонент:', WORKERS)\n"
        "with ThreadPoolExecutor(max_workers=len(COMPS)) as pool:\n"
        "    futures = [pool.submit(one, c) for c in COMPS]\n"
        "    for fut in as_completed(futures):\n"
        "        comp, rc, added, reused = fut.result()\n"
        "        print(f'  {comp}: код {rc}, новых {added}, повтор {reused}')\n"
        "print('ВСЁ ГОТОВО')\n"
    )

    log_file = os.path.join(store_root(), "sync.log")
    with open(log_file, "a") as lf:
        lf.write(f"\n=== ВСЕ КОМПОНЕНТЫ, потоков {workers} ===\n")
        lf.flush()
        subprocess.Popen([sys.executable, "-u", "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True)

    Run.objects.create(action="sync-all",
                       note=f"все компоненты, потоков {workers}")
    messages.success(request,
                     f"Скачивание всех компонентов запущено "
                     f"({workers} потока на компонент)")
    return redirect("repo_page")


@login_required
@require_http_methods(["POST"])
def repo_unpack(request, rid):
    """Распаковывает SRPM репозитория в структуру пакетов.

    Запускается в фоне: создаёт darkcube-packages/<Компонент>/<пакет>/
    с spec, patches и sources, коммитит и пушит в git.
    """
    import subprocess
    import sys

    repo = get_object_or_404(Repository, pk=rid)
    component = (request.POST.get("component")
                 or repo.component or "BaseOS")
    autopush = int(request.POST.get("autopush") or "100")

    script = (
        "import os, sys, django\n"
        f"sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'darkcube.settings')\n"
        "django.setup()\n"
        "from repo import batch, gitpub\n"
        "from repo.models import Repository\n"
        f"r = Repository.objects.get(pk={repo.pk})\n"
        f"print('распаковка {repo.url_path} → компонент {component}')\n"
        f"rep = batch.unpack_repo(r, component={component!r}, autopush={autopush})\n"
        "print()\n"
        "print(f\"итог: ок {rep['ok']}, пропущено {rep['skip']}, "
        "ошибок {rep['fail']}\")\n"
        "for e in rep['errors'][:10]:\n"
        "    print('  ошибка:', e)\n"
    )

    log_file = os.path.join(store_root(), "sync.log")
    with open(log_file, "a") as lf:
        lf.write(f"\n=== РАСПАКОВКА: {repo.url_path} ===\n")
        lf.flush()
        subprocess.Popen([sys.executable, "-u", "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True)

    Run.objects.create(repo=repo, action="unpack-start",
                       note=f"компонент {component}")
    messages.success(
        request,
        f"Распаковка {repo.url_path} запущена в фоне "
        f"(компонент {component})")
    return redirect("repo_page")


# ── брендинг ─────────────────────────────────────────────────────────────

# ── редактор патчей ──────────────────────────────────────────────────────

# ── брендинг ─────────────────────────────────────────────────────────────
@login_required
def branding_page(request):
    """Профиль брендинга, правила замен, проверка пакетов."""
    from . import branding as br

    prof = br.profile()
    result = None

    if request.method == "POST":
        act = request.POST.get("action", "")

        if act == "save":
            prof = br.save_profile(
                request.POST.get("name"),
                request.POST.get("vendor"),
                request.POST.get("url"),
                request.POST.get("tag"),
                request.POST.get("slug"),
                br.parse_rules(request.POST.get("rules") or ""))
            Run.objects.create(action="branding-save",
                               note=f"профиль {prof['slug']} "
                                    f"({prof['rules_count']} правил)")
            messages.success(request, f"Профиль сохранён: "
                                      f"{prof['rules_count']} правил, "
                                      f"хэш {prof['sha256'][:12]}…")
            return redirect("branding_page")

        if act == "check":
            pkg = (request.POST.get("package") or "").strip()
            path, found = br.check_package(pkg)
            result = {"package": pkg, "path": path, "found": found}
            if path is None:
                messages.warning(request, f"Пакет {pkg} не найден в структуре")
            elif found:
                messages.warning(request,
                                 f"{pkg}: остатков {len(found)}")
            else:
                messages.success(request, f"{pkg}: чисто")

        if act == "scan":
            result = br.scan_packages()
            result["scan"] = True
            messages.success(
                request,
                f"Проверено {result['checked']} спеков: "
                f"чисто {result['clean']}, с остатками {result['dirty']}")

        if act == "brand_all":
            dry = request.POST.get("dry") == "1"
            rep = br.full_branding(dry_run=dry, push=not dry,
                                   log=lambda m: None)
            result = dict(rep)
            result["brand_all"] = True

            if dry:
                messages.info(
                    request,
                    f"Пробный прогон: {rep['applied']['files']} файлов, "
                    f"{rep['applied']['lines']} строк, "
                    f"{rep['renamed']['renamed']} каталогов")
            else:
                Run.objects.create(
                    action="branding-all",
                    note=f"файлов {rep['applied']['files']}, "
                         f"каталогов {rep['renamed']['renamed']}, "
                         f"пуш {'да' if rep['pushed'] else 'нет'}")
                if rep["pushed"]:
                    messages.success(
                        request,
                        f"Брендинг выполнен и опубликован: "
                        f"{rep['applied']['files']} файлов, "
                        f"{rep['applied']['lines']} строк, "
                        f"{rep['renamed']['renamed']} каталогов")
                elif rep["committed"]:
                    messages.warning(
                        request,
                        f"Брендинг выполнен, коммит создан, "
                        f"но пуш не прошёл")
                else:
                    messages.error(request, "Брендинг выполнен, "
                                            "но коммит не создан")

        if act == "publish":
            from . import gitpub
            git = gitpub.commit_and_push(
                request.POST.get("message") or "Брендинг: публикация",
                log=lambda m: None)
            result = {"publish": True, "git": git}
            if git.get("pushed"):
                messages.success(request,
                                 f"Опубликовано: {git.get('changed', 0)} файлов")
            elif git.get("reason") == "нечего коммитить":
                messages.info(request, "Нечего публиковать — изменений нет")
            else:
                messages.error(request, "Пуш не прошёл")

        if act == "apply":
            include_names = request.POST.get("include_names") == "1"
            dry = request.POST.get("dry") == "1"
            rep = br.apply_rules(dry_run=dry, include_names=include_names,
                                 log=lambda m: None)
            result = dict(rep)
            result["apply"] = True
            if dry:
                messages.info(
                    request,
                    f"Пробный прогон: изменилось бы {rep['files']} файлов, "
                    f"{rep['lines']} строк")
            else:
                Run.objects.create(
                    action="branding-apply",
                    note=f"файлов {rep['files']}, строк {rep['lines']}")
                messages.success(
                    request,
                    f"Применено: файлов {rep['files']}, строк {rep['lines']} "
                    f"(имена {rep['name_changes']})")

        if act == "rename":
            dry = request.POST.get("dry") == "1"
            rep = br.rename_dirs(dry_run=dry, log=lambda m: None)
            result = dict(rep)
            result["rename"] = True
            if dry:
                messages.info(request,
                              f"Переименовалось бы {rep['renamed']} каталогов")
            else:
                Run.objects.create(
                    action="branding-rename",
                    note=f"каталогов {rep['renamed']}")
                messages.success(request,
                                 f"Переименовано каталогов: {rep['renamed']}")

    return render(request, "repo/branding.html", {
        "title": "Брендинг",
        "crumbs": [{"label": "Обзор", "url": "/"},
                   {"label": "Брендинг"}],
        "profile": prof,
        "rules_text": br.rules_text(prof),
        "result": result,
    })

@login_required
@require_http_methods(["POST"])
def repo_to_build(request, rid):
    """Добавляет все пакеты репозитория в очередь сборки."""
    from build.models import BuildTask
    from django.conf import settings

    repo = get_object_or_404(Repository, pk=rid)
    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")

    # ищем каталоги пакетов этого компонента
    comp_dir = os.path.join(root, repo.component)
    added = skipped = 0

    if os.path.isdir(comp_dir):
        for pkg in sorted(os.listdir(comp_dir)):
            pkg_dir = os.path.join(comp_dir, pkg)
            if not os.path.isdir(pkg_dir):
                continue
            if not any(f.endswith(".spec") for f in os.listdir(pkg_dir)):
                continue

            _, created = BuildTask.objects.get_or_create(
                package=pkg, component=repo.component,
                defaults={"priority": 100,
                          "user": request.user.username})
            if created:
                added += 1
            else:
                skipped += 1
    else:
        # запасной вариант — по именам SRPM в репозитории
        tree = repo.tree_dir
        if os.path.isdir(tree):
            for f in sorted(os.listdir(tree)):
                if not f.endswith(".src.rpm"):
                    continue
                pkg = f.rsplit("-", 2)[0]
                query = BuildTask.objects.filter(
                    package=pkg, component=repo.component)
                if query.exists():
                    skipped += 1
                else:
                    BuildTask.objects.create(
                        package=pkg, component=repo.component,
                        priority=100, user=request.user.username)
                    added += 1

    Run.objects.create(repo=repo, action="to-build",
                       note=f"добавлено {added}, уже было {skipped}")
    if added:
        messages.success(
            request,
            f"{repo.url_path}: в очередь добавлено {added} пакетов")
    else:
        messages.info(
            request,
            f"{repo.url_path}: новых пакетов нет (уже {skipped} в очереди)")
    return redirect("repo_page")
