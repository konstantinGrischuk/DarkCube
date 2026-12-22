%global checkout 20130902svn

Summary: Driver for QPDL/SPL2 printers (Samsung and several Xerox printers)
Name: splix
Version: 2.0.1
Release: 0.53.%{checkout}%{?dist}
License: GPL-2.0-only
URL: http://splix.sourceforge.net/

Source0: splix-%{version}.%{checkout}.tar.bz2

Patch0:  splix-deviceID.patch
Patch1:  splix-ldflags.patch
Patch2:  splix-cxx.patch

Requires: cups

BuildRequires: gcc-c++
BuildRequires: make

BuildRequires: cups-devel

BuildRequires: python3-cups, cups

BuildRequires: jbigkit-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
This driver is usable by all printer devices which understand the QPDL
(Quick Page Description Language) also known as SPL2 (Samsung Printer Language)
language. It covers several Samsung, Xerox and Dell printers.
Splix doesn't support old SPL(1) printers.

%prep
%setup -q -n splix

rm -f *.ppd

pushd ppd
make distclean
popd

%patch -P 0 -p1 -b .deviceID
%patch -P 1 -p1 -b .ldflags
%patch -P 2 -p1 -b .cxx

%build
%set_build_flags
%make_build drv

CXXFLAGS="%{optflags} -fno-strict-aliasing" \
%make_build all V=1 DRV_ONLY=1 LDFLAGS="%{build_ldflags} -pie"

%install
%make_install DRV_ONLY=1 CUPSDRV=%{_datadir}/cups/drv/splix

%files
%license COPYING
%doc AUTHORS ChangeLog THANKS
%{_cups_serverbin}/filter/pstoqpdl
%{_cups_serverbin}/filter/rastertoqpdl
%{_datadir}/cups/drv/splix
