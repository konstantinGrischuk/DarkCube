# -*- coding: utf-8 -*-
from django.contrib import admin
from django.urls import path, include, re_path

from build import views as bviews
from repo import views as rviews

urlpatterns = [
    path("", bviews.index, name="index"),
    path("login/", bviews.login_view, name="login"),
    path("logout/", bviews.logout_view, name="logout"),
    path("build/", include("build.urls")),
    path("repo/", include("repo.urls")),
    path("branding/", rviews.branding_page, name="branding_page"),
    path("admin/", admin.site.urls),

    # раздача деревьев: любой путь, который есть в хранилище.
    # serve_file сам проверит доступ и существование файла.
    re_path(r"^(?P<path>.+)$", rviews.serve_file),
]
