%define with_systemd        %{?_without_systemd:        0} %{?!_without_systemd:        1}

%define with_fedfs           %{?_without_fedfs:         0} %{?!_without_fedfs: 1}

Summary: A tool for automatically mounting and unmounting filesystems
Name: autofs
Version: 5.1.9
Release: 15%{?dist}
Epoch: 1
License: GPL-2.0-or-later
Source: https://www.kernel.org/pub/linux/daemons/autofs/v5/autofs-%{version}.tar.gz
Patch0: autofs-5.1.9-update-configure.patch
Patch1: autofs-5.1.9-fix-ldap_parse_page_control-check.patch
Patch2: autofs-5.1.9-fix-crash-in-make_options_string.patch
Patch3: autofs-5.1.9-Fix-incompatible-function-pointer-types-in-cyrus-sasl-module.patch
Patch4: autofs-5.1.9-fix-always-recreate-credential-cache.patch
Patch5: autofs-5.1.9-fix-get-parent-multi-mount-check-in-try_remount.patch
Patch6: autofs-5.1.9-fix-deadlock-in-remount.patch
Patch7: autofs-5.1.9-fix-amd-external-mount-error-handling.patch
Patch8: autofs-5.1.9-fix-amd-external-mount-mount-handling.patch
Patch9: autofs-5.1.9-dont-free-ext-mount-if-mounted.patch
Patch10: autofs-5.1.9-refactor-amd-function-do_program_mount.patch
Patch11: autofs-5.1.9-refactor-amd-function-umount_amd_ext_mount.patch
Patch12: autofs-5.1.9-add-flags-argument-to-amd-do_program_mount.patch
Patch13: autofs-5.1.9-fix-amd-cache-options-not-copied.patch
Patch14: autofs-5.1.9-seperate-amd-mount-and-entry-flags.patch
Patch15: autofs-5.1.9-make-ioctl-ops-timeout-handle-per-dentry-expire.patch
Patch16: autofs-5.1.9-refactor-amd-mount-options-handling.patch
Patch17: autofs-5.1.9-add-some-unimplemented-amd-map-options.patch

Patch20: autofs-5.1.9-fix-submount-shutdown-race.patch
Patch21: autofs-5.1.9-fix-deadlock-in-master_notify_submount.patch
Patch22: autofs-5.1.9-fix-lock-ordering-deadlock-in-expire_cleanup.patch

Patch30: autofs-5.1.9-fix-handling-of-ignored-offsets.patch
Patch31: autofs-5.1.9-fix-invalidated-map-entry-handling-in-hosts-module.patch

Patch40: autofs-5.1.9-fix-lookup-search-type-in-umount_subtree_mounts.patch
Patch41: autofs-5.1.9-fix-remount_active_mount-not-remounting-symlinks.patch
Patch42: autofs-5.1.9-log-when-setting-amd-per-mount-timeout.patch
Patch43: autofs-5.1.9-update-per-mount-expire-timeout-on-readmap.patch
Patch44: autofs-5.1.7-clear-per-mount-timeout-if-not-set.patch
Patch45: autofs-5.1.9-fix-incorrect-flags-update-in-update_with_defaults.patch
Patch46: autofs-5.1.9-skip-expire-check-for-amd-nounmount-mounts.patch

Patch47: autofs-5.1.9-Fix-masks-in-parse_sub.c-so-that-hosts-are-correctly-matched.patch

%if %{with_systemd}
BuildRequires: systemd-units
BuildRequires: systemd-devel
%endif
BuildRequires: gcc
BuildRequires: autoconf, openldap-devel, bison, flex, libxml2-devel
BuildRequires: cyrus-sasl-devel, openssl-devel module-init-tools util-linux
BuildRequires: e2fsprogs libtirpc-devel libsss_autofs
BuildRequires: pkgconfig krb5-devel
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Conflicts: cyrus-sasl-lib < 2.1.23-9
Requires: bash coreutils sed gawk grep module-init-tools /bin/ps
%if %{with_systemd}
Requires(post): systemd-sysv
Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units
%else
Requires(post): /sbin/chkconfig
Requires(preun): /sbin/service
Requires(postun): /sbin/service
Requires(postun): /sbin/chkconfig
%endif
Summary(de): autofs daemon 
Summary(fr): démon autofs
Summary(tr): autofs sunucu süreci
Summary(sv): autofs-daemon

%description
autofs is a daemon which automatically mounts filesystems when you use
them, and unmounts them later when you are not using them.  This can
include network filesystems, CD-ROMs, floppies, and so forth.

%description -l de
autofs ist ein Dämon, der Dateisysteme automatisch montiert, wenn sie 
benutzt werden, und sie später bei Nichtbenutzung wieder demontiert. 
Dies kann Netz-Dateisysteme, CD-ROMs, Disketten und ähnliches einschließen. 

%description -l fr
autofs est un démon qui monte automatiquement les systèmes de fichiers
lorsqu'on les utilise et les démonte lorsqu'on ne les utilise plus. Cela
inclus les systèmes de fichiers réseau, les CD-ROMs, les disquettes, etc.

%description -l tr
autofs, kullanýlan dosya sistemlerini gerek olunca kendiliðinden baðlar
ve kullanýmlarý sona erince yine kendiliðinden çözer. Bu iþlem, að dosya
sistemleri, CD-ROM'lar ve disketler üzerinde yapýlabilir.

%description -l sv
autofs är en daemon som mountar filsystem när de använda, och senare
unmountar dem när de har varit oanvända en bestämd tid.  Detta kan
inkludera nätfilsystem, CD-ROM, floppydiskar, och så vidare.

%prep
%autosetup -p1 -n %{name}-%{version}
echo %{version}-%{release} > .version
%if %{with_systemd}
  %define unitdir %{?_unitdir:/usr/lib/systemd/system}
  %define systemd_configure_arg --with-systemd
%endif
%if %{with_fedfs}
  %define fedfs_configure_arg --enable-fedfs
%endif

%build
autoreconf -iv
LDFLAGS=-Wl,-z,now
%configure \
	--disable-mount-locking \
	--enable-ignore-busy \
	--enable-force-shutdown \
	--without-hesiod \
	--with-libtirpc \
	%{?systemd_configure_arg:} \
	%{?fedfs_configure_arg:}

make initdir=%{_initrddir} DONTSTRIP=1

%install
%if %{with_systemd}
install -d -m 755 $RPM_BUILD_ROOT%{unitdir}
%else
mkdir -p -m755 $RPM_BUILD_ROOT%{_initrddir}
%endif
mkdir -p -m755 $RPM_BUILD_ROOT%{_sbindir}
mkdir -p -m755 $RPM_BUILD_ROOT%{_libdir}/autofs
mkdir -p -m755 $RPM_BUILD_ROOT%{_mandir}/{man5,man8}
mkdir -p -m755 $RPM_BUILD_ROOT/etc/sysconfig
mkdir -p -m755 $RPM_BUILD_ROOT/etc/auto.master.d

make install mandir=%{_mandir} initdir=%{_initrddir} systemddir=%{unitdir} INSTALLROOT=$RPM_BUILD_ROOT
echo make -C redhat
make -C redhat
install -m 755 -d $RPM_BUILD_ROOT/misc
%if %{with_systemd}
find $RPM_BUILD_ROOT -type f -name autofs.service -exec rm -f {} \;
install -m 644 redhat/autofs.service $RPM_BUILD_ROOT%{unitdir}/autofs.service
%define init_file_name %{unitdir}/autofs.service
%else
install -m 755 redhat/autofs.init $RPM_BUILD_ROOT%{_initrddir}/autofs
%define init_file_name /etc/rc.d/init.d/autofs
%endif
install -m 644 redhat/autofs.conf $RPM_BUILD_ROOT/etc/autofs.conf
install -m 644 redhat/autofs.sysconfig $RPM_BUILD_ROOT/etc/sysconfig/autofs

install -m 644 samples/auto.master $RPM_BUILD_ROOT/etc/auto.master
install -m 644 samples/auto.misc $RPM_BUILD_ROOT/etc/auto.misc
install -m 755 samples/auto.net $RPM_BUILD_ROOT/etc/auto.net
install -m 755 samples/auto.smb $RPM_BUILD_ROOT/etc/auto.smb
install -m 600 samples/autofs_ldap_auth.conf $RPM_BUILD_ROOT/etc/autofs_ldap_auth.conf

%post
%if %{with_systemd}
%systemd_post %{name}.service
%else
if [ $1 -eq 1 ]; then
	%{_sbindir}/sbin/chkconfig --add autofs
fi
%endif

%preun
%if %{with_systemd}
%systemd_preun %{name}.service
%else
if [ $1 -eq 0 ] ; then
    %{_sbindir}/service autofs stop > /dev/null 2>&1 || :
    %{_sbindir}/chkconfig --del autofs
fi
%endif

%postun
%if %{with_systemd}
%systemd_postun_with_restart %{name}.service
%else
if [ $1 -ge 1 ] ; then
    %{_sbindir}/sbin/service autofs condrestart > /dev/null 2>&1 || :
fi
%endif

%triggerun -- %{name} < 5.0.6-5
%{_bindir}/systemd-sysv-convert --save %{name} >/dev/null 2>&1 ||:

%{_sbindir}/chkconfig --del %{name} >/dev/null 2>&1 || :
%{_bindir}/systemctl try-restart %{name}.service >/dev/null 2>&1 || :

%files
%doc CREDITS INSTALL COPY* README* samples/ldap* samples/autofs.schema
%config %{init_file_name}
%config(noreplace,missingok) /etc/auto.master
%config(noreplace) /etc/autofs.conf
%config(noreplace,missingok) /etc/auto.misc
%config(noreplace,missingok) /etc/auto.net
%config(noreplace,missingok) /etc/auto.smb
%config(noreplace) /etc/sysconfig/autofs
%config(noreplace) /etc/autofs_ldap_auth.conf
%{_sbindir}/automount
%if %{with_fedfs}
%{_sbindir}/mount.fedfs
%{_sbindir}/fedfs-map-nfs4
%endif
%{_libdir}/libautofs.so
%{_libdir}/autofs/
%{_mandir}/*/*
%dir /etc/auto.master.d
