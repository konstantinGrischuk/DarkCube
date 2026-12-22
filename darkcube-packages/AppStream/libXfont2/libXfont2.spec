Summary: X.Org X11 libXfont2 runtime library
Name: libXfont2
Version: 2.0.6
Release: 7%{?dist}
License: BSD-2-Clause AND BSD-4-Clause-UC AND HPND-sell-variant AND MIT-open-group AND SMLNJ AND X11
URL: http://www.x.org

Source0: http://www.x.org/pub/individual/lib/%{name}-%{version}.tar.xz

BuildRequires: make
BuildRequires: autoconf automake libtool
BuildRequires: pkgconfig(fontsproto)
BuildRequires: xorg-x11-util-macros
BuildRequires: xorg-x11-xtrans-devel >= 1.0.3-3
BuildRequires: libfontenc-devel
BuildRequires: freetype-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch:         0001-bitscale-fix-integer-overflow-in-BitmapScaleBitmaps-.patch
Patch:         0002-pcfread-validate-bitmap-sizes-and-offsets-against-pe.patch
Patch:         0003-bitscale-add-bounds-check-to-computeProps-for-proper.patch
Patch:         0004-fserve-validate-num_chars-against-encoding-array-siz.patch
Patch:         0005-fserve-bounds-check-cumulative-glyph-data-writes-in-.patch

%description
X.Org X11 libXfont2 runtime library

%package devel
Summary: X.Org X11 libXfont2 development package
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: libfontenc-devel%{?_isa}

%description devel
X.Org X11 libXfont development package

%prep
%autosetup -p1

%build
autoreconf -v --install --force
export CFLAGS="$RPM_OPT_FLAGS -Os"
%configure --disable-static
make %{?_smp_mflags}  

%install
%make_install

rm -f $RPM_BUILD_ROOT%{_libdir}/*.la

%ldconfig_post
%ldconfig_postun

%files
%license COPYING
%doc AUTHORS README.md ChangeLog
%{_libdir}/libXfont2.so.2*

%files devel
%{_includedir}/X11/fonts/libxfont2.h
%{_libdir}/libXfont2.so
%{_libdir}/pkgconfig/xfont2.pc
