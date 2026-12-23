%global debug_package %{nil}

Name: rear
Version: 2.9
Release: 6%{?dist}
Summary: Relax-and-Recover is a Linux disaster recovery and system migration tool
URL: https://relax-and-recover.org

License: GPL-3.0-or-later AND LGPL-2.1-or-later

Source0: https://github.com/rear/rear/archive/%{version}/rear-%{version}.tar.gz
Source1: rear.cron
Source2: rear.service
Source3: rear.timer

BuildRequires: asciidoctor
BuildRequires: efi-srpm-macros
BuildRequires: git-core
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch122: rear-skip-longhorn-iscsi-darkcube-83551.patch

Patch123: rear-detect-prep-boot-on-gpt-darkcube-82098.patch

Patch124: rear-support-multi-keyslot-luks-darkcube-83776.patch

Patch125: rear-rescue-ed25519-hostkey-support-darkcube-83479.patch

Patch126: rear-print-disk-mapping-with-sizes-darkcube-83241.patch

Patch127: rear-support-aarch64-uefi-darkcube-56045.patch

Patch128: rear-sshd-el10-darkcube-109270.patch

Patch129: rear-fix-powerNV-support-darkcube-134218.patch

Patch130: rear-fix-duplicate-auto-recovery-darkcube-110659.patch

Patch131: rear-fix-script-sorting-darkcube-132181.patch

Patch132: rear-dbus-broker-darkcube-134213.patch

Patch137: rear-respect-EXCLUDE_COMPONENTS-in-extract_partitions-darkcube-235767.patch

Patch138: rear-mark-ISO-labels-write-protected-darkcube-143987.patch

Patch139: rear-fix-lftp-options-pass-darkcube-178087.patch

Patch140: rear-add-squashfs-overlay-split-support-darkcube-192030.patch

Patch141: rear-add-lazy-unmounting-with-retry-darkcube-146134.patch

Patch202: rear-bz1747468.patch

Patch204: rear-bz2120736.patch
Patch205: rear-bz2188593-nbu-systemd.patch
Patch206: rear-nbu-darkcube-17390-darkcube-17393.patch

Patch207: rear-restore-output-IPL-darkcube-102563.patch

ExclusiveArch: %ix86 x86_64 ppc ppc64 ppc64le ia64 s390x %arm aarch64
%ifarch %ix86 x86_64
Requires: syslinux-extlinux
%endif
%ifarch ppc ppc64 ppc64le
Requires:   /usr/sbin/ofpathname
Requires:   /usr/sbin/bootlist
%endif
%ifarch s390x
Requires:   s390utils-base
Requires:   s390utils-core
%endif

%ifarch %{efi}
Requires: dosfstools
Requires: grub2-efi-%{efi_arch}-modules
Requires: grub2-tools-extra
%endif

Requires: attr
Requires: bc
Requires: binutils
Requires: dhcpcd
Requires: ethtool
Requires: file
Requires: gawk
Requires: gzip
Requires: iproute
Requires: iputils
Requires: lftp
Requires: openssl
Requires: parted
Requires: squashfs-tools
Requires: tar
%ifnarch s390x
Requires: xorriso
%endif
%if 0%{?rhel}
Requires: util-linux
%endif

%description
Relax-and-Recover is the leading Open Source disaster recovery and system
migration solution. It comprises of a modular
frame-work and ready-to-go workflows for many common situations to produce
a bootable image and restore from backup using this image. As a benefit,
it allows to restore to different hardware and can therefore be used as
a migration tool as well.

Currently Relax-and-Recover supports various boot media (incl. ISO, PXE,
OBDR tape, USB or eSATA storage), a variety of network protocols (incl.
sftp, ftp, http, nfs, cifs) as well as a multitude of backup strategies
(incl.  IBM TSM, MircroFocus Data Protector, Symantec NetBackup, EMC NetWorker,
Bacula, Bareos, BORG, Duplicity, rsync).

Relax-and-Recover was designed to be easy to set up, requires no maintenance
and is there to assist when disaster strikes. Its setup-and-forget nature
removes any excuse for not having a disaster recovery solution implemented.

Professional services and support are available.

%prep
%autosetup -p1 -S git

sed -E -e "s:([\"' ])/lib:\1/usr/lib:g" \
    -i usr/share/rear/prep/GNU/Linux/*include*.sh

sed -e 's:/lib/:/usr/lib/:g' \
    -e 's:/lib\*/:/usr/lib\*/:g' \
    -e 's:/usr/usr/lib:/usr/lib:g' \
    -i 'usr/share/rear/conf/GNU/Linux.conf'

%build
TZ=UTC %make_build doc

%install
%make_install sbindir=%{_sbindir}
install -p -d %{buildroot}%{_docdir}/%{name}/
install -m 0644 %{SOURCE1} %{buildroot}%{_docdir}/%{name}/
install -m 0644 %{SOURCE2} %{buildroot}%{_docdir}/%{name}/
install -m 0644 %{SOURCE3} %{buildroot}%{_docdir}/%{name}/

%files
%license COPYING
%doc MAINTAINERS README.md doc/user-guide doc/*.txt
%dir %{_sysconfdir}/rear/
%config(noreplace) %{_sysconfdir}/rear/local.conf
%{_datadir}/rear/
%{_docdir}/%{name}/rear.*
%{_mandir}/man8/rear.8*
%{_sbindir}/rear
%{_sharedstatedir}/rear/
