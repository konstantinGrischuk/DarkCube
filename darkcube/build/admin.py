# -*- coding: utf-8 -*-
from django.contrib import admin

from .models import BuildTask


@admin.register(BuildTask)
class BuildTaskAdmin(admin.ModelAdmin):
    list_display = ("id", "package", "status", "user", "created_at")
    list_filter = ("status",)
    search_fields = ("package",)
