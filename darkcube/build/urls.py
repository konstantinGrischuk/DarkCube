# -*- coding: utf-8 -*-
from django.urls import path

from . import views

urlpatterns = [
    path("", views.build_page, name="build_page"),
    path("start/", views.build_start, name="build_start"),
]
