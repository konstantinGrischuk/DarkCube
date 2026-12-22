
%bcond check 1

%global crate bindgen-cli

Name:           rust-bindgen-cli
Version:        0.72.1
Release:        1%{?dist}
Summary:        Automatically generates Rust FFI bindings to C and C++ libraries

License:        BSD-3-Clause
URL:            https://crates.io/crates/bindgen-cli
Source:         %{crates_source}

Source1:        bindgen-cli-%{version}-vendor.tar.xz

BuildRequires:  rust-toolset

%global _description %{expand:
Automatically generates Rust FFI bindings to C and C++ libraries.}

%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        %{shrink:
    BSD-3-Clause AND
    Apache-2.0 AND
    ISC AND
    MIT AND
    Unicode-3.0 AND
    (Apache-2.0 OR MIT) AND
    (Unlicense OR MIT)
}

Provides:       bindgen = %{version}-%{release}
Obsoletes:      bindgen < 0.61

Requires:       clang-libs
BuildRequires:  clang-libs
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE
%license LICENSE.dependencies
%license cargo-vendor.txt
%doc README.md
%{_bindir}/bindgen

%prep
%autosetup -n %{crate}-%{version} -p1 -a1
%cargo_prep -v vendor

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%{cargo_vendor_manifest}

%install
%cargo_install

%if %{with check}
%check
%cargo_test
%{cargo_test} --package bindgen
%endif
