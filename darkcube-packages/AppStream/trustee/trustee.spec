
%bcond check 1

%if 0%{?rhel}
%bcond_without bundle_rust_deps
%else
%bcond_with bundle_rust_deps
%endif

Name:           trustee
Version:        0.15.0
Release:        2%{?dist}
Summary:        Tools and components for attesting confidential guests and providing secrets

License:        %{shrink: Apache-2.0 AND
                         (Apache-2.0 OR BSL-1.0) AND
                          BSD-2-Clause AND
                          BSD-3-Clause AND
                          ISC AND
                          MIT AND
                          MPL-2.0 AND
                          Unicode-DFS-2016 AND
                          Unicode-3.0 AND
                          Zlib}
URL:            https://github.com/confidential-containers/trustee
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz
Source1:        https://github.com/confidential-containers/guest-components/archive/refs/tags/v%{version}/guest-components-%{version}.tar.gz
Source2:		trustee-%{version}-vendor.tar.zstd

Patch: 0001-restrict-workspace-members-to-kbs-only.patch
Patch: 0002-kbs-remove-built-in-attestation-service-for-lightwei.patch
Patch: 0003-kbs-replace-concat-kdf-dependency-with-internal-impl.patch
Patch: 0004-Refactor-kbs-replace-jwt-simple-with-jsonwebtoken-in.patch
Patch: 0005-Refactor-deps-align-crate-versions-with-darkcube-upstr.patch
Patch: 0006-replace-derivative-with-educe-for-debug-derivation.patch
Patch: 0007-replace-git-dependencies-with-path-registry-deps-for.patch
Patch: 0008-guard-RVPS-import-in-config-tests.patch

%if %{with bundle_rust_deps}
BuildRequires:  rust-toolset
BuildRequires:  pkgconfig(openssl)
%else
BuildRequires:  cargo-rpm-macros
%endif
BuildRequires:  git-core
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Tools and components for attesting confidential guests and providing secrets to 
them. Collectively, these components are known as Trustee. Trustee typically
operates on behalf of the guest owner and interacts remotely with guest
components, providing the necessary services for Attestation and Secret
Delivery.

%package kbs
Summary:        Key Broker Service for Confidential Computing
Requires:       openssl

%description kbs
The Key Broker Service (KBS) is a key management component for Confidential
Computing scenarios. It provides secure key distribution for confidential
containers and virtual machines. KBS supports multiple backend storage
systems and attestation services.

%prep
%autosetup -n trustee-%{version} -a1 -S git

%if %{with bundle_rust_deps}
tar xf %{SOURCE2}
find vendor -type f -exec chmod -x {} +
%cargo_prep -v vendor
%else
%cargo_prep
%generate_buildrequires
%cargo_generate_buildrequires
%endif

if ! grep -q "OPENSSL_NO_VENDOR" .cargo/config.toml; then
  grep -q "^\[env\]" .cargo/config.toml || printf "\n[env]\n" >> .cargo/config.toml
  sed -i '/^\[env\]/a OPENSSL_NO_VENDOR = "1"' .cargo/config.toml
fi

%build
%cargo_build

%if %{with bundle_rust_deps}
%cargo_vendor_manifest
%endif

%cargo_license_summary
%{cargo_license} > LICENSE.dependencies

%install
install -D -m 755 target/rpm/kbs %{buildroot}%{_bindir}/kbs

%if %{with check}
%check
%cargo_test
%endif

%files kbs
%license LICENSE
%license LICENSE.dependencies
%if %{with bundle_rust_deps}
%license cargo-vendor.txt
%endif
%doc README.md
%{_bindir}/kbs
