# -*- coding: utf-8 -*-
"""Настройка mock: установка, профиль сборки, репозитории."""
import glob
import os
import shutil
import subprocess

MOCK_DIR = "/etc/mock"
PROFILE_NAME = "darkcube-10-x86_64"
PROFILE_PATH = os.path.join(MOCK_DIR, PROFILE_NAME + ".cfg")
CHROOT_TAR = "/home/user/PycharmProjects/DarkCube/storage/build/chroot/darkcube-10-x86_64-chroot.tar.zst"
CHROOT_DIR = "/var/lib/mock/darkcube-10-x86_64/root"


def store_root():
    from .models import store_root as sr
    return sr()


def is_mock_installed():
    return shutil.which("mock") is not None


def profile_exists():
    return os.path.isfile(PROFILE_PATH)


def check_env():
    """Проблемы окружения сборки."""
    problems = []
    if not is_mock_installed():
        problems.append({"what": "mock", "state": "не установлен",
                         "fix": "нажмите Установить"})
    if not profile_exists():
        problems.append({"what": "профиль сборки",
                         "state": PROFILE_NAME + ".cfg отсутствует",
                         "fix": "нажмите Создать профиль"})
    repo_dir = os.path.join(store_root(), "trees", "darkcube",
                            "10", "BaseOS", "x86_64", "os")
    if not os.path.isdir(repo_dir):
        problems.append({"what": "репозиторий BaseOS",
                         "state": "нет собранных пакетов",
                         "fix": "сначала соберите базовые пакеты"})
    return problems


def install_mock(log=print):
    """Ставит mock через dnf."""
    if is_mock_installed():
        log("mock уже установлен")
        return {"ok": True, "already": True}
    log("устанавливаю mock...")
    try:
        p = subprocess.run(
            ["dnf", "install", "-y", "mock", "rpm-build",
             "createrepo_c", "dnf-plugins-core"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=1800)
        out = p.stdout.decode("utf-8", "replace")
        log(out[-2000:])
        if p.returncode != 0:
            return {"ok": False, "error": out[-500:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "таймаут установки"}
    except OSError as e:
        return {"ok": False, "error": str(e)}
    try:
        subprocess.run(["usermod", "-a", "-G", "mock", "user"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=60)
    except (subprocess.TimeoutExpired, OSError):
        pass
    ok = is_mock_installed()
    log("mock установлен: " + str(ok))
    return {"ok": ok}


def _repo_block(rid, url):
    """Один блок репозитория для dnf.conf."""
    return "\n".join([
        "[" + rid + "]",
        "name=" + rid,
        "baseurl=" + url,
        "enabled=1",
        "gpgcheck=0",
        "skip_if_unavailable=1",
        "",
    ])


def _profile_text(repos):
    """Собирает текст профиля mock."""
    q = chr(39)
    q3 = q * 3
    out = []

    out.append("# DarkCube OS 10 — профиль сборки mock")
    out.append("# Создан панелью")
    out.append("")
    out.append("config_opts[%sroot%s] = %s%s%s" % (q, q, q, PROFILE_NAME, q))
    out.append("config_opts[%starget_arch%s] = %sx86_64%s" % (q, q, q, q))
    out.append("config_opts[%slegal_host_arches%s] = (" % (q, q))
    out.append("    %sx86_64%s, %saarch64%s, %snoarch%s, %ssrc%s)"
               % (q, q, q, q, q, q, q, q))
    out.append("")
    out.append("config_opts[" + q + "chroot_setup_cmd" + q + "] = (")
    out.append("    " + q + "install" + q + ", " + q + "bash" + q + ", " + q + "bzip2" + q + ", " + q + "coreutils" + q + ", " + q + "cpio" + q + ",")
    out.append("    " + q + "diffutils" + q + ", " + q + "dnf" + q + ", " + q + "dnf-plugins-core" + q + ", " + q + "file" + q + ", " + q + "findutils" + q + ",")
    out.append("    " + q + "gawk" + q + ", " + q + "grep" + q + ", " + q + "gzip" + q + ", " + q + "make" + q + ", " + q + "patch" + q + ",")
    out.append("    " + q + "rpm-build" + q + ", " + q + "sed" + q + ", " + q + "tar" + q + ", " + q + "unzip" + q + ", " + q + "util-linux" + q + ",")
    out.append("    " + q + "which" + q + ", " + q + "xz" + q + ", " + q + "redhat-rpm-config" + q + ")")
    out.append("")
    out.append("config_opts[%sreleasever%s] = %s10%s" % (q, q, q, q))
    out.append("config_opts[%sdist%s] = %s.p10%s" % (q, q, q, q))
    out.append("")
    out.append("config_opts[%smacros%s] = {" % (q, q))
    out.append("    %s%%vendor%s: %sDarkCube Project%s," % (q, q, q, q))
    out.append("    %s%%distribution%s: %sDarkCube OS 10%s," % (q, q, q, q))
    out.append("    %s%%dist%s: %s.p10%s," % (q, q, q, q))
    out.append("    %s%%_vendor%s: %sdarkcube%s," % (q, q, q, q))
    out.append("    %s%%efi_vendor%s: %sdarkcube%s," % (q, q, q, q))
    out.append("    %s%%_topdir%s: %s/builddir/build%s," % (q, q, q, q))
    out.append("}")
    out.append("")
    out.append("config_opts[%suse_bootstrap%s] = False" % (q, q))
    out.append("config_opts[%suse_nspawn%s] = False" % (q, q))
    out.append("")
    out.append("config_opts[%sdnf.conf%s] = %s" % (q, q, q3))
    out.append("[main]")
    out.append("reposdir=/dev/null")
    out.append("keepcache=1")
    out.append("debuglevel=2")
    out.append("metadata_expire=1")
    out.append("gpgcheck=0")
    out.append("install_weak_deps=0")
    out.append("sslverify=0")
    out.append("best=0")
    out.append("assumeyes=1")
    out.append("")
    out.append(repos)
    out.append(q3)
    out.append("")
    return "\n".join(out)

def make_profile(base_urls=None, log=print):
    """Создаёт профиль mock для сборки DarkCube."""
    from .mockprofile import profile_text

    if not os.path.isdir(MOCK_DIR):
        try:
            os.makedirs(MOCK_DIR, exist_ok=True)
        except OSError as e:
            return {"ok": False, "error": str(e)}

    # наши локальные репозитории — если уже есть собранные пакеты
    local = []
    sr = store_root()
    for comp in ("BaseOS", "AppStream", "CRB", "HighAvailability", "NFV", "RT", "SAP", "SAPHANA", "devel", "extras"):
        d = os.path.join(sr, "trees", "rpm", "10", comp, "x86_64", "os")
        if os.path.isdir(d):
            local.append(("darkcube-" + comp.lower(), "file://" + d))

    cfg = profile_text(local_repos=local)

    try:
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            f.write(cfg)
    except OSError as e:
        return {"ok": False, "error": str(e)}

    log("профиль создан: " + PROFILE_PATH)
    return {"ok": True, "path": PROFILE_PATH, "repos": 3 + len(local)}

def remove_profile():
    try:
        os.unlink(PROFILE_PATH)
        return {"ok": True}
    except OSError as e:
        return {"ok": False, "error": str(e)}


def clean_chroots(log=print):
    total = 0
    for d in glob.glob("/var/lib/mock/" + PROFILE_NAME + "*"):
        try:
            size = sum(os.path.getsize(os.path.join(dp, f))
                       for dp, _ds, fs in os.walk(d) for f in fs)
            shutil.rmtree(d, ignore_errors=True)
            total += size
            log("удалён " + d)
        except OSError:
            pass
    return {"freed": total}


def disk_free():
    st = os.statvfs("/")
    return st.f_bavail * st.f_frsize

def chroot_ready():
    """Готов ли chroot к работе."""
    return os.path.isfile(os.path.join(CHROOT_DIR, "usr/bin/rpmbuild"))


def unpack_chroot(log=print):
    """Распаковывает готовый chroot из архива."""
    if not os.path.isfile(CHROOT_TAR):
        return {"ok": False, "error": "архив не найден: " + CHROOT_TAR}

    if chroot_ready():
        return {"ok": True, "already": True}

    log("распаковываю chroot из " + CHROOT_TAR)

    try:
        os.makedirs(CHROOT_DIR, exist_ok=True)
    except OSError as e:
        return {"ok": False, "error": str(e)}

    cmd = "zstd -dc " + CHROOT_TAR + " | tar -xpf - -C " + CHROOT_DIR
    try:
        p = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=1800)
        out = p.stdout.decode("utf-8", "replace")
        if p.returncode != 0:
            log(out[-1000:])
            return {"ok": False, "error": out[-300:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "таймаут распаковки"}
    except OSError as e:
        return {"ok": False, "error": str(e)}

    # готовим точки монтирования
    for d in ("proc", "sys", "dev", "dev/pts", "run", "tmp", "builddir"):
        try:
            os.makedirs(os.path.join(CHROOT_DIR, d), exist_ok=True)
        except OSError:
            pass

    ok = chroot_ready()
    log("chroot распакован: " + str(ok))
    return {"ok": ok}


def chroot_size():
    """Размер chroot в байтах."""
    total = 0
    for dp, _ds, fs in os.walk(CHROOT_DIR):
        for f in fs:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


def remove_chroot():
    """Удаляет chroot."""
    try:
        shutil.rmtree(CHROOT_DIR, ignore_errors=True)
        return {"ok": True}
    except OSError as e:
        return {"ok": False, "error": str(e)}

def pool_profiles(count=6, log=print):
    """Создаёт пул профилей mock для параллельной сборки.

    Возвращает список имён профилей: darkcube-10-x86_64-1 ... -N.
    Каждый профиль имеет свой root и свой кэш.
    """
    import re

    base_path = PROFILE_PATH
    if not os.path.isfile(base_path):
        res = make_profile(log=log)
        if not res.get("ok"):
            return []

    try:
        with open(base_path, "r", encoding="utf-8") as fh:
            base = fh.read()
    except OSError as e:
        log("не читается базовый профиль: " + str(e))
        return []

    names = []
    for i in range(1, count + 1):
        name = PROFILE_NAME + "-" + str(i)
        txt = base

        # меняем root
        txt = re.sub(r"config_opts\['root'\] = '[^']*'",
                     "config_opts['root'] = '" + name + "'", txt)

        # меняем resultdir (чтобы не пересекались)
        txt = re.sub(r"config_opts\['resultdir'\] = '[^']*'",
                     "config_opts['resultdir'] = '/home/user/PycharmProjects/DarkCube/storage/build/rpms'", txt)

        path = os.path.join(MOCK_DIR, name + ".cfg")
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(txt)
            names.append(name)
        except OSError as e:
            log("не записан " + path + ": " + str(e))

    if names:
        log("создано профилей пула: " + str(len(names)))
    return names


def pool_roots(count=None, ready_only=False):
    """Все root-каталоги chroot (базовый + пул).

    Возвращает пути вида /var/lib/mock/<name>/root.
    ready_only=True — только те, где распакован chroot (есть usr).
    """
    roots = []

    base = chroot_root()
    if os.path.isdir(base) and (not ready_only
                                or os.path.isdir(os.path.join(base, "usr"))):
        roots.append(base)

    import glob
    pattern = os.path.join("/var/lib/mock", PROFILE_NAME + "-*", "root")
    for p in sorted(glob.glob(pattern)):
        if not os.path.isdir(p):
            continue
        if ready_only and not os.path.isdir(os.path.join(p, "usr")):
            continue
        if p not in roots:
            roots.append(p)
    return roots


def pool_status(log=print):
    """Статус пула: какие профили есть, какие chroot готовы."""
    import glob

    profiles = sorted(glob.glob(os.path.join(MOCK_DIR,
                                             PROFILE_NAME + "-*.cfg")))
    res = []
    for p in profiles:
        name = os.path.basename(p)[:-4]
        chroot = os.path.join("/var/lib/mock", name, "root")
        ready = os.path.isdir(chroot)
        size = 0
        if ready:
            # берём из общего кеша sysinfo — иначе двойной du
            # на каждый вызов (страница пула дёргается часто)
            try:
                from build import sysinfo as _si
                size = _si._cached_chroot_size(name, chroot)
            except Exception:
                try:
                    import subprocess
                    r = subprocess.run(["du", "-sm", chroot],
                                       stdout=subprocess.PIPE,
                                       stderr=subprocess.DEVNULL,
                                       text=True, timeout=60)
                    if r.returncode == 0:
                        size = int(r.stdout.split()[0])
                except Exception:
                    pass
        res.append({
            "name": name,
            "profile": p,
            "chroot": chroot,
            "ready": ready,
            "size_mb": size,
        })
    return res


def pool_resize(count, log=print):
    """Приводит пул к нужному числу профилей.

    Создаёт недостающие, удаляет лишние (с chroot).
    """
    import glob
    import shutil

    count = max(1, min(16, int(count)))
    log("пул: целевой размер " + str(count))

    # создаём/обновляем профили
    names = pool_profiles(count=count, log=log)

    # удаляем лишние
    existing = sorted(glob.glob(os.path.join(MOCK_DIR,
                                             PROFILE_NAME + "-*.cfg")))
    removed = 0
    for p in existing:
        name = os.path.basename(p)[:-4]
        try:
            idx = int(name.rsplit("-", 1)[1])
        except (ValueError, IndexError):
            continue
        if idx > count:
            # удаляем chroot
            chroot_dir = os.path.join("/var/lib/mock", name)
            if os.path.isdir(chroot_dir):
                # размонтируем
                try:
                    with open("/proc/mounts", "r") as fh:
                        for line in fh:
                            parts = line.split()
                            if len(parts) >= 2 and chroot_dir in parts[1]:
                                import subprocess
                                subprocess.run(["umount", "-l", parts[1]],
                                               stdout=subprocess.DEVNULL,
                                               stderr=subprocess.DEVNULL,
                                               timeout=60)
                except OSError:
                    pass
                shutil.rmtree(chroot_dir, ignore_errors=True)
            # удаляем кэш
            cache = os.path.join("/var/cache/mock", name)
            if os.path.isdir(cache):
                shutil.rmtree(cache, ignore_errors=True)
            # удаляем профиль
            try:
                os.unlink(p)
            except OSError:
                pass
            removed += 1

    log("пул: создано " + str(len(names)) + ", удалено " + str(removed))
    return {"ok": True, "count": count, "created": names, "removed": removed}


def pool_clean(log=print):
    """Чистит chroot-каталоги пула (размонтирует и удаляет root)."""
    import glob
    import shutil

    freed = 0
    cleaned = 0

    for prof in glob.glob(os.path.join(MOCK_DIR, PROFILE_NAME + "-*.cfg")):
        name = os.path.basename(prof)[:-4]
        chroot_dir = os.path.join("/var/lib/mock", name)
        if not os.path.isdir(chroot_dir):
            continue

        # размонтируем
        try:
            with open("/proc/mounts", "r") as fh:
                mounts = [ln.split()[1] for ln in fh
                          if len(ln.split()) >= 2 and chroot_dir in ln.split()[1]]
        except OSError:
            mounts = []

        import subprocess
        for m in sorted(mounts, reverse=True):
            for flags in (["-l"], [], ["-f"]):
                try:
                    p = subprocess.run(["umount"] + flags + [m],
                                       stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, timeout=60)
                    if p.returncode == 0:
                        break
                except Exception:
                    pass

        # размер до удаления
        try:
            r = subprocess.run(["du", "-sm", chroot_dir],
                               stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL,
                               text=True, timeout=120)
            if r.returncode == 0:
                freed += int(r.stdout.split()[0])
        except Exception:
            pass

        shutil.rmtree(chroot_dir, ignore_errors=True)
        cleaned += 1

    log("пул: очищено " + str(cleaned) + " chroot, освобождено "
        + str(freed) + " МБ")
    return {"ok": True, "cleaned": cleaned, "freed_mb": freed}

def chroot_root(profile=None):
    """Путь к root указанного профиля."""
    return os.path.join("/var/lib/mock", profile or PROFILE_NAME, "root")


def chroot_ready_for(profile=None):
    """Готов ли chroot указанного профиля."""
    root = chroot_root(profile)
    return os.path.isdir(root) and os.path.isdir(os.path.join(root, "usr"))


def chroot_upgrade(profile=None, log=print, timeout=1800):
    """Приводит chroot к нашим пакетам (dnf -y upgrade через mock --shell)."""
    prof = profile or PROFILE_NAME
    cmd = ["mock", "-r", prof, "--shell"]
    env = dict(os.environ)
    env["LANG"] = "C.UTF-8"
    try:
        pr = subprocess.run(cmd, input="dnf -y --setopt=best=0 upgrade --allowerasing\nexit\n", stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "таймаут upgrade", "profile": prof}
    except OSError as e:
        return {"ok": False, "error": str(e), "profile": prof}
    out = pr.stdout or ""
    return {"ok": pr.returncode == 0, "profile": prof, "tail": out[-400:]}


def chroot_init(profile=None, log=print, timeout=3600):
    """Инициализирует chroot через mock --init.

    Идемпотентно: если chroot уже готов — ничего не делает.
    """
    prof = profile or PROFILE_NAME

    if chroot_ready_for(prof):
        try:
            chroot_upgrade(prof, log=log)
        except Exception as e:
            log("upgrade chroot: " + str(e))
        return {"ok": True, "already": True, "profile": prof}

    log("инициализация chroot: " + prof)

    cmd = ["mock", "-r", prof, "--init"]

    env = dict(os.environ)
    env["LANG"] = "C.UTF-8"

    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True,
                           timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "таймаут инициализации", "profile": prof}
    except OSError as e:
        return {"ok": False, "error": str(e), "profile": prof}

    out = p.stdout or ""
    for line in out.splitlines()[-6:]:
        log("  " + line.strip())

    if p.returncode != 0:
        return {"ok": False,
                "error": "mock --init код " + str(p.returncode),
                "profile": prof,
                "tail": out[-800:]}

    ok = chroot_ready_for(prof)
    log("chroot готов: " + prof if ok else "chroot не создан: " + prof)
    if ok:
        try:
            res = chroot_upgrade(prof, log=log)
            log("chroot upgrade: " + ("ok" if res.get("ok") else str(res.get("error"))))
        except Exception as e:
            log("chroot upgrade: " + str(e))
    return {"ok": ok, "profile": prof, "created": ok}
