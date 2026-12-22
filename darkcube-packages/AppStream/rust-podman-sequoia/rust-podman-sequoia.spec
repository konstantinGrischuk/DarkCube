
%bcond check 1

%global cargo_install_lib 0

%global crate podman-sequoia
%global crate_version 0.4.0-pqc.3

%if 0%{?rhel}
%global bundled_rust_deps 1
%global __brp_mangle_shebangs_exclude_from ^/usr/src/debug/.*$
%else
%global bundled_rust_deps 0
%endif

Name:           rust-podman-sequoia
Version:        0.4.0~pqc.3
Release:        1%{?dist}
Summary:        Polyfill to use Sequoia as a signing backend for containers

License:        Apache-2.0
URL:            https://crates.io/crates/podman-sequoia
Source0:        %{crates_source %{crate} %{crate_version}}
Source1:        %{crate}-%{crate_version}-vendor.tar.xz
Patch:          podman-sequoia-fix-metadata.diff

%if 0%{?bundled_rust_deps}
BuildRequires:  rust-toolset
BuildRequires:  openssl-devel
BuildRequires:  sqlite-devel
%else
BuildRequires:  cargo-rpm-macros >= 26
%endif
BuildRequires:  clang-devel >= 3.5
BuildRequires:  capnproto
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
A polyfill to use Sequoia as a signing backend for containers.}

%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        ((MIT OR Apache-2.0) AND Unicode-DFS-2016) AND (0BSD OR MIT OR Apache-2.0) AND Apache-2.0 AND (Apache-2.0 OR MIT) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND (BSD-2-Clause OR Apache-2.0 OR MIT) AND BSD-3-Clause AND BSL-1.0 AND LGPL-2.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (MIT OR Zlib OR Apache-2.0) AND MPL-2.0 AND Unicode-3.0 AND (Unlicense OR MIT) AND Zlib

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE
%license LICENSE.dependencies
%doc README.md
%{_libdir}/libpodman_sequoia.so.*
%{_libdir}/libpodman_sequoia.so
%{_datadir}/containers/podman-sequoia/sequoia.h
%{_datadir}/containers/podman-sequoia/gosequoia.h
%{_datadir}/containers/podman-sequoia/gosequoia.c
%{_datadir}/containers/podman-sequoia/gosequoiafuncs.h

%prep
%autosetup -n %{crate}-%{crate_version} -N %{?bundled_rust_deps:-a1}
%autopatch -M 99 -p1
%if 0%{?bundled_rust_deps}
%cargo_prep -v vendor
%else
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif

%build
export PREFIX="%{_prefix}"
export LIBDIR="%{_libdir}"
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
mkdir -p %{buildroot}/%{_libdir}
cp -pav target/release/libpodman_sequoia.so %{buildroot}/%{_libdir}/libpodman_sequoia.so.0
ln -s libpodman_sequoia.so.0 %{buildroot}/%{_libdir}/libpodman_sequoia.so
mkdir -p %{buildroot}/%{_datadir}/containers/podman-sequoia
cp -pav target/release/bindings/*.[ch] %{buildroot}/%{_datadir}/containers/podman-sequoia/

%if %{with check}
%check
export SEQUOIA_CRYPTO_POLICY=/dev/null
%cargo_test -- -- --skip signature::tests::import_keys
%endif
