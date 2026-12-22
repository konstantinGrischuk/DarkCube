# -*- coding: utf-8 -*-
"""Главная страница, вход, выход."""
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from . import envcheck


def _stats():
    """Сводка для главной страницы."""
    from .models import BuildTask
    from repo.models import Repository

    repos = Repository.objects.filter(removed=False)
    return {
        "repos_all": repos.count(),
        "repos_public": repos.filter(visibility="public").count(),
        "repos_private": repos.filter(visibility="private").count(),
        "files": sum(r.files for r in repos),
        "bytes": sum(r.size_total for r in repos),
        "tasks": BuildTask.objects.count(),
        "tasks_built": BuildTask.objects.filter(state="built").count(),
        "tasks_failed": BuildTask.objects.filter(state="failed").count(),
    }


def index(request):
    """Главная: обзор."""
    import django
    from repo.models import store_root

    if not request.user.is_authenticated:
        return redirect("login")

    env_items = envcheck.check_env()
    return render(request, "build/index.html", {
        "title": "Обзор",
        "crumbs": [{"label": "Обзор"}],
        "stats": _stats(),
        "django_version": django.get_version(),
        "store": store_root(),
        "env": env_items,
        "env_ok": sum(1 for i in env_items if i["ok"]),
        "env_total": len(env_items),
        "env_missing": [i for i in env_items if not i["ok"]],
        "services": envcheck.check_services(),
    })


def login_view(request):
    """Вход по системной учётной записи."""
    if request.user.is_authenticated:
        return redirect("index")

    error = None
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            nxt = request.GET.get("next") or "index"
            return redirect(nxt)
        error = "Неверный логин или пароль, либо нет доступа"

    return render(request, "build/login.html",
                  {"error": error, "title": "Вход"})


@require_http_methods(["POST"])
def env_install(request):
    """Установить недостающую зависимость (одну или все) через sudo/dnf."""
    import subprocess
    from django.contrib import messages

    if not request.user.is_authenticated:
        return redirect("login")

    req_id = (request.POST.get("req_id") or "").strip()
    if req_id:
        code = ("from build import envcheck; rc, msg, log = envcheck.install_one(%r); "
                "print(rc); print(msg)") % req_id
    else:
        code = ("from build import envcheck; rc, msg, log = envcheck.install_missing(); "
                "print(rc); print(msg)")

    try:
        p = subprocess.run(
            ["sudo", "-S", "-p", "", Proj_python(), "-c", code],
            input=b"user\n", stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=900, cwd=Proj_dir())
        out = p.stdout.decode("utf-8", "replace")
        lines = [l for l in out.strip().splitlines() if l.strip()]
        if lines and lines[-2].strip() == "0":
            messages.success(request, "Установлено: " + lines[-1])
        else:
            messages.error(request, "Ошибка установки: " + (lines[-1] if lines else "?")[:200])
    except Exception as ex:
        messages.error(request, "Ошибка: %s" % ex)
    return redirect("index")


def Proj_dir():
    import os
    return os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))


def Proj_python():
    import os
    return os.path.join(Proj_dir(), ".venv", "bin", "python")


@require_http_methods(["GET", "POST"])
def logout_view(request):
    """Выход."""
    logout(request)
    return redirect("login")
