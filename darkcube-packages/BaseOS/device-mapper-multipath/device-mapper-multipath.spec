Name:    device-mapper-multipath
Version: 0.9.9
Release: 19%{?dist}
Summary: Tools to manage multipath devices using device-mapper
License: GPLv2
URL:     http://christophe.varoqui.free.fr/

Source0: multipath-tools-0.9.9.tgz
Source1: multipath.conf
Patch0001: 0001-multipathd-fix-flush-check-in-flush_map.patch
Patch0002: 0002-RH-fixup-udev-rules-for-darkcube.patch
Patch0003: 0003-RH-Remove-the-property-blacklist-exception-builtin.patch
Patch0004: 0004-RH-don-t-start-without-a-config-file.patch
Patch0005: 0005-RH-Fix-nvme-function-missing-argument.patch
Patch0006: 0006-RH-use-rpm-optflags-if-present.patch
Patch0007: 0007-RH-add-mpathconf.patch
Patch0008: 0008-RH-add-wwids-from-kernel-cmdline-mpath.wwids-with-A.patch
Patch0009: 0009-RH-reset-default-find_mutipaths-value-to-off.patch
Patch0010: 0010-RH-attempt-to-get-ANA-info-via-sysfs-first.patch
Patch0011: 0011-RH-make-parse_vpd_pg83-match-scsi_id-output.patch
Patch0012: 0012-RH-add-scsi-device-handlers-to-modules-load.d.patch
Patch0013: 0013-RH-compile-with-libreadline-support.patch
Patch0014: 0014-RH-Add-mpathcleanup.patch
Patch0015: 0015-libmultipath-fix-ontap-prioritizer-snprintf-limits.patch
Patch0016: 0016-multipathd-checker-port_state-before-setting-it.patch
Patch0017: 0017-libmultipath-foreign-fix-memory-leak-in-nvme-foreign.patch
Patch0018: 0018-multipath-tools-move-DEFAULT_SOCKET-definition-into-.patch
Patch0019: 0019-multipath-tools-add-helper-mpath_fill_sockaddr__.patch
Patch0020: 0020-libmpathutil-add-support-for-Unix-pathname-sockets.patch
Patch0021: 0021-libmpathutil-move-systemd_listen_fds-support-into-mu.patch
Patch0022: 0022-multipathd-make-uxsock_listen-take-a-pointer-to-fd.patch
Patch0023: 0023-multipathd-allow-receiving-two-socket-fds-from-syste.patch
Patch0024: 0024-multipathd-listen-on-pathname-and-abstract-socket-by.patch
Patch0025: 0025-libmpathcmd-try-both-abstract-and-pathname-sockets.patch
Patch0026: 0026-libmpathcmd-honor-MULTIPATH_SOCKET_NAME-environment-.patch
Patch0027: 0027-multipathd-honor-MULTIPATH_SOCKET_NAME-environment-v.patch
Patch0028: 0028-multipath-clean-up-find_multipaths-documentation.patch
Patch0029: 0029-multipathd-Add-multipathd-man-page-section-about-soc.patch
Patch0030: 0030-multipathd-monitor-new-multipath-dev-even-if-we-can-.patch
Patch0031: 0031-libmultipath-add-helper-function-check_path_wwid_cha.patch
Patch0032: 0032-multipathd-re-add-paths-skipped-because-they-were-of.patch
Patch0033: 0033-multipath-tools-add-HPE-MSA-Gen7-2070-2072-to-hwtabl.patch
Patch0034: 0034-libmultipath-fix-crash-in-print_foreign_topology.patch
Patch0035: 0035-libmpathpersist-fix-memory-leak-in-mpath_prout_rel.patch
Patch0036: 0036-libmpathpersist-retry-commands-on-other-paths-in-mpa.patch
Patch0037: 0037-libmpathpersist-check-released-key-against-the-reser.patch
Patch0038: 0038-multipathd-remove-thread-from-mpath_pr_event_handle.patch
Patch0039: 0039-libmpathpersist-remove-uneeded-wrapper-function.patch
Patch0040: 0040-libmpathpersist-reduce-log-level-for-persistent-rese.patch
Patch0041: 0041-libmpathpersist-remove-pointless-update_map_pr-ret-v.patch
Patch0042: 0042-multipathd-use-update_map_pr-in-mpath_pr_event_handl.patch
Patch0043: 0043-libmpathpersist-limit-changing-prflag-in-update_map_.patch
Patch0044: 0044-multipathd-Don-t-call-update_map_pr-unnecessarily.patch
Patch0045: 0045-libmpathpersist-remove-useless-function-send_prout_a.patch
Patch0046: 0046-libmpathpersist-redesign-failed-release-workaround.patch
Patch0047: 0047-libmpathpersist-fail-the-release-if-all-threads-fail.patch
Patch0048: 0048-libmpathpersist-Handle-changing-key-corner-case.patch
Patch0049: 0049-libmpathpersist-Handle-REGISTER-AND-IGNORE-changing-.patch
Patch0050: 0050-libmultipath-rename-prflag_value-enums.patch
Patch0051: 0051-libmpathpersist-use-a-switch-statement-for-prout-com.patch
Patch0052: 0052-libmpathpersist-Add-safety-check-for-preempting-on-k.patch
Patch0053: 0053-libmpathpersist-remove-update_map_pr-code-for-NULL-p.patch
Patch0054: 0054-libmpathpersist-move-update_map_pr-to-multipathd.patch
Patch0055: 0055-multipathd-clean-up-update_map_pr-and-mpath_pr_event.patch
Patch0056: 0056-libmpathpersist-clean-up-duplicate-function-declarat.patch
Patch0057: 0057-multipathd-wrap-setting-and-unsetting-prflag.patch
Patch0058: 0058-multipathd-unregister-PR-key-when-path-is-restored-i.patch
Patch0059: 0059-libmpathpersist-Fix-up-reservation_key-checking.patch
Patch0060: 0060-libmpathpersist-change-how-reservation-conflicts-are.patch
Patch0061: 0061-libmpathpersist-Clear-prkey-in-multipathd-before-unr.patch
Patch0062: 0062-libmpathpersist-only-clear-the-key-if-we-are-using-t.patch
Patch0063: 0063-libmpathpersist-Restore-old-reservation-key-on-failu.patch
Patch0064: 0064-libmpathpersist-update-reservation-key-before-checki.patch
Patch0065: 0065-libmpathpersist-retry-on-conflicts-in-mpath_prout_co.patch
Patch0066: 0066-libmpathpersist-Don-t-always-fail-registrations-for-.patch
Patch0067: 0067-libmpathpersist-Don-t-try-release-workaround-for-inv.patch
Patch0068: 0068-libmpathpersist-Don-t-fail-RESERVE-commands-unnecess.patch
Patch0069: 0069-libmpathpersist-reregister-keys-when-self-preempting.patch
Patch0070: 0070-libmpathpersist-handle-updating-key-race-condition.patch
Patch0071: 0071-libmpathpersist-handle-preempting-all-registrants-re.patch
Patch0072: 0072-libmpathpersist-Fix-REGISTER-AND-IGNORE-while-holdin.patch
Patch0073: 0073-libmpathpersist-Handle-RESERVE-with-reservation-held.patch
Patch0074: 0074-libmpathpersist-use-check_holding_reservation-in-mpa.patch
Patch0075: 0075-libmpathpersist-Fix-unregistering-while-holding-the-.patch
Patch0076: 0076-libmpathpersist-Fix-race-between-restoring-a-path-an.patch
Patch0077: 0077-multipathd-Fix-tracking-of-old-PR-key.patch
Patch0078: 0078-multipathd-Fix-race-while-registering-PR-key.patch
Patch0079: 0079-mpathpersist-Fix-REPORT-CAPABILITIES-output.patch
Patch0080: 0080-multipath-tools-update-NFINIDAT-InfiniBox-config-in-.patch
Patch0081: 0081-multipathd-make-multipathd-show-status-busy-checker-.patch
Patch0082: 0082-multipathd-print-path-offline-message-even-without-a.patch
Patch0083: 0083-libmultipath-add-purge_disconnected-configuration-op.patch
Patch0084: 0084-multipathd-implement-purge-functionality-for-disconn.patch
Patch0085: 0085-libmpathpersist-fix-register-retry-status-checking.patch
Patch0086: 0086-multipathd-remember-number-of-registered-keys-when-i.patch
Patch0087: 0087-libmpathpersist-fix-code-for-skipping-multipathd-pat.patch
Patch0088: 0088-libmultipath-set-offline-whenever-path-is-not-online.patch

Requires: %{name}-libs = %{version}-%{release}
Requires: kpartx = %{version}-%{release}
Requires: device-mapper >= 1.02.96
Requires: userspace-rcu
Requires: readline
Requires: libmount
Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units
Conflicts: mdadm < 4.1-rc2.0.2
Conflicts: udisks2 < 2.8.0-2

BuildRequires: libaio-devel, device-mapper-devel >= 1.02.89
BuildRequires: libselinux-devel, libsepol-devel
BuildRequires: readline-devel, ncurses-devel
BuildRequires: systemd-units, systemd-devel
BuildRequires: json-c-devel, perl-interpreter, pkgconfig, gcc
BuildRequires: userspace-rcu-devel
BuildRequires: libmount-devel
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
%{name} provides tools to manage multipath devices by
instructing the device-mapper multipath kernel module what to do. 
The tools are :
* multipath - Scan the system for multipath devices and assemble them.
* multipathd - Detects when paths fail and execs multipath to update things.

%package libs
Summary: The %{name} modules and shared library
License: GPLv2 and LGPLv2+

%description libs
The %{name}-libs provides the path checker
and prioritizer modules. It also contains the libmpathpersist and
libmpathcmd shared libraries, as well as multipath's internal library,
libmultipath.

%package devel
Summary: Development libraries and headers for %{name}
Requires: %{name} = %{version}-%{release}
Requires: %{name}-libs = %{version}-%{release}

%description devel
This package contains the files need to develop applications that use
device-mapper-multipath's lbmpathpersist and libmpathcmd libraries.

%package -n kpartx
Summary: Partition device manager for device-mapper devices

%description -n kpartx
kpartx manages partition creation and removal for device-mapper devices.

%package -n libdmmp
Summary: device-mapper-multipath C API library
License: GPLv3+
Requires: json-c
Requires: %{name} = %{version}-%{release}
Requires: %{name}-libs = %{version}-%{release}

%description -n libdmmp
This package contains the shared library for the device-mapper-multipath
C API library.

%package -n libdmmp-devel
Summary: device-mapper-multipath C API library headers
Requires: pkgconfig
Requires: libdmmp = %{version}-%{release}

%description -n libdmmp-devel
This package contains the files needed to develop applications that use
device-mapper-multipath's libdmmp C API library

%prep
%autosetup -n multipath-tools-0.9.9 -p1
cp %{SOURCE1} .

%build
%define _sbindir /usr/sbin
%define _libdir /usr/%{_lib}
%define _libmpathdir %{_libdir}/multipath
%define _pkgconfdir %{_libdir}/pkgconfig
%make_build LIB=%{_lib}

%install
%make_install \
	bindir=%{_sbindir} \
	syslibdir=%{_libdir} \
	usrlibdir=%{_libdir} \
	plugindir=%{_libmpathdir} \
	mandir=%{_mandir} \
	unitdir=%{_unitdir} \
	includedir=%{_includedir} \
	pkgconfdir=%{_pkgconfdir} \
	tmpfilesdir=%{_tmpfilesdir}

install -d %{buildroot}/etc/multipath
rm -rf %{buildroot}/%{_initrddir}

%post
%systemd_post multipathd.service

%preun
%systemd_preun multipathd.service

%postun
if [ $1 -ge 1 ] ; then
	/sbin/multipathd forcequeueing daemon > /dev/null 2>&1 || :
fi
%systemd_postun_with_restart multipathd.service

%triggerun -- %{name} < 0.4.9-37
/bin/systemctl --quiet is-enabled multipathd.service >/dev/null 2>&1 && /bin/systemctl reenable multipathd.service ||:

%files
%license LICENSES/GPL-2.0 LICENSES/LGPL-2.0 LICENSES/GPL-3.0
%{_sbindir}/multipath
%{_sbindir}/multipathd
%{_sbindir}/multipathc
%{_sbindir}/mpathconf
%{_sbindir}/mpathcleanup
%{_sbindir}/mpathpersist
%{_unitdir}/multipathd.service
%{_unitdir}/multipathd.socket
%{_mandir}/man5/multipath.conf.5*
%{_mandir}/man8/multipath.8*
%{_mandir}/man8/multipathd.8*
%{_mandir}/man8/multipathc.8*
%{_mandir}/man8/mpathconf.8*
%{_mandir}/man8/mpathpersist.8*
%config /usr/lib/udev/rules.d/62-multipath.rules
%config /usr/lib/udev/rules.d/11-dm-mpath.rules
%config /usr/lib/udev/rules.d/99-z-dm-mpath-late.rules
%dir %{_modulesloaddir}
%{_modulesloaddir}/scsi_dh.conf
%{_tmpfilesdir}/multipath.conf
%doc README.md
%doc multipath.conf
%dir /etc/multipath

%files libs
%license LICENSES/GPL-2.0 LICENSES/LGPL-2.0 LICENSES/LGPL-2.1
%doc README.md
%{_libdir}/libmultipath.so
%{_libdir}/libmultipath.so.*
%{_libdir}/libmpathutil.so
%{_libdir}/libmpathutil.so.*
%{_libdir}/libmpathpersist.so.*
%{_libdir}/libmpathcmd.so.*
%{_libdir}/libmpathvalid.so.*
%dir %{_libmpathdir}
%{_libmpathdir}/*

%ldconfig_scriptlets libs

%files devel
%doc README.md
%{_libdir}/libmpathpersist.so
%{_libdir}/libmpathcmd.so
%{_libdir}/libmpathvalid.so
%{_includedir}/mpath_cmd.h
%{_includedir}/mpath_persist.h
%{_includedir}/mpath_valid.h
%{_mandir}/man3/mpath_persistent_reserve_in.3*
%{_mandir}/man3/mpath_persistent_reserve_out.3*

%files -n kpartx
%license LICENSES/GPL-2.0
%doc README.md
%{_sbindir}/kpartx
/usr/lib/udev/kpartx_id
%{_mandir}/man8/kpartx.8*
%config /usr/lib/udev/rules.d/11-dm-parts.rules
%config /usr/lib/udev/rules.d/66-kpartx.rules
%config /usr/lib/udev/rules.d/68-del-part-nodes.rules

%files -n libdmmp
%license LICENSES/GPL-3.0
%doc README.md
%{_libdir}/libdmmp.so.*

%ldconfig_scriptlets -n libdmmp

%files -n libdmmp-devel
%doc README.md
%{_libdir}/libdmmp.so
%dir %{_includedir}/libdmmp
%{_includedir}/libdmmp/*
%{_mandir}/man3/dmmp_*
%{_mandir}/man3/libdmmp.h.3*
%{_pkgconfdir}/libdmmp.pc
