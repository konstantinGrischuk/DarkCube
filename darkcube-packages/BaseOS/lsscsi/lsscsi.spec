Summary:        List SCSI devices (or hosts) and associated information
Name:           lsscsi
Version:        0.32
Release:        17%{?dist}
License:        GPL-2.0-or-later
Source0:        http://sg.danny.cz/scsi/%{name}-%{version}.tgz
URL:            http://sg.danny.cz/scsi/lsscsi.html
BuildRequires:  gcc
BuildRequires:  make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch0: darkcube-48228-lsscsi-Fixes-for-SBP-Firewire-host-in-transport_h_in.patch
Patch1: darkcube-70371-lsscsi-Change-default-output-trailing-space-after-ea.patch
Patch2: darkcube-155569-v2-lsscsi-Transport-type-FC-and-FCOE-output-inconsis.patch
Patch3: darkcube-157252-lsscsi-Device-name-spacing-before-major-minor-when-d.patch

%description
Uses information provided by the sysfs pseudo file system in Linux kernel
2.6 series to list SCSI devices or all SCSI hosts. Includes a "classic"
option to mimic the output of "cat /proc/scsi/scsi" that has been widely
used prior to the lk 2.6 series.

Author:
--------
    Doug Gilbert <dgilbert(at)interlog(dot)com>

%prep
%autosetup -p1

%build
%configure --disable-nvme-supp
%make_build

%install
%make_install

%files
%doc ChangeLog INSTALL README CREDITS AUTHORS COPYING
%{_bindir}/%{name}
%{_mandir}/man8/%{name}.8*
