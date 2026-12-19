%global debug_package %{nil}

Name:           gost-engine
Version:        3.0.5
Release:        1%{?dist}
Summary:        GOST 2012 cryptographic engine for OpenSSL
License:        OpenSSL
URL:            https://github.com/gost-engine/engine
Source0:        https://github.com/gost-engine/engine/archive/refs/tags/v%{version}.tar.gz#/gost-engine-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  openssl-devel
BuildRequires:  pkgconfig
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       openssl-libs

%description
GOST engine provides implementations of Russian cryptographic
standards GOST R 34.10-2012 (digital signature), GOST R 34.11-2012
(hash function, Streebog) and GOST R 34.12-2015 (block ciphers,
Magma and Kuznyechik) for OpenSSL.

DarkCube OS includes this engine to support Russian Trusted
certificates and GOST TLS.

%package devel
Summary:        Development files for gost-engine
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and documentation for developing applications that use
the GOST engine.

%prep
%setup -q -n engine-%{version}

%build
%cmake \
    -DOPENSSL_ROOT_DIR=/usr \
    -DOPENSSL_ENGINES_DIR=%{_libdir}/engines-3 \
    -DOPENSSL_MODULES_DIR=%{_libdir}/ossl-modules \
    -DCMAKE_BUILD_TYPE=Release
%cmake_build

%install
%cmake_install

%files
# OpenSSL 3.5 удалил ENGINE API -> gost.so (engine) не собирается.
# Остаётся провайдер: gostprov.so (ossl-modules) + libgostprov.so.
%{_libdir}/ossl-modules/gostprov.so
%{_libdir}/libgostprov.so
%{_bindir}/gostsum
%{_bindir}/gost12sum
%{_mandir}/man1/gostsum.1.gz
%{_mandir}/man1/gost12sum.1.gz
%doc README.md

%files devel
%dir %{_datadir}/cmake/GostProvider
%{_datadir}/cmake/GostProvider/GostProviderConfig.cmake
%{_datadir}/cmake/GostProvider/GostProviderConfig-release.cmake
%doc README.md

%changelog
* Sat Dec 06 2026 DarkCube Packaging Team <packaging@darkcube.ru> - 3.0.0-1
- Initial package for DarkCube OS
