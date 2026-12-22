%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell 
%else
%global dict_dirname myspell
%endif

Name: hunspell-oc
Summary: Occitan hunspell dictionaries
Version: 1.5
Release: 6%{?dist}
Source: https://addons.mozilla.org/firefox/downloads/file/4085695/diccionari_occitan_lengadocian-%{version}.xpi
URL: https://addons.mozilla.org/en-US/firefox/addon/diccionari-occitan-lengadocian/
License: GPL-2.0-or-later
BuildArch: noarch

Requires: hunspell
Supplements: (hunspell and langpacks-oc)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Occitan hunspell dictionaries.

%prep
%autosetup -c -n hunspell-oc

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p dictionaries/oc_FR.aff dictionaries/oc_FR.dic $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/

%files
%{_datadir}/%{dict_dirname}/*
