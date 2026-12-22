%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell 
%else
%global dict_dirname myspell
%endif
Name: hunspell-ru
Summary: Russian hunspell dictionaries
Version: 0.99g5
Release: 31%{?dist}
Epoch: 1
Source: russian_spellchecking_dictionary-0.4.4-fx+tb+sm.xpi
URL: http://scon155.phys.msu.su/eng/lebedev.html
License: BSD-3-Clause-Modification
BuildArch: noarch

Requires: hunspell
Supplements: (hunspell and langpacks-ru)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Russian hunspell dictionaries.

%prep
%autosetup -c -n hunspell-ru

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p dictionaries/ru.dic $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/ru_RU.dic
cp -p dictionaries/ru.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/ru_RU.aff
pushd $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/
ru_RU_aliases="ru_UA"
for lang in $ru_RU_aliases; do
        ln -s ru_RU.aff $lang.aff
        ln -s ru_RU.dic $lang.dic
done

%files
%doc dictionaries/Changelog dictionaries/LICENSE dictionaries/README
%{_datadir}/%{dict_dirname}/*
