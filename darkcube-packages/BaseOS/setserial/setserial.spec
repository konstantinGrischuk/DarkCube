Summary: A utility for configuring serial ports
Name: setserial
Version: 2.17
Release: 63%{?dist}
Source: https://sourceforge.net/projects/setserial/files/setserial/%{version}/%{name}-%{version}.tar.gz
Patch0: setserial-2.17-fhs.patch
Patch1: setserial-2.17-rc.patch
Patch2: setserial-2.17-readme.patch
Patch3: setserial-2.17-spelling.patch
Patch4: setserial-hayesesp.patch
Patch5: setserial-aarch64.patch
Patch6: setserial-configure-c99.patch
Patch7: setserial-c99.patch
License: GPL-1.0-or-later
URL: http://setserial.sourceforge.net/
ExcludeArch: s390 s390x

BuildRequires: make
BuildRequires: gcc
BuildRequires: groff
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Setserial is a basic system utility for displaying or setting serial
port information. Setserial can reveal and allow you to alter the I/O
port and IRQ that a particular serial device is using, and more.

%prep
%setup -q
%patch0 -p1 -b .fhs

%patch1 -p1 -b .rc

%patch2 -p1 -b .readme

%patch3 -p1 -b .spelling

%patch4 -p1 -b .hayesesp
rm -f config.cache

%patch5 -p1 -b .aarch64
%patch6 -p1
%patch7 -p1

%build
%set_build_flags
CFLAGS="$CFLAGS $LDFLAGS"
%configure
make %{?_smp_mflags}

%install
rm -rf ${RPM_BUILD_ROOT}
mkdir -p ${RPM_BUILD_ROOT}/%{_bindir}
mkdir -p ${RPM_BUILD_ROOT}/%{_mandir}/man8
make install DESTDIR=${RPM_BUILD_ROOT}

%files
%doc README rc.serial
%{_bindir}/setserial
%{_mandir}/man*/*
