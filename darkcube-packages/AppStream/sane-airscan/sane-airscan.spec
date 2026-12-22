%global _hardened_build 1

Name:           sane-airscan
Version:        0.99.27
Release:        14%{?dist}
Summary:        SANE backend for AirScan (eSCL) and WSD document scanners
License:        GPL-2.0-or-later WITH SANE-exception AND MIT
URL:            https://github.com/alexpevzner/sane-airscan
Source:         %{URL}/archive/%{version}/%{name}-%{version}.tar.gz

Patch001: 0001-Fixed-missed-include-stdlib.h-see-305.patch
Patch002: 0002-Fixed-build-with-recent-versions-of-libxml2-fixes-30.patch

BuildRequires:  avahi-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  gnutls-devel
BuildRequires:  libjpeg-turbo-devel, libpng-devel
BuildRequires:  libxml2-devel
BuildRequires: meson
BuildRequires:  pkgconf-pkg-config
BuildRequires:  sane-backends-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if 0%{?fedora} >= 38 || 0%{?rhel} >= 9
Recommends: ipp-usb
%endif

Requires: libsane-airscan%{?_isa} = %{version}-%{release}

%description
This package contains a tool for discovering scanning devices in cases
when automatic discovery fails - airscan-discover.

%package -n libsane-airscan
Summary: SANE backend for eSCL or WSD

%description -n libsane-airscan
This package contain a SANE backend for MFP and document scanners that
implements either eSCL (AirScan/AirPrint scanning) or WSD "driverless"
scanning protocol.

%prep
%autosetup -S git

%build
%meson
%meson_build

%check
%meson_test

%install
%meson_install

rm -f %{buildroot}%{_libdir}/sane/libsane-airscan.so

%files
%license COPYING LICENSE
%{_bindir}/airscan-discover
%{_mandir}/man1/airscan-discover.1*

%files -n libsane-airscan
%license COPYING LICENSE
%dir %{_sysconfdir}/sane.d
%config(noreplace) %{_sysconfdir}/sane.d/airscan.conf
%dir %{_sysconfdir}/sane.d/dll.d
%config(noreplace) %{_sysconfdir}/sane.d/dll.d/airscan
%dir %{_libdir}/sane
%{_libdir}/sane/libsane-airscan.so.1
%{_mandir}/man5/sane-airscan.5*
