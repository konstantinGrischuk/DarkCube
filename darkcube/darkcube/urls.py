# -*- coding: utf-8 -*-
from django.contrib import admin
from django.urls import include, path, re_path

# главная, вход, выход — отдельный модуль,
# чтобы не зависеть от build/views.py
from build import views_index as iviews
from build import views as bviews
from repo import views as rviews

urlpatterns = [
    path("", iviews.index, name="index"),
    path("login/", iviews.login_view, name="login"),
    path("logout/", iviews.logout_view, name="logout"),

    path("build/", include("build.urls")),
    path("repo/", include("repo.urls")),
    path("branding/", rviews.branding_page, name="branding_page"),
    path("admin/", admin.site.urls),

    # раздача деревьев: любой путь, который есть в хранилище
    re_path(r"^(?P<path>.+)$", rviews.serve_file),
]
