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
    path("admin/", admin.site.urls),

    # раздача деревьев: всё остальное
    re_path(r"^(?P<path>darkcube/.*|private/.*)$", rviews.serve_file),
]
