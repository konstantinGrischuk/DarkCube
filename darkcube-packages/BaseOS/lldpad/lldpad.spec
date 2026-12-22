%global _default_patch_fuzz 2

%global _hardened_build 1

%global forgeurl    https://github.com/intel/openlldp/
%global branch      branch-1.1
%global commit      f1dd9eb961fab06723d2bedb2f7e2b81e45ee9ab
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global forgesetupargs -n openlldp-%{version} -p1

Name:               lldpad
Version:            1.1.1
Release:            4.git%{shortcommit}%{?dist}
Summary:            Intel LLDP Agent
%forgemeta

License:            GPL-2.0-only
URL:                %{forgeurl}
Source0:            %{forgesource}#/%{name}-%{version}.tar.gz
Patch1:             0001-patch-to-latest.patch
Patch2:             0002-do-not-remove-config.patch
Patch3:             0003-Protect-uses-of-select.patch
Patch4:             0004-fix-lldpad-netlink-heap-access.patch

BuildRequires:      automake autoconf
BuildRequires:      flex
BuildRequires:      kernel-headers
BuildRequires:      libconfig-devel
BuildRequires:      libnl3-devel
BuildRequires:      libtool
BuildRequires:      make
BuildRequires:      readline-devel
BuildRequires:      systemd
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:           libconfig
Requires:           libnl3
Requires:           readline

Requires(post):     systemd
Requires(preun):    systemd
Requires(postun):   systemd

%description
This package contains the Linux user space daemon and configuration tool for
Intel LLDP Agent with Enhanced Ethernet support for the Data Center.

%package            devel
Summary:            Development files for %{name}
Requires:           %{name}%{?_isa} = %{version}-%{release}
Provides:           dcbd-devel = %{version}-%{release}
Obsoletes:          dcbd-devel < 0.9.26

%description devel
The %{name}-devel package contains header files for developing applications
that use %{name}.

%prep
%forgeautosetup

%build
./bootstrap.sh
CFLAGS=${CFLAGS:-%optflags -Wno-error -fcommon}; export CFLAGS;
%configure --disable-static
sed -i -e 's! \\\$compiler_flags !&\\\$CFLAGS \\\$LDFLAGS !' libtool
make %{?_smp_mflags}

%install
make install DESTDIR=%{buildroot}
mkdir -p %{buildroot}%{_sharedstatedir}/%{name}
rm -f %{buildroot}%{_libdir}/liblldp_clif.la

%post
%systemd_post %{name}.service %{name}.socket

%preun
%systemd_preun %{name}.service %{name}.socket

%postun
%systemd_postun_with_restart %{name}.service %{name}.socket

%files
%doc COPYING README ChangeLog
%{_sbindir}/*
%{_libdir}/liblldp_clif.so.*
%dir %{_sharedstatedir}/%{name}
%{_unitdir}/%{name}.service
%{_unitdir}/%{name}.socket
%{_sysconfdir}/bash_completion.d/*
%{_mandir}/man3/*
%{_mandir}/man8/*

%files devel
%{_includedir}/*
%{_libdir}/pkgconfig/*.pc
%{_libdir}/liblldp_clif.so
