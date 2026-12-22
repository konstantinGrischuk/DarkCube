
%bcond check 1

%global cargo_install_lib 0

%global crate cbindgen

Name:           cbindgen
Version:        0.29.2
Release:        1%{?dist}
Summary:        Tool for generating C bindings to Rust code

License:        %{shrink:
    MPL-2.0 AND
    MIT AND
    Unicode-DFS-2016 AND
    (Apache-2.0 OR BSL-1.0) AND
    (Apache-2.0 OR MIT) AND
    (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND
    (Unlicense OR MIT)
}

URL:            https://crates.io/crates/cbindgen
Source:         %{crates_source}

Source1:        cbindgen-%{version}-vendor.tar.xz

BuildRequires:  rust-toolset
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with check}
BuildRequires:  /usr/bin/cython
BuildRequires:  /usr/bin/gcc
BuildRequires:  /usr/bin/g++
%endif

%global _description %{expand:
A tool for generating C bindings to Rust code.}

%description %{_description}

%files
%license LICENSE
%license LICENSE.dependencies
%license cargo-vendor.txt
%doc README.md
%doc contributing.md
%doc docs.md
%doc internals.md
%{_bindir}/cbindgen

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
%endif
