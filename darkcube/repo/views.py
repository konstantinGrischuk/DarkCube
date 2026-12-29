# -*- coding: utf-8 -*-
"""Сервер репозиториев: управление, раздача файлов, API."""
import json
import mimetypes
import os
import re
import shutil
import subprocess
import time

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
from build.models import audit

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


# ── страница управления ──────────────────────────────────────────────────
@login_required
def repo_page(request):
    """Список репозиториев: публичные и приватные."""
    # Разделяем открытые на две группы: бинарные RPM и исходники SRPM.
    public = (Repository.objects.filter(removed=False, visibility="public")
              .order_by("kind", "family", "release", "component", "arch"))
    public_rpm = [r for r in public if (r.kind or "rpm") != "srpm"]
    public_srpm = [r for r in public if r.kind == "srpm"]
    private = Repository.objects.filter(removed=False, visibility="private")

    return render(request, "repo/repo.html", {
        "title": "Репозитории",
        "crumbs": [{"label": "Обзор", "url": "/"},
                   {"label": "Репозитории"}],
        "public": public,
        "public_rpm": public_rpm,
        "public_srpm": public_srpm,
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
    """Удаляет репозиторий полностью: файлы, БД-запись и блобы.

    Что делается:
      1. размонтируем chroot, если сборка идёт;
      2. удаляем каталог trees/<url_path> (с проверкой пути);
      3. удаляем все TreeFile;
      4. удаляем Repository (не помечаем!);
      5. собираем мусор: блобы без ссылок -> удалить из blobs/.
    """
    repo = get_object_or_404(Repository, pk=rid)
    name = repo.url_path

    root = store_root()
    trees_root = os.path.abspath(os.path.join(root, "trees"))
    tree_dir = os.path.abspath(os.path.join(trees_root,
                                            name.strip("/")))

    # защита от выхода за пределы хранилища
    if not tree_dir.startswith(trees_root + os.sep):
        messages.error(request, "путь вне хранилища: " + name)
        return redirect("repo_page")

    # 1. проверяем, не занят ли каталог сборкой
    busy = False
    try:
        with open("/proc/mounts", "r") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and parts[1].startswith(tree_dir):
                    busy = True
                    break
    except OSError:
        pass

    if busy:
        messages.error(request,
                       "репозиторий используется mock (есть монтирования) — "
                       "остановите сборку")
        return redirect("repo_page")

    # 2. удаляем файлы
    files_gone = 0
    if os.path.isdir(tree_dir):
        for dp, _ds, fs in os.walk(tree_dir):
            files_gone += len(fs)
        # удаляем содержимое, не сам каталог (может быть смонтирован)
        for entry in os.listdir(tree_dir):
            p = os.path.join(tree_dir, entry)
            try:
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=False)
                else:
                    os.unlink(p)
            except OSError as e:
                messages.warning(request, "не удалось удалить %s: %s" % (entry, e))

    # 3. TreeFile
    tf_gone = repo.treefile_set.count()
    repo.treefile_set.all().delete()

    # 4. сама запись (полное удаление!)
    try:
        repo.delete()
    except Exception as e:
        # если есть FK-связи — помечаем
        repo.removed = True
        repo.files = 0
        repo.size_total = 0
        repo.save()
        messages.warning(request, "запись помечена удалённой: " + str(e)[:80])

    # 5. мусор: блобы без ссылок
    freed = 0
    freed_n = 0
    for b in Blob.objects.filter(treefile__isnull=True).iterator():
        try:
            if os.path.exists(b.path):
                freed += os.path.getsize(b.path)
                os.unlink(b.path)
        except OSError:
            pass
        b.delete()
        freed_n += 1

    # 6. чистим пустые каталоги
    if os.path.isdir(tree_dir):
        try:
            os.rmdir(tree_dir)
        except OSError:
            pass

    try:
        Run.objects.create(repo=None, action="remove",
                           note="удалён %s (файлов %d, blobs %d, %.1f МБ)"
                                % (name, tf_gone, freed_n, freed / 2**20))
    except Exception:
        pass

    audit(kind="repo", action="delete", target=name,
          detail="файлов: %d, blobs: %d, освобождено: %.1f МБ"
                 % (tf_gone, freed_n, freed / 2**20),
          level="warn", user=getattr(request.user, "username", ""))

    messages.success(request,
                     "Репозиторий %s удалён: файлов %d, blobs %d, "
                     "освобождено %.1f МБ" % (name, tf_gone, freed_n,
                                              freed / 2**20))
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


# ── отчёт обновлений (update_check.py) ───────────────────────────────────
UPDATE_REPORT = "/home/user/PycharmProjects/DarkCube/storage/build/update_report.json"


def _update_report():
    """Пакеты с доступным обновлением, по компонентам."""
    import json
    try:
        with open(UPDATE_REPORT, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except Exception:
        return {}
    out = {}
    for r in rows:
        if r.get("outdated") is True:
            comp = (r.get("path") or "").split("/")[0]
            out.setdefault(comp, []).append(r)
    return out


def _outdated_from_report():
    """(component, package) с доступным обновлением по /tmp/update_report.json."""
    import json
    out = set()
    try:
        with open(UPDATE_REPORT, "r", encoding="utf-8") as f:
            rows = json.load(f)
    except Exception:
        return out
    for r in rows:
        if r.get("outdated") is True:
            parts = (r.get("path") or "").split("/")
            if len(parts) >= 2:
                out.add((parts[0], parts[1]))
    return out


def _dir_listing(request, path, full):
    """HTML-список каталога."""
    root = os.path.join(store_root(), "trees")
    rel = os.path.relpath(full, root).replace(os.sep, "/")
    if rel == ".":
        rel = ""

    parts = [p for p in rel.split("/") if p]
    up = "/" + "/".join(parts[:-1]) + "/" if parts else "/"

    entries = []
    rpm_count = 0
    old_count = 0
    is_rpm_dir = bool(re.match(r"rpm/10/[^/]+/x86_64/os$", rel))
    updates = _update_report() if rel == "srpm/10.3" else {}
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

            # можно ли пересобрать этот RPM
            rebuild = False
            package = ""
            src_rpm = bool(not is_dir and name.endswith(".src.rpm"))
            update_available = False
            if src_rpm and rel.startswith("srpm/10.3/"):
                try:
                    import re as _re2
                    _comp = rel.split("/")[2]
                    _pkg_full = name[:-len(".src.rpm")]
                    _m2 = _re2.match(r"^(.+?)-(\d[^-]*(?:-[^-]+)*)$", _pkg_full)
                    _pv = _m2.group(1) if _m2 else None
                    if _pv:
                        update_available = (_comp, _pv) in _outdated_from_report()
                except Exception:
                    update_available = False
            # старый = RPM без .darkcube (заменён новой сборкой)
            old = bool(not is_dir and name.endswith(".rpm")
                       and "darkcube" not in name)
            if old:
                old_count += 1

            # можно ли пересобрать этот RPM
            if not is_dir and name.endswith(".rpm") and                     not name.endswith(".src.rpm") and                     "-debuginfo" not in name and "-debugsource" not in name:
                parsed = _parse_rpm_name(name)
                if parsed:
                    package = parsed[0]
                    rebuild = True
                    rpm_count += 1

            entries.append({"name": name, "dir": is_dir, "link": link,
                            "size": size, "rebuild": rebuild,
                            "package": package, "old": old,
                            "src_rpm": src_rpm,
                            "update_available": update_available,
                            "updates": len(updates.get(name, [])) if is_dir else 0})
    except OSError as e:
        return HttpResponseForbidden(f"не читается: {e}")

    return render(request, "repo/listing.html", {
        "title": f"/{rel}",
        "rel": rel,
        "parts": parts,
        "up": up,
        "entries": entries,
        "is_rpm_dir": is_rpm_dir,
        "rpm_count": rpm_count,
        "old_count": old_count,
        "crumbs": [{"label": "Репозитории", "url": "/repo/"},
                   {"label": f"/{rel}"}],
    })


# ── API ──────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def repo_update_component(request):
    """Ставит в очередь пересборку пакетов компонента с новой версией."""
    from build.models import BuildTask
    rel = (request.POST.get("rel") or "").strip("/")
    comp = rel.split("/")[-1] if rel else ""
    updates = _update_report().get(comp, [])
    added = 0
    for r in updates:
        pkg = r.get("name") or ""
        if not pkg:
            continue
        _, created = BuildTask.objects.get_or_create(
            package=pkg, component=comp,
            defaults={"priority": 50, "state": "new", "user": request.user.username})
        if created:
            added += 1
    messages.success(request, f"{comp}: новых версий {len(updates)}, в очередь поставлено {added}")
    return redirect("repo_page")


def _parse_srcrpm(name):
    """acpid-2.0.34-10.p10.darkcube.1.src.rpm -> (acpid, ver)"""
    import re as _re
    base = name[:-len(".src.rpm")]
    m = _re.match(r"^(.+?)-(\d[^-]*(?:-[^-]+)*)$", base)
    if not m:
        return None, None
    return m.group(1), m.group(2)


@login_required
@require_http_methods(["POST"])
def repo_update_package(request):
    """Обновляет .src.rpm-пакет из git-апстрима и ставит сборку в очередь."""
    from build.models import BuildTask
    from . import updates as upd
    name = (request.POST.get("name") or "").strip()
    rel = (request.POST.get("rel") or "").strip()
    back = (request.POST.get("back") or "/" + rel + "/").strip()
    m = re.match(r"^srpm/10\.3/([^/]+)", rel)
    comp = m.group(1) if m else ""
    pkg, _ver = _parse_srcrpm(name)
    if not pkg:
        messages.error(request, "не разобрать имя: " + name)
        return redirect(back)
    ok, msg = upd.apply_update(comp, pkg)
    if ok:
        BuildTask.objects.update_or_create(
            package=pkg, component=comp,
            defaults={"state": "new", "priority": 5, "error": "", "percent": 0})
        messages.success(request, pkg + ": " + msg)
    else:
        messages.info(request, pkg + ": " + msg)
    return redirect(back)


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
def _rm_file(full, rel_to_trees):
    """Удаляет файл из trees/ и связанный TreeFile/Blob."""
    from .models import Blob, TreeFile

    removed = False
    tf = TreeFile.objects.filter(filename=rel_to_trees).first()
    if tf:
        tf.delete()
        removed = True

    try:
        if os.path.isfile(full) or os.path.islink(full):
            os.unlink(full)
            removed = True
    except OSError:
        pass

    return removed


@login_required
@require_http_methods(["POST"])
def repo_delete_file(request):
    """Удаляет один файл из репозитория."""
    name = (request.POST.get("name") or "").strip()
    rel = (request.POST.get("rel") or "").strip()
    back = (request.POST.get("back") or "/" + rel + "/").strip()

    if not name or "/" in name:
        messages.error(request, "неверное имя файла")
        return redirect(back)

    root = os.path.abspath(os.path.join(store_root(), "trees"))
    full = os.path.abspath(os.path.join(root, rel.strip("/"), name))

    if not full.startswith(root + os.sep):
        messages.error(request, "путь вне хранилища")
        return redirect(back)

    if not os.path.exists(full):
        messages.error(request, "файл не найден: " + name)
        return redirect(back)

    rel_to_trees = os.path.relpath(full, root).replace(os.sep, "/")
    ok = _rm_file(full, rel_to_trees)

    # чистим блобы-сироты
    freed = 0
    from .models import Blob
    for b in Blob.objects.filter(treefile__isnull=True).iterator():
        try:
            if os.path.exists(b.path):
                freed += os.path.getsize(b.path)
                os.unlink(b.path)
        except OSError:
            pass
        b.delete()

    # обновляем repodata, если это RPM-каталог
    if re.match(r"rpm/10/[^/]+/x86_64/os$", rel):
        try:
            subprocess.run(["createrepo_c", "--quiet", "--database",
                            os.path.join(root, rel.strip("/"))],
                           capture_output=True, timeout=600)
        except Exception:
            pass

    audit(kind="repo", action="delete_file", target=rel_to_trees,
          detail="освобождено %.1f МБ" % (freed / 2**20),
          level="warn", user=getattr(request.user, "username", ""))

    if ok:
        messages.success(request, "удалён: " + name)
    else:
        messages.warning(request, "не удалось удалить: " + name)

    return redirect(back)


@login_required
@require_http_methods(["POST"])
def repo_delete_old(request):
    """Удаляет СТАРЫЕ сборки: RPM без .darkcube в имени.

    Полезно после смены схемы Release: остаются пакеты
    вида pkg-1.0-1.p10.x86_64.rpm, которые заменены
    на pkg-1.0-1.p10.darkcube.1.x86_64.rpm.
    """
    from .models import Blob, TreeFile

    rel = (request.POST.get("rel") or "").strip()
    back = (request.POST.get("back") or "/" + rel + "/").strip()

    root = os.path.abspath(os.path.join(store_root(), "trees"))
    full_dir = os.path.abspath(os.path.join(root, rel.strip("/")))

    if not full_dir.startswith(root + os.sep):
        messages.error(request, "путь вне хранилища")
        return redirect(back)

    if not os.path.isdir(full_dir):
        messages.error(request, "каталог не найден")
        return redirect(back)

    removed = 0
    names = []
    for name in sorted(os.listdir(full_dir)):
        if not name.endswith(".rpm"):
            continue
        if "darkcube" in name:
            continue
        if "-debuginfo" not in name and "-debugsource" not in name:
            pass
        p = os.path.join(full_dir, name)
        rel_to_trees = os.path.relpath(p, root).replace(os.sep, "/")
        if _rm_file(p, rel_to_trees):
            removed += 1
            names.append(name)

    # чистим блобы-сироты
    freed = 0
    freed_n = 0
    for b in Blob.objects.filter(treefile__isnull=True).iterator():
        try:
            if os.path.exists(b.path):
                freed += os.path.getsize(b.path)
                os.unlink(b.path)
        except OSError:
            pass
        b.delete()
        freed_n += 1

    # пересоздаём repodata
    if re.match(r"rpm/10/[^/]+/x86_64/os$", rel):
        try:
            subprocess.run(["createrepo_c", "--quiet", "--database",
                            full_dir],
                           capture_output=True, timeout=1800)
        except Exception:
            pass

    audit(kind="repo", action="delete_old", target=rel,
          detail="файлов: %d, blobs: %d, освобождено: %.1f МБ"
                 % (removed, freed_n, freed / 2**20),
          level="warn", user=getattr(request.user, "username", ""))

    messages.success(request,
                     "%s: удалено старых %d файлов, blobs %d, "
                     "освобождено %.1f МБ"
                     % (rel, removed, freed_n, freed / 2**20))
    return redirect(back)


def _parse_rpm_name(name):
    """Разбирает имя RPM: pkg-1.0-1.p10.darkcube.1.x86_64.rpm

    Возвращает (package, version, release, arch) или None.
    """
    import re as _re

    if not name.endswith(".rpm"):
        return None

    base = name[:-4]

    # отсекаем .src
    is_src = base.endswith(".src")
    if is_src:
        base = base[:-4]

    # arch в конце
    m = _re.match(r"^(.*)\.(x86_64|noarch|i686|aarch64|ppc64le|s390x)$", base)
    if not m:
        return None
    rest, arch = m.group(1), m.group(2)

    # release: последний -XXX.p10...
    m = _re.match(r"^(.+)-([^-]+-(?:[^-]*\.)?p10[^-]*)$", rest)
    if not m:
        # без .p10 — обычный пакет
        m2 = _re.match(r"^(.+)-(\d[^-]*)-([^-]+)$", rest)
        if m2:
            return m2.group(1), m2.group(2), m2.group(3), arch
        return None

    name_ver, release = m.group(1), m.group(2)

    # version — последний -X.Y.Z
    m3 = _re.match(r"^(.+)-(\d[^-]*)$", name_ver)
    if m3:
        return m3.group(1), m3.group(2), release, arch

    return name_ver, "", release, arch


def _rebuild_target(name, rel):
    """Определяет (пакет, компонент) для пересборки по имени RPM.

    Если это подпакет (bzip2-static) — ищем базовый (bzip2).
    """
    import re as _re

    parsed = _parse_rpm_name(name)
    if not parsed:
        return None, None, "не удалось разобрать имя RPM"

    package, version, release, arch = parsed

    # компонент из пути: rpm/10/<comp>/x86_64/os
    m = _re.match(r"^/?rpm/10/([^/]+)/", rel)
    component = m.group(1) if m else "BaseOS"

    # ищем spec: сначала точное имя, потом базовое (без -static, -devel…)
    from build.worker import _spec_for
    from build.models import BuildTask

    # views.py -> repo -> darkcube -> DarkCube
    pkg_root = os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),  # repo/
        "..", "..",                                    # -> DarkCube/
        "darkcube-packages"))

    candidates = [package]
    # bzip2-static → bzip2, bzip2-devel → bzip2
    base = package
    while "-" in base:
        base = base.rsplit("-", 1)[0]
        candidates.append(base)

    for cand in candidates:
        for comp in ([component] + ["BaseOS", "AppStream", "CRB", "devel"]):
            spec = os.path.join(pkg_root, comp, cand, cand + ".spec")
            if os.path.isfile(spec):
                return cand, comp, ""

    # spec не нашли — но пакет может быть в очереди
    t = BuildTask.objects.filter(package=package).first()
    if t:
        return t.package, t.component, ""

    return package, component, ("spec не найден, но задача создана")


@login_required
@require_http_methods(["POST"])
def repo_rebuild(request):
    """Добавляет пакет в очередь на пересборку.

    Можно передать:
      - name: имя RPM (bzip2-static-1.0.8-25.p10.x86_64.rpm)
      - package: имя пакета напрямую
      - rel: путь каталога (rpm/10/BaseOS/x86_64/os)
    """
    from build.models import BuildTask
    from build.models import audit as audit_log

    name = (request.POST.get("name") or "").strip()
    package = (request.POST.get("package") or "").strip()
    rel = (request.POST.get("rel") or "").strip()
    back = (request.POST.get("back") or "/" + rel + "/").strip()

    note = ""
    if name and not package:
        package, component, note = _rebuild_target(name, rel)
        if not package:
            messages.error(request, "не разобрать имя: " + name)
            return redirect(back)
    else:
        component = "BaseOS"
        if rel:
            import re as _re
            m = _re.match(r"^/?rpm/10/([^/]+)/", rel)
            if m:
                component = m.group(1)

    if not package:
        messages.error(request, "не указан пакет")
        return redirect(back)

    # ставим в очередь с высоким приоритетом
    task, created = BuildTask.objects.get_or_create(
        package=package, component=component,
        defaults={"state": "new", "priority": 5})

    if not created:
        # сбрасываем в new и поднимаем приоритет
        task.state = "new"
        task.priority = 5
        task.error = ""
        task.percent = 0
        task.started_at = None
        task.finished_at = None
        task.save()

    audit_log(kind="build", action="rebuild", target=package,
              detail="из %s" % (name or component), level="info",
              user=getattr(request.user, "username", ""))

    msg = "пересборка: " + package
    if component != (rel and component):
        pass
    if note:
        msg += " (" + note + ")"
    if name and package and "-" in name and not name.startswith(package + "-"):
        msg += " · подпакет " + name.split("-")[0]

    messages.success(request, msg)
    return redirect(back)


@login_required
@require_http_methods(["POST"])
def repo_rebuild_all(request):
    """Ставит на пересборку ВСЕ RPM из каталога (по базовым пакетам)."""
    from build.models import BuildTask
    from build.models import audit as audit_log

    rel = (request.POST.get("rel") or "").strip()
    back = (request.POST.get("back") or "/" + rel + "/").strip()

    root = os.path.join(store_root(), "trees")
    full = os.path.abspath(os.path.join(root, rel.strip("/")))

    if not full.startswith(os.path.abspath(root) + os.sep):
        messages.error(request, "путь вне хранилища")
        return redirect(back)

    if not os.path.isdir(full):
        messages.error(request, "каталог не найден")
        return redirect(back)

    import re as _re
    m = _re.match(r"^/?rpm/10/([^/]+)/", rel)
    component = m.group(1) if m else "BaseOS"

    added = 0
    seen = set()
    for name in sorted(os.listdir(full)):
        if not name.endswith(".rpm") or name.endswith(".src.rpm"):
            continue
        if "-debuginfo" in name or "-debugsource" in name:
            continue
        pkg, comp, _n = _rebuild_target(name, rel)
        if not pkg or pkg in seen:
            continue
        seen.add(pkg)

        task, created = BuildTask.objects.get_or_create(
            package=pkg, component=comp or component,
            defaults={"state": "new", "priority": 5})
        if not created:
            task.state = "new"
            task.priority = 5
            task.error = ""
            task.percent = 0
            task.save()
        added += 1

    audit_log(kind="build", action="rebuild_all", target=rel,
              detail="пакетов: %d" % added, level="info",
              user=getattr(request.user, "username", ""))

    messages.success(request, "в очередь на пересборку: %d пакетов" % added)
    return redirect(back)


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

def _build_priority(package):
    """Приоритет пакета: чем важнее для сборки — тем меньше число."""
    WAVE1 = {
        "darkcube-rpm-config", "basesystem", "filesystem", "setup",
        "glibc", "bash", "coreutils", "sed", "grep", "gawk",
        "gzip", "bzip2", "xz", "zstd", "tar", "cpio", "findutils",
        "diffutils", "patch", "make", "gcc", "binutils",
        "rpm", "dnf", "python3.12", "python3",
        "openssl", "ca-certificates", "crypto-policies",
        "perl", "m4", "bison", "flex", "autoconf", "automake", "libtool",
        "pkgconf", "which", "util-linux", "shadow-utils",
        "ncurses", "readline", "zlib-ng", "sqlite",
        "elfutils", "libselinux", "popt", "lua", "libxml2", "libcap",
        "audit", "gmp", "mpfr", "libmpc", "libxcrypt",
    }
    WAVE2 = {
        "systemd", "kmod", "dracut", "e2fsprogs", "xfsprogs",
        "iproute", "iputils", "openssh", "curl", "wget",
        "procps-ng", "psmisc", "less", "sudo",
        "chrony", "logrotate", "rsyslog", "cronie",
        "passwd", "pam", "acl", "attr",
        "dbus", "dbus-broker", "expat", "pcre2", "glib2",
        "krb5", "libcurl", "libssh", "openldap", "cyrus-sasl",
        "nspr", "nss", "libffi", "libyaml", "json-c",
        "device-mapper", "lvm2", "cryptsetup", "libaio",
        "parted", "gdisk", "dosfstools", "squashfs-tools",
        "grub2", "shim", "efi-rpm-macros", "kernel",
    }
    if package in WAVE1:
        return 5
    if package in WAVE2:
        return 20
    return 50


@login_required
@require_http_methods(["POST"])
def repo_to_build(request, rid):
    """Добавляет все пакеты репозитория в очередь сборки.

    Приоритеты расставляются автоматически:
      5  — тулчейн (glibc, gcc, binutils, rpm, dnf...)
      20 — системные утилиты (systemd, openssh, curl...)
      50 — остальные
    """
    from build.models import BuildTask

    repo = get_object_or_404(Repository, pk=rid)
    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")

    comp_dir = os.path.join(root, repo.component)
    added = skipped = 0
    prio_count = {}

    if os.path.isdir(comp_dir):
        for pkg in sorted(os.listdir(comp_dir)):
            pkg_dir = os.path.join(comp_dir, pkg)
            if not os.path.isdir(pkg_dir):
                continue
            if not any(f.endswith(".spec") for f in os.listdir(pkg_dir)):
                continue

            prio = _build_priority(pkg)
            task, created = BuildTask.objects.get_or_create(
                package=pkg, component=repo.component,
                defaults={"priority": prio, "state": "new",
                          "user": request.user.username})
            if created:
                added += 1
                prio_count[prio] = prio_count.get(prio, 0) + 1
            else:
                skipped += 1
    else:
        tree = repo.tree_dir
        if os.path.isdir(tree):
            for f in sorted(os.listdir(tree)):
                if not f.endswith(".src.rpm"):
                    continue
                pkg = f.rsplit("-", 2)[0]
                if BuildTask.objects.filter(
                        package=pkg, component=repo.component).exists():
                    skipped += 1
                    continue
                prio = _build_priority(pkg)
                BuildTask.objects.create(
                    package=pkg, component=repo.component,
                    priority=prio, state="new",
                    user=request.user.username)
                added += 1
                prio_count[prio] = prio_count.get(prio, 0) + 1

    Run.objects.create(repo=repo, action="to-build",
                       note=f"добавлено {added}, уже было {skipped}")

    if added:
        parts = ", ".join("%d: %d" % (k, v)
                          for k, v in sorted(prio_count.items()))
        messages.success(
            request,
            f"{repo.url_path}: добавлено {added} пакетов "
            f"(приоритеты {parts})")
    else:
        messages.info(
            request,
            f"{repo.url_path}: новых пакетов нет (уже {skipped} в очереди)")

    return redirect("repo_page")


# ── ISO ───────────────────────────────────────────────────────────────────
ISO_DIR = os.path.join(store_root(), "iso")


def _iso_list():
    """Список готовых ISO в storage/dcrepo-data/iso."""
    out = []
    if os.path.isdir(ISO_DIR):
        for fn in sorted(os.listdir(ISO_DIR)):
            # служебный установочный ISO (нужен ВМ-сборке) — в списке не показываем
            if fn.startswith("DarkCube-") and "-p10." in fn and fn.endswith(".iso"):
                continue
            if fn.endswith((".iso", ".tar", ".tar.gz", ".qcow2", ".img")):
                p = os.path.join(ISO_DIR, fn)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                out.append({
                    "name": fn,
                    "size": st.st_size,
                    "mtime": time.strftime("%Y-%m-%d %H:%M",
                                           time.localtime(st.st_mtime)),
                    "url": "/iso/" + fn,
                })
    return out


def iso_file(request, fn):
    """Скачать готовый образ из storage/dcrepo-data/iso (Range поддерживается)."""
    from django.http import FileResponse, Http404
    fn = os.path.basename(fn or "")
    full = os.path.join(ISO_DIR, fn)
    if not fn or not os.path.isfile(full):
        raise Http404("образ не найден")
    resp = FileResponse(open(full, "rb"), as_attachment=True, filename=fn)
    resp["Content-Length"] = str(os.path.getsize(full))
    return resp


def _editions():
    """Читает редакции из repo/images/editions.json."""
    import json
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "images", "editions.json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f).get("editions", [])
    except Exception:
        return []


@login_required
def iso_page(request):
    """Сборка образа (ISO/ВМ/контейнер) по редакции (кнопка в панели)."""
    import threading
    editions = _editions()
    log = os.path.join(ISO_DIR, "build.log")

    if request.method == "POST" and request.POST.get("action") == "delete":
        fn = os.path.basename((request.POST.get("name") or "").strip())
        if fn:
            p = os.path.join(ISO_DIR, fn)
            if os.path.isfile(p):
                try:
                    os.remove(p)
                    # sha256 рядом
                    for suf in (".sha256",):
                        sp = p + suf
                        if os.path.isfile(sp):
                            os.remove(sp)
                    # symlink в trees/iso (если не удалось — не критично)
                    sl = os.path.join(os.path.dirname(ISO_DIR), "trees", "iso", fn)
                    try:
                        if os.path.islink(sl):
                            os.remove(sl)
                    except OSError:
                        pass
                    audit(kind="repo", action="delete_image", target=fn,
                          detail="удалён образ из панели",
                          user=(getattr(request.user, "username", "") or ""))
                    messages.success(request, f"Удалён образ {fn}")
                except OSError as e:
                    messages.error(request, f"Не удалось удалить: {e}")
            else:
                messages.error(request, f"Файл не найден: {fn}")
        return redirect("iso_page")

    if request.method == "POST" and request.POST.get("action") == "build":
        ver = (request.POST.get("version") or "10").strip()
        edition = (request.POST.get("edition") or "server").strip()
        if edition not in [e["id"] for e in editions]:
            edition = "server"
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "95-build-edition.sh")
        os.makedirs(ISO_DIR, exist_ok=True)

        def _run():
            started = time.time()
            with open(log, "a") as f:
                f.write("\n=== %s старт сборки: редакция %s, версия %s\n"
                        % (time.strftime("%F %T"), edition, ver))
                # podman и dnf --installroot требуют root
                rc = subprocess.run(["sudo", "-S", "-p", "", script, edition, ver],
                                    input=b"user\n", stdout=f, stderr=f).returncode
                dur = int(time.time() - started)
                if rc == 0:
                    f.write("=== %s завершено: редакция %s, версия %s (%d c)\n"
                            % (time.strftime("%F %T"), edition, ver, dur))
                else:
                    f.write("=== %s ОШИБКА: редакция %s, версия %s (rc=%d, %d c)\n"
                            % (time.strftime("%F %T"), edition, ver, rc, dur))
            audit(kind="build",
                  action="build_image_done" if rc == 0 else "build_image_error",
                  target="%s %s" % (edition, ver),
                  detail="сборка образа %s %s: %s, %d c"
                         % (edition, ver, "успех" if rc == 0 else "ошибка rc=%d" % rc, dur),
                  level="info" if rc == 0 else "error",
                  user=(getattr(request.user, "username", "") or ""))

        threading.Thread(target=_run, daemon=True).start()
        audit(kind="build", action="build_image",
              target="%s %s" % (edition, ver),
              detail="сборка образа из панели: редакция %s, версия %s" % (edition, ver),
              user=(getattr(request.user, "username", "") or ""))
        messages.success(request, f"Сборка ({edition} {ver}) запущена (фон)")
        return redirect("iso_page")

    return render(request, "repo/iso.html", {
        "title": "ISO",
        "images": _iso_list(),
        "running": False,
        "editions": editions,
    })

