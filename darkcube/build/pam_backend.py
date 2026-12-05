# -*- coding: utf-8 -*-
"""Вход в панель по системной учётной записи через PAM.

Доступ разрешён только администраторам: root и членам группы wheel.
Панель управляет сборкой и работает от root, поэтому круг входящих
ограничен администраторами системы.
"""
import grp
import pwd
import sys

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

# python3-pam ставится системно в /usr/lib/python3.12/site-packages.
# venv по умолчанию системные пакеты не видит — добавляем путь.
_SYS_SITE = "/usr/lib/python3.12/site-packages"
if _SYS_SITE not in sys.path:
    sys.path.append(_SYS_SITE)

try:
    import pam as pypam
except ImportError:      # pragma: no cover
    pypam = None

# группа администраторов, которой разрешён вход
ALLOWED_GROUP = "wheel"


def in_allowed_group(username):
    """Проверяет, входит ли пользователь в круг администраторов.

    Администраторами считаются:
      * root — всегда (он и так имеет полные права);
      * члены группы wheel — по списку и по основной группе.
    """
    if username == "root":
        return True

    try:
        group = grp.getgrnam(ALLOWED_GROUP)
    except KeyError:
        # группы нет в системе — пускаем только root
        return False

    if username in group.gr_mem:
        return True

    # основная группа пользователя тоже считается
    try:
        primary_gid = pwd.getpwnam(username).pw_gid
        return primary_gid == group.gr_gid
    except KeyError:
        return False


def pam_authenticate(username, password, service="login"):
    """Проверяет логин и пароль системной учётной записи через PAM."""
    if not username or not password:
        return False
    if any(ch in username for ch in " \t\n\r/"):
        return False

    if pypam is None:
        return False

    try:
        return bool(pypam.authenticate(username, password, service=service))
    except Exception:
        return False


class PamBackend(ModelBackend):
    """Вход по системной учётной записи для администраторов.

    Django-пользователь создаётся при первом успешном входе.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        # 1. учётная запись должна быть административной
        if not in_allowed_group(username):
            return None

        # 2. пароль проверяется через PAM
        if not pam_authenticate(username, password):
            return None

        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            user = User(username=username)
            user.is_staff = True
            user.is_superuser = True
            user.set_unusable_password()
            user.save()

        if not user.is_active:
            return None
        return user

    def get_user(self, user_id):
        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
