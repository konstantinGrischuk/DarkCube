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

from .models import BuildRun, BuildTask

BUILD_ROOT = "/srv/build"
LOCK_FILE = "/srv/build/build.lock"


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
    root = getattr(settings, "PACKAGES_ROOT",
                   "/home/user/PycharmProjects/DarkCube/darkcube-packages")
    comp = task.component or "BaseOS"
    src_dir = os.path.join(root, comp, task.package, "sources")
    if os.path.isdir(src_dir):
        for f in sorted(os.listdir(src_dir)):
            if f.endswith(".src.rpm"):
                return os.path.join(src_dir, f)
    tree = os.path.join(store_root(), "trees", "private", "srpm",
                        "10.3", comp)
    if os.path.isdir(tree):
        for f in sorted(os.listdir(tree)):
            if f.startswith(task.package + "-") and f.endswith(".src.rpm"):
                return os.path.join(tree, f)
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


def build_one(task, run=None):
    profile = "darkcube-10-x86_64"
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

    if not _ensure_chroot():
        _log("chroot не готов — mock создаст его сам")
    else:
        # ставим недостающие зависимости сборки
        ensure_builddeps(srpm)

    out_dir = os.path.join(BUILD_ROOT, "rpms", task.package)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir, exist_ok=True)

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
            for line in p.stdout:
                lf.write(line)
                lf.flush()
                pct = _parse_percent(line)
                if pct and pct > last_pct:
                    last_pct = pct
                    task.percent = pct
                    task.save(update_fields=["percent"])
            rc = p.wait(timeout=7200)
    except subprocess.TimeoutExpired:
        if p:
            p.kill()
        rc = -1
        _log("таймаут сборки " + task.package)
    except OSError as e:
        rc = -1
        _log("ошибка запуска mock: " + str(e))

    took = time.time() - started

    rpms = []
    if os.path.isdir(out_dir):
        rpms = [os.path.join(out_dir, f) for f in sorted(os.listdir(out_dir))
                if f.endswith(".rpm") and not f.endswith(".src.rpm")]

    # mock не всегда копирует бинарники — забираем из chroot
    if not rpms:
        rpms = collect_rpms(task.package, out_dir)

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
        return True, "собрано " + str(len(rpms)) + " rpm"

    task.state = "failed"
    task.error = "код " + str(rc) + ("" if rpms else ", rpm нет")
    task.save()
    _log("ошибка: " + task.package + ", код " + str(rc))
    return False, task.error


def run_queue(limit=10, priority_max=1000, run_id=None, log=print):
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

    built = failed = 0
    try:
        tasks = list(BuildTask.objects.filter(
            state="new", priority__lte=priority_max
        ).order_by("priority", "created_at")[:limit])

        log("в очереди: " + str(len(tasks)))

        for i, task in enumerate(tasks, 1):
            log("[" + str(i) + "/" + str(len(tasks)) + "] " + task.package)
            ok, msg = build_one(task)
            if ok:
                built += 1
            else:
                failed += 1
            if run_id:
                BuildRun.objects.filter(pk=run_id).update(
                    built=built, failed=failed)
    finally:
        _release_lock(fh)

    if run_id:
        BuildRun.objects.filter(pk=run_id).update(
            finished_at=timezone.now(), active=False,
            built=built, failed=failed)

    log("итог: собрано " + str(built) + ", ошибок " + str(failed))
    return {"ok": True, "built": built, "failed": failed}


def start_background(limit=10, priority_max=1000, user=""):
    # закрываем висящие прогоны от прошлых запусков
    BuildRun.objects.filter(active=True).update(
        active=False, finished_at=timezone.now())

    run = BuildRun.objects.create(
        mode="once", limit_count=limit, priority_max=priority_max,
        user=user, active=True)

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
        + str(run.pk) + ")\n"
    )

    log_file = os.path.join(BUILD_ROOT, "build.log")
    lf = open(log_file, "a")
    p = subprocess.Popen([sys.executable, "-u", "-c", script],
                         stdout=lf, stderr=lf, start_new_session=True,
                         cwd=base)
    lf.close()

    return run, p.pid

def collect_rpms(package, dest):
    """Забирает собранные RPM из chroot mock.

    mock не всегда копирует бинарники в --resultdir,
    поэтому забираем их напрямую из дерева chroot.
    """
    from repo import mocksetup

    found = []
    base = os.path.join(mocksetup.CHROOT_DIR, "builddir/build/RPMS")
    if not os.path.isdir(base):
        return found

    for arch in sorted(os.listdir(base)):
        arch_dir = os.path.join(base, arch)
        if not os.path.isdir(arch_dir):
            continue
        for f in sorted(os.listdir(arch_dir)):
            if not f.endswith(".rpm"):
                continue
            if not (f.startswith(package + "-") or f.startswith(package + "_")):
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
    """Читает BuildRequires из SRPM."""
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
            # убираем версии: pkg >= 1.0 → pkg
            name = re.split(r"[\s<>=]", line)[0]
            if name and name not in reqs:
                reqs.append(name)
        return reqs
    except (subprocess.TimeoutExpired, OSError):
        return []


def ensure_builddeps(srpm, log=None):
    """Ставит в chroot пакеты, которых не хватает для сборки."""
    from repo import mocksetup

    log = log or _log
    reqs = _srpm_buildrequires(srpm)
    if not reqs:
        return {"ok": True, "installed": 0, "missing": []}

    chroot = mocksetup.CHROOT_DIR
    if not os.path.isdir(chroot):
        return {"ok": False, "error": "chroot не распакован"}

    # что уже стоит
    try:
        p = subprocess.run(
            ["rpm", "--root=" + chroot, "-qa", "--qf", "%{NAME}\n"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=300)
        installed = set(p.stdout.split())
    except (subprocess.TimeoutExpired, OSError) as e:
        return {"ok": False, "error": str(e)}

    # чего не хватает
    missing = [r for r in reqs if r not in installed]
    if not missing:
        log("зависимости сборки на месте (" + str(len(reqs)) + ")")
        return {"ok": True, "installed": 0, "missing": []}

    log("не хватает для сборки: " + " ".join(missing[:8]))

    # ставим через dnf в chroot (нужен root — через sudo)
    cmd = ["sudo", "-n", "/usr/bin/dnf", "install", "-y",
           "--installroot=" + chroot, "--releasever=10",
           "--setopt=install_weak_deps=0",
           "--setopt=tsflags=nocontexts"] + missing

    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True,
                           timeout=3600)
        if p.returncode != 0:
            tail = p.stdout[-800:] if p.stdout else ""
            log("ошибка установки зависимостей: " + tail)
            return {"ok": False, "error": tail, "missing": missing}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "таймаут установки"}
    except OSError as e:
        return {"ok": False, "error": str(e)}

    log("установлено зависимостей: " + str(len(missing)))
    return {"ok": True, "installed": len(missing), "missing": missing}
