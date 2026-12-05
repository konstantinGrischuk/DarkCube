# -*- coding: utf-8 -*-
from django.contrib import admin

from .models import BuildRun, BuildTask


@admin.register(BuildTask)
class BuildTaskAdmin(admin.ModelAdmin):
    list_display = ("package", "component", "state", "priority",
                    "percent", "exit_code", "created_at")
    list_filter = ("state", "component")
    search_fields = ("package", "component")
    ordering = ("priority", "-created_at")
    readonly_fields = ("created_at", "updated_at", "started_at",
                       "finished_at")


@admin.register(BuildRun)
class BuildRunAdmin(admin.ModelAdmin):
    list_display = ("mode", "started_at", "built", "failed", "active")
    list_filter = ("mode", "active")
    readonly_fields = ("started_at",)
