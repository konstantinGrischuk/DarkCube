Name: hyphen-uk
Summary: Ukrainian hyphenation rules
%global upstreamid 20030903
Version: 0.%{upstreamid}
Release: 32%{?dist}
Source: http://download.services.openoffice.org/contrib/dictionaries/hyph_uk_UA.zip
URL: http://wiki.services.openoffice.org/wiki/Dictionaries
License: GPL-2.0-or-later
BuildArch: noarch

Requires: hyphen
Supplements: (hyphen and langpacks-uk)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Ukrainian hyphenation rules.

%prep
%autosetup -c

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/hyphen
cp -p *.dic $RPM_BUILD_ROOT/%{_datadir}/hyphen

%files
%doc README_hyph_uk_UA.txt
%{_datadir}/hyphen/*
