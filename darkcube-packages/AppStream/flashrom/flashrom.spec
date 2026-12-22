Name:		flashrom
Version:	1.3.0
Release:	8%{?dist}
Summary:	Simple program for reading/writing flash chips content
License:	GPL-2.0-only
URL:		https://flashrom.org

Source0:	https://download.flashrom.org/releases/%{name}-v%{version}.tar.bz2
Source1:	https://download.flashrom.org/releases/%{name}-v%{version}.tar.bz2.asc
Source2:	6E6EF9A0BA478006E2776E4CC037BB413134D111.gpg
BuildRequires:	gcc
BuildRequires:	gnupg2
%if ! 0%{?rhel}
BuildRequires:	libftdi-devel
BuildRequires:	libjaylink-devel
%endif
BuildRequires:	libusb1-devel
BuildRequires:	meson
BuildRequires:	pciutils-devel
BuildRequires:	systemd
BuildRequires:	zlib-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%ifarch %{ix86} x86_64 aarch64
BuildRequires:	dmidecode
Requires:	dmidecode
%endif
Requires:	udev
ExcludeArch:	s390 s390x

%description
flashrom is a utility for identifying, reading, writing, verifying and erasing
flash chips. It is designed to flash BIOS/EFI/coreboot/firmware/optionROM
images on mainboards, network/graphics/storage controller cards, and various
other programmer devices.

%package devel
Summary: Development package for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
Files for development with %{name}.

%prep
%{gpgverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -p1 -n %{name}-v%{version}
sed -e 's/MODE="[0-9]*", GROUP="plugdev"/TAG+="uaccess"/g' util/flashrom_udev.rules -i

%build
%meson -Dtests=disabled
%meson_build

%install
%meson_install

install -D -p -m 0644 util/flashrom_udev.rules %{buildroot}/%{_udevrulesdir}/60_flashrom.rules
rm %{buildroot}/%{_libdir}/libflashrom.a

%files
%license COPYING
%doc README
%{_sbindir}/%{name}
%{_mandir}/man8/%{name}.*
%{_udevrulesdir}/60_flashrom.rules
%{_libdir}/libflashrom.so.1
%{_libdir}/libflashrom.so.1.0.0

%files devel
%{_includedir}/libflashrom.h
%{_libdir}/libflashrom.so
%{_libdir}/pkgconfig/flashrom.pc
