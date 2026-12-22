Version:    1.4.7
Release:    5%{?dist}
URL:        https://gitlab.com/rit-fonts/%{fontsource}

%global foundry RIT
%global fontlicense OFL-1.1
%global fontlicenses LICENSE.txt
%global fontdocs *.md

%global fontfamily RIT Rachana
%global fontsource RIT-Rachana
%global fontsummary    OpenType font for Malayalam traditional script

%global fonts fonts/otf/*.otf
%global fontconfs meta/65-0-rit-rachana-fonts.conf

%global fontappstreams meta/in.org.rachana.rit-rachana.metainfo.xml

%global fontdescription %{expand:
RIT Rachana is opentype font for Malayalam traditional script designed by Hussain K H.
It covers Unicode 13.0 and entire character set in 'definitive character set' of Malayalam. 
}

Source0:    https://gitlab.com/rit-fonts/RIT-Rachana/-/archive/%{version}/%{fontsource}-%{version}.tar.bz2

BuildRequires:    fontforge
BuildRequires:    python3
BuildRequires:    python3-fonttools
BuildRequires:    python3-cffsubr
BuildRequires:    make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Obsoletes:   smc-rachana-fonts <= 7.0.3

%fontpkg

%prep
%setup -n RIT-Rachana-%{version}

%build
%fontbuild
make otf

%install
%fontinstall

%check
%fontcheck

%fontfiles
