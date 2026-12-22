%global version_no_dot 27

Name:           c2esp
Version:        2.7
Release:        34%{?dist}
Summary:        CUPS driver for Kodak AiO printers

License:        GPL-2.0-or-later
URL:            http://sourceforge.net/projects/cupsdriverkodak/
Source0:        http://downloads.sourceforge.net/cupsdriverkodak/c2esp-%{version_no_dot}.tar.gz

Patch01: c2esp-ftbfs-gcc7.patch
Patch02: c2esp-gcc10.patch
Patch03: c2esp-c99.patch
Patch04: c2esp-use-libcupsfilters.patch

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: cups-devel
BuildRequires: gcc
BuildRequires: git-core
BuildRequires: jbigkit-devel
BuildRequires: libcupsfilters-devel
BuildRequires: libppd-devel
BuildRequires: make
BuildRequires: python3-cups
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: cups-filesystem

%description
CUPS filters and drivers for Kodak ESP and Hero all in one printers.

%prep
%autosetup -n c2esp-%{version_no_dot} -S git

%build
autoreconf -vfi

%configure
make %{_smp_mflags} -C src/

%install
make -C src/ install DESTDIR=%{buildroot}

%files
%license doc/COPYING
%doc doc/README
%{_cups_serverbin}/filter/c2esp
%{_cups_serverbin}/filter/c2espC
%{_cups_serverbin}/filter/command2esp
%{_datadir}/cups/drv/c2esp
