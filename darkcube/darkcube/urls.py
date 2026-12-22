# -*- coding: utf-8 -*-
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve as static_serve
from django.conf import settings
from pathlib import Path

# главная, вход, выход — отдельный модуль,
# чтобы не зависеть от build/views.py
from build import views_index as iviews
from build import views as bviews
from build import views_pool as pviews
from repo import views as rviews
from build import views_log as lviews

urlpatterns = [
    path("", iviews.index, name="index"),
    path("login/", iviews.login_view, name="login"),
    path("env/install/", iviews.env_install, name="env_install"),
    path("logout/", iviews.logout_view, name="logout"),

    path("build/", include("build.urls")),
    path("iso/<str:fn>", rviews.iso_file, name="iso_file"),
    path("log/", lviews.log_page, name="log_page"),
    path("log/raw/", lviews.log_raw, name="log_raw"),
    path("audit/", lviews.audit_page, name="audit_page"),
    path("audit/clear/", lviews.audit_clear, name="audit_clear"),

    path("pool/", pviews.pool_page, name="pool_page"),
    path("pool/save/", pviews.pool_save, name="pool_save"),
    path("pool/apply/", pviews.pool_apply, name="pool_apply"),
    path("pool/clean/", pviews.pool_clean, name="pool_clean"),
    path("pool/init/", pviews.pool_init, name="pool_init"),
    path("repo/verify/", pviews.repo_verify, name="repo_verify"),
    path("repo/repair/", pviews.repo_repair, name="repo_repair"),
    path("disk/clean/", pviews.disk_clean, name="disk_clean"),
    path("pool/status/", pviews.pool_status_json, name="pool_status"),
    path("repo/", include("repo.urls")),
    path("branding/", rviews.branding_page, name="branding_page"),
    path("admin/", admin.site.urls),

    # статика панели: img/logo.png и пр. (DEBUG=False, поэтому
    # django.contrib.staticfiles не раздаёт — serve напрямую)
    path("static/<path:path>", static_serve,
         {"document_root": str(Path(settings.BASE_DIR).parent / "img")}),

    # раздача деревьев: любой путь, который есть в хранилище
    re_path(r"^(?P<path>.+)$", rviews.serve_file),
]
