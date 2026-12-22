%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-da
Summary: Danish hunspell dictionaries
Version: 1.7.42
Release: 26%{?dist}
Source: http://da.speling.org/filer/myspell-da-%{version}.tar.bz2
URL: http://da.speling.org/
License: GPL-2.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-da)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Danish hunspell dictionaries.

%prep
%setup -q -n myspell-da-%{version}

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README Copyright contributors COPYING
%{_datadir}/%{dict_dirname}/*
