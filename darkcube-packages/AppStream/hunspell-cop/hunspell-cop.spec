%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-cop
Summary: Coptic hunspell dictionaries
Version: 0.3
Release: 30%{?dist}
Source: http://www.moheb.de/download/dict-cop_EG_v03.oxt
URL: http://www.moheb.de/coptic_oo.html
License: GPL-3.0-or-later
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-cop)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Coptic hunspell dictionaries.

%prep
%autosetup -c

%build
for i in README.txt; do
  tr -d '\r' < $i > $i.new
  touch -r $i $i.new
  mv -f $i.new $i
done

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p cop_EG-Bohairic/cop_EG.* $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}

%files
%doc README.txt
%license license-gpl.txt
%{_datadir}/%{dict_dirname}/*
