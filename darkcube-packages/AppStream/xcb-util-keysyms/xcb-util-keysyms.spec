Name:		xcb-util-keysyms
Version:	0.4.1
Release:	7%{?dist}
Summary:	Standard X key constants and keycodes conversion on top of libxcb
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
XCB util-keysyms module provides the following library:

  - keysyms: Standard X key constants and conversion to/from keycodes.

%package	devel
Summary:	Development and header files for xcb-util-keysyms
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	devel
Development files for xcb-util-keysyms.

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
%{_libdir}/*.so.*

%files devel
%doc NEWS
%{_libdir}/pkgconfig/*.pc
%{_libdir}/*.so
%{_includedir}/xcb/*.h
