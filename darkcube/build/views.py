# -*- coding: utf-8 -*-
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
import django

from .models import BuildTask


def login_view(request):
    """Вход по системной учётной записи (PAM)."""
    if request.user.is_authenticated:
        return redirect("index")

    error = ""
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        if not username or not password:
            error = "Укажите логин и пароль"
        else:
            user = authenticate(request, username=username, password=password)
            if user is None:
                error = "Неверный логин или пароль"
            else:
                login(request, user)
                messages.success(request, f"Добро пожаловать, {user.username}")
                return redirect("index")

    return render(request, "build/login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def index(request):
    """Главная страница — обзор."""
    tasks = BuildTask.objects.all()
    stats = {
        "builds": tasks.count(),
        "packages": tasks.filter(status="new").count(),
        "built": tasks.filter(status="done").count(),
        "patches": 0,
    }
    return render(request, "build/index.html", {
        "stats": stats,
        "django_version": django.get_version(),
    })


@login_required
def build_page(request):
    """Страница сборки."""
    return render(request, "build/build.html", {
        "tasks": BuildTask.objects.all()[:50],
    })


@login_required
def build_start(request):
    """Запуск задачи сборки."""
    if request.method == "POST":
        pkg = (request.POST.get("package") or "").strip()
        if pkg:
            BuildTask.objects.create(package=pkg, user=request.user.username)
            messages.success(request, f"Задача сборки {pkg} создана")
        else:
            messages.error(request, "Укажите имя пакета")
    return redirect("build_page")
