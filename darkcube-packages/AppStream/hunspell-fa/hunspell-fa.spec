%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-fa
Summary: Farsi hunspell dictionaries
%global upstreamid 20070116
Version: 0.%{upstreamid}
Release: 36%{?dist}
Source: hunspell-fa-0.11.tar.bz2
URL: http://ftp.gnu.org/gnu/aspell/dict/fa
License: GPL-2.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-fa)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Farsi hunspell dictionaries.

%prep
%setup -q -n hunspell-fa-0.11

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p *.dic *.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc COPYING Copyright README ChangeLog
%{_datadir}/%{dict_dirname}/*
