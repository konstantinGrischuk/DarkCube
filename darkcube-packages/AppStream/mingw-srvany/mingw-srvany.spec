%{?mingw_package_header}

%global mingw_build_win32 1
%global mingw_build_win64 0

Name:	        mingw-srvany
Version:        1.1
Release:        10%{?dist}
Summary:        Utility for creating services for Windows

License:        GPL-2.0-or-later
BuildArch:      noarch

URL:	        https://github.com/rwmjones/rhsrvany
Source0:        https://github.com/rwmjones/rhsrvany/archive/refs/tags/v%{version}.tar.gz#/rhsrvany-%{version}.tar.gz
Source1:        COPYING

BuildRequires:  make
BuildRequires:  automake autoconf libtool

BuildRequires:  mingw32-filesystem
BuildRequires:  mingw32-gcc
BuildRequires:  mingw32-gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Utility for creating a service from any MinGW Windows binary

%package -n mingw32-srvany
Summary:	Utility for creating services for Windows

%description -n mingw32-srvany
Utility for creating a service from any MinGW Windows binary

%{?mingw_debug_package}

%package redistributable
Summary:	Utility for creating services for Windows
Conflicts:	virt-v2v < 1:2.3.5-4

%description redistributable
srvany is a utility for creating a service from any MinGW Windows binary.
This package contains the binaries without any mingw toolchain dependencies,
for use with virt-v2v.

%prep
%setup -q -n rhsrvany-%{version}
cp %{SOURCE1} .

%build
autoreconf -i
%{mingw32_configure}
make %{?_smp_mflags}

%install
make DESTDIR=$RPM_BUILD_ROOT install
make DESTDIR=$RPM_BUILD_ROOT install bindir=%{_datadir}/virt-tools

%files -n mingw32-srvany
%doc COPYING
%{mingw32_bindir}/rhsrvany.exe
%{mingw32_bindir}/pnp_wait.exe

%files redistributable
%doc COPYING
%dir %{_datadir}/virt-tools/
%{_datadir}/virt-tools/rhsrvany.exe
%{_datadir}/virt-tools/pnp_wait.exe
%exclude /usr/lib/debug%{_datadir}/virt-tools/*.debug
