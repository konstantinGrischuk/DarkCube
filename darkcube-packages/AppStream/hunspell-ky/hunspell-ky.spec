%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-ky
Summary: Kirghiz hunspell dictionaries
%global upstreamid 20090415
Version: 0.%{upstreamid}
Release: 34%{?dist}
Source: hunspell-ky-0.01.tar.bz2
URL: http://ftp.gnu.org/gnu/aspell/dict/ky
License: GPL-2.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-ky)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Kirghiz hunspell dictionaries.

%prep
%setup -q -n hunspell-ky-0.01

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc COPYING Copyright README Crawler.txt
%{_datadir}/%{dict_dirname}/*
