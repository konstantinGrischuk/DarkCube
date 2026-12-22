%bcond_without check

%if 0%{?rhel}
%global bundled_rust_deps 1
%else
%global bundled_rust_deps 0
%endif

%global crate sevctl

Name:           rust-sevctl
Version:        0.4.3
Release:        3%{?dist}
Summary:        Administrative utility for AMD SEV

License:        Apache-2.0
URL:            https://crates.io/crates/sevctl
Source0:        %{crates_source}
Source1:        LICENSE.dependencies
Source2:        %{crate}-%{version}-vendor.tar.xz

ExclusiveArch:  x86_64

%if 0%{?bundled_rust_deps}
BuildRequires:  rust-toolset
BuildRequires:  openssl-devel
%else
BuildRequires:  rust-packaging >= 21
%endif

%global _description %{expand:
Administrative utility for AMD SEV.}

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        Apache-2.0 AND MIT

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE
%license LICENSE.dependencies
%if 0%{?bundled_rust_deps}
%license cargo-vendor.txt
%endif
%doc README.md
%{_bindir}/sevctl

%prep
%autosetup -n %{crate}-%{version_no_tilde} -p1 %{?bundled_rust_deps:-a2}
cp -pav %{SOURCE1} .
%if 0%{?bundled_rust_deps}
%cargo_prep -v vendor
%else
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%if 0%{?bundled_rust_deps}
%cargo_vendor_manifest
%endif

%install
%cargo_install

%if %{with check}
%check
%cargo_test
%endif
