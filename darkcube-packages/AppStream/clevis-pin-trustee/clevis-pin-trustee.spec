
%if 0%{?rhel} || 0%{?epel}
%global bundled_rust_deps 1
%else
%global bundled_rust_deps 1
%endif

%global upstream_version 0.1.0

Name:           clevis-pin-trustee
Version:        %{upstream_version}
Release:        4%{?dist}
Summary:        Clevis PIN for Trustee attestation

License:        MIT
URL:            https://github.com/latchset/%{name}
Source0:        https://github.com/latchset/%{name}/archive/refs/tags/v%{upstream_version}.tar.gz#/%{name}-%{upstream_version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.zstd

%if 0%{?bundled_rust_deps}
BuildRequires:  rust-toolset
%else
BuildRequires:  rust-packaging >= 25
%endif
BuildRequires:  openssl-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       clevis
Requires:       jose

%description
clevis-pin-trustee is a Clevis PIN that implements encryption and decryption
operations using remote attestation via a Trustee server. It enables automated
unlocking of LUKS-encrypted volumes in confidential computing environments by
fetching encryption keys from Trustee servers after successful attestation.

%prep
%autosetup -n %{name}-%{upstream_version} %{?bundled_rust_deps:-a1}

%if 0%{?bundled_rust_deps}
%cargo_prep -v vendor
%endif

%build
%cargo_build

%install
install -D -m 0755 target/release/clevis-pin-trustee %{buildroot}%{_bindir}/clevis-pin-trustee

install -D -m 0755 clevis-encrypt-trustee %{buildroot}%{_bindir}/clevis-encrypt-trustee
install -D -m 0755 clevis-decrypt-trustee %{buildroot}%{_bindir}/clevis-decrypt-trustee

%check
%cargo_test

%files
%{_bindir}/%{name}
%{_bindir}/clevis-encrypt-trustee
%{_bindir}/clevis-decrypt-trustee
