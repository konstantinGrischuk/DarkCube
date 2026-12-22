%global libpqos_ver 7.0.0
%global desc %{expand: \
This package provides basic support for Intel Resource Director Technology
including, Cache Monitoring Technology (CMT), Memory Bandwidth Monitoring
(MBM), Cache Allocation Technology (CAT), Code and Data Prioritization
(CDP) and Memory Bandwidth Allocation (MBA).}

Name:		intel-cmt-cat
Version:	26.03
Release:	2%{?dist}
Summary:	Intel cache monitoring and allocation technology config tool

License:	BSD-3-Clause
URL: 		https://github.com/intel/intel-cmt-cat
Source: 	%{url}/archive/v%{version}/%{name}-%{version}.tar.gz

Patch0001:	0001-rdtset-close-inherited-fds-before-execvp.patch
Patch0002:	0002-libpqos-add-O_CLOEXEC-to-MSR-and-lock-fd-opens.patch
Patch0003:	0003-pqos-safe_fopen-use-O_NOFOLLOW-to-prevent-symlink-race.patch

ExclusiveArch:	x86_64

BuildRequires:	gcc
BuildRequires:	make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
%{desc}

%package devel
Summary:	Development files for %{name}
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel %{desc}

Development files.

%prep
%autosetup -p1 -n %{name}-%{version}

sed -i 's|\$(LIB_INSTALL_DIR)|$(DESTDIR)$(LIB_INSTALL_DIR)|g' lib/Makefile
sed -i 's|\$(HDR_DIR)|$(DESTDIR)$(HDR_DIR)|g' lib/Makefile
sed -i '/^[[:space:]]*ldconfig[[:space:]]*$/d' lib/Makefile

sed -i 's|\$(PREFIX)/bin|$(DESTDIR)$(PREFIX)/bin|g' pqos/Makefile
sed -i 's|^MAN_DIR *=.*|MAN_DIR = $(DESTDIR)%{_mandir}/man8|' pqos/Makefile

sed -i 's|\$(PREFIX)/bin|$(DESTDIR)$(PREFIX)/bin|g' rdtset/Makefile
sed -i 's|^MAN_DIR *=.*|MAN_DIR = $(DESTDIR)%{_mandir}/man8|' rdtset/Makefile

sed -i 's|\$(PREFIX)/bin|$(DESTDIR)$(PREFIX)/bin|g' tools/membw/Makefile
sed -i 's|^MAN_DIR *=.*|MAN_DIR = $(DESTDIR)%{_mandir}/man8|' tools/membw/Makefile

for mf in $(find . -name Makefile); do
    sed -i 's/^\(CFLAGS\)[[:space:]]*=/\1 +=/' "$mf"
    sed -i 's/^\(LDFLAGS\)[[:space:]]*=/\1 +=/' "$mf"
done

%build
%make_build

%install
%make_install PREFIX=%{_prefix} LIB_INSTALL_DIR=%{_libdir} HDR_DIR=%{_includedir} MANDIR=%{_mandir}

for tool in pqos pqos-msr pqos-os rdtset; do
    install -D -m 0755 %{buildroot}%{_bindir}/$tool %{buildroot}%{_sbindir}/$tool
    rm -f %{buildroot}%{_bindir}/$tool
done

%ldconfig_scriptlets

%files
%license LICENSE
%doc ChangeLog README.md
%{_bindir}/membw
%{_sbindir}/pqos
%{_sbindir}/pqos-msr
%{_sbindir}/pqos-os
%{_sbindir}/rdtset
%{_libdir}/libpqos.so.7
%{_libdir}/libpqos.so.%{libpqos_ver}
%{_mandir}/man8/membw.8*
%{_mandir}/man8/pqos.8*
%{_mandir}/man8/pqos-msr.8*
%{_mandir}/man8/pqos-os.8*
%{_mandir}/man8/rdtset.8*

%files -n %{name}-devel
%{_includedir}/pqos.h
%{_libdir}/libpqos.so
