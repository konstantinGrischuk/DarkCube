BuildRequires: fontforge
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Version: 2.000
Release: 40%{?dist}
URL: http://madanpuraskar.org/

%global fontlicense       GPL-1.0-or-later
%global fontlicenses      license.txt

%global fontfamily        Madan
%global fontsummary       Font for Nepali language
%global fonts             madan.ttf
%global fontconfs         %{SOURCE1}
%global fontdescription   %{expand:
This package provides the Madan font for Nepali made by the
Madan Puraskar Pustakalaya project.}

Source0: http://ltk.org.np/downloads/fonts.zip
Source1: 65-0-%{fontpkgname}.conf
Source2: license.txt
Source3: sfd2ttf.pe
Source4: madan.py
Source5: madan_u0970_glyph.svg

%fontpkg

%prep
%autosetup -c
cp -p %{SOURCE2} %{SOURCE3} \
      %{SOURCE4} %{SOURCE5} .

%linuxtext license.txt

chmod 755 sfd2ttf.pe madan.py 
./madan.py madan.ttf madan_u0970_glyph.svg
./sfd2ttf.pe madan.sfd

%build
%fontbuild

%install
%fontinstall

%check
%fontcheck

%fontfiles
