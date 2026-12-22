%global	project_name	idxd-config

Name:		accel-config
Version:	4.1.8
Release:	3%{?dist}
Summary:	Configure accelerator subsystem devices
License:	GPL-2.0-only
URL:		https://github.com/intel/%{project_name}
Source0:	%{URL}/archive/%{name}-v%{version}.tar.gz
Patch0:		0001-dsa_test-Use-syscall-write-to-submit-descriptor.patch
Patch1:		0002-Update-dsa_config_test_runner.sh.patch
Patch2:		0003-accel-config-Change-license-to-LGPL-2.1.patch
Patch3:		0004-accel-config-Add-options-for-subcommand-enable-disab.patch
Patch4:		0005-accel-config-Refine-the-Usage-of-enable-disable-devi.patch
Patch5:		0006-Add-decode-subcommand-info.patch
Patch6:		0007-Doc-Add-document-for-new-added-subcommand-info.patch
Patch7:		0008-accfg-enable.c-Remove-the-redundant-check.patch
Patch8:		0009-iaa_test-Use-syscall-write-to-submit-descriptor.patch
Patch9:		0010-accel_test-Setup-Memmap-for-Dedicated-workqueue.patch
Patch10:	0011-test-common-Conditionally-remove-the-module.patch
Patch11:	0012-test-Use-ENQCMD-for-Betch-Testing.patch
Patch12:	0013-test-dsa-Fix-typo-chekcing-checking.patch
Patch13:	0014-accfg-list-fix-typo-Momery-Memory.patch
Patch14:	0015-Documentation-fix-typo-limt-limit.patch

Requires:	%{name}-libs%{?_isa} = %{version}-%{release}
BuildRequires:	gcc
BuildRequires:	autoconf
BuildRequires:	asciidoc
BuildRequires:	xmlto
BuildRequires:	automake
BuildRequires:	libtool
BuildRequires:	openssl-devel
BuildRequires:	pkgconfig
BuildRequires:	pkgconfig(libkmod)
BuildRequires:	pkgconfig(uuid)
BuildRequires:	pkgconfig(json-c)
BuildRequires:	pkgconfig(libudev)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	systemd
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

ExclusiveArch:	%{ix86} x86_64

%description
Utility library for configuring the accelerator subsystem.

%package devel
Summary:	Development files for libaccfg
License:	LGPL-2.1-only
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}

%description devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package libs
Summary:	Configuration library for accelerator subsystem devices
License:	LGPL-2.1-only
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description libs
Libraries for %{name}.

%package test
Summary:        Tests for accel-config
License:        GPL-2.0-only
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description test
Tests for accel-config command.

%prep
%autosetup -p1 -n %{project_name}-%{name}-v%{version}

%build
echo %{version} > version
./autogen.sh
%configure --disable-static --disable-silent-rules --enable-test
%make_build

%install
%make_install
find $RPM_BUILD_ROOT -name '*.la' -exec rm -f {} ';'

%check
make check

%files
%license Documentation/COPYING licenses/BSD-MIT licenses/CC0
%license licenses/accel-config-licenses LICENSE_GPL_2_0
%{_bindir}/%{name}
%{_mandir}/man1/%{name}*
%{_sysconfdir}/%{name}/contrib/configs/*

%files libs
%doc README.md
%license Documentation/COPYING licenses/BSD-MIT licenses/CC0
%license licenses/accel-config-licenses accfg/lib/LICENSE_LGPL_2_1
%{_libdir}/lib%{name}.so.*

%files devel
%license Documentation/COPYING
%{_includedir}/%{name}/
%{_libdir}/lib%{name}.so
%{_libdir}/pkgconfig/lib%{name}.pc

%files test
%license Documentation/COPYING LICENSE_GPL_2_0
%doc test/README.md
%{_libexecdir}/accel-config/test/*
