Name:           iw
Version:        6.17
Release:        1%{?dist}
Summary:        A nl80211 based wireless configuration tool

License:        ISC
URL:            http://wireless.kernel.org/en/users/Documentation/iw
Source0:        http://www.kernel.org/pub/software/network/iw/iw-%{version}.tar.xz

BuildRequires:  gcc
BuildRequires:  kernel-headers
BuildRequires:  libnl3-devel
BuildRequires:  make
BuildRequires:  pkgconfig      
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
iw is a new nl80211 based CLI configuration utility for wireless devices.
Currently you can only use this utility to configure devices which
use a mac80211 driver as these are the new drivers being written - 
only because most new wireless devices being sold are now SoftMAC.

%prep
%autosetup

%build
export CFLAGS="$RPM_OPT_FLAGS" LDFLAGS="$RPM_LD_FLAGS"
%{make_build}

%install
%{make_install} SBINDIR=%{_sbindir}

%files
%license COPYING
%{_sbindir}/%{name}
%{_datadir}/man/man8/iw.*
