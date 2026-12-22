%bcond_without pam

Summary:    Job spooling tools
Name:       at
Version:    3.2.5
Release:    14%{?dist}
License:    GPL-3.0-or-later AND GPL-2.0-or-later AND ISC
URL:        http://ftp.debian.org/debian/pool/main/a/at

Source:     http://software.calhariz.com/at/at_%{version}.orig.tar.gz
Source1:    pam_atd
Source2:    at-tmpfiles.conf
Source3:    atd.sysconf
Source5:    atd.systemd

Patch:      at-aarch64.patch
Patch:      at-3.2.5-make.patch
Patch:      at-3.2.5-pam.patch
Patch:      at-3.1.14-opt_V.patch
Patch:      at-3.2.2-shell.patch
Patch:      at-3.2.5-nitpicks.patch
Patch:      at-3.1.14-fix_no_export.patch
Patch:      at-3.2.5-mailwithhostname.patch
Patch:      at-3.2.5-aborted-jobs.patch
Patch:      at-3.2.5-noabort.patch
Patch:      at-3.1.16-fclose-error.patch
Patch:      at-3.1.16-clear-nonjobs.patch
Patch:      at-3.2.2-lock-locks.patch
Patch:      at-3.1.23-document-n.patch
Patch:      at-3.1.20-log-jobs.patch
Patch:      at-3.2.5-address-issues-from-static-analyzer.patch
Patch:      at-3.2.5-past-date.patch

BuildRequires: gcc
BuildRequires: flex flex-static bison autoconf
BuildRequires: libselinux-devel >= 1.27.9
BuildRequires: perl(Test::Harness)
BuildRequires: perl(Test::More)
BuildRequires: systemd-rpm-macros

%if %{with pam}
BuildRequires: pam-devel
%endif
Conflicts: crontabs <= 1.5
BuildRequires: smtpdaemon
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units

Obsoletes: at-sysvinit < 3.1.16-1

%description
At and batch read commands from standard input or from a specified
file. At allows you to specify that a command will be run at a
particular time. Batch will execute commands when the system load
levels drop to a particular level. Both commands use user's shell.

You should install the at package if you need a utility for
time-oriented job control. Note: If it is a recurring job that will
need to be repeated at the same time every day/week, etc. you should
use crontab instead.

%prep
%autosetup -N
cp %{SOURCE1} .
%autopatch -p1

%build
rm -f lex.yy.* y.tab.*

%configure --with-atspool=%{_localstatedir}/spool/at/spool \
    --with-jobdir=%{_localstatedir}/spool/at \
    --with-daemon_username=root  \
    --with-daemon_groupname=root \
    --with-selinux \
    %{?with_pam:--with-pam}

make

%install
make install \
    DAEMON_USERNAME=`id -nu` \
    DAEMON_GROUPNAME=`id -ng` \
    DESTDIR=%{buildroot} \
    sbindir=%{_prefix}/sbin \
    bindir=%{_bindir} \
    datadir=%{_datadir} \
    prefix=%{_prefix} \
    exec_prefix=%{_prefix} \
    docdir=%{_prefix}/doc \
    mandir=%{_mandir} \
    etcdir=%{_sysconfdir} \
    ATJOB_DIR=%{_localstatedir}/spool/at \
    ATSPOOL_DIR=%{_localstatedir}/spool/at/spool \
    INSTALL_ROOT_USER=`id -nu` \
    INSTALL_ROOT_GROUP=`id -nu`;

echo > %{buildroot}%{_sysconfdir}/at.deny
mkdir docs
cp  %{buildroot}%{_prefix}/doc/at/* docs/

mkdir -p %{buildroot}%{_sysconfdir}/pam.d
install -m 644 %{SOURCE1} %{buildroot}%{_sysconfdir}/pam.d/atd

mkdir -p %{buildroot}/etc/sysconfig
install -m 644 %{SOURCE3} %{buildroot}/etc/sysconfig/atd

mkdir -p %{buildroot}/%{_unitdir}/
install -m 644 %{SOURCE5} %{buildroot}/%{_unitdir}/atd.service

mkdir -p %{buildroot}%{_tmpfilesdir}
install -m 644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/at.conf

rm -r  %{buildroot}%{_prefix}/doc
rm -f %{buildroot}%{_localstatedir}/spool/at/.SEQ

%check
make test

%post
%systemd_post atd.service

%tmpfiles_create at.conf

%preun
%systemd_preun atd.service

%postun
%systemd_postun_with_restart atd.service

%triggerun -- at < 3.1.12-6
/usr/bin/systemd-sysv-convert --save atd

/bin/systemctl enable atd.service >/dev/null 2>&1

/sbin/chkconfig --del atd >/dev/null 2>&1 || :
/bin/systemctl try-restart atd.service >/dev/null 2>&1 || :
/bin/systemctl daemon-reload >/dev/null 2>&1 || :

%files
%license Copyright COPYING
%doc README timespec ChangeLog
%attr(0644,root,root)       %config(noreplace) %{_sysconfdir}/at.deny
%attr(0644,root,root)       %config(noreplace) %{_sysconfdir}/sysconfig/atd
%attr(0644,root,root)       %config(noreplace) %{_sysconfdir}/pam.d/atd
%attr(0700,root,root)       %dir %{_localstatedir}/spool/at
%attr(0700,root,root)       %dir %{_localstatedir}/spool/at/spool
%{_tmpfilesdir}/at.conf
%{_sbindir}/atrun
%attr(0755,root,root)       %{_sbindir}/atd
%{_mandir}/man*/*
%{_bindir}/batch
%{_bindir}/atrm
%{_bindir}/atq
%attr(4755,root,root)       %{_bindir}/at
%{_datadir}/at/
%attr(0644,root,root)       /%{_unitdir}/atd.service
