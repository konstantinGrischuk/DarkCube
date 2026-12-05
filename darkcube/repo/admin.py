# -*- coding: utf-8 -*-
from django.contrib import admin

from .models import Blob, Repository, Run, TreeFile


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = ("url_path", "visibility", "kind", "files", "size_total",
                    "updated")
    list_filter = ("visibility", "kind", "family")
    search_fields = ("url_path", "family", "component")


@admin.register(Blob)
class BlobAdmin(admin.ModelAdmin):
    list_display = ("sha256", "size", "created")
    search_fields = ("sha256",)


@admin.register(TreeFile)
class TreeFileAdmin(admin.ModelAdmin):
    list_display = ("repo", "filename", "blob")
    list_filter = ("repo",)


@admin.register(Run)
class RunAdmin(admin.ModelAdmin):
    list_display = ("ts", "action", "repo", "added", "reused", "note")
    list_filter = ("action",)
