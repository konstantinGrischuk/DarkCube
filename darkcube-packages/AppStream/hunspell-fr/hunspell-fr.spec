%if 0%{?fedora} >= 36 || 0%{?rhel} > 9
%global dict_dirname hunspell
%else
%global dict_dirname myspell
%endif

Name: hunspell-fr
Summary: French hunspell dictionaries
Version: 6.2
Release: 18%{?dist}
Source: http://www.dicollecte.org/download/fr/hunspell-french-dictionaries-v%{version}.zip
URL: http://www.dicollecte.org/home.php?prj=fr
License: MPL-2.0
BuildArch: noarch

Requires: hunspell-filesystem
Supplements: (hunspell and langpacks-fr)

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
French (France, Belgium, etc.) hunspell dictionaries.

%prep
%setup -q -c -n hunspell-fr

%build

%install
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}
cp -p fr-toutesvariantes.dic $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/fr_FR.dic
cp -p fr-toutesvariantes.aff $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/fr_FR.aff

pushd $RPM_BUILD_ROOT/%{_datadir}/%{dict_dirname}/
fr_FR_aliases="fr_BE fr_CA fr_CH fr_LU fr_MC"
for lang in $fr_FR_aliases; do
	ln -s fr_FR.aff $lang.aff
	ln -s fr_FR.dic $lang.dic
done
popd

%files
%doc README_dict_fr.txt
%{_datadir}/%{dict_dirname}/*
