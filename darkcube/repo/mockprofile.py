# -*- coding: utf-8 -*-
"""Генерация профиля mock для сборки DarkCube."""
import os

PROFILE_NAME = "darkcube-10-x86_64"
MOCK_DIR = "/etc/mock"
PROFILE_PATH = os.path.join(MOCK_DIR, PROFILE_NAME + ".cfg")


def profile_text(local_repos=None):
    """Собирает текст профиля mock.

    local_repos — список (id, url) наших собранных пакетов.
    """
    if local_repos is None:
        local_repos = []

    q = chr(39)
    q3 = q * 3
    out = []

    out.append("# DarkCube OS 10 — профиль сборки mock")
    out.append("# Создан панелью DarkCube")
    out.append("")
    out.append("config_opts[%sroot%s] = %s%s%s"
               % (q, q, q, PROFILE_NAME, q))
    out.append("config_opts[%starget_arch%s] = %sx86_64%s" % (q, q, q, q))
    out.append("config_opts[%slegal_host_arches%s] = (%sx86_64%s,)"
               % (q, q, q, q))
    out.append("config_opts[%sreleasever%s] = %s10%s" % (q, q, q, q))
    out.append("config_opts[%spackage_manager%s] = %sdnf%s" % (q, q, q, q))
    out.append("config_opts[%sdist%s] = %s.p10.darkcube.1%s" % (q, q, q, q))
    out.append("")

    # chroot не удалять при ошибке — иначе теряем распакованное
    out.append("config_opts[%scleanup_on_success%s] = False" % (q, q))
    out.append("config_opts[%scleanup_on_failure%s] = False" % (q, q))
    out.append("config_opts[%suse_bootstrap%s] = False" % (q, q))
    out.append("config_opts[%suse_nspawn%s] = False" % (q, q))

    # ── ОТКЛЮЧАЕМ yum_cache ────────────────────────────────────
    # Плагин yum_cache монтирует <chroot>/var/cache/dnf и
    # /var/cache/yum с хост-ФС как bind-mount и НЕ снимает их
    # при clean(). mock 6.9 падает:
    #   OSError: [Errno 16] Device or resource busy:
    #     /var/lib/mock/<profile>/root/var/cache/dnf
    # Это валило ~38 пакетов (dotnet, SDL2, uid_wrapper, ceph...).
    # Без плагина кеш остаётся внутри chroot — чуть медленнее,
    # зато без падений.
    out.append("config_opts[%splugin_conf%s][%syum_cache_enable%s] = False"
               % (q, q, q, q))
    # сеть и DNS внутри chroot — иначе dnf не видит AlmaLinux-репо
    # ("Could not resolve host: mirrors.almalinux.org")
    out.append("config_opts[%senable_network%s] = True" % (q, q))
    out.append("config_opts[%suse_host_resolv%s] = True" % (q, q))
    out.append("config_opts[%suse_host_etc_hosts%s] = True" % (q, q))
    # ВАЖНО: mock копирует resolv.conf только если BOTH
    # use_host_resolv AND rpmbuild_networking (buildroot.py:516)
    out.append("config_opts[%srpmbuild_networking%s] = True" % (q, q))
    out.append("config_opts[%sresultdir%s] = %s"
               % (q, q, q + "/home/user/PycharmProjects/DarkCube/storage/build/rpms" + q))
    out.append("")

    # набор инструментов сборки
    out.append("config_opts[%schroot_setup_cmd%s] = (" % (q, q))
    out.append("    " + q + "install" + q + ", " + q + "bash" + q + ", " + q + "bzip2" + q + ", " + q + "coreutils" + q + ",")
    out.append("    " + q + "cpio" + q + ", " + q + "diffutils" + q + ", " + q + "dnf" + q + ", " + q + "file" + q + ",")
    out.append("    " + q + "findutils" + q + ", " + q + "gawk" + q + ", " + q + "grep" + q + ", " + q + "gzip" + q + ",")
    out.append("    " + q + "make" + q + ", " + q + "patch" + q + ", " + q + "patchutils" + q + ", " + q + "sed" + q + ",")
    out.append("    " + q + "tar" + q + ", " + q + "unzip" + q + ", " + q + "util-linux" + q + ", " + q + "which" + q + ",")
    out.append("    " + q + "xz" + q + ", " + q + "gcc" + q + ", " + q + "gcc-c++" + q + ", " + q + "bison" + q + ",")
    out.append("    " + q + "flex" + q + ", " + q + "m4" + q + ", " + q + "autoconf" + q + ", " + q + "automake" + q + ",")
    out.append("    " + q + "libtool" + q + ", " + q + "pkgconf" + q + ", " + q + "rpm-build" + q + ", " + q + "rpm-devel" + q + ",")
    out.append("    " + q + "rpm-build-libs" + q + ", " + q + "git-core" + q + ", " + q + "dnf-plugins-core" + q + ",")
    out.append("    " + q + "glibc-devel" + q + ", " + q + "perl" + q + ", " + q + "python3" + q + ", " + q + "dos2unix" + q + ")")

    # БЕЗ --allowerasing: dnf не должен удалять rpm-build
    out.append("config_opts[%sdnf4_common_opts%s] = [" % (q, q))
    out.append("    %s--setopt=deltarpm=False%s," % (q, q))
    out.append("    %s--setopt=allow_vendor_change=yes%s," % (q, q))
    out.append("    %s--setopt=protected_packages="
               "rpm,rpm-build,rpm-libs,rpm-build-libs,"
               "rpm-devel,rpm-sequoia%s," % (q, q))
    out.append("]")
    out.append("config_opts[%sdnf5_common_opts%s] = "
               % (q, q) + "config_opts[%sdnf4_common_opts%s]" % (q, q))
    out.append("")

    # переменные окружения chroot
    out.append("config_opts[%senvironment%s] = {" % (q, q))
    out.append("    %sFORCE_UNSAFE_CONFIGURE%s: %s1%s," % (q, q, q, q))
    out.append("}")
    out.append("")

    # макросы rpmbuild — ВАЖНО: путь /builddir/build
    out.append("config_opts[%smacros%s] = {" % (q, q))
    # 10 потоков сборки (make -j10) — по просьбе: 1 воркер, 10 потоков
    out.append("    %s%%_smp_mflags%s: %s-j10%s," % (q, q, q, q))
    out.append("    %s%%_smp_build_ncpus%s: %s10%s," % (q, q, q, q))
    out.append("    %s%%_topdir%s: %s/builddir/build%s," % (q, q, q, q))
    out.append("    %s%%_builddir%s: %s/builddir/build/BUILD%s,"
               % (q, q, q, q))
    out.append("    %s%%_specdir%s: %s/builddir/build/SPECS%s,"
               % (q, q, q, q))
    out.append("    %s%%_sourcedir%s: %s/builddir/build/SOURCES%s,"
               % (q, q, q, q))
    out.append("    %s%%_srcrpmdir%s: %s/builddir/build/SRPMS%s,"
               % (q, q, q, q))
    out.append("    %s%%_rpmdir%s: %s/builddir/build/RPMS%s,"
               % (q, q, q, q))
    out.append("    %s%%_buildrootdir%s: %s/builddir/build/BUILDROOT%s,"
               % (q, q, q, q))
    out.append("    %s%%vendor%s: %sDarkCube Project%s," % (q, q, q, q))
    out.append("    %s%%packager%s: %sDarkCube Packaging Team "
               "<packaging@darkcube.ru>%s," % (q, q, q, q))
    out.append("    %s%%disturl%s: %shttps://repo.darkcube.ru/darkcube%s,"
               % (q, q, q, q))
    out.append("    %s%%bugurl%s: %shttps://bugzilla.darkcube.ru%s,"
               % (q, q, q, q))
    out.append("    %s%%distribution%s: %sDarkCube OS 10%s,"
               % (q, q, q, q))
    out.append("    %s%%_vendor%s: %sdarkcube%s," % (q, q, q, q))
    out.append("    %s%%efi_vendor%s: %sdarkcube%s," % (q, q, q, q))
    out.append("    %s%%dist%s: %s.p10.darkcube.1%s," % (q, q, q, q))
    out.append("    %s%%distcore%s: %s.p10.darkcube.1%s," % (q, q, q, q))
    out.append("    %s%%dist_name%s: %sDarkCube%s," % (q, q, q, q))
    out.append("    %s%%dist_vendor%s: %sDarkCube Project%s,"
               % (q, q, q, q))
    out.append("    %s%%darkcube%s: %s1%s," % (q, q, q, q))
    out.append("    %s%%p10%s: %s1%s," % (q, q, q, q))
    out.append("}")
    out.append("")

    # конфигурация dnf внутри chroot
    out.append("config_opts[%sdnf.conf%s] = %s" % (q, q, q3))
    out.append("[main]")
    out.append("keepcache=1")
    out.append("debuglevel=2")
    out.append("reposdir=/dev/null")
    out.append("retries=20")
    out.append("obsoletes=1")
    out.append("gpgcheck=0")
    out.append("localpkg_gpgcheck=0")
    out.append("repo_gpgcheck=0")
    out.append("sslverify=0")
    out.append("assumeyes=1")
    out.append("install_weak_deps=0")
    out.append("metadata_expire=0")
    out.append("timeout=300")
    out.append("minrate=100")
    out.append("skip_if_unavailable=1")
    out.append("best=0")
    out.append("")

    # наши собранные пакеты — высший приоритет
    # пустые репозитории (без repodata) ОТКЛЮЧАЕМ:
    # иначе dnf падает с "Unable to find a match"
    for rid, url in local_repos:
        # проверяем есть ли repodata
        path = url.replace("file://", "")
        has_repo = os.path.isfile(
            os.path.join(path, "repodata", "repomd.xml"))

        out.append("[" + rid + "]")
        out.append("name=DarkCube " + rid)
        out.append("baseurl=" + url)
        out.append("enabled=" + ("1" if has_repo else "0"))
        out.append("gpgcheck=0")
        out.append("priority=1" if has_repo else "priority=99")
        out.append("metadata_expire=0")
        out.append("skip_if_unavailable=1")
        out.append("")

    # upstream AlmaLinux — для инструментов сборки
    for name, repo_id in (("BaseOS", "baseos"),
                          ("AppStream", "appstream"),
                          ("CRB", "crb")):
        out.append("[alma-" + repo_id + "]")
        out.append("name=AlmaLinux " + name)
        out.append("mirrorlist=https://mirrors.almalinux.org/"
                   + "mirrorlist/$releasever/" + repo_id)
        out.append("enabled=1")
        out.append("gpgcheck=0")
        out.append("priority=20")
        out.append("skip_if_unavailable=1")
        out.append("")

    out.append(q3)
    out.append("")

    return "\n".join(out)