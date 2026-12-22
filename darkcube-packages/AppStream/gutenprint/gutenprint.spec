
%global majminver $(echo %{version} | sed -E 's/\.[0-9]+$//')

%if 0%{?rhel} <= 8 || 0%{?fedora}
%bcond_without plugin
%else
%bcond_with plugin
%endif

%if 0%{?rhel} <= 9 || 0%{?fedora}
%bcond_without gtk2
%else
%bcond_with gtk2
%endif

%{!?_cups_datadir:%global _cups_datadir %(/usr/bin/pkg-config --variable=cups_datadir cups)}
%{!?_cups_serverroot:%global _cups_serverroot %(/usr/bin/pkg-config --variable=cups_serverroot cups)}

Name:           gutenprint
Summary:        Printer Drivers Package
Version:        5.3.4
Release:        18%{?dist}
URL:            http://gimp-print.sourceforge.net/
Source0:        http://downloads.sourceforge.net/gimp-print/%{name}-%{version}.tar.xz
Source1:        cups-genppdupdate.py.in
Patch0:         gutenprint-menu.patch
Patch1:         gutenprint-postscriptdriver.patch
Patch2:         gutenprint-yyin.patch
Patch3:         gutenprint-manpage.patch
Patch4:         gutenprint-python36syntax.patch
Patch5:         gutenprint-xmlfixes.patch
Patch6:         gutenprint-libusb-crash.patch
Patch7:         gutenprint-c99.patch
License:        GPL-2.0-or-later AND LGPL-2.0-or-later AND MIT AND GPL-3.0-or-later WITH Bison-exception-2.2

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: chrpath
BuildRequires: cups
BuildRequires: cups-devel
BuildRequires: cups-libs
BuildRequires: gcc
BuildRequires: gettext-devel
BuildRequires: libjpeg-devel
BuildRequires: libpng-devel
BuildRequires: libtiff-devel
BuildRequires: libtool
BuildRequires: make
BuildRequires: pkgconfig
BuildRequires: pkgconfig(libusb-1.0)
BuildRequires:  python3-cups
BuildRequires: python3-devel
BuildRequires: sed
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with plugin}
BuildRequires:  pkgconfig(gimpui-2.0)
%endif

%if %{with gtk2}
BuildRequires: pkgconfig(gtk+-2.0)
%endif

Requires:      cups-client%{?_isa}

%description
Gutenprint is a package of high quality printer drivers for Linux, BSD,
Solaris, IRIX, and other UNIX-alike operating systems.
Gutenprint was formerly called Gimp-Print.

%package doc
Summary:        Documentation for gutenprint

%description doc
Documentation for gutenprint.

%package libs
Summary:       libgutenprint library

%description libs
This package includes libgutenprint library, necessary to run gutenprint.

%if %{with gtk2}
%package libs-ui
Summary:       libgutenprintui2 library
Requires:      %{name}-libs%{?_isa} = %{version}-%{release}
Requires:      cups-client%{?_isa}

%description libs-ui
This package includes libgutenprintui2 library, which contains
GTK+ widgets, which may be used for print dialogs etc.
%endif

%package devel
Summary:        Library development files for gutenprint
Requires:       %{name}%{?_isa} = %{version}-%{release}
%if %{with gtk2}
Requires:       gtk2-devel
%endif

%description devel
This package contains headers and libraries required to build applications that
uses gutenprint package.

%if %{with plugin}
%package plugin
Summary:        GIMP plug-in for gutenprint
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       gimp

%description plugin
This package contains the gutenprint GIMP plug-in.

%package extras
Summary:        Sample test pattern generator for gutenprint-devel
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description extras
This package contains test pattern generator and the sample test pattern
that is used by gutenprint-devel package.
%endif

%package cups
Summary:        CUPS drivers for Canon, Epson, HP and compatible printers
Requires:       cups
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       python3
Requires:       python3-charset-normalizer

%description cups
This package contains native CUPS support for a wide range of Canon,
Epson, HP and compatible printers.

%prep
%setup -q -n %{name}-%{version}
%patch -P 0 -p1 -b .menu
%patch -P 1 -p1 -b .postscriptdriver
%patch -P 2 -p1 -b .yyin
%patch -P 3 -p1 -b .manpage

cp %{SOURCE1} src/cups/cups-genppdupdate.in

sed -i -e 's,^#!/usr/bin/python3,#!%{__python3},' src/cups/cups-genppdupdate.in

%patch -P 4 -p1 -b .python36syntax
%patch -P 5 -p1 -b .xmlfixes
%patch -P 6 -p1 -b .crash

%patch -P 7 -p1 -b .c99

%build
sed -i -e 's,^\(TESTS *=.*\) run-weavetest,\1,' test/Makefile.in

%configure --disable-dependency-tracking \
    --disable-static \
    --enable-samples \
    --enable-escputil \
    --enable-test \
    --disable-rpath \
    --enable-cups-1_2-enhancements \
    --disable-cups-ppds \
%if %{without gtk2}
    --disable-libgutenprintui2 \
%endif
    --enable-simplified-cups-ppds

%make_build

 
%install
%make_install

mkdir -p %{buildroot}%{_sbindir}

rm -rf %{buildroot}%{_datadir}/gutenprint/doc
rm -f %{buildroot}%{_datadir}/foomatic/kitload.log

rm -rf %{buildroot}%{_libdir}/gutenprint/%{majminver}/modules/*.la
rm -f %{buildroot}%{_cups_serverroot}/command.types

%find_lang %{name}
sed 's!%{_datadir}/locale/\([^/]*\)/LC_MESSAGES/gutenprint.mo!%{_datadir}/locale/\1/gutenprint_\1.po!g' %{name}.lang >%{name}-po.lang
rm -f %{name}.lang
%find_lang %{name} --all-name
cat %{name}-po.lang >>%{name}.lang

for file in \
  %{buildroot}%{_sbindir}/cups-genppd.%{majminver} \
%if %{with plugin}
  %{buildroot}%{_libdir}/gimp/*/plug-ins/* \
%endif
  %{buildroot}%{_libdir}/*.so.* \
  %{buildroot}%{_cups_serverbin}/driver/* \
  %{buildroot}%{_cups_serverbin}/filter/* \
  %{buildroot}%{_bindir}/*
do
  chrpath --delete ${file}
done

%if %{without plugin}
%{_bindir}/rm -f %{buildroot}%{_bindir}/testpattern \
%endif

%ldconfig_scriptlets libs
%ldconfig_scriptlets libs-ui

%post cups
%{_sbindir}/cups-genppdupdate >/dev/null 2>&1 || :
%{_bindir}/systemctl restart cups >/dev/null 2>&1 || :
exit 0

%files -f %{name}.lang
%license COPYING
%{_bindir}/escputil
%{_mandir}/man1/escputil.1*
%{_datadir}/%{name}
%{_libdir}/%{name}

%files doc
%doc AUTHORS NEWS README doc/FAQ.html doc/gutenprint-users-manual.odt doc/gutenprint-users-manual.pdf
%license COPYING

%files libs
%{_libdir}/libgutenprint.so.9
%{_libdir}/libgutenprint.so.9.5.0

%if %{with gtk2}
%files libs-ui
%{_libdir}/libgutenprintui2.so.2
%{_libdir}/libgutenprintui2.so.2.5.0
%endif

%files devel
%doc ChangeLog doc/developer/reference-html doc/developer/gutenprint.pdf
%doc doc/gutenprint
%{_includedir}/gutenprint/
%{_libdir}/*.so
%{_libdir}/pkgconfig/gutenprint.pc
%exclude %{_libdir}/*.la
%if %{with gtk2}
%doc doc/gutenprintui2
%{_includedir}/gutenprintui2/
%{_libdir}/pkgconfig/gutenprintui2.pc
%endif

%if %{with plugin}
%files plugin
%{_libdir}/gimp/*/plug-ins/gutenprint

%files extras
%doc
%{_bindir}/testpattern
%{_datadir}/gutenprint/samples/*
%endif

%files cups
%doc
%{_cups_datadir}/calibrate.ppm
%{_cups_datadir}/usb/net.sf.gimp-print.usb-quirks
%{_cups_serverbin}/filter/*
%{_cups_serverbin}/driver/*
%{_cups_serverbin}/backend/*
%{_bindir}/cups-calibrate
%{_sbindir}/cups-genppd*
%{_mandir}/man8/cups-calibrate.8*
%{_mandir}/man8/cups-genppd*8*.gz
