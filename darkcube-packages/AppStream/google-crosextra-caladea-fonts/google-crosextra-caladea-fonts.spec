%global archivename crosextrafonts-20130214

Version:        1.002
Release:        0.20.20130214%{?dist}
Epoch:          1
URL:            http://code.google.com/p/chromium/issues/detail?id=168879

%global foundry           Google Crosextra
%global fontlicense       Apache-2.0
%global fontlicenses      LICENSE-2.0.txt

%global fontfamily        Caladea
%global fontsummary       Serif font metric-compatible with Cambria font

%global fonts             *.ttf
%global fontconfs         %{SOURCE1} %{SOURCE2}
%global fontdescription   %{expand:
Caladea is metric-compatible with Cambria font. This font is a serif
typeface family based on Lato.
}

Source0:        http://gsdview.appspot.com/chromeos-localmirror/distfiles/%{archivename}.tar.gz
Source1:        30-0-%{fontpkgname}.conf
Source2:        62-%{fontpkgname}.conf
Source3:        https://www.apache.org/licenses/LICENSE-2.0.txt

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global fontpkgheader     %{expand:
Obsoletes: ht-caladea-fonts < 1:1.001-10.20200428git336a529
}

%fontpkg

%prep
%autosetup -n %{archivename}
cp -p %{SOURCE3} .

%build
%fontbuild

%install
%fontinstall

%check
%fontcheck

%fontfiles
