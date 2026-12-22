
%bcond_without check

%global crate crypto-auditing-log-parser

%if 0%{?rhel}
%global bundled_rust_deps 1
%global __brp_mangle_shebangs_exclude_from ^/usr/src/debug/.*$
%else
%global bundled_rust_deps 0
%endif

Name:           rust-crypto-auditing-log-parser
Version:        0.3.2
Release:        1%{?dist}
Summary:        Event log parser for crypto-auditing project

License:        GPL-3.0-or-later
URL:            https://crates.io/crates/crypto-auditing-log-parser
Source0:         %{crates_source}
Source1:        %{crate}-%{version}-vendor.tar.xz
Source2:        query.conf

%if 0%{?bundled_rust_deps}
BuildRequires:  rust-toolset
BuildRequires:  clang
%else
BuildRequires:  cargo-rpm-macros >= 24
%endif

%global _description %{expand:
Event log parser for crypto-auditing project.}

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        GPL-3.0-or-later AND (Apache-2.0 OR BSL-1.0) AND (Apache-2.0 OR MIT) AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE
%license LICENSE.dependencies
%doc README.md
%{_bindir}/crau-query
%config(noreplace) %{_sysconfdir}/crypto-auditing/query.conf
%dir %{_sysconfdir}/crypto-auditing/

%prep
%autosetup -n %{crate}-%{version} -p1 %{?bundled_rust_deps:-a1}
%if 0%{?bundled_rust_deps}
%cargo_prep -v vendor
%else
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%cargo_install

mkdir -p $RPM_BUILD_ROOT%{_sysconfdir}/crypto-auditing
install -p -m 644 %{SOURCE2} $RPM_BUILD_ROOT%{_sysconfdir}/crypto-auditing

%if %{with check}
%check
%cargo_test
%endif
