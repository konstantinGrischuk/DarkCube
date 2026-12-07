# -*- coding: utf-8 -*-
"""Мониторинг системы: CPU, память, температура, chroot."""
import os
import shutil
import subprocess


def cpu_count():
    return os.cpu_count() or 4


def load_avg():
    """Возвращает (1min, 5min, 15min)."""
    try:
        with open("/proc/loadavg", "r") as fh:
            parts = fh.read().split()
        return float(parts[0]), float(parts[1]), float(parts[2])
    except (OSError, ValueError, IndexError):
        return 0.0, 0.0, 0.0


def memory():
    """Возвращает dict: total, used, free, available, percent (МБ)."""
    info = {}
    try:
        with open("/proc/meminfo", "r") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2:
                    info[parts[0].rstrip(":")] = int(parts[1]) // 1024
    except (OSError, ValueError):
        return {"total": 0, "used": 0, "free": 0,
                "available": 0, "percent": 0}

    total = info.get("MemTotal", 0)
    avail = info.get("MemAvailable", 0)
    used = total - avail
    pct = int(round(used * 100 / total)) if total else 0
    return {"total": total, "used": used,
            "free": info.get("MemFree", 0),
            "available": avail, "percent": pct}


def temperature():
    """Максимальная температура CPU (°C) или None."""
    temps = []
    for zone in ("/sys/class/thermal", "/sys/class/hwmon"):
        if not os.path.isdir(zone):
            continue
        for name in os.listdir(zone):
            base = os.path.join(zone, name)
            for fname in ("temp", "temp1_input", "temp2_input",
                          "temp3_input"):
                path = os.path.join(base, fname)
                if not os.path.isfile(path):
                    continue
                try:
                    with open(path, "r") as fh:
                        val = int(fh.read().strip())
                    if val > 1000:
                        val = val // 1000
                    if 0 < val < 150:
                        temps.append(val)
                except (OSError, ValueError):
                    pass
    return max(temps) if temps else None


def disk_free(path="/"):
    """Свободно на диске, ГБ."""
    try:
        st = shutil.disk_usage(path)
        return round(st.free / 2**30, 1)
    except OSError:
        return 0.0


def disk_total(path="/"):
    try:
        st = shutil.disk_usage(path)
        return round(st.total / 2**30, 1)
    except OSError:
        return 0.0


def chroots():
    """Список chroot-каталогов mock с размерами."""
    base = "/var/lib/mock"
    res = []
    if not os.path.isdir(base):
        return res
    for name in sorted(os.listdir(base)):
        if not name.startswith("darkcube-"):
            continue
        path = os.path.join(base, name)
        if not os.path.isdir(path):
            continue
        # размер root
        size = 0
        root = os.path.join(path, "root")
        try:
            p = subprocess.run(["du", "-sm", root],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL,
                               text=True, timeout=60)
            if p.returncode == 0:
                size = int(p.stdout.split()[0])
        except (subprocess.TimeoutExpired, OSError, ValueError, IndexError):
            pass
        # монтирования
        mounted = 0
        try:
            with open("/proc/mounts", "r") as fh:
                for line in fh:
                    if path in line:
                        mounted += 1
        except OSError:
            pass
        res.append({
            "name": name,
            "path": path,
            "size_mb": size,
            "mounted": mounted,
            "busy": mounted > 0,
        })
    return res


def mock_procs():
    """Количество запущенных процессов mock."""
    try:
        p = subprocess.run(["pgrep", "-c", "-f", "mock -r darkcube"],
                           stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL,
                           text=True, timeout=10)
        return int(p.stdout.strip() or 0)
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return 0


def snapshot():
    """Полный снимок состояния системы."""
    l1, l5, l15 = load_avg()
    cores = cpu_count()
    mem = memory()
    temp = temperature()
    return {
        "cores": cores,
        "load1": round(l1, 2),
        "load5": round(l5, 2),
        "load15": round(l15, 2),
        "load_percent": int(round(l1 * 100 / cores)) if cores else 0,
        "mem": mem,
        "temp": temp,
        "disk_free": disk_free(),
        "disk_total": disk_total(),
        "mock_procs": mock_procs(),
    }
