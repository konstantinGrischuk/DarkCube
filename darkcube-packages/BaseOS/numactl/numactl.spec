Name:		numactl
Summary:	Library for tuning for Non Uniform Memory Access machines
Version:	2.0.19
Release:	3%{?dist}
License:	GPL-2.0-only
URL:		https://github.com/numactl/numactl
Source0:	%{url}/releases/download/v%{version}/%{name}-%{version}.tar.gz

BuildRequires: make
BuildRequires: libtool automake autoconf
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

ExcludeArch: s390 %{arm}

Patch001: 0001-libnuma.c-Introduce-numa_preferred_err.patch
Patch002: 0002-doc-Update-man-for-numa_preferred_err.patch
Patch003: 0003-numastat-command-fails-on-LPAR-which-is-not-having-n.patch

%description
Simple NUMA policy support. It consists of a numactl program to run
other programs with a specific NUMA policy.

%package libs
Summary: libnuma libraries
Requires: %{name}-libs = %{version}-%{release}
License: LGPL-2.1-only AND GPL-2.0-only

%description libs
numactl-libs provides libnuma, a library to do allocations with
NUMA policy in applications.

%package devel
Summary: Development package for building Applications that use numa
Requires: %{name}-libs = %{version}-%{release}
License: LGPL-2.1-only AND GPL-2.0-only

%description devel
Provides development headers for numa library calls

%prep
%autosetup
autoreconf -i

%build
%configure --prefix=/usr --libdir=%{_libdir}
%make_build

%install
rm -rf $RPM_BUILD_ROOT
%make_install

%ldconfig_scriptlets
%ldconfig_scriptlets libs

%files
%doc README.md
%{_bindir}/numactl
%{_bindir}/numademo
%{_bindir}/numastat
%{_bindir}/memhog
%{_bindir}/migspeed
%{_bindir}/migratepages
%{_mandir}/man8/*.8*
%exclude %{_mandir}/man2/*.2*

%files libs
%{_libdir}/libnuma.so.1.0.0
%{_libdir}/libnuma.so.1

%files devel
%{_libdir}/libnuma.so
%exclude %{_libdir}/libnuma.a
%{_libdir}/pkgconfig/numa.pc
%{_includedir}/numa.h
%{_includedir}/numaif.h
%{_includedir}/numacompat1.h
%{_mandir}/man3/*.3*
