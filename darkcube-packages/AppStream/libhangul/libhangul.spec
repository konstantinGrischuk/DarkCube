Name:		libhangul
Version:	0.1.0
Release:	33%{?dist}

License:	LGPL-2.1-or-later
URL:		https://github.com/libhangul/libhangul
Source0:	https://libhangul.googlecode.com/files/libhangul-%{version}.tar.gz

Summary:	Hangul input library
BuildRequires:	  gettext-devel, automake, libtool
BuildRequires:	  make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
libhangul provides common features for Hangul input method programs.

%package devel
Summary:	Development files for libhangul
Requires:	%{name} = %{version}-%{release}
Requires:	pkgconfig
%description devel
This package contains development files necessary to develop programs
providing Hangul input.

%prep
%setup -q

%build
autoreconf -fi
%configure --disable-static

make %{?_smp_mflags}

%install
make install DESTDIR=$RPM_BUILD_ROOT INSTALL="install -p"

rm $RPM_BUILD_ROOT%{_libdir}/%{name}.la
%find_lang %{name}

%ldconfig_scriptlets

%files -f %{name}.lang
%doc AUTHORS COPYING ChangeLog NEWS README
%{_libdir}/lib*.so.*
%{_datadir}/%{name}
%{_bindir}/hangul

%files devel
%{_includedir}/hangul-*
%{_libdir}/pkgconfig/*.pc
%{_libdir}/*.so
