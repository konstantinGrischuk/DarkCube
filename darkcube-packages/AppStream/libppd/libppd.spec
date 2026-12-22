%global _hardened_build 1

%bcond_with tools

Name:           libppd
Epoch:          1
Version:        2.0.0
Release:        10%{?dist}
Summary:        Library for retro-fitting legacy printer drivers

License:        Apache-2.0 WITH LLVM-exception
URL:            https://github.com/OpenPrinting/libppd
Source0:        %{URL}/releases/download/%{version}/%{name}-%{version}.tar.gz

Patch001: libppd-check-required-attrs.patch
Patch002: libppd-fix-delta-for-sizes.patch
Patch003: 0001-prevent-ppd-generation-based-on-invalid-ipp-response.patch
Patch004: 0001-Fix-issues-reported-by-OSH.patch

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: gettext-devel
BuildRequires: ghostscript >= 10.0.0
BuildRequires: git-core
BuildRequires: libtool
BuildRequires: make
BuildRequires: pkgconf-pkg-config
BuildRequires: pkgconfig(cups) >= 2.2.2
BuildRequires: pkgconfig(libcupsfilters) >= 2.0b3
BuildRequires: pkgconfig(zlib)
BuildRequires: poppler-utils
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{without tools}
Requires: cups
%else
Requires: %{name}-tools%{?_isa} = %{epoch}:%{version}-%{release}
%endif

Requires: ghostscript >= 10.0.0
Requires: poppler-utils

%description
Libppd provides all PPD related function/API which is going
to be removed from CUPS 3.X, but are still required for retro-fitting
support of legacy printers. The library is meant only for retro-fitting
printer applications, any new printer drivers have to be written as
native printer application without libppd.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{epoch}:%{version}-%{release}
Requires:       cups-devel
Requires:       libcupsfilters-devel

%description    devel
The %{name}-devel package contains libraries and header files for
developing retro-fitting printer applications.

%if %{with tools}
%package tools
Summary: PPD compiler tools and definition files
Requires: %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description tools
The package contains PPD compiler and definition files needed for generating
PPD files from *.drv files.
%endif

%prep
%autosetup -S git

%build
./autogen.sh

%configure\
  --disable-acroread\
  --disable-mutool\
  --disable-rpath\
  --disable-silent-rules\
  --disable-static\
%if %{with tools}
  --enable-ppdc-utils\
  --enable-testppdfile\
%else
  --disable-ppdc-utils\
  --disable-testppdfile\
%endif
  --with-pdftops=hybrid

sed -i -e 's! -shared ! -Wl,--as-needed\0!g' libtool

%make_build

%check
make check

%install
%make_install
find %{buildroot} -name '*.la' -exec rm -f {} ';'

rm -f %{buildroot}%{_pkgdocdir}/{LICENSE,NOTICE,COPYING}

rm -f %{buildroot}%{_pkgdocdir}/INSTALL

rm -f %{buildroot}%{_pkgdocdir}/CHANGES-1.x.md

%if %{without tools}
rm -rf %{buildroot}%{_datadir}/ppdc
%endif

%{?ldconfig_scriptlets}

%files
%license LICENSE NOTICE COPYING
%doc ABOUT-NLS AUTHORS CHANGES.md README.md
%{_libdir}/libppd.so.2*

%files devel
%{_docdir}/%{name}/CONTRIBUTING.md
%{_docdir}/%{name}/DEVELOPING.md
%dir %{_includedir}/ppd
%{_includedir}/ppd/ppd-filter.h
%{_includedir}/ppd/ppdc.h
%{_includedir}/ppd/ppd.h
%{_libdir}/libppd.so
%{_libdir}/pkgconfig/libppd.pc

%if %{with tools}
%files tools
%{_bindir}/ppdc
%{_bindir}/ppdhtml
%{_bindir}/ppdi
%{_bindir}/ppdmerge
%{_bindir}/ppdpo
%{_bindir}/testppdfile
%dir %{_datadir}/ppdc/
%{_datadir}/ppdc/epson.h
%{_datadir}/ppdc/font.defs
%{_datadir}/ppdc/hp.h
%{_datadir}/ppdc/label.h
%{_datadir}/ppdc/media.defs
%{_datadir}/ppdc/raster.defs
%endif
