# -*- coding: utf-8 -*-
import os
import subprocess
import sys
import threading

from django.apps import AppConfig


class BuildConfig(AppConfig):
    name = 'build'

    def ready(self):
        """Автоустановка недостающих зависимостей при старте панели.

        Выполняется в фоне, чтобы не задерживать старт. Управляется
        настройкой AUTO_INSTALL_DEPS в settings.py (по умолчанию True).
        """
        try:
            from django.conf import settings
            if not getattr(settings, "AUTO_INSTALL_DEPS", True):
                return
            if os.environ.get("DARKCUBE_NO_AUTOINSTALL"):
                return
            if any(a in sys.argv for a in ("migrate", "makemigrations", "collectstatic",
                                           "test", "shell")):
                return
            threading.Thread(target=self._auto_install, daemon=True).start()
        except Exception:
            pass

    @staticmethod
    def _auto_install():
        """Проверить окружение и доустановить недостающее (через sudo dnf)."""
        try:
            import time
            time.sleep(3)  # дать панели подняться
            from . import envcheck
            missing = [i for i in envcheck.check_env() if i["need_install"]]
            if not missing:
                return
            # под root: sudo с паролем пользователя (как сборка образов)
            py = sys.executable
            code = ("from build import envcheck; ids = envcheck.ensure_installed(); "
                    "print('installed:', ','.join(ids))")
            p = subprocess.run(
                ["sudo", "-S", "-p", "", py, "-c", code],
                input=b"user\n", stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=900,
                cwd=os.path.dirname(os.path.dirname(os.path.dirname(
                    os.path.abspath(__file__)))))
            out = p.stdout.decode("utf-8", "replace")
            try:
                from .models import audit
                audit(kind="system", action="auto_install_deps",
                      target=",".join(i["id"] for i in missing),
                      detail="автоустановка при старте панели: %s"
                             % (out.strip().splitlines()[-1] if out.strip() else "?"),
                      level="info" if p.returncode == 0 else "warning")
            except Exception:
                pass
        except Exception:
            pass
