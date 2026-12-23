%bcond check 1

%global projectname guest-components

Name:           trustee-guest-components
Version:        0.13.0
Release:        1%{?dist}
Summary:        Tools that run in confidential VMs, attest and get secrets from Trustee

License:        (MIT OR Apache-2.0) AND Unicode-DFS-2016 AND Apache-2.0 AND (Apache-2.0 OR Apache-2.0 WITH LLVM-exception OR MIT) AND (Apache-2.0 OR BSD-2-Clause OR MIT) AND (Apache-2.0 OR BSL-1.0) AND (Apache-2.0 OR MIT) AND ISC AND MIT AND (MIT OR Unlicense) AND MPL-2.0 AND Unicode-3.0

URL:            https://github.com/confidential-containers/guest-components
Source:         https://github.com/confidential-containers/%{projectname}/archive/refs/tags/v%{version}/%{projectname}-%{version}.tar.gz

Source1:        %{name}-%{version}-vendor.tar.xz
Patch1:         0001-darkcube-Remove-workspace-members-which-are-not-built.patch
Patch2:         0002-darkcube-AA-deps-crypto-default-to-openssl.patch
Patch3:         0003-darkcube-kbs_protocol-use-openssl-instead-of-rust-cryp.patch
Patch4:         0004-darkcube-attester-pick-attesters-in-all-attesters.patch
Patch5:         0005-darkcube-remove-ttrpc-dependency.patch
Patch6:         0006-darkcube-remove-jwt-simple-dependency.patch
Patch7:         0007-darkcube-remove-testcontainers-dependency.patch
Patch8:         0008-darkcube-rstest-0.23.patch
Patch9:         0009-darkcube-kbs-type-0.11.0.patch
Patch10:         0010-darkcube-tempfile-3.20.patch
Patch11:         0011-darkcube-tokio-1.45.patch
Patch12:         0012-darkcube-zeroize-1.8.1.patch
Patch13:         0013-darkcube-use-clap-4.2.7.patch
Patch14:         0014-darkcube-sev-6.2.1.patch
Patch15:         0015-darkcube-az-snp-vtpm-az-tdx-vtpm-0.7.4.patch

ExclusiveArch:  x86_64
BuildRequires:  rust-toolset
BuildRequires:  /usr/bin/pkg-config
BuildRequires:  openssl-devel
BuildRequires:  tpm2-tss-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
Running in a confidential VM, gather confidential-computing evidence,
send it to Trustee and get secrets.
A part of the confidential-containers project}

%description %{_description}

%prep
%autosetup -n %{projectname}-%{version} -p1 -a1
rm -f Cargo.lock
%cargo_prep -v vendor

%build
cd attestation-agent/kbs_protocol
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%{cargo_vendor_manifest}
mv LICENSE.dependencies ../../
mv cargo-vendor.txt     ../../
cd ../../
sed -i '/^attester /d'      cargo-vendor.txt
sed -i '/^crypto /d'        cargo-vendor.txt
sed -i '/^resource_uri /d'   cargo-vendor.txt
sed -i '/^sev /d'           cargo-vendor.txt

%install
cd attestation-agent/kbs_protocol
mkdir -p %{buildroot}%{_docdir}/%{name}
install -m 0644 src/bin/trustee-attester/README.md %{buildroot}%{_docdir}/%{name}/trustee-attester-README.md
%cargo_install

%if %{with check}
%check
cd attestation-agent/kbs_protocol
%cargo_test
%endif

%files
%license LICENSE
%license LICENSE.dependencies
%license cargo-vendor.txt
%doc README.md
%doc trustee-attester-README.md
%{_bindir}/trustee-attester
