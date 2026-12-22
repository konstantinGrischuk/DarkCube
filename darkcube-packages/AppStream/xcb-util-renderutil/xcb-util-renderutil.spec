Name:		xcb-util-renderutil
Version:	0.3.10
Release:	7%{?dist}
Summary:	Convenience functions for the Render extension
License:	X11-distribute-modifications-variant AND HPND-sell-variant
URL:		http://xcb.freedesktop.org
Source0:	http://xcb.freedesktop.org/dist/%{name}-%{version}.tar.xz
BuildRequires:	make
BuildRequires:	gcc
BuildRequires:	pkgconfig(xcb-util) >= 0.3.8
BuildRequires:	m4
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
XCB util-renderutil module provides the following library:

  - renderutil: Convenience functions for the Render extension.

%package	devel
Summary:	Development and header files for xcb-util-renderutil
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	devel
Development files for xcb-util-renderutil.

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
