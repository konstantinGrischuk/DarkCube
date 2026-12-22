# -*- coding: utf-8 -*-
"""Страницы: лог сборки и аудит действий."""
import os
import re

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import AuditLog, BuildTask, BuildRun

LOG_DIR = "/home/user/PycharmProjects/DarkCube/storage/build/logs"
IMAGE_LOG_DIR = "/home/user/PycharmProjects/DarkCube/storage/dcrepo-data/iso"
LOG_TAIL_LINES = 400


@login_required
def log_page(request):
    """Вкладка «Лог»: файлы логов сборки."""
    files = []
    if os.path.isdir(LOG_DIR):
        for name in os.listdir(LOG_DIR):
            if not name.endswith(".log"):
                continue
            path = os.path.join(LOG_DIR, name)
            try:
                st = os.stat(path)
            except OSError:
                continue
            files.append({
                "name": name,
                "pkg": name[:-4],
                "size": st.st_size,
                "mtime": timezone.datetime.fromtimestamp(st.st_mtime),
            })
    # логи сборки образов (ISO/контейнер/ВМ/десктоп)
    if os.path.isdir(IMAGE_LOG_DIR):
        for name in os.listdir(IMAGE_LOG_DIR):
            if not name.endswith(".log"):
                continue
            path = os.path.join(IMAGE_LOG_DIR, name)
            try:
                st = os.stat(path)
            except OSError:
                continue
            files.append({
                "name": "iso/" + name,
                "pkg": "iso/" + name[:-4],
                "size": st.st_size,
                "mtime": timezone.datetime.fromtimestamp(st.st_mtime),
                "image": True,
            })
    files.sort(key=lambda f: f["mtime"], reverse=True)

    # текущая сборка
    current = BuildTask.objects.filter(state="building").first()

    # выбранный файл
    selected = request.GET.get("f", "")
    tail = ""
    if selected:
        safe = os.path.basename(selected)
        base = IMAGE_LOG_DIR if selected.startswith("iso/") else LOG_DIR
        path = os.path.join(base, safe)
        if os.path.isfile(path):
            try:
                size = os.path.getsize(path)
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    if size > 512 * 1024:
                        fh.seek(max(0, size - 512 * 1024))
                        fh.readline()
                    tail = fh.read()
                lines = tail.splitlines()
                if len(lines) > LOG_TAIL_LINES:
                    lines = lines[-LOG_TAIL_LINES:]
                tail = "\n".join(lines)
                selected = safe
            except OSError:
                tail = "не удалось прочитать"
                selected = safe
        else:
            selected = ""
            tail = "файл не найден"

    return render(request, "build/log.html", {
        "files": files,
        "current": current,
        "selected": selected,
        "tail": tail,
        "total": len(files),
    })


@login_required
def log_raw(request):
    """Отдаёт хвост лога в JSON (для автообновления)."""
    sel = request.GET.get("f", "")
    name = os.path.basename(sel)
    if not name:
        return JsonResponse({"ok": False, "error": "нет имени"}, status=400)
    base = IMAGE_LOG_DIR if sel.startswith("iso/") else LOG_DIR
    path = os.path.join(base, name)
    if not os.path.isfile(path):
        return JsonResponse({"ok": False, "error": "нет файла"}, status=404)
    try:
        size = os.path.getsize(path)
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            if size > 512 * 1024:
                fh.seek(max(0, size - 512 * 1024))
                fh.readline()
            text = fh.read()
        lines = text.splitlines()
        if len(lines) > LOG_TAIL_LINES:
            lines = lines[-LOG_TAIL_LINES:]
        return JsonResponse({"ok": True, "size": size,
                             "text": "\n".join(lines)})
    except OSError as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=500)


@login_required
def audit_page(request):
    """Вкладка «Аудит»: журнал действий."""
    kind = request.GET.get("kind", "")
    level = request.GET.get("level", "")
    q = request.GET.get("q", "").strip()

    qs = AuditLog.objects.all()
    if kind:
        qs = qs.filter(kind=kind)
    if level:
        qs = qs.filter(level=level)
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(target__icontains=q) | Q(action__icontains=q)
                       | Q(detail__icontains=q))

    total = qs.count()
    rows = qs[:500]

    # статистика
    stats = {
        "total": AuditLog.objects.count(),
        "error": AuditLog.objects.filter(level="error").count(),
        "warn": AuditLog.objects.filter(level="warn").count(),
        "today": AuditLog.objects.filter(
            created_at__date=timezone.localdate()).count(),
    }

    return render(request, "build/audit.html", {
        "rows": rows,
        "total": total,
        "shown": len(rows),
        "stats": stats,
        "kinds": AuditLog.KIND,
        "kind": kind,
        "level": level,
        "q": q,
    })


@login_required
def audit_clear(request):
    """Чистит журнал аудита."""
    if request.method != "POST":
        return JsonResponse({"ok": False}, status=405)
    n, _ = AuditLog.objects.all().delete()
    AuditLog.objects.create(kind="other", action="audit_clear",
                            detail="очищено записей: %d" % n,
                            user=request.user.username)
    return JsonResponse({"ok": True, "deleted": n})
