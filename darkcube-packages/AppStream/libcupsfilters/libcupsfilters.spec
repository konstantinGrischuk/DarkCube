%global _hardened_build 1

Name: libcupsfilters
Epoch: 1
Version: 2.0.0
Release: 13%{?dist}
Summary: Library for developing printing filters
License: Apache-2.0 WITH LLVM-exception
URL: https://github.com/OpenPrinting/libcupsfilters
Source0: %{URL}/releases/download/%{version}/%{name}-%{version}.tar.gz

Patch001: libcf-color-raster-printing.patch
Patch002: 0001-cfImageCMYKToCMY-Fixed-copy-and-paste-error.patch
Patch003: 0001-cfgetprinterattributes5-validate-response-attributes.patch
Patch004: 0001-Fix-issues-reported-by-OpenScanHub-79.patch
Patch005: 0001-bannertopdf.c-Fix-segfault-when-printing-banners-tes.patch
Patch0006: 0001-configure.ac-Make-CJK-fonts-name-configurable.patch
Patch0007: libcupsfilters-2.0.0-CVE-2026-64612.patch
Patch0008: libcupsfilters-2.0.0-CVE-2026-64611.patch

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: dejavu-sans-fonts
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: gettext-devel
BuildRequires: ghostscript >= 10.0.0
BuildRequires: git-core
BuildRequires: libtool
BuildRequires: make
BuildRequires: pkgconf-pkg-config
BuildRequires: pkgconfig(cups) >= 2.2.2
BuildRequires: pkgconfig(dbus-1)
BuildRequires: pkgconfig(fontconfig)
BuildRequires: pkgconfig(lcms2)
BuildRequires: pkgconfig(libexif)
BuildRequires: pkgconfig(libjpeg)
BuildRequires: pkgconfig(libpng)
BuildRequires: pkgconfig(libqpdf) >= 10.3.2
BuildRequires: pkgconfig(libtiff-4)
BuildRequires: pkgconfig(poppler-cpp)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Obsoletes: cups-filters-libs < 2.0

Recommends: liberation-mono-fonts

Requires: colord
Requires: cups-filesystem
Requires: ghostscript >= 10.0.0

%description
Libcupsfilters provides a library, which implements common functions used
in cups-browsed daemon and printing filters, and additional files
as banner templates and character sets. The filters are used in CUPS daemon
and in printer applications.

%package devel
Summary: Development files for libcupsfilters

Conflicts: cups-filters-devel{?_isa} < 2.0
Obsoletes: cups-filters-devel < 2.0
Provides: cups-filters-devel = %{epoch}:%{version}-%{release}

Requires: %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description devel
Development files for OpenPrinting cupsfilters library.

%prep
%autosetup -S git

%build
./autogen.sh

%configure --disable-mutool\
 --disable-rpath\
 --disable-silent-rules\
 --disable-static\
 --enable-dbus \
 --with-cjk-fonts=droidsansfallback

sed -i -e 's! -shared ! -Wl,--as-needed\0!g' libtool

%make_build

%check
make check

%install
%make_install
find %{buildroot} -name '*.la' -exec rm -f {} ';'

mkdir -p %{buildroot}%{_pkgdocdir}/fontembed/
install -p -m 0644 cupsfilters/fontembed/README %{buildroot}%{_pkgdocdir}/fontembed/README

rm -f %{buildroot}%{_datadir}/cups/data/*.odt

rm -f %{buildroot}%{_pkgdocdir}/{INSTALL,ABOUT-NLS}

rm -f %{buildroot}%{_pkgdocdir}/{LICENSE,COPYING,NOTICE}

%{?ldconfig_scriptlets}

%files
%license COPYING LICENSE NOTICE
%dir %{_datadir}/cups/banners
%{_datadir}/cups/banners/classified
%{_datadir}/cups/banners/confidential
%{_datadir}/cups/banners/form
%{_datadir}/cups/banners/secret
%{_datadir}/cups/banners/standard
%{_datadir}/cups/banners/topsecret
%{_datadir}/cups/banners/unclassified
%dir %{_datadir}/cups/charsets
%{_datadir}/cups/charsets/pdf.utf-8
%{_datadir}/cups/charsets/pdf.utf-8.heavy
%{_datadir}/cups/charsets/pdf.utf-8.simple
%{_datadir}/cups/data/classified.pdf
%{_datadir}/cups/data/confidential.pdf
%{_datadir}/cups/data/default-testpage.pdf
%{_datadir}/cups/data/default.pdf
%{_datadir}/cups/data/form_english.pdf
%{_datadir}/cups/data/form_russian.pdf
%{_datadir}/cups/data/secret.pdf
%{_datadir}/cups/data/standard.pdf
%{_datadir}/cups/data/testprint
%{_datadir}/cups/data/topsecret.pdf
%{_datadir}/cups/data/unclassified.pdf
%doc AUTHORS CHANGES.md CHANGES-1.x.md README.md
%dir %{_docdir}/%{name}/fontembed
%{_docdir}/%{name}/fontembed/README
%{_libdir}/libcupsfilters.so.2*

%files devel
%{_docdir}/%{name}/CONTRIBUTING.md
%{_docdir}/%{name}/DEVELOPING.md
%dir %{_includedir}/cupsfilters
%{_includedir}/cupsfilters/*
%{_libdir}/libcupsfilters.so
%{_libdir}/pkgconfig/libcupsfilters.pc
