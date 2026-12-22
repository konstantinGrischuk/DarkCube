%global baserelease 296

Name:           redhat-rpm-config
Version:        %{baserelease}
Release:        1%{?dist}
Summary:        DarkCube OS specific rpm configuration files (compat)
License:        GPL-2.0-or-later
URL:            https://darkcube.ru
BuildArch:      noarch

Requires:       darkcube-rpm-config = %{version}-%{release}
Provides:       system-rpm-config = %{version}-%{release}

%description
Compatibility meta package for DarkCube OS rpm configuration.

%files
