Summary: A utility for converting amounts from one unit to another
Name: units
Version: 2.22
Release: 11%{?dist}
Source: https://ftp.gnu.org/gnu/units/%{name}-%{version}.tar.gz
Source1: units.tmpfiles.conf
URL: https://www.gnu.org/software/units/units.html
License: GPL-3.0-or-later
BuildRequires: bison
BuildRequires: systemd-rpm-macros
BuildRequires: gcc
BuildRequires: make
BuildRequires: ncurses-devel
BuildRequires: python3-devel
BuildRequires: readline-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch1: 0001-units-2.22-no-network.patch
Patch2: units-configure-c99.patch

%description
Units converts an amount from one unit to another, or tells you what
mathematical operation you need to perform to convert from one unit to
another. The units program can handle multiplicative scale changes as 
well as conversions such as Fahrenheit to Celsius.

%prep
%autosetup -p1

%build
%configure
%make_build

%install
%make_install

mkdir -p %{buildroot}%{_datadir}/units/defaults
cp -p %{buildroot}%{_sharedstatedir}/units/currency.units %{buildroot}%{_datadir}/units/defaults/

rm -rf %{buildroot}%{_sharedstatedir}/units

ln -fsv ../../../var/lib/units/currency.units %{buildroot}%{_datadir}/units/currency.units

install -m0644 -D %{SOURCE1} %{buildroot}%{_tmpfilesdir}/units.conf

gzip %{buildroot}%{_infodir}/units.info

ln -s units.1 %{buildroot}%{_mandir}/man1/units_cur.1

%post
%tmpfiles_create units.conf

%postun
if [ $1 -eq 0 ]; then
  systemd-tmpfiles --purge %{_tmpfilesdir}/units.conf 2>/dev/null || :
fi

%check
make check

%files
%doc COPYING NEWS README
%{_bindir}/units
%{_bindir}/units_cur
%{_datadir}/units
%{_tmpfilesdir}/units.conf
%{_infodir}/*
%{_mandir}/man1/*
