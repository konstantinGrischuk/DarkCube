
%global python3_pkgversion 3.14

%bcond_with tests

%global srcname cryptography

Name:           python%{python3_pkgversion}-%{srcname}
Version:        45.0.4
Release:        5%{?dist}
Summary:        PyCA's cryptography library

License:        (Apache-2.0 OR BSD-3-Clause) AND PSF-2.0 AND Apache-2.0 AND BSD-3-Clause AND MIT AND (MIT OR Apache-2.0)
URL:            https://cryptography.io/en/latest/
Source0:        https://github.com/pyca/cryptography/archive/%{version}/%{srcname}-%{version}.tar.gz
Source1:        cryptography-%{version}-vendor.tar.bz2
Source2:        conftest-skipper.py

Patch:          Replace-maturin-build-backend-with-setuptools-rust.patch

Patch:          CVE-2026-69248.patch

Patch:          CVE-2026-69249.patch

ExclusiveArch:  %{rust_arches}

BuildRequires:  openssl-devel
BuildRequires:  gcc
BuildRequires:  gnupg2
%if 0%{?fedora}
BuildRequires:  rust-packaging
%else
BuildRequires:  rust-toolset
%endif

BuildRequires:  python%{python3_pkgversion}-cffi >= 1.12
BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  python%{python3_pkgversion}-setuptools
BuildRequires:  python%{python3_pkgversion}-setuptools-rust >= 0.11.4
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with tests}
%if 0%{?fedora}
BuildRequires:  python%{python3_pkgversion}-certifi
BuildRequires:  python%{python3_pkgversion}-hypothesis >= 1.11.4
BuildRequires:  python%{python3_pkgversion}-iso8601
BuildRequires:  python%{python3_pkgversion}-pretend
BuildRequires:  python%{python3_pkgversion}-pytest-benchmark
BuildRequires:  python%{python3_pkgversion}-pytest-xdist
BuildRequires:  python%{python3_pkgversion}-pytz
%endif
BuildRequires:  python%{python3_pkgversion}-pytest >= 6.2.0
%endif

Requires:       openssl-libs
Requires:       python%{python3_pkgversion}-cffi >= 1.12

Provides: bundled(crate(asn1)) = 0.21.3
Provides: bundled(crate(asn1_derive)) = 0.21.3
Provides: bundled(crate(autocfg)) = 1.4.0
Provides: bundled(crate(base64)) = 0.22.1
Provides: bundled(crate(bitflags)) = 2.9.1
Provides: bundled(crate(cc)) = 1.2.23
Provides: bundled(crate(cfg-if)) = 1.0.0
Provides: bundled(crate(foreign-types)) = 0.3.2
Provides: bundled(crate(foreign-types-shared)) = 0.1.1
Provides: bundled(crate(heck)) = 0.5.0
Provides: bundled(crate(indoc)) = 2.0.6
Provides: bundled(crate(itoa)) = 1.0.15
Provides: bundled(crate(libc)) = 0.2.172
Provides: bundled(crate(memoffset)) = 0.9.1
Provides: bundled(crate(once_cell)) = 1.21.3
Provides: bundled(crate(openssl)) = 0.10.72
Provides: bundled(crate(openssl-macros)) = 0.1.1
Provides: bundled(crate(openssl-sys)) = 0.9.108
Provides: bundled(crate(pem)) = 3.0.5
Provides: bundled(crate(pkg-config)) = 0.3.32
Provides: bundled(crate(portable-atomic)) = 1.11.0
Provides: bundled(crate(proc-macro2)) = 1.0.95
Provides: bundled(crate(pyo3)) = 0.25.0
Provides: bundled(crate(pyo3-build-config)) = 0.25.0
Provides: bundled(crate(pyo3-ffi)) = 0.25.0
Provides: bundled(crate(pyo3-macros)) = 0.25.0
Provides: bundled(crate(pyo3-macros-backend)) = 0.25.0
Provides: bundled(crate(quote)) = 1.0.40
Provides: bundled(crate(self_cell)) = 1.2.0
Provides: bundled(crate(shlex)) = 1.3.0
Provides: bundled(crate(syn)) = 2.0.101
Provides: bundled(crate(target-lexicon)) = 0.13.2
Provides: bundled(crate(unicode-ident)) = 1.0.18
Provides: bundled(crate(unindent)) = 0.2.4
Provides: bundled(crate(vcpkg)) = 0.2.15

Provides: bundled(crate(cryptography-cffi)) = 0.1.0
Provides: bundled(crate(cryptography-crypto)) = 0.1.0
Provides: bundled(crate(cryptography-keepalive)) = 0.1.0
Provides: bundled(crate(cryptography-key-parsing)) = 0.1.0
Provides: bundled(crate(cryptography-rust)) = 0.1.0
Provides: bundled(crate(cryptography-x509)) = 0.1.0
Provides: bundled(crate(cryptography-x509-verification)) = 0.1.0
Provides: bundled(crate(cryptography-openssl)) = 0.1.0

%description
cryptography is a package designed to expose cryptographic primitives and
recipes to Python developers.

%prep
%autosetup -p1 %{!?fedora:-a1} -n %{srcname}-%{version}
%if 0%{?fedora}
%cargo_prep
sed -i 's/locked = true//g' pyproject.toml
%else
%cargo_prep -v vendor
%endif

%if ! 0%{?fedora}
sed -i 's,--benchmark-disable,,' pyproject.toml
%endif

%generate_buildrequires
%pyproject_buildrequires
%if 0%{?fedora}
%cargo_generate_buildrequires
%endif

%build
export RUSTFLAGS="%build_rustflags"
export OPENSSL_NO_VENDOR=1
export CFLAGS="${CFLAGS} -DOPENSSL_NO_ENGINE=1 "
%pyproject_wheel

%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%if ! 0%{?fedora}
%cargo_vendor_manifest
%endif

%install
find . -name .keep -print -delete
find . -name Cargo.toml -print -delete
%pyproject_install
%pyproject_save_files %{srcname}

%check
%if %{with tests}
%if 0%{?rhel}
rm -rf tests/bench tests/hypothesis
cat < %{SOURCE2} >> tests/conftest.py
%endif

export OPENSSL_ENABLE_SHA1_SIGNATURES=yes

PYTHONPATH=${PWD}/vectors:%{buildroot}%{python3_sitearch} \
    %{__python3} -m pytest \
    --ignore vendor \
    -k "not (test_buffer_protocol_alternate_modes or test_dh_parameters_supported or test_load_ecdsa_no_named_curve or test_decrypt_invalid_decrypt or test_openssl_memleak or test_load_invalid_ec_key_from_pem)"
%endif

%files -n python%{python3_pkgversion}-%{srcname} -f %{pyproject_files}
%doc README.rst docs
%license LICENSE LICENSE.APACHE LICENSE.BSD
%license LICENSE.dependencies
%if ! 0%{?fedora}
%license cargo-vendor.txt
%endif
