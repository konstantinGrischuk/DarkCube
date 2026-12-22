%bcond_without check
%global __cargo_skip_build 0
%global __cargo_is_lib() false

Name:           clevis-pin-tpm2
Version:        0.5.5
Release:        1%{?dist}
Summary:        Clevis PIN for unlocking with TPM2 supporting Authorized Policies

License:        MIT
URL:            https://github.com/latchset/clevis-pin-tpm2/
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.xz

ExclusiveArch:  %{rust_arches}
%if 0%{?rhel}
BuildRequires:  rust-toolset
%else
BuildRequires:  rust-packaging
%endif
BuildRequires:  git-core
BuildRequires:  clang-devel
BuildRequires:  openssl-devel
BuildRequires:  tpm2-tss-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with check}
BuildRequires:  swtpm
BuildRequires:  swtpm-tools
BuildRequires:  clevis
%endif
Requires:       clevis

%description
%{summary}.

%prep
%autosetup -S git %{?rhel:-a1}
%if 0%{?rhel}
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
%if 0%{?rhel}
%cargo_vendor_manifest
%endif

%install
%cargo_install
ln -s /usr/bin/clevis-pin-tpm2 %{buildroot}/usr/bin/clevis-encrypt-tpm2plus
ln -s /usr/bin/clevis-pin-tpm2 %{buildroot}/usr/bin/clevis-decrypt-tpm2plus

%if %{with check}
%check
export SWTPM_DIR="$(mktemp -d)"
swtpm_setup --tpm2 \
    --tpmstate "${SWTPM_DIR}" \
    --createek --decryption \
    --pcr-banks sha1,sha256 \
    --display
swtpm socket --tpm2 \
    --tpmstate dir="${SWTPM_DIR}" \
    --flags startup-clear \
    --ctrl type=tcp,port=2322 \
    --server type=tcp,port=2321 &
SWTPM_PID=$!
export TCTI=swtpm:

SKIP_CLEVIS=true %cargo_test -- -- --nocapture

kill "${SWTPM_PID}" 2>/dev/null || true
[ -d "${SWTPM_DIR}" ] && rm -rf "${SWTPM_DIR}"
%endif

%files
%license LICENSES/MIT.txt
%license LICENSE.dependencies
%if 0%{?rhel}
%license cargo-vendor.txt
%endif
%{_bindir}/clevis-pin-tpm2
%{_bindir}/clevis-*-tpm2plus
