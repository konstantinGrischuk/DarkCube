# -*- coding: utf-8 -*-
from django.urls import path

from . import views

urlpatterns = [
    path("", views.build_page, name="build_page"),
    path("setup/", views.build_setup, name="build_setup"),
    path("run/", views.build_run, name="build_run"),
    path("unlock/", views.build_unlock, name="build_unlock"),
    path("stop/", views.build_stop, name="build_stop"),
    path("add/", views.build_add_task, name="build_add_task"),
    path("add-all/", views.build_add_all, name="build_add_all"),
    path("progress/", views.build_progress, name="build_progress"),
    path("clear-done/", views.build_clear_done, name="build_clear_done"),
    path("clear-all/", views.build_clear_all, name="build_clear_all"),
    path("<int:tid>/reset/", views.build_task_reset, name="build_task_reset"),
    path("<int:tid>/delete/", views.build_task_delete,
         name="build_task_delete"),
]
