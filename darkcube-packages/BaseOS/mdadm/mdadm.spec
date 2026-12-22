%bcond abrt %{undefined rhel}

Name:        mdadm
Version:     4.4
%define extraversion 4
%define versionsuffix .2
Release:     %{extraversion}%{?dist}%{?versionsuffix}
Summary:     The mdadm program controls Linux md devices (software RAID arrays)
URL:         https://git.kernel.org/pub/scm/utils/mdadm/mdadm.git
License:     GPLv2+

Source:      https://git.kernel.org/pub/scm/utils/mdadm/mdadm.git/snapshot/%{name}-%{version}%{?subversion:-%{subversion}}.tar.gz
Source1:     raid-check
Source2:     mdadm-raid-check-sysconfig
Source3:     mdmonitor.service
Source4:     mdadm.conf
Source5:     mdadm_event.conf
Source6:     raid-check.timer
Source7:     raid-check.service
Source8:     mdcheck
Source9:     md-auto-readd.rule
Source10:    md-auto-readd.sh

Patch000:    0001-Coverity-fixes-resources-leaks.patch
Patch001:    0002-Incremental-Document-workaround.patch
Patch002:    0003-sysfs-functions-for-writing-md-memb-state.patch
Patch003:    0004-Incremental-Simplify-remove-logic.patch
Patch004:    0005-checkpatch.conf-ignore-NEW_TYPEDEFS.patch
Patch005:    0006-mdadm-add-MAINTAINERS-file.patch
Patch006:    0007-mdadm.man-Remove-external-bitmap.patch
Patch007:    0008-Remove-freeze-reshape-logic.patch
Patch008:    0009-Detail-Export-reshape-status.patch
Patch009:    0010-mdadm-Do-not-start-reshape-before-switchroot.patch
Patch010:    0011-Better-error-messages-for-broken-reshape.patch
Patch011:    0012-Refactor-continue_via_systemd.patch
Patch012:    0013-mdadm-raid6check-add-xmalloc.h-to-raid6check.c.patch
Patch013:    0014-mdopen-add-sbin-path-to-env-PATH-when-call-system-mo.patch
Patch014:    0015-udev-persist-properties-of-MD-devices-after-switch_r.patch
Patch015:    0016-mdadm-fix-grow-with-add-for-linear.patch
Patch016:    0017-platform-intel-Disable-legacy-option-ROM-scan-on-UEF.patch
Patch017:    0018-super-ddf-Prevent-crash-when-handling-DDF-metadata.patch
Patch018:    0019-super-ddf-optimize-DDF-header-search-for-widely-used.patch
Patch019:    0020-bitmap.h-clear-__KERNEL__-based-headers.patch
Patch020:    0021-bitmap.h-Minor-fixes.patch
Patch021:    0022-Move-release-steps-to-documentation.patch
Patch022:    0023-Rework-MAINTAINERS-file.patch
Patch023:    0024-mdmon-imsm-fix-metadata-corruption-when-managing-new.patch
Patch024:    0025-Regression-fix-156.patch
Patch025:    0026-super1-Clear-extra-flags-when-initializing-metadata.patch
Patch026:    0027-imsm-Fix-RAID0-to-RAID10-migration.patch
Patch027:    0028-Allow-RAID0-to-be-created-with-v0.90-metadata-161.patch
Patch028:    0029-Update-tests.yml.patch
Patch029:    0030-Update-tests.yml.patch
Patch030:    0031-Update-tests.yml.patch
Patch031:    0032-Update-tests.yml.patch
Patch032:    0033-This-is-a-test-for-CI-do-not-merge.patch
Patch033:    0034-Update-README.md.patch
Patch034:    0035-mdadm-Remove-klibc-and-uclibc-support.patch
Patch035:    0036-mdadm-include-asm-byteorder.h.patch
Patch036:    0037-mdadm-use-kernel-raid-headers.patch
Patch037:    0038-Update-tests.yml.patch
Patch038:    0039-Update-tests.yml.patch
Patch039:    0040-Update-run_mdadm_tests.sh.patch
Patch040:    0041-tests-support-second-runner.patch
Patch041:    0042-mdadm-allow-any-valid-minor-number-in-md-device-name.patch
Patch042:    0043-mdadm-use-standard-libc-nftw.patch
Patch043:    0044-mdadm-fix-building-errors.patch
Patch044:    0045-mdadm-add-attribute-nonstring-for-signature.patch
Patch045:    0046-mdadm-give-more-time-to-wait-sync-thread-to-reap.patch
Patch046:    0047-mdadm-tests-mark-10ddf-fail-two-spares-broken.patch
Patch047:    0048-mdadm-tests-mark-09imsm-assemble-broken.patch
Patch048:    0049-mdadm-tests-mark-10ddf-fail-readd-readonly-broken.patch
Patch049:    0050-optim-al-ize-write-indent-write-intent.patch
Patch050:    0051-mdadm-enable-sync-file-for-udev-rules.patch
Patch051:    0052-mdadm-remove-POSIX-check.patch
Patch052:    0053-mdadm-assemble-Don-t-stop-array-after-creating-it.patch
Patch053:    0054-mdmonitor-use-MAILFROM-to-set-sendmail-envelope-send.patch
Patch054:    0055-mdadm-use-lseek-consistently.patch
Patch055:    0056-build-deps-bump-actions-checkout-from-4-to-5.patch
Patch056:    0057-systemd-use-Type-simple-for-mdcheck-services.patch
Patch057:    0058-mdcheck-reset-sync_action-to-idle-when-stopped.patch
Patch058:    0059-mdcheck-make-sure-signals-are-processed-immediately.patch
Patch059:    0060-systemd-start-mdcheck_continue.timer-before-mdcheck_.patch
Patch060:    0061-Fix-monitor-scan-with-relative-ARRAY-devnames.patch
Patch061:    0062-Re-enable-mdadm-monitor-.-for-dev-mdX.patch
Patch062:    0063-Fix-meaing-typo-in-mdadm.conf-example.patch
Patch063:    0064-Update-raid6check-man-page.patch
Patch064:    0065-udev-Fix-memleak.patch
Patch065:    0066-mdadm-modify-the-order-of-free_super_xxx-to-avoid-me.patch
Patch066:    0067-mdadm-Fix-memory-leak-issue-in-check_raid.patch
Patch067:    0068-mdadm-Fix-memory-leak-issue-in-Manage_stop.patch
Patch068:    0069-mdadm-Fix-memory-leak-issue-in-load_ddf_local.patch
Patch069:    0070-mdadm-Incremental-wait-a-while-before-removing-a-mem.patch
Patch070:    0071-mdadm-sysfs-close-fd-before-return.patch
Patch071:    0072-Update-README.md.patch
Patch072:    0073-mdadm-Create-array-with-sync-del-gendisk-mode.patch
Patch073:    0074-mdadm-Assemble-alloc-superblock-in-Assemble.patch
Patch074:    0075-imsm-Fix-UEFI-backward-compatibility-for-RAID10D4.patch
Patch075:    0076-mdadm-incremental-set-sysfs-name-after-assembling-im.patch
Patch076:    0077-Assemble-Fix-use-after-free-of-the-config-owned-supe.patch

Patch197:    mdadm-udev.patch
Patch198:    mdadm-2.5.2-static.patch

BuildRequires: make
BuildRequires: systemd-rpm-macros binutils-devel gcc systemd-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with abrt}
Requires: libreport-filesystem
%endif
Requires(post): systemd coreutils
Requires(preun): systemd
Requires(postun): systemd coreutils

%description 
The mdadm program is used to create, manage, and monitor Linux MD (software
RAID) devices.  As such, it provides similar functionality to the raidtools
package.  However, mdadm is a single program, and it can perform
almost all functions without a configuration file, though a configuration
file can be used to help with some common tasks.

%prep
%autosetup -p1 -n %{name}-%{version}%{?subversion:_%{subversion}}

%build
make %{?_smp_mflags} CXFLAGS="$RPM_OPT_FLAGS" LDFLAGS="$RPM_LD_FLAGS" SYSCONFDIR="%{_sysconfdir}" EXTRAVERSION="%{extraversion}" mdadm mdmon

%install
make DESTDIR=%{buildroot} MANDIR=%{_mandir} BINDIR=%{_sbindir} SYSTEMD_DIR=%{_unitdir} UDEVDIR=/usr/lib/udev/ install install-systemd
install -Dp -m 755 %{SOURCE1} %{buildroot}%{_sbindir}/raid-check
install -Dp -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/sysconfig/raid-check
mkdir -p -m 710 %{buildroot}/run/mdadm
mkdir -p -m 700 %{buildroot}/usr/share/mdadm
install -Dp -m 755 %{SOURCE8} %{buildroot}/usr/share/mdadm/mdcheck
install -Dp -m 644 %{SOURCE9} %{buildroot}%{_udevrulesdir}/66-md-auto-readd.rules
install -Dp -m 755 %{SOURCE10} %{buildroot}%{_sbindir}/md-auto-readd.sh

mkdir -p %{buildroot}%{_unitdir}
install -m644 %{SOURCE3} %{buildroot}%{_unitdir}
install -m644 %{SOURCE6} %{buildroot}%{_unitdir}
install -m644 %{SOURCE7} %{buildroot}%{_unitdir}

mkdir -p %{buildroot}%{_tmpfilesdir}
install -m 0644 %{SOURCE4} %{buildroot}%{_tmpfilesdir}/%{name}.conf
mkdir -p %{buildroot}%{_localstatedir}/run/
install -d -m 0710 %{buildroot}/run/%{name}/

%if %{with abrt}
mkdir -p %{buildroot}/etc/libreport/events.d
install -m644 %{SOURCE5} %{buildroot}/etc/libreport/events.d
%endif

%post
%systemd_post mdmonitor.service raid-check.timer
%{_bindir}/systemctl disable mdmonitor-takeover.service  >/dev/null 2>&1 || :

%preun
%systemd_preun mdmonitor.service raid-check.timer

%postun
%systemd_postun_with_restart mdmonitor.service

%files
%license COPYING
%doc documentation/mdadm.conf-example misc/*
%{_udevrulesdir}/*
%{_sbindir}/*
%{_unitdir}/*
%{_mandir}/man*/md*
%{_prefix}/lib/systemd/system-shutdown/*
%config(noreplace) %{_sysconfdir}/sysconfig/*
%dir /run/%{name}/
%config(noreplace) %{_tmpfilesdir}/%{name}.conf
%if %{with abrt}
/etc/libreport/events.d/*
%endif
/usr/share/mdadm/mdcheck
