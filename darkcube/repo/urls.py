# -*- coding: utf-8 -*-
from django.urls import path, re_path

from . import views

urlpatterns = [
    # управление
    path("", views.repo_page, name="repo_page"),
    path("add/", views.repo_add, name="repo_add"),
    path("<int:rid>/delete/", views.repo_delete, name="repo_delete"),
    path("<int:rid>/toggle/", views.repo_toggle, name="repo_toggle"),
    path("<int:rid>/force/", views.repo_force_sync, name="repo_force_sync"),
    path("<int:rid>/reindex/", views.repo_reindex, name="repo_reindex"),
    path("<int:rid>/unpack/", views.repo_unpack, name="repo_unpack"),
    path("<int:rid>/to-build/", views.repo_to_build, name="repo_to_build"),
    path("delete-file/", views.repo_delete_file,
         name="repo_delete_file"),
    path("delete-old/", views.repo_delete_old,
         name="repo_delete_old"),
    path("rebuild/", views.repo_rebuild, name="repo_rebuild"),
    path("rebuild-all/", views.repo_rebuild_all, name="repo_rebuild_all"),
    path("gc/", views.repo_gc, name="repo_gc"),
    path("update-component/", views.repo_update_component,
         name="repo_update_component"),
    path("update-package/", views.repo_update_package,
         name="repo_update_package"),
    path("branding/", views.branding_page, name="branding_page"),
    path("sync/", views.repo_sync, name="repo_sync"),
    path("sync-srpm/", views.repo_sync_srpm, name="repo_sync_srpm"),
    path("sync-all/", views.repo_sync_all, name="repo_sync_all"),
    path("cancel/", views.repo_cancel, name="repo_cancel"),
    path("progress/", views.repo_progress, name="repo_progress"),

    # API
    path("iso/", views.iso_page, name="iso_page"),
    path("api/status", views.api_status, name="repo_api_status"),
    path("api/repos", views.api_repos, name="repo_api_repos"),
    path("api/runs", views.api_runs, name="repo_api_runs"),
]
