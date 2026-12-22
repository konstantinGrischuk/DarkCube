%global fontname paktype-naskh-basic

Version:       6.0
Release:       14%{?dist}
URL:           https://sourceforge.net/projects/paktype/

%global foundry           paktype
%global fontlicense       GPL-2.0-only WITH Font-exception-2.0
%global fontlicenses      PakType_Naskh_Basic_License.txt
%global fontdocs          PakTypeNaskhBasicFeatures.pdf

%global fontfamily        PakType Naskh Basic
%global fontsummary       Fonts for Arabic, Farsi, Urdu and Sindhi from PakType
%global fonts             *.ttf
%global fontconfs         %{SOURCE10}

%global fontdescription   %{expand:
The paktype-naskh-basic-fonts package contains fonts for the display of \
Arabic, Farsi, Urdu and Sindhi from PakType by Lateef Sagar.
}

Source0:        https://sourceforge.net/p/paktype/code/HEAD/tree/Fonts/Release/PakType-Naskh-Basic-%{version}.tar.gz?format=raw#/%{name}-%{version}.tar.gz
Source10:       55-0-%{fontpkgname}.conf

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%fontpkg

%prep
%autosetup -c
%linuxtext -e ascii "PakType Naskh Basic License.txt"

mv PakType\ Naskh\ Basic\ License.txt PakType_Naskh_Basic_License.txt
mv PakType\ Naskh\ Basic\ Features.pdf PakTypeNaskhBasicFeatures.pdf
chmod 644 PakTypeNaskhBasicFeatures.pdf

%build
%fontbuild

%install
%fontinstall

%check
%fontcheck

%fontfiles
