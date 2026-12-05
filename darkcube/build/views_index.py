# -*- coding: utf-8 -*-
"""Главная страница, вход, выход."""
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods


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

    return render(request, "build/index.html", {
        "title": "Обзор",
        "crumbs": [{"label": "Обзор"}],
        "stats": _stats(),
        "django_version": django.get_version(),
        "store": store_root(),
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


@require_http_methods(["GET", "POST"])
def logout_view(request):
    """Выход."""
    logout(request)
    return redirect("login")
