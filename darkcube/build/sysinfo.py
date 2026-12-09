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


# датчики CPU в порядке приоритета (name из /sys/class/hwmon/*/name)
CPU_SENSORS = ("k10temp", "coretemp", "zenpower", "k8temp")


def _read_temp_file(path):
    """Читает temp-файл, возвращает °C или None."""
    try:
        with open(path, "r") as fh:
            val = int(fh.read().strip())
    except (OSError, ValueError):
        return None
    if val > 1000:
        val = val // 1000
    return val if 0 < val < 150 else None


def temperature():
    """Температура CPU (°C) или None.

    ВАЖНО: приоритет у настоящих датчиков CPU (k10temp для AMD,
    coretemp для Intel). acpitz показывает температуру корпуса и
    может отставать от ядер на 20-30 °C — по нему guard
    срабатывает слишком поздно.
    """
    # 1. сначала настоящие датчики CPU
    for hw in sorted(os.listdir("/sys/class/hwmon")) \
            if os.path.isdir("/sys/class/hwmon") else []:
        base = os.path.join("/sys/class/hwmon", hw)
        try:
            with open(os.path.join(base, "name"), "r") as fh:
                name = fh.read().strip()
        except OSError:
            continue
        if name not in CPU_SENSORS:
            continue

        # Tctl/Tdie (k10temp), Package id 0 (coretemp)
        best = None
        for fname in ("temp1_input", "temp2_input", "temp3_input",
                      "temp4_input"):
            path = os.path.join(base, fname)
            if not os.path.isfile(path):
                continue
            val = _read_temp_file(path)
            if val is None:
                continue
            # пропускаем Tccd (уже Tctl) и мусор ниже 10 °C
            if val < 10:
                continue
            best = val if best is None else max(best, val)
        if best is not None:
            return best

    # 2. fallback — все датчики, максимум
    temps = []
    for zone in ("/sys/class/thermal", "/sys/class/hwmon"):
        if not os.path.isdir(zone):
            continue
        for name in os.listdir(zone):
            base = os.path.join(zone, name)
            for fname in ("temp", "temp1_input", "temp2_input",
                          "temp3_input"):
                val = _read_temp_file(os.path.join(base, fname))
                if val is not None:
                    temps.append(val)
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


# кеш размеров chroot: du по 3-5 ГБ занимает секунды,
# а /pool/status/ опрашивается каждые 2 с — панель висла
_CHROOT_SIZE_CACHE = {}       # name -> (size_mb, monotonic_ts)
_CHROOT_SIZE_TTL = 600        # секунд (du дорогой)


def _cached_chroot_size(name, root):
    """Размер chroot в МБ с кешем на 120 с.

    ВАЖНО: du по 9 ГБ идёт несколько секунд. Эта функция
    вызывается на КАЖДЫЙ запрос /pool/status/ (каждые 2 с),
    поэтому результат кешируется, включая 0.
    """
    import time as _time
    now = _time.monotonic()
    hit = _CHROOT_SIZE_CACHE.get(name)
    if hit and (now - hit[1]) < _CHROOT_SIZE_TTL:
        return hit[0]

    size = 0
    try:
        # -s: только итог, -x: не уходить на другие ФС,
        # -l: не считать дважды hardlink
        p = subprocess.run(["du", "-smlx", root],
                           stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL,
                           text=True, timeout=180)
        # ВАЖНО: rc может быть 1 из-за "Отказано в доступе" на
        # отдельных подкаталогах chroot (root/var/cache/ldconfig),
        # но stdout всё равно содержит правильный размер.
        # Поэтому парсим stdout независимо от returncode.
        if p.stdout.strip():
            size = int(p.stdout.split()[0])
    except (subprocess.TimeoutExpired, OSError, ValueError, IndexError):
        pass

    _CHROOT_SIZE_CACHE[name] = (size, now)
    return size


def chroots():
    """Список chroot-каталогов mock с размерами (с кешем)."""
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
        # размер root (без вложенных монтирований: -x и -l)
        size = 0
        root = os.path.join(path, "root")
        if os.path.isdir(root):
            # только кеш/du. os.walk по 9 ГБ занимает секунды и
            # вешает панель — не используем его на горячем пути.
            size = _cached_chroot_size(name, root)
        # монтирования (точное совпадение пути, не подстрока!)
        mounted = 0
        try:
            with open("/proc/mounts", "r") as fh:
                for line in fh:
                    parts = line.split()
                    if len(parts) < 2:
                        continue
                    target = parts[1]
                    # путь монтирования должен начинаться с path + "/"
                    if target == path or target.startswith(path + "/"):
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
