# -*- coding: utf-8 -*-
from django.db import models


class BuildTask(models.Model):
    """Задача сборки пакета."""

    STATUS = [
        ("new", "новая"),
        ("running", "идёт"),
        ("done", "готово"),
        ("failed", "ошибка"),
    ]

    package = models.CharField("пакет", max_length=200)
    status = models.CharField("статус", max_length=20,
                              choices=STATUS, default="new")
    result = models.TextField("результат", blank=True, default="")
    user = models.CharField("кто", max_length=100, blank=True, default="")
    created_at = models.DateTimeField("создана", auto_now_add=True)
    updated_at = models.DateTimeField("обновлена", auto_now=True)

    class Meta:
        verbose_name = "задача сборки"
        verbose_name_plural = "задачи сборки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.package} ({self.get_status_display()})"
