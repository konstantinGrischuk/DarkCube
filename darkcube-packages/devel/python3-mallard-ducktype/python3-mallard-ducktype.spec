%global srcname mallard-ducktype

Name:    python3-mallard-ducktype
Version: 1.0.2
Release: 20%{?dist}
Summary: Parse Ducktype files and convert them to Mallard

License: MIT
URL:     https://pypi.python.org/pypi/%{srcname}
Source0: https://github.com/projectmallard/%{srcname}/archive/%{version}/%{version}.tar.gz

BuildArch:     noarch
BuildRequires: python3-devel
BuildRequires: python3-setuptools
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Parse Ducktype files and convert them to Mallard.

%prep
%setup -q -n %{srcname}-%{version}

%build
%py3_build

%install
%py3_install

%check
%{__python3} setup.py test

%files
%doc AUTHORS README.md
%license COPYING
%{_bindir}/ducktype
%{python3_sitelib}/*
