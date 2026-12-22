Name:          libservicelog
Version:       1.1.19
Release:       14%{?dist}
Summary:       Servicelog Database and Library

License:       LGPL-2.0-only AND GPL-2.0-or-later

URL:           https://github.com/power-ras/%{name}/releases
Source:        https://github.com/power-ras/%{name}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:       libservicelog.sysusers.conf

Patch0: libservicelog-1.1.9-libs.patch

BuildRequires: systemd-rpm-macros
%{?sysusers_requires_compat}
BuildRequires: sqlite-devel autoconf libtool bison librtas-devel flex
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

ExclusiveArch: ppc %{power64}

%description
The libservicelog package contains a library to create and maintain a
database for storing events related to system service.  This database
allows for the logging of serviceable and informational events, and for
the logging of service procedures that have been performed upon the system.

%package       devel
Summary:       Development files for %{name}
Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      pkgconfig sqlite-devel

%description   devel
Contains header files for building with libservicelog.

%prep
%setup -q
%patch 0 -p1 -b .libs

%build
autoreconf -fiv
%configure --disable-static
CFLAGS="%{optflags} -fPIC -DPIC"
CFLAGS=`echo $CFLAGS | sed 's/-Werror=format-security//'`
make CFLAGS="$CFLAGS" %{?_smp_mflags}

%install
make install DESTDIR=%{buildroot}
rm -f %{buildroot}%{_libdir}/*.la

install -m0644 -D %{SOURCE1} %{buildroot}%{_sysusersdir}/libservicelog.conf

%check
make check || true

%pre
%sysusers_create_compat %{SOURCE1}

%post -p /sbin/ldconfig

%postun -p /sbin/ldconfig

%files
%{!?_licensedir:%global license %%doc}
%license COPYING
%doc AUTHORS
%{_libdir}/libservicelog-*.so.*
%dir %attr(755, root, service) /var/lib/servicelog
%config(noreplace) %verify(not md5 size mtime) %attr(644,root,service) /var/lib/servicelog/servicelog.db
%{_sysusersdir}/libservicelog.conf

%files devel
%{_includedir}/servicelog-1
%{_libdir}/*.so
%{_libdir}/pkgconfig/servicelog-1.pc
