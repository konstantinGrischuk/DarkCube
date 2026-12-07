# -*- coding: utf-8 -*-
"""Воркер сборки: очередь, mock, публикация результатов."""
import os
import re
import shutil
import subprocess
import sys
import time

from django.conf import settings
from django.utils import timezone

from repo.models import store_root

from .models import BuildRun, BuildTask, AuditLog, audit

BUILD_ROOT = "/home/user/PycharmProjects/DarkCube/storage/build"
LOCK_FILE = "/home/user/PycharmProjects/DarkCube/storage/build/build.lock"
# сколько минут без вывода считать зависанием
STALL_MINUTES = 45


def _log(msg):
    path = os.path.join(BUILD_ROOT, "build.log")
    line = "[" + time.strftime("%H:%M:%S") + "] " + str(msg)
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass
    print(line)


def _log_path(task):
    d = os.path.join(BUILD_ROOT, "logs")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, task.package + ".log")


def _srpm_for(task):
    """Находит SRPM для задачи: точное совпадение имени пакета."""
    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    comp = task.component or "BaseOS"
    pkg = task.package

    def _matches(fname):
        """fname — <pkg>-<ver>-<rel>.src.rpm для нашего pkg?

        Версия может начинаться с буквы (lshw-B.02.20-9.el10).
        Проверяем, что после <pkg>- идёт версия: цифра или заглавная буква+точка.
        """
        if not fname.endswith(".src.rpm"):
            return False
        base = fname[:-8]
        if not base.startswith(pkg + "-"):
            return False
        tail = base[len(pkg) + 1:]
        if not tail:
            return False
        # версия: начинается с цифры ИЛИ буквы (B.02.20, v1.2)
        if tail[0].isdigit():
            return True
        # буквенная версия: B.02.20, B.02, v1.2
        if tail[0].isalpha() and len(tail) > 1 and (
                tail[1] == "." or tail[1].isdigit()):
            return True
        return False

    # 1. sources/ внутри структуры пакета
    src_dir = os.path.join(root, comp, pkg, "sources")
    if os.path.isdir(src_dir):
        for f in sorted(os.listdir(src_dir)):
            if _matches(f):
                return os.path.join(src_dir, f)

    # 2. приватное хранилище
    tree = os.path.join(store_root(), "trees", "private", "srpm",
                        "10.3", comp)
    if os.path.isdir(tree):
        for f in sorted(os.listdir(tree)):
            if _matches(f):
                return os.path.join(tree, f)

    # 3. собранный нами SRPM
    built = os.path.join(BUILD_ROOT, "srpm", pkg)
    if os.path.isdir(built):
        for f in sorted(os.listdir(built)):
            if _matches(f):
                return os.path.join(built, f)

    return None


def _spec_for(task):
    """Путь к нашему spec-файлу пакета."""
    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    comp = task.component or "BaseOS"
    pkg_dir = os.path.join(root, comp, task.package)
    if not os.path.isdir(pkg_dir):
        return None
    # ищем <pkg>.spec, иначе любой .spec
    direct = os.path.join(pkg_dir, task.package + ".spec")
    if os.path.isfile(direct):
        return direct
    for f in sorted(os.listdir(pkg_dir)):
        if f.endswith(".spec"):
            return os.path.join(pkg_dir, f)
    return None


def _find_srpm_by_provide(name):
    """Ищет SRPM в приватном хранилище, который предоставляет name.

    Поддерживает: имена пакетов, pkgconfig(x), /usr/bin/x, rpmlib-файлы.
    Возвращает (component, package) или None.
    """
    priv = os.path.join(store_root(), "trees", "private", "srpm", "10.3")
    if not os.path.isdir(priv):
        return None

    # нормализуем запрос
    want = name.strip()
    is_file = want.startswith("/")
    if want.startswith("pkgconfig(") and want.endswith(")"):
        want = want[10:-1]
    want_clean = re.split(r"[\s<>=]", want)[0]
    if not want_clean:
        return None

    # базовое имя без -devel/-libs и т.п.
    bases = {want_clean}
    for suffix in ("-devel", "-libs", "-static", "-tools"):
        if want_clean.endswith(suffix):
            bases.add(want_clean[: -len(suffix)])

    # известные соответствия: файл -> пакет
    FILE_HINTS = {
        "/usr/bin/ducktype": "dbus-broker",
        "/usr/bin/asciidoctor": "asciidoctor",
        "/usr/bin/sphinx-build-3": "python3-sphinx",
        "/usr/bin/cmake": "cmake",
        "/usr/bin/meson": "meson",
        "/usr/bin/ninja": "ninja-build",
    }
    if want_clean in FILE_HINTS:
        hint = FILE_HINTS[want_clean]
        for comp in sorted(os.listdir(priv)):
            cdir = os.path.join(priv, comp)
            if not os.path.isdir(cdir):
                continue
            for f in os.listdir(cdir):
                if not f.endswith(".src.rpm"):
                    continue
                pkg = f[:-8].rsplit("-", 2)[0]
                if pkg == hint or pkg.startswith(hint):
                    return (comp, pkg)

    # 1. быстрый поиск по имени файла
    for comp in sorted(os.listdir(priv)):
        cdir = os.path.join(priv, comp)
        if not os.path.isdir(cdir):
            continue
        for f in os.listdir(cdir):
            if not f.endswith(".src.rpm"):
                continue
            pkg = f[:-8].rsplit("-", 2)[0]
            if pkg in bases:
                return (comp, pkg)

    # 2. поиск по provides (медленно)
    for comp in sorted(os.listdir(priv)):
        cdir = os.path.join(priv, comp)
        if not os.path.isdir(cdir):
            continue
        for f in os.listdir(cdir):
            if not f.endswith(".src.rpm"):
                continue
            path = os.path.join(cdir, f)
            try:
                p = subprocess.run(
                    ["rpm", "-qp", "--provides", path],
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    text=True, timeout=20)
                provides = p.stdout
            except (subprocess.TimeoutExpired, OSError):
                continue
            for line in provides.splitlines():
                prov = line.strip()
                if not prov:
                    continue
                if prov.startswith("pkgconfig(") and prov.endswith(")"):
                    prov = prov[10:-1]
                prov = re.split(r"[\s<>=]", prov)[0]
                if prov == want_clean:
                    pkg = f[:-8].rsplit("-", 2)[0]
                    return (comp, pkg)

    return None


def queue_missing_deps(task, missing, log=None):
    """Добавляет в очередь пакеты, которые предоставляют missing.

    missing — список [req, error] из ensure_builddeps.
    Возвращает список добавленных задач.
    """
    from build.models import BuildTask

    log = log or _log
    added = []

    for item in missing or []:
        req = item[0] if isinstance(item, (list, tuple)) else item
        found = _find_srpm_by_provide(req)
        if not found:
            log("не найден источник для " + req)
            continue
        comp, pkg = found
        if pkg == task.package:
            continue
        exists = BuildTask.objects.filter(package=pkg, component=comp).first()
        if exists:
            if exists.state == "new":
                continue
            # перезапускаем
            exists.state = "new"
            exists.error = ""
            exists.priority = max(0, (task.priority or 100) - 1)
            exists.save()
            log("в очередь (перезапуск): " + pkg)
        else:
            BuildTask.objects.create(
                package=pkg, component=comp, state="new",
                priority=max(0, (task.priority or 100) - 1))
            log("в очередь: " + pkg)
        added.append((comp, pkg))

    return added


def _ensure_sources(task, spec, src_dir, log=None):
    """Проверяет исходники в sources/ и достаёт недостающие из SRPM.

    Панель сама находит архив, которого не хватает, и извлекает
    его из приватного SRPM.
    """
    import glob
    import shutil
    import tempfile

    log = log or _log

    if not os.path.isdir(src_dir):
        return

    have = set(os.listdir(src_dir))

    # что требует spec
    try:
        with open(spec, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return

    # Source: / SourceN: с URL или именем файла
    needed = []
    for line in text.splitlines():
        ls = line.strip()
        if not ls.startswith("Source"):
            continue
        parts = ls.split(":", 1)
        if len(parts) < 2:
            continue
        val = parts[1].strip()
        # раскрываем простые макросы
        for macro, repl in (("%{name}", task.package),
                            ("%{version}", ""),
                            ("%{realver}", "")):
            val = val.replace(macro, repl)
        fname = os.path.basename(val)
        if not fname or "%" in fname:
            continue
        if not fname.endswith((".tar.gz", ".tar.xz", ".tar.bz2",
                               ".tgz", ".zip")):
            continue
        needed.append(fname)

    missing = [f for f in needed if f not in have]
    if not missing:
        return

    log("нет исходников: " + ", ".join(missing[:3]))

    # ищем SRPM
    srpm = _srpm_for(task)
    if not srpm:
        return

    tmp = tempfile.mkdtemp(prefix="dcsrc-")
    try:
        # извлекаем SRPM
        p1 = subprocess.run(["rpm2cpio", srpm], stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=600)
        subprocess.run(["cpio", "-idm", "--quiet"], input=p1.stdout,
                       cwd=tmp, timeout=600)

        copied = []
        for f in os.listdir(tmp):
            if not f.endswith((".tar.gz", ".tar.xz", ".tar.bz2",
                               ".tgz", ".zip")):
                continue
            dst = os.path.join(src_dir, f)
            if os.path.isfile(dst):
                continue
            try:
                shutil.copy2(os.path.join(tmp, f), dst)
                copied.append(f)
            except OSError:
                pass

        if copied:
            log("исходники добавлены: " + ", ".join(copied[:3]))
    except (subprocess.TimeoutExpired, OSError) as e:
        log("не удалось извлечь исходники: " + str(e)[:100])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _build_srpm(task, log=None, profile=None):
    """Собирает SRPM из нашего spec. Возвращает путь или None.

    Если spec нет — возвращает None (тогда используется готовый SRPM).
    """
    log = log or _log
    spec = _spec_for(task)
    if not spec:
        log("spec не найден, используем готовый SRPM")
        return None

    pkg_dir = os.path.dirname(spec)
    src_dir = os.path.join(pkg_dir, "sources")
    if not os.path.isdir(src_dir):
        os.makedirs(src_dir, exist_ok=True)

    # копируем все файлы из корня пакета и patches/ в sources/
    # (Source-файлы часто лежат в корне, а mock ищет в sources/)
    try:
        for name in os.listdir(pkg_dir):
            if name.endswith(".spec"):
                continue
            p = os.path.join(pkg_dir, name)
            if not os.path.isfile(p):
                continue
            dst = os.path.join(src_dir, name)
            if not os.path.exists(dst):
                shutil.copy2(p, dst)
    except OSError as e:
        log("предупреждение: " + str(e))

    # то же для patches/
    patches_dir = os.path.join(pkg_dir, "patches")
    if os.path.isdir(patches_dir):
        try:
            for name in os.listdir(patches_dir):
                p = os.path.join(patches_dir, name)
                if not os.path.isfile(p):
                    continue
                dst = os.path.join(src_dir, name)
                if not os.path.exists(dst):
                    shutil.copy2(p, dst)
        except OSError:
            pass

    out_dir = os.path.join(BUILD_ROOT, "srpm", task.package)
    os.makedirs(out_dir, exist_ok=True)

    # если готовый SRPM новее нашего spec — используем его, не пересобираем
    try:
        spec_mtime = os.path.getmtime(spec)
    except OSError:
        spec_mtime = 0
    for f in sorted(os.listdir(out_dir)):
        if not f.endswith(".src.rpm"):
            continue
        p = os.path.join(out_dir, f)
        try:
            if os.path.getmtime(p) >= spec_mtime:
                log("SRPM актуален: " + f)
                return p
        except OSError:
            pass

    # пересобираем — spec новее
    for f in os.listdir(out_dir):
        if f.endswith(".src.rpm"):
            try:
                os.unlink(os.path.join(out_dir, f))
            except OSError:
                pass

    nice_cmd = []
    try:
        from .models import BuildSettings
        nv = BuildSettings.get().nice
        if nv:
            nice_cmd = ["nice", "-n", str(nv)]
    except Exception:
        pass

    cmd = nice_cmd + ["mock", "-r", profile or "darkcube-10-x86_64", "--buildsrpm",
           "--spec", spec, "--sources", src_dir,
           "--resultdir", out_dir]

    # достаём недостающие исходники из SRPM
    _ensure_sources(task, spec, src_dir, log)

    log("сборка SRPM из " + os.path.basename(spec))
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True,
                           timeout=1800)
    except subprocess.TimeoutExpired:
        log("таймаут сборки SRPM")
        return None
    except OSError as e:
        log("ошибка сборки SRPM: " + str(e))
        return None

    if p.returncode != 0:
        tail = (p.stdout or "")[-600:]
        log("SRPM не собрался: " + tail)
        return None

    for f in sorted(os.listdir(out_dir)):
        if f.endswith(".src.rpm"):
            path = os.path.join(out_dir, f)
            log("SRPM готов: " + f)
            return path

    log("SRPM не найден в " + out_dir)
    return None


def _acquire_lock():
    import fcntl
    try:
        os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)
        fh = open(LOCK_FILE, "w")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fh.write(str(os.getpid()))
        fh.flush()
        return fh
    except (OSError, IOError):
        return None


def _release_lock(fh):
    if fh is None:
        return
    try:
        import fcntl
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        try:
            os.unlink(LOCK_FILE)
        except OSError:
            pass
    except (OSError, IOError):
        pass


def lock_info():
    if not os.path.isfile(LOCK_FILE):
        return {"locked": False}
    import fcntl
    try:
        fh = open(LOCK_FILE, "r+")
    except OSError as e:
        return {"locked": False, "error": str(e)}
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        return {"locked": False, "stale": True}
    except (OSError, IOError):
        try:
            fh.seek(0)
            pid = fh.read().strip()
        except OSError:
            pid = ""
        fh.close()
        alive = pid.isdigit() and os.path.isdir("/proc/" + pid)
        return {"locked": True, "pid": pid, "alive": alive}


def reset_lock(log=print):
    info = lock_info()
    if not info.get("locked"):
        try:
            os.unlink(LOCK_FILE)
        except OSError:
            pass
        return {"ok": True, "was": "свободен"}
    pid = info.get("pid", "")
    if info.get("alive"):
        return {"ok": False, "error": "сборка идёт, PID " + pid}
    try:
        os.unlink(LOCK_FILE)
        log("сброшена блокировка PID " + pid)
        return {"ok": True, "was": "снята PID " + pid}
    except OSError as e:
        return {"ok": False, "error": str(e)}


def _clean_profile_mounts(profile, log=None):
    """Размонтирует зависшие монтирования в chroot профиля.

    Вызывается перед сборкой: mock падает с 'Operation not permitted'
    на /proc/dma, если в chroot остались старые монтирования.
    """
    log = log or (lambda s: None)
    root = os.path.join("/var/lib/mock", profile or "darkcube-10-x86_64", "root")

    mounts = []
    try:
        with open("/proc/mounts", "r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and root in parts[1]:
                    mounts.append(parts[1])
    except OSError:
        return 0

    if not mounts:
        return 0

    log("чищу монтирования chroot: " + str(len(mounts)))

    unmounted = 0
    for mnt in sorted(mounts, reverse=True):
        for flags in (["-l"], [], ["-f"], ["-l", "-f"]):
            try:
                p = subprocess.run(["umount"] + flags + [mnt],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=60)
                if p.returncode == 0:
                    unmounted += 1
                    break
            except (subprocess.TimeoutExpired, OSError):
                pass

    if unmounted:
        log("размонтировано: " + str(unmounted))
    return unmounted


def _reset_profile_chroot(profile, log=None):
    """Полностью сбрасывает chroot профиля, если он сломан.

    Удаляет root-каталог и кэш, чтобы mock создал заново.
    """
    import shutil

    log = log or _log
    name = profile or "darkcube-10-x86_64"

    # 1. размонтируем
    _clean_profile_mounts(name, log)

    # 2. удаляем root
    root_dir = os.path.join("/var/lib/mock", name)
    if os.path.isdir(root_dir):
        shutil.rmtree(root_dir, ignore_errors=True)
        log("chroot удалён: " + name)

    # 3. удаляем кэш
    cache_dir = os.path.join("/var/cache/mock", name)
    if os.path.isdir(cache_dir):
        shutil.rmtree(cache_dir, ignore_errors=True)
        log("кэш удалён: " + name)

    return True


def _ensure_chroot_for(profile=None):
    """Готовит chroot указанного профиля (для пула).

    Всегда сначала чистит зависшие монтирования.
    Если chroot битый — пересоздаёт.
    """
    from repo import mocksetup

    # 1. чистим монтирования (частая причина 'Operation not permitted')
    _clean_profile_mounts(profile, _log)

    if mocksetup.chroot_ready_for(profile):
        return True

    # 2. chroot не готов — создаём
    res = mocksetup.chroot_init(profile=profile, log=_log)
    if res.get("ok"):
        return True

    # 3. не получилось — сбрасываем и пробуем ещё раз
    _log("chroot не создался — сбрасываю профиль")
    _reset_profile_chroot(profile, _log)
    res = mocksetup.chroot_init(profile=profile, log=_log)
    return bool(res.get("ok"))


def _ensure_chroot():
    from repo import mocksetup
    if mocksetup.chroot_ready():
        return True
    res = mocksetup.unpack_chroot(log=_log)
    return res.get("ok", False)


def _ensure_repo(url_path, visibility, kind, component):
    """Создаёт запись репозитория, если её нет."""
    from repo.models import Repository

    if kind == "rpm":
        family, release = "darkcube", "10"
        arch = "x86_64"
    else:
        family, release = "darkcube", "10.3"
        arch = "source"

    repo, created = Repository.objects.get_or_create(
        url_path=url_path,
        defaults={
            "family": family,
            "release": release,
            "component": component,
            "arch": arch,
            "visibility": visibility,
            "kind": kind,
        })

    if repo.removed:
        repo.removed = False
        repo.save(update_fields=["removed"])

    return repo, created


def _createrepo(repo):
    """Обновляет repodata и индексирует её в БД."""
    from repo import store

    path = repo.tree_dir
    try:
        subprocess.run(["createrepo_c", "--update", path],
                       stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=1800)
    except (subprocess.TimeoutExpired, OSError) as e:
        _log("ошибка createrepo_c " + path + ": " + str(e))
        return False

    # индексируем repodata в хранилище — иначе 404 по HTTP
    repodata = os.path.join(path, "repodata")
    if os.path.isdir(repodata):
        for f in sorted(os.listdir(repodata)):
            try:
                store.add_path(repo, os.path.join(repodata, f),
                               filename="repodata/" + f)
            except Exception as e:
                _log("ошибка индексации repodata/" + f + ": " + str(e))

    return True

def _publish(rpms, srpm, component):
    """Публикует RPM и SRPM в открытые репозитории."""
    from repo import store
    from repo.models import Repository

    comp = component or "BaseOS"
    published = {"rpm": 0, "srpm": 0}

    # ── открытый RPM-репозиторий ────────────────────────────────────
    if rpms:
        rpm_repo, created = _ensure_repo(
            "rpm/10/" + comp + "/x86_64/os", "public", "rpm", comp)
        if created:
            _log("создан открытый репозиторий " + rpm_repo.url_path)

        for src in rpms:
            try:
                tf, was_new, reused = store.add_path(rpm_repo, src)
                if was_new:
                    published["rpm"] += 1
            except Exception as e:
                _log("ошибка публикации " + os.path.basename(src)
                     + ": " + str(e))

        # repodata обновляем ВСЕГДА — даже если файлы уже были
        _createrepo(rpm_repo)
        rpm_repo.refresh_counts()
        _log("репозиторий " + rpm_repo.url_path + ": "
             + str(rpm_repo.files) + " файлов, новых "
             + str(published["rpm"]))

    # ── открытый SRPM-репозиторий ───────────────────────────────────
    if srpm and os.path.isfile(srpm):
        srpm_repo, created = _ensure_repo(
            "srpm/10.3/" + comp, "public", "srpm", comp)
        if created:
            _log("создан открытый репозиторий " + srpm_repo.url_path)

        try:
            tf, was_new, reused = store.add_path(srpm_repo, srpm)
            if was_new:
                published["srpm"] += 1
        except Exception as e:
            _log("ошибка публикации SRPM: " + str(e))

        _createrepo(srpm_repo)
        srpm_repo.refresh_counts()
        _log("репозиторий " + srpm_repo.url_path + ": "
             + str(srpm_repo.files) + " файлов, новых "
             + str(published["srpm"]))

    return published

def _parse_percent(line):
    m = re.search(r"^(Start|Finish): (.+)$", line.strip())
    if not m:
        return None
    kind, phase = m.group(1), m.group(2)
    if kind == "Start":
        if "installing" in phase.lower():
            return 15
        if "chroot init" in phase:
            return 10
        if "build setup" in phase:
            return 30
        if "rpmbuild" in phase:
            return 45
    else:
        if "chroot init" in phase:
            return 20
        if "installing" in phase.lower():
            return 25
        if "build setup" in phase:
            return 40
        if "rpmbuild" in phase:
            return 90
    return None


def build_one(task, run=None, profile="darkcube-10-x86_64"):

    # сначала пробуем собрать SRPM из нашего spec
    srpm = _build_srpm(task, profile=profile)
    if not srpm:
        # не вышло — берём готовый
        srpm = _srpm_for(task)

    if not srpm:
        task.state = "failed"
        task.error = "SRPM не найден: " + task.package
        task.finished_at = timezone.now()
        task.save()
        return False, task.error

    log_file = _log_path(task)
    task.state = "building"
    task.started_at = timezone.now()
    task.percent = 5
    task.log_file = log_file
    task.save()

    _log("сборка " + task.package + " из " + os.path.basename(srpm))

    if not _ensure_chroot_for(profile):
        _log("chroot не готов — mock создаст его сам")
    else:
        # ставим недостающие зависимости сборки
        deps = ensure_builddeps(srpm, profile=profile)
        if deps.get("missing"):
            names = ", ".join(_dep_name(m[0]) for m in deps["missing"])
            _log("не хватает зависимостей: " + names)
            # пробуем найти их в приватных SRPM и поставить в очередь
            added = queue_missing_deps(task, deps["missing"])
            if added:
                _log("в очередь добавлено: "
                     + ", ".join(p for _, p in added))
            task.state = "failed"
            task.error = ("нет зависимостей сборки: " + names
                          + (" | поставлены в очередь: "
                             + ", ".join(p for _, p in added) if added else ""))[:900]
            task.finished_at = timezone.now()
            task.percent = 100
            task.save()
            if run is not None:
                run.failed = (run.failed or 0) + 1
                run.save(update_fields=["failed"])
            return False, task.error
        if deps.get("installed"):
            _log("доустановлено зависимостей: " + str(deps["installed"]))

    out_dir = os.path.join(BUILD_ROOT, "rpms", task.package)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir, exist_ok=True)

    # чистим RPMS в chroot — чтобы забрать только новые
    clear_rpms_dir(profile)

    cmd = ["mock", "-r", profile, "--rebuild", srpm,
           "--resultdir", out_dir]

    started = time.time()
    rc = -1
    p = None
    try:
        with open(log_file, "w", encoding="utf-8") as lf:
            lf.write("команда: " + " ".join(cmd) + "\n\n")
            lf.flush()
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 text=True, bufsize=1)
            last_pct = 0
            last_output = time.time()
            stalled = False

            # читаем в отдельном потоке, следим за тишиной
            import threading

            def _reader(proc, fh):
                for line in proc.stdout:
                    fh.write(line)
                    fh.flush()

            th = threading.Thread(target=_reader, args=(p, lf), daemon=True)
            th.start()

            while p.poll() is None:
                time.sleep(10)
                # обновляем активность по размеру лога
                try:
                    size = os.path.getsize(log_file)
                except OSError:
                    size = 0

                if size != last_output:
                    last_output = size
                    idle_since = time.time()
                else:
                    if 'idle_since' not in dir():
                        idle_since = time.time()

                # тишина дольше STALL_MINUTES — считаем зависанием
                if time.time() - idle_since > STALL_MINUTES * 60:
                    _log("зависание: " + str(STALL_MINUTES)
                         + " минут без вывода, убиваю")
                    p.kill()
                    stalled = True
                    break

                # парсим новые строки для прогресса
                pct = _progress_from_log(log_file)
                if pct and pct > last_pct:
                    last_pct = pct
                    task.percent = pct
                    task.save(update_fields=["percent"])

            th.join(timeout=5)
            rc = p.wait() if not stalled else -9
    except subprocess.TimeoutExpired:
        if p:
            p.kill()
        rc = -1
        _log("таймаут сборки " + task.package)
    except OSError as e:
        rc = -1
        _log("ошибка запуска mock: " + str(e))

    took = time.time() - started

    # забираем все свежие RPM из chroot
    rpms = collect_rpms(out_dir, profile)

    # пересобранный SRPM (p10) — приоритет над исходным el10
    built_srpm = None
    if os.path.isdir(out_dir):
        for f in sorted(os.listdir(out_dir)):
            if f.endswith(".src.rpm"):
                built_srpm = os.path.join(out_dir, f)
                break

    task.finished_at = timezone.now()
    task.exit_code = rc

    if rc == 0 and rpms:
        published = _publish(rpms, built_srpm or srpm,
                             task.component)
        task.state = "built"
        task.percent = 100
        task.rpm_files = "\n".join(os.path.basename(r) for r in rpms)
        task.save()
        _log("готово: " + task.package + ", rpm " + str(len(rpms))
             + ", rpm " + str(published.get("rpm", 0))
             + ", srpm " + str(published.get("srpm", 0))
             + ", " + str(round(took)) + " с")

        # коммит после публикации
        if published.get("rpm") or published.get("srpm"):
            _git_publish(task.component or "BaseOS")
        audit(kind="build", action="built", target=task.package,
              detail="%s: rpm %d, srpm %d, %d с"
                     % (task.component, published.get("rpm", 0),
                        published.get("srpm", 0), round(took)),
              level="info")
        audit(kind="publish", action="published", target=task.package,
              detail="rpm %d, srpm %d" % (published.get("rpm", 0),
                                          published.get("srpm", 0)),
              level="info")
        return True, "собрано " + str(len(rpms)) + " rpm"

    # mock упал — пробуем понять, каких зависимостей не хватило
    miss = _parse_mock_missing(log_file)
    queued = []
    if miss:
        _log("mock: не хватает " + ", ".join(miss[:6]))
        queued = queue_missing_deps(task, [[m, "mock"] for m in miss])
        if queued:
            _log("в очередь: " + ", ".join(p for _, p in queued))

    task.state = "failed"
    msg = "код " + str(rc) + ("" if rpms else ", rpm нет")
    if miss:
        msg += " | не хватает: " + ", ".join(miss[:6])
    if queued:
        msg += " | в очередь: " + ", ".join(p for _, p in queued)
    task.error = msg[:900]
    task.save()
    _log("ошибка: " + task.package + ", " + msg[:120])
    audit(kind="build", action="failed", target=task.package,
          detail="%s: %s" % (task.component, msg[:400]), level="error")
    if miss:
        audit(kind="dep", action="missing", target=task.package,
              detail=", ".join(miss[:10]), level="warn")
    return False, task.error


def _check_pressure(log=print):
    """Проверяет нагрузку. Возвращает (ok, причина).

    Если нагрузка/температура/память превышены — возвращает
    (False, причина) и воркер ждёт.
    """
    from . import sysinfo
    from .models import BuildSettings

    cfg = BuildSettings.get()
    if not cfg.throttle:
        return True, ""

    snap = sysinfo.snapshot()

    # load average
    limit = cfg.effective_load()
    if snap["load1"] > limit:
        return False, "load %.1f > %.1f" % (snap["load1"], limit)

    # температура
    if snap["temp"] and cfg.max_temp and snap["temp"] >= cfg.max_temp:
        return False, "temp %d >= %d" % (snap["temp"], cfg.max_temp)

    # память
    if cfg.max_mem_percent and snap["mem"]["percent"] >= cfg.max_mem_percent:
        return False, "mem %d%% >= %d%%" % (
            snap["mem"]["percent"], cfg.max_mem_percent)

    return True, ""


def _wait_pressure(log=print, max_wait=1800):
    """Ждёт, пока нагрузка спадёт. Возвращает True если дождались.

    Проверяет load, температуру и память. При перегрузке спит 15 с
    и проверяет снова. Если за max_wait не спало — всё равно идём
    (чтобы не встать навсегда), но с предупреждением.
    """
    import time

    waited = 0
    warned = False
    while waited < max_wait:
        ok, why = _check_pressure()
        if ok:
            if warned:
                log("нагрузка нормализовалась, продолжаем")
            return True
        if not warned:
            log("ПАУЗА: " + why + " — ждём снижения")
            warned = True
        time.sleep(15)
        waited += 15

    log("пауза истекла (%d с), продолжаем несмотря на нагрузку" % max_wait)
    return True


def _pressure_limit_jobs(log=print):
    """Сколько воркеров допустимо сейчас (по нагрузке).

    Возвращает число: пул надо уменьшить до него.
    """
    from . import sysinfo
    from .models import BuildSettings

    cfg = BuildSettings.get()
    snap = sysinfo.snapshot()
    cores = snap["cores"] or 4
    load = snap["load1"]

    # 1 воркер ≈ 1.2 единицы load; держим запас 20%
    limit = cfg.effective_load()
    allowed = max(1, int(limit / 1.2))
    return allowed


def _wait_cool(log=print, max_wait=1800):
    """Ждёт, пока температура опустится ниже безопасной.

    Безопасная = max_temp - 10 (запас).
    Возвращает True, если дождались.
    """
    import time
    from . import sysinfo
    from .models import BuildSettings

    cfg = BuildSettings.get()
    if not cfg.throttle or not cfg.max_temp:
        return True

    safe = max(40, cfg.max_temp - 10)
    waited = 0
    warned = False

    while waited < max_wait:
        snap = sysinfo.snapshot()
        temp = snap.get("temp")
        load = snap.get("load1") or 0

        if temp is None or temp <= safe:
            if warned:
                log("остыло до %s°C — продолжаю" % temp)
            return True

        if not warned:
            log("ЖДУ ОСТЫВАНИЯ: %d°C > %d°C (безопасно)" % (temp, safe))
            warned = True

        time.sleep(15)
        waited += 15

    log("ожидание истекло, температура всё ещё высокая")
    return True


def _mock_pids():
    """PID процессов mock (только обёртка /usr/bin/mock, не libexec)."""
    try:
        p = subprocess.run(
            ["pgrep", "-f", "^/usr/bin/(python3 )?.*mock -r darkcube"],
            stdout=subprocess.PIPE, text=True, timeout=30)
        pids = [int(x) for x in (p.stdout or "").split() if x.isdigit()]
    except (subprocess.TimeoutExpired, OSError, ValueError):
        pids = []

    if pids:
        return pids

    # запасной вариант: ищем по cmdline, исключая libexec
    try:
        p = subprocess.run(["pgrep", "-f", "mock -r darkcube"],
                           stdout=subprocess.PIPE, text=True, timeout=30)
        cands = [int(x) for x in (p.stdout or "").split() if x.isdigit()]
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return []

    res = []
    for pid in cands:
        try:
            with open("/proc/%d/cmdline" % pid, "rb") as fh:
                cmd = fh.read().decode("utf-8", "replace")
        except OSError:
            continue
        if "libexec/mock" in cmd or "libexec/mock/mock" in cmd:
            continue
        res.append(pid)
    return res


def _thermal_guard(stop_flag, pause_flag, log=print, interval=10):
    """Сторож: двухуровневый контроль температуры.

    Уровень 1 (max_temp):        пауза — новые пакеты не берём,
                                  текущие mock дорабатывают.
    Уровень 2 (max_temp + 10):   SIGTERM mock — мягкая остановка,
                                  mock успевает завершиться.

    Пауза снимается, когда температура опустится на 5° ниже лимита.
    """
    import time
    from . import sysinfo
    from .models import BuildSettings

    paused = False
    stopping = False

    while not stop_flag.is_set():
        time.sleep(interval)
        if stop_flag.is_set():
            break

        cfg = BuildSettings.get()
        if not cfg.throttle:
            if paused:
                pause_flag.clear()
                paused = False
                stopping = False
            continue

        snap = sysinfo.snapshot()
        temp = snap.get("temp")
        if not temp or not cfg.max_temp:
            continue

        pause_at = cfg.max_temp            # 80°
        stop_at = cfg.max_temp + 10        # 90°
        resume_at = cfg.max_temp - 5       # 75°

        # ── уровень 1: пауза ────────────────────────────────
        if temp >= pause_at and not paused:
            log("СТОРОЖ: %d°C >= %d°C — пауза (новые пакеты не берём)"
                % (temp, pause_at))
            paused = True
            pause_flag.set()

        # ── уровень 2: мягкая остановка ─────────────────────
        if temp >= stop_at and not stopping:
            pids = _mock_pids()
            log("СТОРОЖ: %d°C >= %d°C — SIGTERM mock (%d)"
                % (temp, stop_at, len(pids)))
            for pid in pids:
                try:
                    os.kill(pid, 15)   # SIGTERM, не KILL
                except OSError:
                    pass
            stopping = True

        # ── возврат к работе ────────────────────────────────
        if paused and temp <= resume_at:
            log("СТОРОЖ: %d°C — норма, продолжаю" % temp)
            paused = False
            stopping = False
            pause_flag.clear()


def run_queue(limit=10, priority_max=1000, run_id=None, log=print,
              batch_size=5, jobs=1):
    """Собирает очередь пулом из jobs воркеров.

    Каждый воркер использует свой профиль mock (свой chroot),
    поэтому сборки не мешают друг другу.
    """
    import threading
    from queue import Queue, Empty

    fh = _acquire_lock()
    if fh is None:
        info = lock_info()
        if info.get("locked"):
            msg = "сборка уже идёт, PID " + info.get("pid", "?")
        else:
            msg = "не удалось получить блокировку"
        log(msg)
        if run_id:
            BuildRun.objects.filter(pk=run_id).update(
                active=False, finished_at=timezone.now())
        return {"ok": False, "error": msg}

    jobs = max(1, int(jobs or 1))

    # готовим пул профилей
    profiles = []
    if jobs > 1:
        try:
            from repo import mocksetup
            profiles = mocksetup.pool_profiles(count=jobs, log=log)
        except Exception as e:
            log("пул профилей не создан: " + str(e))
            profiles = []
    if not profiles:
        profiles = ["darkcube-10-x86_64"] * jobs
        jobs = 1

    log("пул: %d воркеров, профили: %s" % (jobs, ", ".join(profiles)))

    # сторож температуры и нагрузки (только пауза, без убийства)
    import threading as _thr
    guard_stop = _thr.Event()
    pause_flag = _thr.Event()
    guard = _thr.Thread(target=_thermal_guard,
                        args=(guard_stop, pause_flag, log),
                        daemon=True)
    guard.start()

    q = Queue()
    stop_flag = threading.Event()
    stats = {"built": 0, "failed": 0, "done": 0}
    lock = threading.Lock()

    def worker(slot):
        prof = profiles[slot] if slot < len(profiles) else profiles[0]
        # стартовый разброс: не все сразу
        import time as _t
        _t.sleep(slot * 3)
        while not stop_flag.is_set():
            try:
                task_id = q.get(timeout=5)
            except Empty:
                break
            if task_id is None:
                break
            try:
                task = BuildTask.objects.filter(pk=task_id).first()
                if not task or task.state != "new":
                    continue
                # ждём, если сторож поставил паузу
                while pause_flag.is_set() and not stop_flag.is_set():
                    import time as _t
                    _t.sleep(5)
                if stop_flag.is_set():
                    break
                # ждём остывания перед запуском
                _wait_cool(log)
                ok, err = build_one(task, run=None, profile=prof)
                with lock:
                    stats["done"] += 1
                    if ok:
                        stats["built"] += 1
                    else:
                        stats["failed"] += 1
                    if run_id:
                        BuildRun.objects.filter(pk=run_id).update(
                            built=stats["built"], failed=stats["failed"])
            except Exception as e:
                log("воркер %d: %s" % (slot, str(e)[:150]))
            finally:
                q.task_done()

    total_built = 0
    total_failed = 0
    batch_no = 0

    try:
        while not stop_flag.is_set():
            batch_no += 1

            # берём батч: минимум jobs*3, чтобы воркеры не простаивали
            take = max(batch_size, jobs * 3)
            cands = list(BuildTask.objects.filter(
                state__in=("new", "skipped")).order_by(
                "priority", "package")[:take])
            if not cands:
                log("очередь пуста")
                break

            ids = [t.pk for t in cands]
            BuildTask.objects.filter(pk__in=ids).update(
                state="new", error="", percent=0)

            log("=== батч %d: %d пакетов, %d воркеров ===" % (batch_no, len(cands), jobs))

            # заполняем очередь
            for i in ids:
                q.put(i)

            # запускаем воркеров
            threads = []
            for s in range(min(jobs, len(ids))):
                th = threading.Thread(target=worker, args=(s,), daemon=True)
                th.start()
                threads.append(th)

            for th in threads:
                th.join()

            # собираем итоги
            total_built = stats["built"]
            total_failed = stats["failed"]
            log("=== батч %d: собрано %d, упало %d ===" % (
                batch_no, total_built, total_failed))

            if limit and (total_built + total_failed) >= limit:
                log("достигнут limit %d" % limit)
                break
            if batch_no > 500:
                log("слишком много батчей — стоп")
                break

    finally:
        stop_flag.set()
        try:
            guard_stop.set()
        except Exception:
            pass
        _release_lock(fh)
        if run_id:
            BuildRun.objects.filter(pk=run_id).update(
                active=False, finished_at=timezone.now(),
                built=total_built, failed=total_failed)

    log("прогон завершён: собрано %d, упало %d, батчей %d"
        % (total_built, total_failed, batch_no))

    if run_id:
        audit(kind="build", action="run_end",
              detail="собрано %d, упало %d, батчей %d, воркеров %d"
                     % (total_built, total_failed, batch_no, jobs))

    return {"ok": True, "built": total_built, "failed": total_failed,
            "batches": batch_no, "jobs": jobs}


def start_background(limit=10, priority_max=1000, user="", jobs=1):
    # закрываем висящие прогоны от прошлых запусков
    BuildRun.objects.filter(active=True).update(
        active=False, finished_at=timezone.now())

    run = BuildRun.objects.create(
        mode="once", limit_count=limit, priority_max=priority_max,
        user=user, active=True, jobs=jobs)

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    script = (
        "import os, sys, django\n"
        "sys.path.insert(0, " + repr(base) + ")\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE',"
        " 'darkcube.settings')\n"
        "django.setup()\n"
        "from build import worker\n"
        "worker.run_queue(limit=" + str(limit) + ", "
        "priority_max=" + str(priority_max) + ", run_id="
        + str(run.pk) + ", jobs=" + str(jobs) + ")\n"
    )

    log_file = os.path.join(BUILD_ROOT, "build.log")
    lf = open(log_file, "a")
    p = subprocess.Popen([sys.executable, "-u", "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True,
                         cwd=base)
    lf.close()

    return run, p.pid

def clear_rpms_dir(profile=None):
    """Очищает каталог RPMS в chroot перед сборкой."""
    from repo import mocksetup

    root = "/var/lib/mock/" + (profile or mocksetup.PROFILE_NAME)
    rpms_dir = os.path.join(root, "root/builddir/build/RPMS")
    if os.path.isdir(rpms_dir):
        for arch in os.listdir(rpms_dir):
            arch_dir = os.path.join(rpms_dir, arch)
            if os.path.isdir(arch_dir):
                shutil.rmtree(arch_dir, ignore_errors=True)
    return rpms_dir


def collect_rpms(dest, profile=None):
    """Забирает ВСЕ собранные RPM из chroot.

    Перед сборкой каталог RPMS очищается, поэтому здесь только
    свежие пакеты — включая подпакеты с другими именами
    (python3-cython, libfoo-devel и т.п.).
    """
    from repo import mocksetup

    root = "/var/lib/mock/" + (profile or mocksetup.PROFILE_NAME)

    found = []
    base = os.path.join(os.path.join(root, "root"), "builddir/build/RPMS")
    if not os.path.isdir(base):
        return found

    for arch in sorted(os.listdir(base)):
        arch_dir = os.path.join(base, arch)
        if not os.path.isdir(arch_dir):
            continue
        for f in sorted(os.listdir(arch_dir)):
            if not f.endswith(".rpm"):
                continue
            src = os.path.join(arch_dir, f)
            target = os.path.join(dest, f)
            try:
                shutil.copy2(src, target)
                found.append(target)
            except OSError as e:
                _log("ошибка копирования " + f + ": " + str(e))
    return found
def _git_publish(packages_url):
    """Коммитит и пушит изменения в Git."""
    from repo import gitpub

    try:
        res = gitpub.commit_and_push(
            "Сборка: " + packages_url,
            path=os.environ.get("DARKCUBE_REPO",
                                "/home/user/PycharmProjects/DarkCube"),
            log=_log)
        if res.get("pushed"):
            _log("git: опубликовано " + str(res.get("changed", 0))
                 + " файлов, коммит " + str(res.get("sha", ""))[:8])
        elif res.get("reason") == "нечего коммитить":
            _log("git: изменений нет")
        else:
            _log("git: " + str(res.get("reason") or "ошибка"))
        return res
    except Exception as e:
        _log("git ошибка: " + str(e))
        return {"ok": False, "error": str(e)}

def _srpm_buildrequires(srpm):
    """Читает BuildRequires из SRPM (полные строки с версиями)."""
    try:
        p = subprocess.run(
            ["rpm", "-qp", "--requires", srpm],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=120)
        if p.returncode != 0:
            return []
        reqs = []
        for line in p.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            # пропускаем rpmlib и файловые зависимости
            if line.startswith("rpmlib(") or line.startswith("/"):
                continue
            if line not in reqs:
                reqs.append(line)
        return reqs
    except (subprocess.TimeoutExpired, OSError):
        return []


def _dep_name(req):
    """Имя пакета из строки зависимости: pkg >= 1.0 -> pkg."""
    return re.split(r"[\s<>=]", req.strip())[0]


def _chroot_installed(chroot):
    """Множество установленных имён в chroot."""
    try:
        p = subprocess.run(
            ["rpm", "--root=" + chroot, "-qa", "--qf", "%{NAME}\n"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=300)
        return set(p.stdout.split())
    except (subprocess.TimeoutExpired, OSError):
        return set()


def _mock_install(profile, reqs, log=None):
    """Ставит пакеты в chroot через mock --install (без sudo).

    Возвращает (ok, stderr_tail).
    """
    log = log or _log
    if not reqs:
        return True, ""

    cmd = ["mock", "-r", profile or "darkcube-10-x86_64",
           "--install"] + list(reqs)
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True,
                           timeout=3600)
    except subprocess.TimeoutExpired:
        return False, "таймаут mock --install"
    except OSError as e:
        return False, str(e)

    out = p.stdout or ""
    if p.returncode == 0:
        return True, ""

    reasons = []
    for line in out.splitlines():
        ls = line.strip()
        if (ls.startswith("No matching package") or
                ls.startswith("Problem") or
                ls.startswith("nothing provides")):
            reasons.append(ls)
    return False, " | ".join(reasons[:4]) or out[-300:]


def _chroot_provides(chroot):
    """Имена + provides установленных пакетов в chroot.

    Читает rpm-базу напрямую — работает, если есть права.
    Если прочитать нельзя, возвращает None (не пустое множество!).
    """
    try:
        p = subprocess.run(
            ["rpm", "--root=" + chroot, "-qa", "--qf",
             "%{NAME}\n[%{PROVIDENAMES}\n]"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=300)
    except (subprocess.TimeoutExpired, OSError):
        return None

    if p.returncode != 0 or not (p.stdout or "").strip():
        return None
    return set(p.stdout.split())


def ensure_builddeps(srpm, log=None, profile=None):
    """Ставит в chroot пакеты, которых не хватает для сборки.

    Использует mock --install (работает от группы mock, sudo не нужен).
    Ставит по одному: если пакета нет в репозитории, остальные встанут.
    Возвращает dict: ok, installed, missing [ [req, причина] ], total.
    """
    log = log or _log
    reqs = _srpm_buildrequires(srpm)
    if not reqs:
        return {"ok": True, "installed": 0, "missing": [], "total": 0}

    have = _chroot_provides(
        os.path.join("/var/lib/mock", profile or "darkcube-10-x86_64", "root"))

    # не смогли прочитать базу — mock сам поставит BuildRequires
    if have is None:
        log("база chroot не читается — mock поставит зависимости сам")
        return {"ok": True, "installed": 0, "missing": [], "total": len(reqs),
                "delegated": True}

    need = []
    for r in reqs:
        name = _dep_name(r)
        if name and name not in have:
            need.append(r)

    if not need:
        log("зависимости сборки на месте (" + str(len(reqs)) + ")")
        return {"ok": True, "installed": 0, "missing": [], "total": len(reqs)}

    log("не хватает для сборки: " + " ".join(_dep_name(x) for x in need[:10]))

    installed = 0
    missing = []
    for req in need:
        name = _dep_name(req)
        ok, err = _mock_install(profile, [name], log)
        if ok:
            installed += 1
        else:
            missing.append([req, err])
            log("НЕ УСТАНОВЛЕН " + name + ": " + err[:120])

    return {"ok": not missing, "installed": installed,
            "missing": missing, "total": len(reqs)}


def _find_srpm_by_provide(name):
    """Ищет SRPM в приватном хранилище, который предоставляет name.

    Поддерживает: имена пакетов, pkgconfig(x), /usr/bin/x, rpmlib-файлы.
    Возвращает (component, package) или None.
    """
    priv = os.path.join(store_root(), "trees", "private", "srpm", "10.3")
    if not os.path.isdir(priv):
        return None

    # нормализуем запрос
    want = name.strip()
    is_file = want.startswith("/")
    if want.startswith("pkgconfig(") and want.endswith(")"):
        want = want[10:-1]
    want_clean = re.split(r"[\s<>=]", want)[0]
    if not want_clean:
        return None

    # базовое имя без -devel/-libs и т.п.
    bases = {want_clean}
    for suffix in ("-devel", "-libs", "-static", "-tools"):
        if want_clean.endswith(suffix):
            bases.add(want_clean[: -len(suffix)])

    # известные соответствия: файл -> пакет
    FILE_HINTS = {
        "/usr/bin/ducktype": "dbus-broker",
        "/usr/bin/asciidoctor": "asciidoctor",
        "/usr/bin/sphinx-build-3": "python3-sphinx",
        "/usr/bin/cmake": "cmake",
        "/usr/bin/meson": "meson",
        "/usr/bin/ninja": "ninja-build",
    }
    if want_clean in FILE_HINTS:
        hint = FILE_HINTS[want_clean]
        for comp in sorted(os.listdir(priv)):
            cdir = os.path.join(priv, comp)
            if not os.path.isdir(cdir):
                continue
            for f in os.listdir(cdir):
                if not f.endswith(".src.rpm"):
                    continue
                pkg = f[:-8].rsplit("-", 2)[0]
                if pkg == hint or pkg.startswith(hint):
                    return (comp, pkg)

    # 1. быстрый поиск по имени файла
    for comp in sorted(os.listdir(priv)):
        cdir = os.path.join(priv, comp)
        if not os.path.isdir(cdir):
            continue
        for f in os.listdir(cdir):
            if not f.endswith(".src.rpm"):
                continue
            pkg = f[:-8].rsplit("-", 2)[0]
            if pkg in bases:
                return (comp, pkg)

    # 2. поиск по provides (медленно)
    for comp in sorted(os.listdir(priv)):
        cdir = os.path.join(priv, comp)
        if not os.path.isdir(cdir):
            continue
        for f in os.listdir(cdir):
            if not f.endswith(".src.rpm"):
                continue
            path = os.path.join(cdir, f)
            try:
                p = subprocess.run(
                    ["rpm", "-qp", "--provides", path],
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    text=True, timeout=20)
                provides = p.stdout
            except (subprocess.TimeoutExpired, OSError):
                continue
            for line in provides.splitlines():
                prov = line.strip()
                if not prov:
                    continue
                if prov.startswith("pkgconfig(") and prov.endswith(")"):
                    prov = prov[10:-1]
                prov = re.split(r"[\s<>=]", prov)[0]
                if prov == want_clean:
                    pkg = f[:-8].rsplit("-", 2)[0]
                    return (comp, pkg)

    return None


def queue_missing_deps(task, missing, log=None):
    """Добавляет в очередь пакеты, которые предоставляют missing.

    missing — список [req, error] из ensure_builddeps.
    Возвращает список добавленных задач.
    """
    from build.models import BuildTask

    log = log or _log
    added = []

    for item in missing or []:
        req = item[0] if isinstance(item, (list, tuple)) else item
        found = _find_srpm_by_provide(req)
        if not found:
            log("не найден источник для " + req)
            continue
        comp, pkg = found
        if pkg == task.package:
            continue
        exists = BuildTask.objects.filter(package=pkg, component=comp).first()
        if exists:
            if exists.state == "new":
                continue
            # перезапускаем
            exists.state = "new"
            exists.error = ""
            exists.priority = max(0, (task.priority or 100) - 1)
            exists.save()
            log("в очередь (перезапуск): " + pkg)
        else:
            BuildTask.objects.create(
                package=pkg, component=comp, state="new",
                priority=max(0, (task.priority or 100) - 1))
            log("в очередь: " + pkg)
        added.append((comp, pkg))

    return added


def _build_srpm(task, log=None, profile=None):
    """Собирает SRPM из нашего spec. Возвращает путь или None.

    Если spec нет — возвращает None (тогда используется готовый SRPM).
    """
    log = log or _log
    spec = _spec_for(task)
    if not spec:
        log("spec не найден, используем готовый SRPM")
        return None

    pkg_dir = os.path.dirname(spec)
    src_dir = os.path.join(pkg_dir, "sources")
    if not os.path.isdir(src_dir):
        os.makedirs(src_dir, exist_ok=True)

    # копируем все файлы из корня пакета и patches/ в sources/
    # (Source-файлы часто лежат в корне, а mock ищет в sources/)
    try:
        for name in os.listdir(pkg_dir):
            if name.endswith(".spec"):
                continue
            p = os.path.join(pkg_dir, name)
            if not os.path.isfile(p):
                continue
            dst = os.path.join(src_dir, name)
            if not os.path.exists(dst):
                shutil.copy2(p, dst)
    except OSError as e:
        log("предупреждение: " + str(e))

    # то же для patches/
    patches_dir = os.path.join(pkg_dir, "patches")
    if os.path.isdir(patches_dir):
        try:
            for name in os.listdir(patches_dir):
                p = os.path.join(patches_dir, name)
                if not os.path.isfile(p):
                    continue
                dst = os.path.join(src_dir, name)
                if not os.path.exists(dst):
                    shutil.copy2(p, dst)
        except OSError:
            pass

    out_dir = os.path.join(BUILD_ROOT, "srpm", task.package)
    os.makedirs(out_dir, exist_ok=True)

    # если готовый SRPM новее нашего spec — используем его, не пересобираем
    try:
        spec_mtime = os.path.getmtime(spec)
    except OSError:
        spec_mtime = 0
    for f in sorted(os.listdir(out_dir)):
        if not f.endswith(".src.rpm"):
            continue
        p = os.path.join(out_dir, f)
        try:
            if os.path.getmtime(p) >= spec_mtime:
                log("SRPM актуален: " + f)
                return p
        except OSError:
            pass

    # пересобираем — spec новее
    for f in os.listdir(out_dir):
        if f.endswith(".src.rpm"):
            try:
                os.unlink(os.path.join(out_dir, f))
            except OSError:
                pass

    nice_cmd = []
    try:
        from .models import BuildSettings
        nv = BuildSettings.get().nice
        if nv:
            nice_cmd = ["nice", "-n", str(nv)]
    except Exception:
        pass

    cmd = nice_cmd + ["mock", "-r", profile or "darkcube-10-x86_64", "--buildsrpm",
           "--spec", spec, "--sources", src_dir,
           "--resultdir", out_dir]

    # достаём недостающие исходники из SRPM
    _ensure_sources(task, spec, src_dir, log)

    log("сборка SRPM из " + os.path.basename(spec))
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True,
                           timeout=1800)
    except subprocess.TimeoutExpired:
        log("таймаут сборки SRPM")
        return None
    except OSError as e:
        log("ошибка сборки SRPM: " + str(e))
        return None

    if p.returncode != 0:
        tail = (p.stdout or "")[-600:]
        log("SRPM не собрался: " + tail)
        return None

    for f in sorted(os.listdir(out_dir)):
        if f.endswith(".src.rpm"):
            path = os.path.join(out_dir, f)
            log("SRPM готов: " + f)
            return path

    log("SRPM не найден в " + out_dir)
    return None


def _acquire_lock():
    import fcntl
    try:
        os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)
        fh = open(LOCK_FILE, "w")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fh.write(str(os.getpid()))
        fh.flush()
        return fh
    except (OSError, IOError):
        return None


def _release_lock(fh):
    if fh is None:
        return
    try:
        import fcntl
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        try:
            os.unlink(LOCK_FILE)
        except OSError:
            pass
    except (OSError, IOError):
        pass


def lock_info():
    if not os.path.isfile(LOCK_FILE):
        return {"locked": False}
    import fcntl
    try:
        fh = open(LOCK_FILE, "r+")
    except OSError as e:
        return {"locked": False, "error": str(e)}
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        return {"locked": False, "stale": True}
    except (OSError, IOError):
        try:
            fh.seek(0)
            pid = fh.read().strip()
        except OSError:
            pid = ""
        fh.close()
        alive = pid.isdigit() and os.path.isdir("/proc/" + pid)
        return {"locked": True, "pid": pid, "alive": alive}


def reset_lock(log=print):
    info = lock_info()
    if not info.get("locked"):
        try:
            os.unlink(LOCK_FILE)
        except OSError:
            pass
        return {"ok": True, "was": "свободен"}
    pid = info.get("pid", "")
    if info.get("alive"):
        return {"ok": False, "error": "сборка идёт, PID " + pid}
    try:
        os.unlink(LOCK_FILE)
        log("сброшена блокировка PID " + pid)
        return {"ok": True, "was": "снята PID " + pid}
    except OSError as e:
        return {"ok": False, "error": str(e)}


def _ensure_chroot_for(profile=None):
    """Готовит chroot указанного профиля (для пула).

    Всегда сначала чистит зависшие монтирования.
    Если chroot битый — пересоздаёт.
    """
    from repo import mocksetup

    # 1. чистим монтирования (частая причина 'Operation not permitted')
    _clean_profile_mounts(profile, _log)

    if mocksetup.chroot_ready_for(profile):
        return True

    # 2. chroot не готов — создаём
    res = mocksetup.chroot_init(profile=profile, log=_log)
    if res.get("ok"):
        return True

    # 3. не получилось — сбрасываем и пробуем ещё раз
    _log("chroot не создался — сбрасываю профиль")
    _reset_profile_chroot(profile, _log)
    res = mocksetup.chroot_init(profile=profile, log=_log)
    return bool(res.get("ok"))


def _ensure_chroot():
    from repo import mocksetup
    if mocksetup.chroot_ready():
        return True
    res = mocksetup.unpack_chroot(log=_log)
    return res.get("ok", False)


def _ensure_repo(url_path, visibility, kind, component):
    """Создаёт запись репозитория, если её нет."""
    from repo.models import Repository

    if kind == "rpm":
        family, release = "darkcube", "10"
        arch = "x86_64"
    else:
        family, release = "darkcube", "10.3"
        arch = "source"

    repo, created = Repository.objects.get_or_create(
        url_path=url_path,
        defaults={
            "family": family,
            "release": release,
            "component": component,
            "arch": arch,
            "visibility": visibility,
            "kind": kind,
        })

    if repo.removed:
        repo.removed = False
        repo.save(update_fields=["removed"])

    return repo, created


def _createrepo(repo):
    """Обновляет repodata и индексирует её в БД."""
    from repo import store

    path = repo.tree_dir
    try:
        subprocess.run(["createrepo_c", "--update", path],
                       stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=1800)
    except (subprocess.TimeoutExpired, OSError) as e:
        _log("ошибка createrepo_c " + path + ": " + str(e))
        return False

    # индексируем repodata в хранилище — иначе 404 по HTTP
    repodata = os.path.join(path, "repodata")
    if os.path.isdir(repodata):
        for f in sorted(os.listdir(repodata)):
            try:
                store.add_path(repo, os.path.join(repodata, f),
                               filename="repodata/" + f)
            except Exception as e:
                _log("ошибка индексации repodata/" + f + ": " + str(e))

    return True

def _publish(rpms, srpm, component):
    """Публикует RPM и SRPM в открытые репозитории."""
    from repo import store
    from repo.models import Repository

    comp = component or "BaseOS"
    published = {"rpm": 0, "srpm": 0}

    # ── открытый RPM-репозиторий ────────────────────────────────────
    if rpms:
        rpm_repo, created = _ensure_repo(
            "rpm/10/" + comp + "/x86_64/os", "public", "rpm", comp)
        if created:
            _log("создан открытый репозиторий " + rpm_repo.url_path)

        for src in rpms:
            try:
                tf, was_new, reused = store.add_path(rpm_repo, src)
                if was_new:
                    published["rpm"] += 1
            except Exception as e:
                _log("ошибка публикации " + os.path.basename(src)
                     + ": " + str(e))

        # repodata обновляем ВСЕГДА — даже если файлы уже были
        _createrepo(rpm_repo)
        rpm_repo.refresh_counts()
        _log("репозиторий " + rpm_repo.url_path + ": "
             + str(rpm_repo.files) + " файлов, новых "
             + str(published["rpm"]))

    # ── открытый SRPM-репозиторий ───────────────────────────────────
    if srpm and os.path.isfile(srpm):
        srpm_repo, created = _ensure_repo(
            "srpm/10.3/" + comp, "public", "srpm", comp)
        if created:
            _log("создан открытый репозиторий " + srpm_repo.url_path)

        try:
            tf, was_new, reused = store.add_path(srpm_repo, srpm)
            if was_new:
                published["srpm"] += 1
        except Exception as e:
            _log("ошибка публикации SRPM: " + str(e))

        _createrepo(srpm_repo)
        srpm_repo.refresh_counts()
        _log("репозиторий " + srpm_repo.url_path + ": "
             + str(srpm_repo.files) + " файлов, новых "
             + str(published["srpm"]))

    return published

def _parse_percent(line):
    m = re.search(r"^(Start|Finish): (.+)$", line.strip())
    if not m:
        return None
    kind, phase = m.group(1), m.group(2)
    if kind == "Start":
        if "installing" in phase.lower():
            return 15
        if "chroot init" in phase:
            return 10
        if "build setup" in phase:
            return 30
        if "rpmbuild" in phase:
            return 45
    else:
        if "chroot init" in phase:
            return 20
        if "installing" in phase.lower():
            return 25
        if "build setup" in phase:
            return 40
        if "rpmbuild" in phase:
            return 90
    return None


def build_one(task, run=None, profile="darkcube-10-x86_64"):

    # сначала пробуем собрать SRPM из нашего spec
    srpm = _build_srpm(task, profile=profile)
    if not srpm:
        # не вышло — берём готовый
        srpm = _srpm_for(task)

    if not srpm:
        task.state = "failed"
        task.error = "SRPM не найден: " + task.package
        task.finished_at = timezone.now()
        task.save()
        return False, task.error

    log_file = _log_path(task)
    task.state = "building"
    task.started_at = timezone.now()
    task.percent = 5
    task.log_file = log_file
    task.save()

    _log("сборка " + task.package + " из " + os.path.basename(srpm))

    if not _ensure_chroot_for(profile):
        _log("chroot не готов — mock создаст его сам")
    else:
        # ставим недостающие зависимости сборки
        deps = ensure_builddeps(srpm, profile=profile)
        if deps.get("missing"):
            names = ", ".join(_dep_name(m[0]) for m in deps["missing"])
            _log("не хватает зависимостей: " + names)
            # пробуем найти их в приватных SRPM и поставить в очередь
            added = queue_missing_deps(task, deps["missing"])
            if added:
                _log("в очередь добавлено: "
                     + ", ".join(p for _, p in added))
            task.state = "failed"
            task.error = ("нет зависимостей сборки: " + names
                          + (" | поставлены в очередь: "
                             + ", ".join(p for _, p in added) if added else ""))[:900]
            task.finished_at = timezone.now()
            task.percent = 100
            task.save()
            if run is not None:
                run.failed = (run.failed or 0) + 1
                run.save(update_fields=["failed"])
            return False, task.error
        if deps.get("installed"):
            _log("доустановлено зависимостей: " + str(deps["installed"]))

    out_dir = os.path.join(BUILD_ROOT, "rpms", task.package)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir, exist_ok=True)

    # чистим RPMS в chroot — чтобы забрать только новые
    clear_rpms_dir(profile)

    cmd = ["mock", "-r", profile, "--rebuild", srpm,
           "--resultdir", out_dir]

    started = time.time()
    rc = -1
    p = None
    try:
        with open(log_file, "w", encoding="utf-8") as lf:
            lf.write("команда: " + " ".join(cmd) + "\n\n")
            lf.flush()
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 text=True, bufsize=1)
            last_pct = 0
            last_output = time.time()
            stalled = False

            # читаем в отдельном потоке, следим за тишиной
            import threading

            def _reader(proc, fh):
                for line in proc.stdout:
                    fh.write(line)
                    fh.flush()

            th = threading.Thread(target=_reader, args=(p, lf), daemon=True)
            th.start()

            while p.poll() is None:
                time.sleep(10)
                # обновляем активность по размеру лога
                try:
                    size = os.path.getsize(log_file)
                except OSError:
                    size = 0

                if size != last_output:
                    last_output = size
                    idle_since = time.time()
                else:
                    if 'idle_since' not in dir():
                        idle_since = time.time()

                # тишина дольше STALL_MINUTES — считаем зависанием
                if time.time() - idle_since > STALL_MINUTES * 60:
                    _log("зависание: " + str(STALL_MINUTES)
                         + " минут без вывода, убиваю")
                    p.kill()
                    stalled = True
                    break

                # парсим новые строки для прогресса
                pct = _progress_from_log(log_file)
                if pct and pct > last_pct:
                    last_pct = pct
                    task.percent = pct
                    task.save(update_fields=["percent"])

            th.join(timeout=5)
            rc = p.wait() if not stalled else -9
    except subprocess.TimeoutExpired:
        if p:
            p.kill()
        rc = -1
        _log("таймаут сборки " + task.package)
    except OSError as e:
        rc = -1
        _log("ошибка запуска mock: " + str(e))

    took = time.time() - started

    # забираем все свежие RPM из chroot
    rpms = collect_rpms(out_dir, profile)

    # пересобранный SRPM (p10) — приоритет над исходным el10
    built_srpm = None
    if os.path.isdir(out_dir):
        for f in sorted(os.listdir(out_dir)):
            if f.endswith(".src.rpm"):
                built_srpm = os.path.join(out_dir, f)
                break

    task.finished_at = timezone.now()
    task.exit_code = rc

    if rc == 0 and rpms:
        published = _publish(rpms, built_srpm or srpm,
                             task.component)
        task.state = "built"
        task.percent = 100
        task.rpm_files = "\n".join(os.path.basename(r) for r in rpms)
        task.save()
        _log("готово: " + task.package + ", rpm " + str(len(rpms))
             + ", rpm " + str(published.get("rpm", 0))
             + ", srpm " + str(published.get("srpm", 0))
             + ", " + str(round(took)) + " с")

        # коммит после публикации
        if published.get("rpm") or published.get("srpm"):
            _git_publish(task.component or "BaseOS")
        audit(kind="build", action="built", target=task.package,
              detail="%s: rpm %d, srpm %d, %d с"
                     % (task.component, published.get("rpm", 0),
                        published.get("srpm", 0), round(took)),
              level="info")
        audit(kind="publish", action="published", target=task.package,
              detail="rpm %d, srpm %d" % (published.get("rpm", 0),
                                          published.get("srpm", 0)),
              level="info")
        return True, "собрано " + str(len(rpms)) + " rpm"

    # mock упал — пробуем понять, каких зависимостей не хватило
    miss = _parse_mock_missing(log_file)
    queued = []
    if miss:
        _log("mock: не хватает " + ", ".join(miss[:6]))
        queued = queue_missing_deps(task, [[m, "mock"] for m in miss])
        if queued:
            _log("в очередь: " + ", ".join(p for _, p in queued))

    task.state = "failed"
    msg = "код " + str(rc) + ("" if rpms else ", rpm нет")
    if miss:
        msg += " | не хватает: " + ", ".join(miss[:6])
    if queued:
        msg += " | в очередь: " + ", ".join(p for _, p in queued)
    task.error = msg[:900]
    task.save()
    _log("ошибка: " + task.package + ", " + msg[:120])
    audit(kind="build", action="failed", target=task.package,
          detail="%s: %s" % (task.component, msg[:400]), level="error")
    if miss:
        audit(kind="dep", action="missing", target=task.package,
              detail=", ".join(miss[:10]), level="warn")
    return False, task.error


def _check_pressure(log=print):
    """Проверяет нагрузку. Возвращает (ok, причина).

    Если нагрузка/температура/память превышены — возвращает
    (False, причина) и воркер ждёт.
    """
    from . import sysinfo
    from .models import BuildSettings

    cfg = BuildSettings.get()
    if not cfg.throttle:
        return True, ""

    snap = sysinfo.snapshot()

    # load average
    limit = cfg.effective_load()
    if snap["load1"] > limit:
        return False, "load %.1f > %.1f" % (snap["load1"], limit)

    # температура
    if snap["temp"] and cfg.max_temp and snap["temp"] >= cfg.max_temp:
        return False, "temp %d >= %d" % (snap["temp"], cfg.max_temp)

    # память
    if cfg.max_mem_percent and snap["mem"]["percent"] >= cfg.max_mem_percent:
        return False, "mem %d%% >= %d%%" % (
            snap["mem"]["percent"], cfg.max_mem_percent)

    return True, ""


def _wait_pressure(log=print, max_wait=900):
    """Ждёт, пока нагрузка спадёт. Возвращает True если дождались."""
    import time

    waited = 0
    while waited < max_wait:
        ok, why = _check_pressure()
        if ok:
            return True
        log("пауза: " + why)
        time.sleep(20)
        waited += 20
    log("пауза истекла (%d с), продолжаем" % max_wait)
    return True


def run_queue(limit=10, priority_max=1000, run_id=None, log=print,
              batch_size=5, jobs=1):
    """Собирает очередь пулом из jobs воркеров.

    Каждый воркер использует свой профиль mock (свой chroot),
    поэтому сборки не мешают друг другу.
    """
    import threading
    from queue import Queue, Empty

    fh = _acquire_lock()
    if fh is None:
        info = lock_info()
        if info.get("locked"):
            msg = "сборка уже идёт, PID " + info.get("pid", "?")
        else:
            msg = "не удалось получить блокировку"
        log(msg)
        if run_id:
            BuildRun.objects.filter(pk=run_id).update(
                active=False, finished_at=timezone.now())
        return {"ok": False, "error": msg}

    jobs = max(1, int(jobs or 1))

    # готовим пул профилей
    profiles = []
    if jobs > 1:
        try:
            from repo import mocksetup
            profiles = mocksetup.pool_profiles(count=jobs, log=log)
        except Exception as e:
            log("пул профилей не создан: " + str(e))
            profiles = []
    if not profiles:
        profiles = ["darkcube-10-x86_64"] * jobs
        jobs = 1

    log("пул: %d воркеров, профили: %s" % (jobs, ", ".join(profiles)))

    # сторож температуры и нагрузки (только пауза, без убийства)
    import threading as _thr
    guard_stop = _thr.Event()
    pause_flag = _thr.Event()
    guard = _thr.Thread(target=_thermal_guard,
                        args=(guard_stop, pause_flag, log),
                        daemon=True)
    guard.start()

    q = Queue()
    stop_flag = threading.Event()
    stats = {"built": 0, "failed": 0, "done": 0}
    lock = threading.Lock()

    def worker(slot):
        prof = profiles[slot] if slot < len(profiles) else profiles[0]
        # стартовый разброс: не все сразу
        import time as _t
        _t.sleep(slot * 3)
        while not stop_flag.is_set():
            try:
                task_id = q.get(timeout=5)
            except Empty:
                break
            if task_id is None:
                break
            try:
                task = BuildTask.objects.filter(pk=task_id).first()
                if not task or task.state != "new":
                    continue
                # ждём, если сторож поставил паузу
                while pause_flag.is_set() and not stop_flag.is_set():
                    import time as _t
                    _t.sleep(5)
                if stop_flag.is_set():
                    break
                # ждём остывания перед запуском
                _wait_cool(log)
                ok, err = build_one(task, run=None, profile=prof)
                with lock:
                    stats["done"] += 1
                    if ok:
                        stats["built"] += 1
                    else:
                        stats["failed"] += 1
                    if run_id:
                        BuildRun.objects.filter(pk=run_id).update(
                            built=stats["built"], failed=stats["failed"])
            except Exception as e:
                log("воркер %d: %s" % (slot, str(e)[:150]))
            finally:
                q.task_done()

    total_built = 0
    total_failed = 0
    batch_no = 0

    try:
        while not stop_flag.is_set():
            batch_no += 1

            # берём батч: минимум jobs*3, чтобы воркеры не простаивали
            take = max(batch_size, jobs * 3)
            cands = list(BuildTask.objects.filter(
                state__in=("new", "skipped")).order_by(
                "priority", "package")[:take])
            if not cands:
                log("очередь пуста")
                break

            ids = [t.pk for t in cands]
            BuildTask.objects.filter(pk__in=ids).update(
                state="new", error="", percent=0)

            log("=== батч %d: %d пакетов, %d воркеров ===" % (batch_no, len(cands), jobs))

            # заполняем очередь
            for i in ids:
                q.put(i)

            # запускаем воркеров
            threads = []
            for s in range(min(jobs, len(ids))):
                th = threading.Thread(target=worker, args=(s,), daemon=True)
                th.start()
                threads.append(th)

            for th in threads:
                th.join()

            # собираем итоги
            total_built = stats["built"]
            total_failed = stats["failed"]
            log("=== батч %d: собрано %d, упало %d ===" % (
                batch_no, total_built, total_failed))

            if limit and (total_built + total_failed) >= limit:
                log("достигнут limit %d" % limit)
                break
            if batch_no > 500:
                log("слишком много батчей — стоп")
                break

    finally:
        stop_flag.set()
        try:
            guard_stop.set()
        except Exception:
            pass
        _release_lock(fh)
        if run_id:
            BuildRun.objects.filter(pk=run_id).update(
                active=False, finished_at=timezone.now(),
                built=total_built, failed=total_failed)

    log("прогон завершён: собрано %d, упало %d, батчей %d"
        % (total_built, total_failed, batch_no))

    if run_id:
        audit(kind="build", action="run_end",
              detail="собрано %d, упало %d, батчей %d, воркеров %d"
                     % (total_built, total_failed, batch_no, jobs))

    return {"ok": True, "built": total_built, "failed": total_failed,
            "batches": batch_no, "jobs": jobs}


def start_background(limit=10, priority_max=1000, user="", jobs=1):
    # закрываем висящие прогоны от прошлых запусков
    BuildRun.objects.filter(active=True).update(
        active=False, finished_at=timezone.now())

    run = BuildRun.objects.create(
        mode="once", limit_count=limit, priority_max=priority_max,
        user=user, active=True, jobs=jobs)

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    script = (
        "import os, sys, django\n"
        "sys.path.insert(0, " + repr(base) + ")\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE',"
        " 'darkcube.settings')\n"
        "django.setup()\n"
        "from build import worker\n"
        "worker.run_queue(limit=" + str(limit) + ", "
        "priority_max=" + str(priority_max) + ", run_id="
        + str(run.pk) + ", jobs=" + str(jobs) + ")\n"
    )

    log_file = os.path.join(BUILD_ROOT, "build.log")
    lf = open(log_file, "a")
    p = subprocess.Popen([sys.executable, "-u", "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True,
                         cwd=base)
    lf.close()

    return run, p.pid

def clear_rpms_dir(profile=None):
    """Очищает каталог RPMS в chroot перед сборкой."""
    from repo import mocksetup

    root = "/var/lib/mock/" + (profile or mocksetup.PROFILE_NAME)
    rpms_dir = os.path.join(root, "root/builddir/build/RPMS")
    if os.path.isdir(rpms_dir):
        for arch in os.listdir(rpms_dir):
            arch_dir = os.path.join(rpms_dir, arch)
            if os.path.isdir(arch_dir):
                shutil.rmtree(arch_dir, ignore_errors=True)
    return rpms_dir


def collect_rpms(dest, profile=None):
    """Забирает ВСЕ собранные RPM из chroot.

    Перед сборкой каталог RPMS очищается, поэтому здесь только
    свежие пакеты — включая подпакеты с другими именами
    (python3-cython, libfoo-devel и т.п.).
    """
    from repo import mocksetup

    root = "/var/lib/mock/" + (profile or mocksetup.PROFILE_NAME)

    found = []
    base = os.path.join(os.path.join(root, "root"), "builddir/build/RPMS")
    if not os.path.isdir(base):
        return found

    for arch in sorted(os.listdir(base)):
        arch_dir = os.path.join(base, arch)
        if not os.path.isdir(arch_dir):
            continue
        for f in sorted(os.listdir(arch_dir)):
            if not f.endswith(".rpm"):
                continue
            src = os.path.join(arch_dir, f)
            target = os.path.join(dest, f)
            try:
                shutil.copy2(src, target)
                found.append(target)
            except OSError as e:
                _log("ошибка копирования " + f + ": " + str(e))
    return found
def _git_publish(packages_url):
    """Коммитит и пушит изменения в Git."""
    from repo import gitpub

    try:
        res = gitpub.commit_and_push(
            "Сборка: " + packages_url,
            path=os.environ.get("DARKCUBE_REPO",
                                "/home/user/PycharmProjects/DarkCube"),
            log=_log)
        if res.get("pushed"):
            _log("git: опубликовано " + str(res.get("changed", 0))
                 + " файлов, коммит " + str(res.get("sha", ""))[:8])
        elif res.get("reason") == "нечего коммитить":
            _log("git: изменений нет")
        else:
            _log("git: " + str(res.get("reason") or "ошибка"))
        return res
    except Exception as e:
        _log("git ошибка: " + str(e))
        return {"ok": False, "error": str(e)}

def _srpm_buildrequires(srpm):
    """Читает BuildRequires из SRPM (полные строки с версиями)."""
    try:
        p = subprocess.run(
            ["rpm", "-qp", "--requires", srpm],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=120)
        if p.returncode != 0:
            return []
        reqs = []
        for line in p.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            # пропускаем rpmlib и файловые зависимости
            if line.startswith("rpmlib(") or line.startswith("/"):
                continue
            if line not in reqs:
                reqs.append(line)
        return reqs
    except (subprocess.TimeoutExpired, OSError):
        return []


def _dep_name(req):
    """Имя пакета из строки зависимости: pkg >= 1.0 -> pkg."""
    return re.split(r"[\s<>=]", req.strip())[0]


def _chroot_installed(chroot):
    """Множество установленных имён в chroot."""
    try:
        p = subprocess.run(
            ["rpm", "--root=" + chroot, "-qa", "--qf", "%{NAME}\n"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=300)
        return set(p.stdout.split())
    except (subprocess.TimeoutExpired, OSError):
        return set()


def _chroot_provides(chroot):
    """Множество имён + provides в chroot (для pkgconfig(x) и т.п.)."""
    try:
        p = subprocess.run(
            ["rpm", "--root=" + chroot, "-qa", "--qf", "%{NAME}\n[%{PROVIDENAMES}\n]"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=300)
        return set(p.stdout.split())
    except (subprocess.TimeoutExpired, OSError):
        return set()


def ensure_builddeps(srpm, log=None, profile=None):
    """Ставит в chroot пакеты, которых не хватает для сборки.

    Ставит ПО ОДНОМУ: если пакета нет в репозитории, остальные всё равно
    встанут. Возвращает dict с полями ok, installed, missing (список пар
    [req, причина]), log.
    """
    from repo import mocksetup

    log = log or _log
    reqs = _srpm_buildrequires(srpm)
    if not reqs:
        return {"ok": True, "installed": 0, "missing": [], "total": 0}

    chroot = os.path.join("/var/lib/mock", profile or mocksetup.PROFILE_NAME, "root")
    if not os.path.isdir(chroot):
        return {"ok": False, "error": "chroot не распакован",
                "installed": 0, "missing": [], "total": len(reqs)}

    have = _chroot_provides(chroot)
    if not have:
        return {"ok": False, "error": "не удалось прочитать chroot",
                "installed": 0, "missing": [], "total": len(reqs)}

    # чего не хватает (по provides, а не только по именам)
    need = []
    for r in reqs:
        name = _dep_name(r)
        if name and name not in have:
            need.append(r)

    if not need:
        log("зависимости сборки на месте (" + str(len(reqs)) + ")")
        return {"ok": True, "installed": 0, "missing": [], "total": len(reqs)}

    log("не хватает для сборки: " + " ".join(_dep_name(x) for x in need[:10]))

    installed = 0
    missing = []
    for req in need:
        ok, err = _dnf_install_one(chroot, req, log)
        if ok:
            installed += 1
        else:
            missing.append([req, err])
            log("НЕ УСТАНОВЛЕН " + _dep_name(req) + ": " + err[:120])

    log("установлено: " + str(installed) + ", отсутствует: " + str(len(missing)))
    return {
        "ok": len(missing) == 0,
        "installed": installed,
        "missing": missing,
        "total": len(reqs),
    }


def _parse_mock_missing(log_file):
    """Извлекает недостающие пакеты из лога mock.

    Ищет строки вида:
      No matching package to install: 'name'
      nothing provides requested name
      Problem: nothing provides requested (name)
    Возвращает список имён.
    """
    missing = []
    try:
        with open(log_file, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return missing

    patterns = [
        r"No matching package to install:\s*'([^']+)'",
        r"nothing provides requested \(([^)]+)\)",
        r"nothing provides requested ([\w.+-]+)",
        r"Problem: nothing provides ([\w.+-]+)",
        r"Nothing to do\.",
    ]
    for pat in patterns:
        for m in re.finditer(pat, text):
            if m.lastindex and m.lastindex >= 1:
                name = m.group(1).strip()
                # убираем версии
                name = re.split(r"[\s<>=]", name)[0]
                if name and name not in missing:
                    missing.append(name)
    return missing


def _progress_from_log(log_file):
    """Оценивает прогресс по размеру и содержимому лога."""
    try:
        size = os.path.getsize(log_file)
    except OSError:
        return None

    # от 40 до 90% — по объёму вывода
    if size > 0:
        pct = 40 + min(50, int(size / 200000))
        return pct
    return None

def cleanup_chroot(log=None, profile=None):
    """Размонтирует chroot (один профиль или все пула)."""
    from repo import mocksetup

    log = log or _log

    if profile:
        roots = [mocksetup.chroot_root(profile)]
    else:
        roots = mocksetup.pool_roots()

    if not roots:
        return {"ok": True, "unmounted": 0, "total": 0, "left": []}

    # собираем все монтирования внутри ЛЮБОГО из chroot
    mounts = []
    try:
        with open("/proc/mounts", "r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) < 2:
                    continue
                if any(r in parts[1] for r in roots):
                    mounts.append(parts[1])
    except OSError as e:
        return {"ok": False, "error": str(e)}

    if not mounts:
        return {"ok": True, "unmounted": 0, "total": 0, "left": []}

    unmounted = set()
    for attempt in range(4):
        remaining = [m for m in mounts if m not in unmounted]
        if not remaining:
            break
        for mnt in sorted(remaining, reverse=True):
            for flags in (["-l"], [], ["-f"], ["-l", "-f"]):
                try:
                    p = subprocess.run(["umount"] + flags + [mnt],
                                       stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, timeout=60)
                    if p.returncode == 0:
                        unmounted.add(mnt)
                        break
                except (subprocess.TimeoutExpired, OSError):
                    pass
        before = len([m for m in mounts if m not in unmounted])
        if before == len(remaining):
            time.sleep(2)

    left = []
    try:
        with open("/proc/mounts", "r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and any(r in parts[1] for r in roots):
                    left.append(parts[1])
    except OSError:
        pass

    log("chroot: размонтировано " + str(len(unmounted)) + " из "
        + str(len(mounts)) + (", осталось " + str(len(left)) if left else ""))
    return {"ok": not left, "unmounted": len(unmounted),
            "total": len(mounts), "left": left, "roots": len(roots)}


def _chroot_is_clean():
    """Нет ли зависших монтирований ни в одном chroot пула."""
    from repo import mocksetup

    roots = mocksetup.pool_roots()
    if not roots:
        return True
    try:
        with open("/proc/mounts", "r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and any(r in parts[1] for r in roots):
                    return False
    except OSError:
        pass
    return True


def _kill_tree(pid, sig=9, log=None):
    """Убивает процесс и всех его потомков."""
    log = log or (lambda s: None)
    try:
        p = subprocess.run(["pkill", "-" + ("TERM" if sig == 15 else "KILL"),
                            "-P", str(pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=30)
    except (subprocess.TimeoutExpired, OSError):
        pass
    try:
        os.kill(pid, sig)
    except OSError:
        pass


def _children_pids(pid):
    """Все потомки процесса через /proc."""
    kids = {}
    try:
        for name in os.listdir("/proc"):
            if not name.isdigit():
                continue
            try:
                with open("/proc/" + name + "/stat", "r") as fh:
                    parts = fh.read().split()
                ppid = int(parts[3])
                kids.setdefault(ppid, []).append(int(name))
            except (OSError, ValueError, IndexError):
                pass
    except OSError:
        return []

    out = []
    stack = [int(pid)]
    while stack:
        cur = stack.pop()
        for k in kids.get(cur, []):
            out.append(k)
            stack.append(k)
    return out


def stop_build(log=print):
    """Останавливает ВСЮ сборку: прогон, все mock, все chroot."""
    from repo import mocksetup

    info = lock_info()
    pid = info.get("pid")
    killed = []

    # 1. Останавливаем процессы mock (все, включая пул)
    try:
        p = subprocess.run(["pgrep", "-f", "mock -r darkcube"],
                           stdout=subprocess.PIPE, text=True, timeout=30)
        mock_pids = [int(x) for x in (p.stdout or "").split() if x.isdigit()]
    except (subprocess.TimeoutExpired, OSError, ValueError):
        mock_pids = []

    # 2. Останавливаем прогон вместе с детьми
    if pid:
        try:
            run_pid = int(pid)
        except (TypeError, ValueError):
            run_pid = None
        if run_pid:
            kids = _children_pids(run_pid)
            log("прогон PID " + str(run_pid)
                + (", потомков: " + str(len(kids)) if kids else ""))

            # сначала всем TERM
            for k in kids:
                try:
                    os.kill(k, 15)
                except OSError:
                    pass
            try:
                os.kill(run_pid, 15)
            except OSError:
                pass

            # ждём до 20 с
            deadline = time.time() + 20
            while time.time() < deadline:
                alive = [p for p in [run_pid] + kids
                         if os.path.exists("/proc/" + str(p))]
                if not alive:
                    break
                time.sleep(1)

            # потом KILL
            for k in _children_pids(run_pid) + kids:
                try:
                    os.kill(k, 9)
                except OSError:
                    pass
            try:
                os.kill(run_pid, 9)
            except OSError:
                pass
            killed.append(str(run_pid))

    # 3. Добиваем все mock-процессы
    for mp in mock_pids:
        try:
            os.kill(mp, 15)
        except OSError:
            pass
    time.sleep(3)
    for mp in mock_pids:
        try:
            os.kill(mp, 9)
        except OSError:
            pass
    if mock_pids:
        log("остановлено mock-процессов: " + str(len(mock_pids)))
        killed.extend(str(x) for x in mock_pids)

    # 4. Размонтируем chroot пула
    res = cleanup_chroot(log=log)

    # 5. Снимаем lock
    try:
        os.unlink(LOCK_FILE)
    except OSError:
        pass

    # 6. Помечаем задачи
    n = BuildTask.objects.filter(state="building").update(
        state="failed", error="остановлено пользователем", percent=0,
        finished_at=timezone.now())
    BuildRun.objects.filter(active=True).update(
        active=False, finished_at=timezone.now())

    audit(kind="build", action="stopped",
          detail="остановлено PID: " + ", ".join(killed[:5])
                 + (", задач: " + str(n) if n else ""),
          level="warn")

    return {"ok": True, "pid": pid or "—", "unmounted": res.get("unmounted", 0),
            "killed": len(killed), "tasks": n}


def activity_info():
    """Информация об активности текущей сборки."""
    info = lock_info()
    if not info.get("locked"):
        return {"active": False}

    task = BuildTask.objects.filter(state="building").first()
    if not task or not task.log_file:
        return {"active": True, "idle": None}

    try:
        mtime = os.path.getmtime(task.log_file)
        size = os.path.getsize(task.log_file)
    except OSError:
        return {"active": True, "idle": None}

    idle = int(time.time() - mtime)
    return {
        "active": True,
        "package": task.package,
        "idle": idle,
        "size": size,
        "stalled": idle > STALL_MINUTES * 60,
    }
