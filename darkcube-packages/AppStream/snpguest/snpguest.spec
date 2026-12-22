%bcond check 1

%global version 0.8.3
%global crate snpguest

Name:           snpguest
Version:        %{version}
Release:        1%{?dist}
Summary:        A CLI tool for interacting with SEV-SNP guest environment

URL:            https://github.com/virtee/%{crate}
Source:         https://github.com/virtee/%{crate}/archive/refs/tags/%{crate}-%{version}.tar.gz
Source1:        https://github.com/virtee/%{crate}/releases/download/v%{version}/%{crate}-%{version}-vendor.tar.gz
Patch:          snpguest-remove-openssl-vendored-dependency.diff

ExclusiveArch:  x86_64

License: Apache-2.0 AND BSD-3-Clause AND MIT AND MPL-2.0 AND Unicode-DFS-2016 AND (Apache-2.0 OR MIT) AND (Unlicense OR MIT)

BuildRequires:  rust-toolset
BuildRequires:  /usr/bin/pkg-config
BuildRequires:  openssl-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
Administrative utility for AMD SEV-SNP.}

%description %{_description}

%files
%license LICENSE
%license LICENSE.dependencies
%doc README.md
%{_bindir}/snpguest

%prep
%autosetup -n %{crate}-%{version} -p1 -a1
rm -rf Cargo.lock
%cargo_prep -v vendor

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%cargo_install

%if %{with check}
%check
%cargo_test
%endif
