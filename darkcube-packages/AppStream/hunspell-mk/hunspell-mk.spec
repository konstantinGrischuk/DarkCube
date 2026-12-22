%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-mk
Summary: Macedonian hunspell dictionaries
%global upstreamid 20051126
Version: 0.%{upstreamid}
Release: 34%{?dist}
Source: http://download.services.openoffice.org/contrib/dictionaries/mk_MK.zip
URL: https://wiki.openoffice.org/wiki/Dictionaries
License: GPL-1.0-or-later
BuildArch: noarch
Patch0: hunspell-mk-iconv.patch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-mk)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Macedonian hunspell dictionaries.

%prep
%autosetup -c -n hunspell-mk

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README_mk_MK.txt
%{_datadir}/%{dict_dirname}/*
