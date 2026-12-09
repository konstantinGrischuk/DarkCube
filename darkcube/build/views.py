# -*- coding: utf-8 -*-
"""Страница сборки: очередь, настройка окружения, запуск."""
import os
import subprocess
import sys

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from repo.models import Run, store_root

from .models import BuildRun, BuildTask, audit



def _audit(request, kind="other", action="", target="", detail="",
           level="info"):
    """Пишет действие пользователя в аудит."""
    user = ""
    if request is not None and getattr(request, "user", None):
        user = getattr(request.user, "username", "") or ""
    ip = ""
    if request is not None:
        ip = (request.META.get("REMOTE_ADDR") or "")[:64]
    return audit(kind=kind, action=action, target=target,
                 detail=detail, level=level, user=user)

def _log_write(text):
    """Пишет строку в общий лог панели."""
    path = os.path.join(store_root(), "build.log")
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except OSError:
        pass


def worker_pids():
    """PID процессов сборки (run_queue / mock)."""
    import subprocess

    pids = []
    for pat in ("run_queue", "mock -r darkcube"):
        try:
            p = subprocess.run(["pgrep", "-f", pat],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL,
                               text=True, timeout=15)
            pids.extend(x for x in (p.stdout or "").split() if x.isdigit())
        except (subprocess.TimeoutExpired, OSError):
            pass
    return pids


@login_required
def build_page(request):
    """Страница сборки: состояние, очередь, настройка."""
    from repo import mocksetup

    # состояние окружения
    env = {
        "mock": mocksetup.is_mock_installed(),
        "profile": mocksetup.profile_exists(),
        "problems": mocksetup.check_env(),
        "disk_gb": round(mocksetup.disk_free() / 2**30, 1),
    }

    # задачи по стадиям
    # порядок: собирается → ошибка → в очереди → собрано → пропущено
    tasks = list(BuildTask.objects.filter(state="building").order_by("package"))
    tasks += list(BuildTask.objects.filter(state="failed").order_by("-finished_at"))
    tasks += list(BuildTask.objects.filter(state="new").order_by("priority", "package"))
    tasks += list(BuildTask.objects.filter(state="built").order_by("-finished_at"))
    tasks += list(BuildTask.objects.filter(state="skipped").order_by("package"))
    tasks = tasks[:300]
    # агрегация в SQL — иначе на каждый запрос читаем ВСЕ строки
    counts = dict(BuildTask.objects.values_list("state")
                  .annotate(n=Count("id"))
                  .values_list("state", "n"))

    total = sum(counts.values())
    built = counts.get("built", 0)
    percent = round(100 * built / total) if total else 0

    # активный прогон
    active_run = BuildRun.objects.filter(active=True).first()

    # блокировка
    from . import worker as _w
    lock = _w.lock_info()
    activity = _w.activity_info()

    # последние прогоны
    runs = BuildRun.objects.all()[:10]

    # идёт ли что-то прямо сейчас
    building_count = counts.get("building", 0)
    is_running = bool((lock.get("locked") and lock.get("alive"))
                      or building_count > 0
                      or worker_pids())

    return render(request, "build/build.html", {
        "env": env,
        "tasks": tasks,
        "is_running": is_running,
        "building_count": building_count,
        "counts": counts,
        "total": total,
        "built_count": built,
        "percent": percent,
        "active_run": active_run,
        "lock": lock,
        "activity": activity,
        "runs": runs,
        "titles": dict(BuildTask.STATE),
    })


@login_required
@require_http_methods(["POST"])
def build_setup(request):
    """Установка mock и создание профиля."""
    from repo import mocksetup

    act = request.POST.get("action", "")
    logs = []

    def log(msg):
        logs.append(str(msg))

    if act == "install":
        res = mocksetup.install_mock(log=log)
        if res.get("ok"):
            messages.success(request, "mock установлен")
            _audit(request, "setup", "install_mock", target="mock",
                   detail="установлен")
        else:
            messages.error(request, f"ошибка установки: {res.get('error')}")

    elif act == "profile":
        res = mocksetup.make_profile(log=log)
        if res.get("ok"):
            messages.success(
                request, f"Профиль создан: {res['path']} "
                         f"({res.get('repos', 0)} репозиториев)")
            _audit(request, "setup", "profile", target=res.get("path", ""),
                   detail="репозиториев: %s" % res.get("repos", 0))
        else:
            messages.error(request, f"ошибка профиля: {res.get('error')}")

    elif act == "remove_profile":
        res = mocksetup.remove_profile()
        messages.warning(request, "Профиль удалён")

    elif act == "clean":
        res = mocksetup.clean_chroots(log=log)
        messages.success(
            request,
            f"Освобождено {res['freed'] / 2**20:.0f} МБ")
        _audit(request, "setup", "clean_chroots", target="chroots",
               detail="освобождено %.0f МБ" % (res["freed"] / 2**20))

    for line in logs:
        _log_write(line)

    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_add_task(request):
    """Добавляет пакет в очередь сборки."""
    pkg = (request.POST.get("package") or "").strip()
    component = (request.POST.get("component") or "").strip()
    priority = int(request.POST.get("priority") or "100")

    if not pkg:
        messages.error(request, "Укажите имя пакета")
        return redirect("build_page")

    task, created = BuildTask.objects.get_or_create(
        package=pkg, component=component,
        defaults={"priority": priority,
                  "user": request.user.username})

    if created:
        messages.success(request, f"{pkg} добавлен в очередь")
    else:
        messages.info(request, f"{pkg} уже в очереди "
                               f"({task.get_state_display()})")

    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_add_all(request):
    """Добавляет все распакованные пакеты в очередь."""
    from django.conf import settings

    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    if not os.path.isdir(root):
        messages.error(request, "Нет структуры пакетов")
        return redirect("build_page")

    added = skipped = 0
    for component in sorted(os.listdir(root)):
        comp_dir = os.path.join(root, component)
        if not os.path.isdir(comp_dir):
            continue
        for pkg in sorted(os.listdir(comp_dir)):
            pkg_dir = os.path.join(comp_dir, pkg)
            if not os.path.isdir(pkg_dir):
                continue
            has_spec = any(f.endswith(".spec")
                           for f in os.listdir(pkg_dir))
            if not has_spec:
                continue

            _, created = BuildTask.objects.get_or_create(
                package=pkg, component=component,
                defaults={"priority": 100,
                          "user": request.user.username})
            if created:
                added += 1
            else:
                skipped += 1

    messages.success(
        request,
        f"Добавлено задач: {added}, уже было: {skipped}")

    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_task_reset(request, tid):
    """Сбрасывает задачу в очередь."""
    task = get_object_or_404(BuildTask, pk=tid)
    task.state = "new"
    task.error = ""
    task.exit_code = 0
    task.percent = 0
    task.finished_at = None
    task.save()
    messages.success(request, f"{task.package} возвращён в очередь")
    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_task_delete(request, tid):
    """Удаляет задачу."""
    task = get_object_or_404(BuildTask, pk=tid)
    name = task.package
    task.delete()
    messages.warning(request, f"{name} удалён из очереди")
    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_clear_done(request):
    """Убирает завершённые задачи."""
    n = BuildTask.objects.filter(
        state__in=("built", "failed", "skipped")).delete()[0]
    messages.success(request, f"Удалено завершённых: {n}")
    return redirect("build_page")


@login_required
@require_http_methods(["POST"])
def build_clear_all(request):
    """Полностью очищает очередь.

    Останавливает сборку, если идёт, и удаляет ВСЕ задачи
    (new, building, built, failed, skipped).
    """
    from . import worker

    # что удаляем
    counts = {}
    for st, n in ((s, BuildTask.objects.filter(state=s).count())
                  for s in ("new", "building", "built", "failed", "skipped")):
        if n:
            counts[st] = n

    total = sum(counts.values())
    if not total:
        messages.info(request, "Очередь уже пуста")
        return redirect("build_page")

    # если идёт сборка — останавливаем
    stopped = False
    info = worker.lock_info()
    if info.get("locked"):
        try:
            worker.stop_build(log=_log_write)
            stopped = True
        except Exception as e:
            messages.warning(request, "не удалось остановить: " + str(e)[:100])

    # удаляем всё
    deleted = BuildTask.objects.all().delete()[0]

    # закрываем прогоны
    from django.utils import timezone
    BuildRun.objects.filter(active=True).update(
        active=False, finished_at=timezone.now())

    detail = ", ".join("%s=%d" % (k, v) for k, v in sorted(counts.items()))
    msg = "Очередь очищена: удалено %d задач" % deleted
    if stopped:
        msg += " (сборка остановлена)"

    messages.success(request, msg)

    _audit(request, "task", "clear_all", target="queue",
           detail=detail + ("; сборка остановлена" if stopped else ""),
           level="warn")

    return redirect("build_page")


def build_progress(request):
    """JSON с прогрессом сборки."""
    from django.http import JsonResponse

    # агрегация в SQL — эта вьюха дёргается каждые 8 с
    counts = dict(BuildTask.objects.values_list("state")
                  .annotate(n=Count("id"))
                  .values_list("state", "n"))

    active = BuildTask.objects.filter(state="building").first()
    return JsonResponse({
        "counts": counts,
        "total": sum(counts.values()),
        "active": {
            "package": active.package,
            "component": active.component,
            "percent": active.percent,
        } if active else None,
    })

@login_required
@require_http_methods(["POST"])
def build_run(request):
    """Запускает сборку очереди в фоне."""
    from . import worker

    limit = int(request.POST.get("limit") or "10")
    priority_max = int(request.POST.get("priority_max") or "1000")

    queued = BuildTask.objects.filter(state="new").count()
    if queued == 0:
        messages.warning(request, "Очередь пуста — добавьте пакеты")
        return redirect("build_page")

    # размер пула из настроек
    from .models import BuildSettings
    jobs = BuildSettings.get().effective_jobs()

    try:
        run, pid = worker.start_background(
            limit=limit, priority_max=priority_max,
            user=request.user.username, jobs=jobs)
        messages.success(
            request,
            "Сборка запущена: до " + str(limit) + " пакетов из "
            + str(queued) + " в очереди, воркеров " + str(jobs)
            + " (PID " + str(pid) + ")")
        _audit(request, "build", "run", target="",
               detail="limit=%d, в очереди=%d, PID=%s" % (limit, queued, pid))
    except Exception as e:
        messages.error(request, "Не удалось запустить: " + str(e))

    return redirect("build_page")

@login_required
@require_http_methods(["POST"])
def build_unlock(request):
    """Снимает устаревшую блокировку сборки."""
    from . import worker

    info = worker.lock_info()
    res = worker.reset_lock(log=_log_write)

    if res.get("ok"):
        messages.success(request, "Блокировка снята: " + res.get("was", ""))
        _audit(request, "build", "unlock", target="",
               detail="было: " + res.get("was", ""), level="warn")
    else:
        messages.error(request, res.get("error", "не удалось"))

    return redirect("build_page")

@login_required
@require_http_methods(["POST"])
def build_stop(request):
    """Останавливает текущую сборку."""
    from . import worker

    res = worker.stop_build(log=_log_write)
    if res.get("ok"):
        messages.warning(request,
                         "Сборка остановлена (PID " + res.get("pid", "?") + ")")
        _audit(request, "build", "stop", target="",
               detail="PID " + res.get("pid", "?"), level="warn")
    else:
        messages.error(request, res.get("error", "не удалось"))

    return redirect("build_page")
