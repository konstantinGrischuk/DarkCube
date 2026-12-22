Name:		xcb-util-image
Version:	0.4.1
Release:	7%{?dist}
Summary:	Port of Xlib's XImage and XShmImage functions on top of libxcb
License:	X11-distribute-modifications-variant
URL:		http://xcb.freedesktop.org
Source0:	http://xcb.freedesktop.org/dist/%{name}-%{version}.tar.xz
BuildRequires:	make
BuildRequires:	gcc
BuildRequires:	pkgconfig(xcb-util) >= 0.3.8
BuildRequires:	m4
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
XCB util-image module provides the following library:

  - image: Port of Xlib's XImage and XShmImage functions.

%package	devel
Summary:	Development and header files for xcb-util-image
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	devel
Development files for xcb-util-image.

%prep
%setup -q

%build
%configure --with-pic --disable-static --disable-silent-rules
%make_build

%check
make check

%install
%make_install
rm %{buildroot}%{_libdir}/*.la

%ldconfig_post

%ldconfig_postun

%files
%doc README.md
%if 0%{?_licensedir:1}
%license COPYING
%else
%doc COPYING
%endif
%{_libdir}/*.so.*

%files devel
%doc NEWS
%{_libdir}/pkgconfig/*.pc
%{_libdir}/*.so
%{_includedir}/xcb/*.h
