%bcond_without check

Summary:       A library of functions for manipulating PNG image format files
Name:          libpng
Epoch:         2
Version:       1.6.40
Release:       11%{?dist}.1
License:       zlib
URL:           http://www.libpng.org/pub/png/

Source0:       https://github.com/glennrp/%{name}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:       pngusr.dfa
Patch0:        libpng-multilib.patch
Patch1:        libpng-1.6.40-nomore_neon_asm.patch
Patch2:        libpng-1.6.40-fix_sast.patch
Patch3:        libpng-1.6-CVE-2025-64720.patch
Patch4:        libpng-1.6-CVE-2025-65018_p1of2.patch
Patch5:        libpng-1.6-CVE-2025-65018_p2of2.patch
Patch6:        libpng-1.6-CVE-2025-66293_p1of2.patch
Patch7:        libpng-1.6-CVE-2025-66293_p2of2.patch
Patch8:        libpng-1.6-cve-2026-22695.patch
Patch9:        libpng-1.6-cve-2026-22801.patch
Patch10:       libpng-1.6-cve-2026-25646.patch
Patch11:       libpng-1.6-CVE-2026-33636.patch
Patch12:       libpng-1.6-CVE-2026-33416_p1of5.patch
Patch13:       libpng-1.6-CVE-2026-33416_p2of5.patch
Patch14:       libpng-1.6-CVE-2026-33416_p3of5.patch
Patch15:       libpng-1.6-CVE-2026-33416_p4of5.patch
Patch16:       libpng-1.6-CVE-2026-33416_p5of5.patch

BuildRequires: gcc
BuildRequires: zlib-devel
BuildRequires: autoconf automake libtool
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
The libpng package contains a library of functions for creating and
manipulating PNG (Portable Network Graphics) image format files.  PNG
is a bit-mapped graphics format similar to the GIF format.  PNG was
created to replace the GIF format, since GIF uses a patented data
compression algorithm.

Libpng should be installed if you need to manipulate PNG format image
files.

%package devel
Summary:       Development tools for programs to manipulate PNG image format files
Requires:      %{name}%{?_isa} = %{epoch}:%{version}-%{release}
Requires:      zlib-devel%{?_isa} pkgconfig

%description devel
The libpng-devel package contains header files and documentation necessary
for developing programs using the PNG (Portable Network Graphics) library.

If you want to develop programs which will manipulate PNG image format
files, you should install libpng-devel.  You'll also need to install
the libpng package.

%package static
Summary:       Static PNG image format file library
Requires:      %{name}-devel%{?_isa} = %{epoch}:%{version}-%{release}

%description static
The libpng-static package contains the statically linkable version of libpng.
Linking to static libraries is discouraged for most applications, but it is
necessary for some boot packages.

%package tools
Summary:       Tools for PNG image format file library
Requires:      %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description tools
The libpng-tools package contains tools used by the authors of libpng.

%prep
%setup -q
cp -p %{SOURCE1} .

%patch -P 0 -p1
%patch -P 1 -p1 -b .nomore_neon_asm
%patch -P 2 -p1 -b .fix_sast
%patch -P 3 -p1 -b .CVE-2025-64720
%patch -P 4 -p1 -b .CVE-2025-65018_p1of2
%patch -P 5 -p1 -b .CVE-2025-65018_p2of2
%patch -P 6 -p1 -b .CVE-2025-66293_p1of2
%patch -P 7 -p1 -b .CVE-2025-66293_p2of2
%patch -P 8 -p1 -b .cve-2026-22695
%patch -P 9 -p1 -b .cve-2026-22801
%patch -P 10 -p1 -b .cve-2026-25646
%patch -P 11 -p1 -b .CVE-2026-33636
%patch -P 12 -p1 -b .CVE-2026-33416_p1of4
%patch -P 13 -p1 -b .CVE-2026-33416_p2of4
%patch -P 14 -p1 -b .CVE-2026-33416_p3of5
%patch -P 15 -p1 -b .CVE-2026-33416_p4of5
%patch -P 16 -p1 -b .CVE-2026-33416_p5of5

%build
autoreconf -vif
%configure
%make_build DFA_XTRA=pngusr.dfa

%install
%make_install

rm -f $RPM_BUILD_ROOT%{_libdir}/*.la

%if 0%{?with_check}
%check
make check
%endif

%ldconfig_scriptlets

%files
%{!?_licensedir:%global license %%doc}
%license LICENSE
%{_libdir}/libpng16.so.*
%{_mandir}/man5/*

%files devel
%doc libpng-manual.txt example.c TODO CHANGES
%{_bindir}/*
%{_includedir}/*
%{_libdir}/libpng*.so
%{_libdir}/pkgconfig/libpng*.pc
%{_mandir}/man3/*

%files static
%{_libdir}/libpng*.a

%files tools
%{_bindir}/pngfix
