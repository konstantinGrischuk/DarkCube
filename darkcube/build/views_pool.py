# -*- coding: utf-8 -*-
"""Управление пулом сборки."""
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods

from . import sysinfo
from .models import BuildSettings, BuildTask, BuildRun, audit


@login_required
def pool_page(request):
    """Страница управления пулом."""
    from repo import mocksetup

    cfg = BuildSettings.get()
    snap = sysinfo.snapshot()
    status = mocksetup.pool_status()
    chroots = sysinfo.chroots()

    # сколько chroot реально готовы
    ready = sum(1 for p in status if mocksetup.chroot_ready_for(p["name"]))
    total = len(status)

    # активный прогон
    active = BuildRun.objects.filter(active=True).first()
    building = list(BuildTask.objects.filter(state="building"))

    return __import__("django.shortcuts", fromlist=["render"]).render(
        request, "build/pool.html", {
            "cfg": cfg,
            "snap": snap,
            "pool": status,
            "chroots": chroots,
            "active": active,
            "building": building,
            "auto_jobs": cfg.effective_jobs(),
            "auto_load": round(cfg.effective_load(), 1),
            "ready_count": ready,
            "total_count": total,
        })


@login_required
@require_http_methods(["POST"])
def pool_save(request):
    """Сохраняет настройки пула."""
    cfg = BuildSettings.get()

    def num(name, default, lo, hi):
        try:
            v = int(request.POST.get(name, default))
        except (TypeError, ValueError):
            v = default
        return max(lo, min(hi, v))

    cfg.jobs = num("jobs", 0, 0, 16)
    cfg.max_temp = num("max_temp", 85, 40, 110)
    cfg.max_mem_percent = num("max_mem_percent", 85, 30, 99)
    cfg.nice = num("nice", 10, 0, 19)
    cfg.throttle = request.POST.get("throttle") == "on"
    try:
        cfg.max_load = float(request.POST.get("max_load") or 0)
    except (TypeError, ValueError):
        cfg.max_load = 0.0
    cfg.save()

    audit(kind="setup", action="pool_settings",
          detail="jobs=%d, load=%.1f, temp=%d, mem=%d%%"
                 % (cfg.jobs, cfg.max_load, cfg.max_temp, cfg.max_mem_percent),
          user=request.user.username)

    messages.success(request, "Настройки пула сохранены")
    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def pool_apply(request):
    """Применяет размер пула: создаёт/удаляет профили."""
    from repo import mocksetup

    cfg = BuildSettings.get()
    jobs = cfg.effective_jobs()

    try:
        res = mocksetup.pool_resize(jobs, log=lambda s: None)
        messages.success(
            request,
            "Пул приведён к %d: создано %d, удалено %d"
            % (jobs, len(res.get("created") or []), res.get("removed", 0)))
        audit(kind="setup", action="pool_resize",
              detail="размер %d, создано %d, удалено %d"
                     % (jobs, len(res.get("created") or []),
                        res.get("removed", 0)),
              user=request.user.username)
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])

    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def pool_clean(request):
    """Чистит chroot пула."""
    from repo import mocksetup

    try:
        res = mocksetup.pool_clean(log=lambda s: None)
        messages.success(
            request,
            "Очищено %d chroot, освобождено %d МБ"
            % (res.get("cleaned", 0), res.get("freed_mb", 0)))
        audit(kind="setup", action="pool_clean",
              detail="chroot %d, освобождено %d МБ"
                     % (res.get("cleaned", 0), res.get("freed_mb", 0)),
              user=request.user.username)
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])

    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def pool_init(request):
    """Инициализирует chroot всех профилей пула (mock --init)."""
    from repo import mocksetup

    cfg = BuildSettings.get()
    jobs = cfg.effective_jobs()

    logs = []
    ok_count = 0
    fail = []

    try:
        status = mocksetup.pool_status()
        for p in status:
            name = p["name"]
            res = mocksetup.chroot_init(
                profile=name, log=lambda s: logs.append(s))
            if res.get("ok"):
                ok_count += 1
            else:
                fail.append(name + ": " + str(res.get("error"))[:80])
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])
        return redirect("pool_page")

    if fail:
        messages.warning(
            request,
            "Готово %d из %d. Ошибки: %s"
            % (ok_count, len(status), "; ".join(fail[:3])))
    else:
        messages.success(request, "Все chroot готовы (%d)" % ok_count)

    audit(kind="setup", action="pool_init",
          detail="готово %d, ошибок %d" % (ok_count, len(fail)),
          user=request.user.username)

    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def repo_verify(request):
    """Проверяет целостность репозиториев."""
    from repo import store

    try:
        problems = store.verify_repos(log=lambda s: None)
        if problems:
            messages.warning(
                request,
                "Найдено проблем: %d. Первая: %s — %s"
                % (len(problems), problems[0][1], problems[0][2]))
        else:
            messages.success(request, "Репозитории в порядке")

        audit(kind="repo", action="verify",
              detail="проблем: %d" % len(problems),
              level="warn" if problems else "info",
              user=request.user.username)
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])

    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def repo_repair(request):
    """Удаляет битые файлы и пересоздаёт repodata."""
    from repo import store

    try:
        res = store.repair_repos(log=lambda s: None)
        messages.success(
            request,
            "Удалено битых: %d, пересоздано репозиториев: %d"
            % (res.get("removed", 0), res.get("repos", 0)))

        audit(kind="repo", action="repair",
              detail="удалено %d, пересоздано %d"
                     % (res.get("removed", 0), res.get("repos", 0)),
              user=request.user.username)
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])

    return redirect("pool_page")


@login_required
@require_http_methods(["POST"])
def disk_clean(request):
    """Безопасная чистка диска (без repodata и .git)."""
    from repo import store

    try:
        res = store.safe_gc(dry_run=False, log=lambda s: None)
        messages.success(
            request,
            "Освобождено %.0f МБ (blobs: %d, пустых: %d)"
            % (res.get("freed", 0) / 2**20, res.get("blobs", 0),
               res.get("empty", 0)))

        audit(kind="repo", action="disk_clean",
              detail="освобождено %.0f МБ" % (res.get("freed", 0) / 2**20),
              user=request.user.username)
    except Exception as e:
        messages.error(request, "Ошибка: " + str(e)[:200])

    return redirect("pool_page")


@login_required
def pool_status_json(request):
    """JSON со статусом системы (для автообновления)."""
    from repo import mocksetup

    snap = sysinfo.snapshot()
    cfg = BuildSettings.get()
    building = []
    for t in BuildTask.objects.filter(state="building"):
        building.append({
            "package": t.package,
            "component": t.component,
            "percent": t.percent or 0,
        })

    return JsonResponse({
        "ok": True,
        "snap": snap,
        "jobs": cfg.effective_jobs(),
        "load_limit": round(cfg.effective_load(), 1),
        "temp_limit": cfg.max_temp,
        "mem_limit": cfg.max_mem_percent,
        "building": building,
        "chroots": sysinfo.chroots(),
    })
