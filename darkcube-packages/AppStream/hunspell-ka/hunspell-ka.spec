%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-ka
Summary: Georgian hunspell dictionaries
Version: 0.1
Release: 3.1%{?dist}
Source: https://github.com/gamag/ka_GE.spell/archive/refs/tags/%{version}.tar.gz#/ka_GE-%{version}.tar.gz
URL: https://github.com/gamag/ka_GE.spell/
License: MIT AND CC-BY-4.0
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-ka)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Georgian hunspell dictionaries.

%prep
%setup -q -n ka_GE.spell-%{version}

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p dictionaries/*.dic dictionaries/*.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README.md LICENSE.mit
%{_datadir}/%{dict_dirname}/*
