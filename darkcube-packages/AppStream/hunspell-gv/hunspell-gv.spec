%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-gv
Summary: Manx hunspell dictionaries
%global upstreamid 20040505
Version: 0.%{upstreamid}
Release: 35%{?dist}
Source: hunspell-gv-0.50.tar.bz2
URL: http://ftp.gnu.org/gnu/aspell/dict/gv
License: GPL-1.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-gv)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Manx hunspell dictionaries.

%prep
%setup -q -n hunspell-gv-0.50

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc COPYING Copyright README Crawler.txt
%{_datadir}/%{dict_dirname}/*
