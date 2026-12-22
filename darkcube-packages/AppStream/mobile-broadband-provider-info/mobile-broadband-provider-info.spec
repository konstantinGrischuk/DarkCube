Summary: Mobile broadband provider database
Name: mobile-broadband-provider-info
Version: 20230416
Release: 7%{?dist}
URL: https://wiki.gnome.org/Projects/NetworkManager/MobileBroadband/ServiceProviders
License: CC-PDDC
Source: https://download.gnome.org/sources/%{name}/%{version}/%{name}-%{version}.tar.xz

BuildArch: noarch
BuildRequires: make
BuildRequires: /usr/bin/xmllint
BuildRequires: /usr/bin/xsltproc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
The mobile-broadband-provider-info package contains listings of mobile
broadband (3G) providers and associated network and plan information.

%package devel
Summary: Development files for %{name}
Requires: %{name} = %{version}-%{release}

%description devel
The %{name}-devel package contains files necessary for
developing developing applications that use %{name}.

%prep
%autosetup

%build
%configure
%make_build

%check
make check

%install
%make_install

%files
%{_datadir}/%{name}
%doc README
%license COPYING

%files devel
%{_datadir}/pkgconfig/%{name}.pc
