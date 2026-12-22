
%bcond check 0

%global crate crypto-auditing-agent

%if 0%{?rhel}
%global bundled_rust_deps 1
%global __brp_mangle_shebangs_exclude_from ^/usr/src/debug/.*$
%else
%global bundled_rust_deps 0
%endif

Name:           rust-crypto-auditing-agent
Version:        0.3.2
Release:        1%{?dist}
Summary:        Event collector agent for crypto-auditing project

License:        GPL-3.0-or-later AND GPL-2.0-or-later
URL:            https://crates.io/crates/crypto-auditing-agent
Source0:        %{crates_source}
Source1:        %{crate}-%{version}-vendor.tar.xz
Source2:        agent.conf
Source3:        crau-agent.service
Source4:        crypto-auditing.sysusers
Patch10:        rust-crypto-auditing-agent-0.2.4-no-probe.patch

%if 0%{?bundled_rust_deps}
BuildRequires:  rust-toolset
BuildRequires:  clang
%else
BuildRequires:  cargo-rpm-macros >= 26
%endif
BuildRequires:  kernel-devel
BuildRequires:  libbpf-devel
BuildRequires:  bpftool
BuildRequires:  systemd-rpm-macros
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

ExcludeArch: i386 i686

%global _description %{expand:
Event collector agent for crypto-auditing project.}

%description %{_description}

%package     -n %{crate}
Summary:        %{summary}
License:        %{shrink:
    GPL-3.0-or-later AND
    Apache-2.0 AND
    BSD-2-Clause AND
    MIT AND
    Unicode-DFS-2016 AND
    (Apache-2.0 OR MIT) AND
    (LGPL-2.1-only OR BSD-2-Clause) AND
    (Unlicense OR MIT)
    }

%description -n %{crate} %{_description}

%files       -n %{crate}
%license LICENSE
%license LICENSE.GPL-2.0
%license LICENSE.LGPL-2.1
%license LICENSE.dependencies
%doc README.md
%{_bindir}/crau-agent
%attr(0755,root,root) %dir %{_sysconfdir}/crypto-auditing
%config(noreplace) %{_sysconfdir}/crypto-auditing/agent.conf
%dir %{_sysconfdir}/crypto-auditing/
%{_unitdir}/crau-agent.service
%{_sysusersdir}/crypto-auditing.conf
%attr(0755,crypto-auditing,crypto-auditing) %dir %{_localstatedir}/log/crypto-auditing

%post -n %{crate}
%systemd_post crau-agent.service

%preun -n %{crate}
%systemd_preun crau-agent.service

%postun -n %{crate}
%systemd_postun_with_restart crau-agent.service

%prep
%autosetup -n %{crate}-%{version} -N %{?bundled_rust_deps:-a1}
%autopatch -M 99 -p1
%if 0%{?bundled_rust_deps}
%cargo_prep -v vendor
%else
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif

cp $(rpm -ql kernel-devel | grep '/vmlinux.h$' | tail -1) src/bpf

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%cargo_install
mkdir -p $RPM_BUILD_ROOT%{_sysconfdir}/crypto-auditing
install -p -m 644 %{SOURCE2} $RPM_BUILD_ROOT%{_sysconfdir}/crypto-auditing

mkdir -p $RPM_BUILD_ROOT%{_unitdir}
install -p -m 644 %{SOURCE3} $RPM_BUILD_ROOT%{_unitdir}

mkdir -p $RPM_BUILD_ROOT%{_sysusersdir}
install -p -m 644 %{SOURCE4} $RPM_BUILD_ROOT%{_sysusersdir}/crypto-auditing.conf

mkdir -p $RPM_BUILD_ROOT%{_localstatedir}/log/crypto-auditing

%if %{with check}
%check
%cargo_test
%endif
