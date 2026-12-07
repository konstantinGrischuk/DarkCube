# -*- coding: utf-8 -*-
"""Задачи сборки пакетов DarkCube."""
from django.db import models
from django.utils import timezone


class BuildTask(models.Model):
    """Задача сборки одного пакета.

    Стадии повторяют конвейер builder:
      new → fetched → patched → rebranded → building → built
                                              ↓
                                           failed
    """

    STATE = [
        ("new", "новая"),
        ("fetched", "сырьё готово"),
        ("patched", "патчи применены"),
        ("rebranded", "брендирован"),
        ("building", "сборка"),
        ("built", "собрано"),
        ("failed", "ошибка"),
        ("skipped", "пропущено"),
    ]

    # ── что собираем ─────────────────────────────────────────────────
    package = models.CharField("пакет", max_length=200, db_index=True)
    component = models.CharField("компонент", max_length=64, blank=True,
                                 default="")
    version = models.CharField("версия", max_length=120, blank=True,
                               default="")

    # ── состояние ────────────────────────────────────────────────────
    state = models.CharField("состояние", max_length=20,
                             choices=STATE, default="new", db_index=True)
    priority = models.IntegerField("приоритет", default=100, db_index=True)
    percent = models.IntegerField("прогресс", default=0)

    # ── результаты ───────────────────────────────────────────────────
    exit_code = models.IntegerField("код выхода", default=0)
    error = models.TextField("ошибка", blank=True, default="")
    log_file = models.CharField("лог", max_length=512, blank=True, default="")
    rpm_files = models.TextField("rpm-файлы", blank=True, default="")

    # ── кто и когда ──────────────────────────────────────────────────
    user = models.CharField("кто", max_length=100, blank=True, default="")
    created_at = models.DateTimeField("создана", auto_now_add=True)
    started_at = models.DateTimeField("начата", null=True, blank=True)
    finished_at = models.DateTimeField("завершена", null=True, blank=True)
    updated_at = models.DateTimeField("обновлена", auto_now=True)

    class Meta:
        verbose_name = "задача сборки"
        verbose_name_plural = "задачи сборки"
        ordering = ["priority", "-created_at"]
        indexes = [
            models.Index(fields=["state", "priority"]),
        ]

    def __str__(self):
        return f"{self.package} ({self.get_state_display()})"

    # ── свойства ─────────────────────────────────────────────────────
    @property
    def is_active(self):
        return self.state in ("building",)

    @property
    def is_done(self):
        return self.state in ("built", "failed", "skipped")

    @property
    def duration(self):
        if self.started_at and self.finished_at:
            return (self.finished_at - self.started_at).total_seconds()
        return None


class BuildRun(models.Model):
    """Один прогон сборки — от запуска до завершения."""

    MODE = [
        ("once", "один прогон"),
        ("daemon", "автопилот"),
        ("single", "один пакет"),
    ]

    mode = models.CharField("режим", max_length=20, choices=MODE,
                            default="once")
    limit_count = models.IntegerField("лимит", default=10)
    priority_max = models.IntegerField("приоритет до", default=1000)
    jobs = models.IntegerField("потоков", default=1)

    started_at = models.DateTimeField("начат", auto_now_add=True)
    finished_at = models.DateTimeField("завершён", null=True, blank=True)

    built = models.IntegerField("собрано", default=0)
    failed = models.IntegerField("ошибок", default=0)
    user = models.CharField("кто", max_length=100, blank=True, default="")
    log_file = models.CharField("лог", max_length=512, blank=True, default="")
    active = models.BooleanField("активен", default=True)

    class Meta:
        verbose_name = "прогон сборки"
        verbose_name_plural = "прогоны сборки"
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.get_mode_display()} {self.started_at:%d.%m %H:%M}"

class AuditLog(models.Model):
    """Журнал действий в панели."""

    KIND = [
        ("build", "сборка"),
        ("repo", "репозиторий"),
        ("publish", "публикация"),
        ("git", "git"),
        ("setup", "настройка"),
        ("auth", "вход"),
        ("task", "задача"),
        ("dep", "зависимости"),
        ("error", "ошибка"),
        ("other", "прочее"),
    ]

    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    user = models.CharField(max_length=150, blank=True, default="")
    kind = models.CharField(max_length=16, choices=KIND, default="other",
                            db_index=True)
    action = models.CharField(max_length=64, blank=True, default="")
    target = models.CharField(max_length=255, blank=True, default="")
    detail = models.TextField(blank=True, default="")
    level = models.CharField(max_length=10, default="info")  # info/warn/error
    ip = models.CharField(max_length=64, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "аудит"
        verbose_name_plural = "аудит"

    def __str__(self):
        return "%s %s %s" % (self.created_at, self.kind, self.action)


def audit(kind="other", action="", target="", detail="", level="info",
          user=""):
    """Записывает действие в журнал аудита."""
    try:
        return AuditLog.objects.create(
            kind=kind, action=action, target=target[:255],
            detail=detail, level=level, user=user[:150])
    except Exception:
        return None

class BuildSettings(models.Model):
    """Настройки пула сборки (единственная запись)."""

    jobs = models.PositiveSmallIntegerField(
        default=0,
        help_text="Размер пула. 0 = авто (по числу ядер)")
    max_load = models.FloatField(
        default=0.0,
        help_text="Максимальная load average. 0 = авто (ядра × 0.9)")
    max_temp = models.PositiveSmallIntegerField(
        default=85,
        help_text="Максимальная температура CPU (°C), выше — пауза")
    max_mem_percent = models.PositiveSmallIntegerField(
        default=85,
        help_text="Максимальный процент занятой памяти")
    throttle = models.BooleanField(
        default=True,
        help_text="Приостанавливать сборку при перегрузке")
    nice = models.PositiveSmallIntegerField(
        default=10,
        help_text="Приоритет nice для mock (0-19)")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "настройки сборки"
        verbose_name_plural = "настройки сборки"

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def effective_jobs(self):
        """Реальный размер пула с учётом авто-режима."""
        import os
        cores = os.cpu_count() or 4
        if self.jobs and self.jobs > 0:
            return min(self.jobs, cores)
        # авто: половина ядер, но не больше 8 и не меньше 2
        auto = max(2, min(8, cores // 2))
        return auto

    def effective_load(self):
        """Реальный порог load average."""
        import os
        cores = os.cpu_count() or 4
        if self.max_load and self.max_load > 0:
            return self.max_load
        return cores * 0.9
