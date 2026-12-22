# -*- coding: utf-8 -*-
"""Проверка окружения панели DarkCube: что нужно для сборки образов.

Список требований — в REQUIREMENTS. Проверка быстрая (rpm -q + which),
установка — через dnf (системные репы; наш репозиторий тоже подключён).
"""
import os
import shutil
import subprocess

# (id, название, пакет RPM, команда, описание)
REQUIREMENTS = [
    ("lorax", "lorax", "lorax", "lorax",
     "сборка установочного ISO"),
    ("livemedia", "livemedia-creator", "lorax-lmc-novirt", "livemedia-creator",
     "сборка ВМ / серверной / десктопа"),
    ("mkksiso", "mkksiso", "lorax", "mkksiso",
     "добавление inst.repo в ISO"),
    ("podman", "podman", "podman", "podman",
     "сборка контейнерного образа"),
    ("qemu-img", "qemu-img", "qemu-img", "qemu-img",
     "конвертация дисков (qcow2)"),
    ("qemu-kvm", "qemu-kvm-core", "qemu-kvm-core", "/usr/libexec/qemu-kvm",
     "виртуальная установка ВМ (KVM)"),
    ("anaconda", "anaconda-core", "anaconda-core", None,
     "установщик для образов (наш, с chpasswd -P)"),
    ("mock", "mock", "mock", "mock",
     "сборка RPM-пакетов"),
    ("createrepo", "createrepo_c", "createrepo_c", "createrepo_c",
     "индексы репозиториев"),
    ("xorriso", "xorriso", "xorriso", "xorriso",
     "сборка ISO"),
    ("syslinux", "syslinux", "syslinux", None,
     "загрузчик BIOS"),
    ("isomd5sum", "isomd5sum", "isomd5sum", "implantisomd5",
     "контрольная сумма ISO"),
    ("grub2-mkimage", "grub2-tools", "grub2-tools", "grub2-mkimage",
     "загрузчик GRUB"),
    ("flock", "util-linux", "util-linux", "flock",
     "блокировка параллельных сборок"),
]

SERVICES = [
    ("darkcube-panel", "Панель DarkCube"),
    ("firewalld", "Файрвол (порт 8000)"),
]


def _rpm_version(pkg):
    """Версия установленного RPM или None."""
    try:
        p = subprocess.run(["rpm", "-q", "--qf", "%{VERSION}-%{RELEASE}",
                            pkg],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=15)
    except Exception:
        return None
    if p.returncode != 0:
        return None
    v = p.stdout.decode("utf-8", "replace").strip()
    return v or None


def _which(cmd):
    if not cmd:
        return True
    return shutil.which(cmd) is not None


def check_env():
    """Проверить окружение. Возвращает (items, ok, total)."""
    items = []
    for rid, title, pkg, cmd, desc in REQUIREMENTS:
        ver = _rpm_version(pkg)
        ok = ver is not None and _which(cmd)
        items.append({
            "id": rid,
            "title": title,
            "pkg": pkg,
            "cmd": cmd or "",
            "desc": desc,
            "ok": ok,
            "version": ver or "",
            "need_install": not ok,
        })
    return items


def check_services():
    """Статус сервисов (systemctl is-active)."""
    out = []
    for name, title in SERVICES:
        try:
            p = subprocess.run(["systemctl", "is-active", name],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, timeout=10)
            st = p.stdout.decode("utf-8", "replace").strip() or "unknown"
        except Exception:
            st = "unknown"
        out.append({"name": name, "title": title, "active": st == "active",
                    "status": st})
    return out


def install_missing():
    """Установить недостающие пакеты через dnf (от root/sudo)."""
    items = check_env()
    pkgs = sorted({i["pkg"] for i in items if i["need_install"]})
    if not pkgs:
        return 0, "всё уже установлено", ""
    # наш репозиторий (если есть) + системные
    cmd = ["dnf", "-y", "--nogpgcheck", "--skip-broken",
           "--setopt=install_weak_deps=False", "install"] + pkgs
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=900)
    log = p.stdout.decode("utf-8", "replace")
    return p.returncode, ("установлено: " + ", ".join(pkgs)
                          if p.returncode == 0 else "ошибка dnf"),
    log


def _find(req_id):
    for rid, title, pkg, cmd, desc in REQUIREMENTS:
        if rid == req_id:
            return {"id": rid, "title": title, "pkg": pkg, "cmd": cmd or "",
                    "desc": desc}
    return None


def install_one(req_id):
    """Установить один компонент по id. Возвращает (rc, msg, log)."""
    it = _find(req_id)
    if not it:
        return 2, "неизвестный компонент: %s" % req_id, ""
    cmd = ["dnf", "-y", "--nogpgcheck", "--skip-broken",
           "--setopt=install_weak_deps=False", "install", it["pkg"]]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=900)
    except Exception as ex:
        return 1, "ошибка запуска dnf: %s" % ex, ""
    log = p.stdout.decode("utf-8", "replace")
    return p.returncode, ("установлен: " + it["title"] if p.returncode == 0
                          else "ошибка dnf"), log


def ensure_installed():
    """Автоустановка при старте панели: доустановить всё недостающее.

    Возвращает список id, которые реально пришлось ставить (пусто — всё ок).
    """
    missing = [i for i in check_env() if i["need_install"]]
    if not missing:
        return []
    rc, msg, log = install_missing()
    return [i["id"] for i in missing]
