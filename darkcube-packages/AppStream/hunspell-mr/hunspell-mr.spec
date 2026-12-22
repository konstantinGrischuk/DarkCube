%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-mr
Summary: Marathi hunspell dictionaries
Version: 8.0
Release: 7%{?dist}
Epoch: 1
Source: https://extensions.libreoffice.org/assets/downloads/73/1662621066/mr_IN-v8.oxt
URL: https://extensions.libreoffice.org/en/extensions/show/marathi-spellchecker
License: GPL-3.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-mr)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Marathi hunspell dictionaries.

%prep
%autosetup -c -n mr_IN
sed -i 's/\r$//' README.md

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p dicts/mr_IN.dic dicts/mr_IN.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README.md
%license LICENCE
%{_datadir}/%{dict_dirname}/*
