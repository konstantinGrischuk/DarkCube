# -*- coding: utf-8 -*-
"""Модели хранилища репозиториев."""
import os

from django.db import models


def store_root():
    """Корень хранилища — рядом с проектом или задан в настройках."""
    from django.conf import settings
    return getattr(settings, "REPO_STORE_ROOT", "/home/user/PycharmProjects/DarkCube/storage/dcrepo-data")


class Blob(models.Model):
    """Уникальный файл в хранилище. Один блок на все деревья."""

    sha256 = models.CharField("SHA256", max_length=64, unique=True)
    size = models.BigIntegerField("размер", default=0)
    created = models.DateTimeField("создан", auto_now_add=True)

    class Meta:
        verbose_name = "блоб"
        verbose_name_plural = "блобы"
        ordering = ["-created"]

    def __str__(self):
        return self.sha256[:16]

    @property
    def path(self):
        """Путь на диске: blobs/ab/cd/abcdef..."""
        return os.path.join(store_root(), "blobs",
                            self.sha256[:2], self.sha256[2:4], self.sha256)


class Repository(models.Model):
    """Репозиторий: одно дерево файлов с определённым доступом."""

    PRIVATE = "private"
    PUBLIC = "public"
    VISIBILITY = [
        (PRIVATE, "приватный"),
        (PUBLIC, "открытый"),
    ]

    family = models.CharField("семейство", max_length=64)
    release = models.CharField("релиз", max_length=32)
    component = models.CharField("компонент", max_length=64)
    arch = models.CharField("архитектура", max_length=32, default="x86_64")

    visibility = models.CharField("доступ", max_length=16,
                                  choices=VISIBILITY, default=PUBLIC)
    kind = models.CharField("тип", max_length=16, default="rpm",
                            help_text="rpm, srpm или meta")

    url_path = models.CharField("путь в URL", max_length=255, unique=True)
    upstream = models.CharField("источник", max_length=512, blank=True,
                                default="")
    signed = models.BooleanField("подписан", default=False)
    removed = models.BooleanField("удалён", default=False)

    files = models.IntegerField("файлов", default=0)
    size_total = models.BigIntegerField("объём", default=0)
    updated = models.DateTimeField("обновлён", auto_now=True)

    class Meta:
        verbose_name = "репозиторий"
        verbose_name_plural = "репозитории"
        ordering = ["visibility", "family", "release", "component", "arch"]

    def __str__(self):
        return self.url_path

    @property
    def tree_dir(self):
        """Каталог дерева на диске."""
        clean = "/".join(p for p in self.url_path.strip("/").split("/") if p)
        return os.path.join(store_root(), "trees", clean)

    @property
    def is_public(self):
        return self.visibility == self.PUBLIC

    def refresh_counts(self):
        agg = self.treefile_set.aggregate(
            n=models.Count("id"), b=models.Sum("blob__size"))
        self.files = agg["n"] or 0
        self.size_total = agg["b"] or 0
        self.save(update_fields=["files", "size_total", "updated"])


class TreeFile(models.Model):
    """Файл внутри дерева — ссылка на блоб."""

    repo = models.ForeignKey(Repository, verbose_name="репозиторий",
                             on_delete=models.CASCADE)
    filename = models.CharField("имя", max_length=512)
    blob = models.ForeignKey(Blob, verbose_name="блоб",
                             on_delete=models.PROTECT)

    class Meta:
        verbose_name = "файл дерева"
        verbose_name_plural = "файлы деревьев"
        unique_together = [("repo", "filename")]
        indexes = [models.Index(fields=["blob"])]

    def __str__(self):
        return self.filename

    @property
    def size(self):
        return self.blob.size


class Run(models.Model):
    """Журнал операций с хранилищем."""

    repo = models.ForeignKey(Repository, verbose_name="репозиторий",
                             on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField("действие", max_length=32)
    added = models.IntegerField("новых", default=0)
    reused = models.IntegerField("переиспользовано", default=0)
    note = models.TextField("примечание", blank=True, default="")
    ts = models.DateTimeField("когда", auto_now_add=True)

    class Meta:
        verbose_name = "операция"
        verbose_name_plural = "операции"
        ordering = ["-ts"]

    def __str__(self):
        return f"{self.action} · {self.ts:%d.%m %H:%M}"
