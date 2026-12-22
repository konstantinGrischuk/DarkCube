%global tarball_version %%(echo %{version} | tr '~' '.')

Name:           gnome-user-docs
Version:        46.1
Release:        2%{?dist}
Summary:        GNOME User Documentation

License:        CC-BY-SA-3.0
URL:            https://help.gnome.org/
Source0:        https://download.gnome.org/sources/%{name}/46/%{name}-%{tarball_version}.tar.xz

BuildArch:      noarch

BuildRequires:  gettext
BuildRequires:  itstool
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  yelp-tools
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
This package contains end-user documentation for the GNOME desktop
environment.

%prep
%autosetup -p1 -n %{name}-%{tarball_version}

%build
%configure
%make_build

%install
%make_install

%find_lang %{name} --all-name --with-gnome

%files -f %{name}.lang
%license COPYING
%doc NEWS README.md
