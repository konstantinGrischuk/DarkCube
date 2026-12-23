Summary: Tracks runtime library calls from dynamically linked executables
Name: ltrace
Version: 0.7.91
Release: 53%{?dist}
URL: https://gitlab.com/cespedes/ltrace
License: GPLv2+

BuildRequires: elfutils-devel dejagnu
BuildRequires: libselinux-devel
BuildRequires: autoconf automake libtool
BuildRequires: gcc-c++
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Source: ltrace-%{version}.tar.bz2

Patch0: ltrace-0.7.91-arm.patch

Patch1: ltrace-0.7.91-account_execl.patch

Patch2: ltrace-0.7.91-x86_64-irelative.patch

Patch3: ltrace-0.7.91-s390-fetch-syscall.patch

Patch4: ltrace-0.7.91-s390-irelative.patch

Patch5: ltrace-0.7.91-ppc64-fork.patch

Patch6: ltrace-0.7.91-breakpoint-on_install.patch
Patch7: ltrace-0.7.91-ppc64-unprelink.patch

Patch8: ltrace-0.7.91-man.patch

Patch9: ltrace-0.7.91-cant_open.patch

Patch10: ltrace-0.7.91-aarch64.patch

Patch11: ltrace-0.7.2-e_machine.patch

Patch13: ltrace-0.7.91-ppc64le-support.patch
Patch14: ltrace-0.7.91-ppc64le-fixes.patch

Patch15: ltrace-0.7.91-parser-ws_after_id.patch

Patch16: ltrace-0.7.91-ppc-bias.patch

Patch17: ltrace-0.7.91-x86-plt_map.patch
Patch18: ltrace-0.7.91-x86-unused_label.patch

Patch19: ltrace-0.7.91-unwind-elfutils.patch

Patch20: ltrace-0.7.91-multithread-no-f-1.patch
Patch21: ltrace-0.7.91-multithread-no-f-2.patch

Patch22: ltrace-0.7.91-testsuite-includes.patch
Patch23: ltrace-0.7.91-testsuite-includes-2.patch

Patch24: ltrace-0.7.91-ppc64le-configure.patch

Patch25: ltrace-rh1307754.patch

Patch26: ltrace-0.7.91-tautology.patch

Patch27: ltrace-rh1423913.patch

Patch28: ltrace-0.7.91-aarch64-params.patch

Patch29: ltrace-0.7.91-null.patch

Patch30: ltrace-0.7.91-cet.patch

Patch31: ltrace-0.7.91-aarch64-headers.patch
Patch32: ltrace-rh1225568.patch

Patch33: ltrace-0.7.91-testsuite-system_call_params.patch

Patch34: ltrace-0.7.91-XDG_CONFIG_DIRS.patch

Patch35: ltrace-0.7.91-rh1799619.patch

Patch36: ltrace-0.7.91-ppc64le-scv.patch

Patch37: ltrace-0.7.91-W-use-after-free.patch

Patch38: ltrace-darkcube68373.patch

Patch1001: 0001-riscv64-add-initial-riscv64-support.patch

%description
Ltrace is a debugging program which runs a specified command until the
command exits.  While the command is executing, ltrace intercepts and
records both the dynamic library calls called by the executed process
and the signals received by the executed process.  Ltrace can also
intercept and print system calls executed by the process.

You should install ltrace if you need a sysadmin tool for tracking the
execution of processes.

%prep
%setup -q -n %{name}-%{version}
%patch0 -p1
%patch1 -p1
%patch2 -p1
%patch3 -p1
%patch4 -p1
%patch5 -p1
%patch6 -p1
%patch7 -p1
%patch8 -p1
%patch9 -p1
%patch10 -p1
%patch11 -p1
%patch13 -p1
%patch14 -p1
%patch15 -p1
%patch16 -p1
%patch17 -p1
%patch18 -p1
%patch19 -p1
%patch20 -p1
%patch21 -p1
%patch22 -p1
%patch23 -p1
%patch24 -p1
%patch25 -p1
%patch26 -p1
%patch27 -p1
%patch28 -p1
%patch29 -p1
%patch30 -p1
%patch31 -p1
%patch32 -p1
%patch33 -p1
%patch34 -p1
%patch35 -p1
%patch36 -p1
%patch37 -p1
%patch38 -p1

%patch1001 -p1 -b .0001-riscv64-add-initial-riscv64-support

%build
autoreconf -i
%configure --docdir=%{?_pkgdocdir}%{!?_pkgdocdir:%{_docdir}/%{name}-%{version}}
%make_build

%install
%make_install bindir=%{_bindir}

%check
echo ====================TESTING=========================
%ifnarch ppc64le
timeout 180 make check ||:
%endif
echo ====================TESTING END=====================

%files
%doc NEWS COPYING CREDITS INSTALL README TODO
%{_bindir}/ltrace
%{_mandir}/man1/ltrace.1*
%{_mandir}/man5/ltrace.conf.5*
%{_datadir}/ltrace
