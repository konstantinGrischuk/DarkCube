
%global efi_vendor darkcube
%global efidir darkcube
%global efi_esp_dir /boot/efi/EFI/%{efidir}

%global debug_package %{nil}

%define sb_ca		%{_datadir}/pki/sb-certs/secureboot-ca-%{_arch}.cer
%define sb_cer		%{_datadir}/pki/sb-certs/secureboot-fwupd-%{_arch}.cer
%define sb_key		darkcubesecureboot0

Summary:   Firmware update EFI binaries
Name:      fwupd-efi
Version:   1.8
Release:        1%{?dist}
License:   LGPL-2.1-or-later
URL:       https://github.com/fwupd/fwupd-efi
Source0:   https://github.com/fwupd/%{name}/archive/refs/tags/%{name}-%{version}.tar.gz

ExclusiveArch: x86_64 aarch64

BuildRequires: gcc
BuildRequires: meson
BuildRequires: gnu-efi-devel >= 3.0.18
BuildRequires: pesign >= 113-20
BuildRequires: python3-pefile
BuildRequires: system-sb-certs
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
fwupd is a project to allow updating device firmware, and this package provides
the EFI binary that is used for updating using UpdateCapsule.

%prep
%autosetup -p1

%build

%meson \
    -Dgenpeimg=disabled \
-Defi_sbat_distro_id="darkcube" \
-Defi_sbat_distro_summary="DarkCube" \
-Defi_sbat_distro_url="https://git.darkcube.org/rpms/%{name}" \
    -Dgenpeimg=disabled \
    -Defi_sbat_distro_pkgname="%{name}" \
    -Defi_sbat_distro_version="%{version}-%{release}"

%meson_build

%install
%meson_install

%ifarch x86_64
%global efiarch x64
%endif
%ifarch aarch64
%global efiarch aa64
%endif
%global fwup_efi_fn $RPM_BUILD_ROOT%{_libexecdir}/fwupd/efi/fwupd%{efiarch}.efi
%define __pesign_client_cert fwupd-signer
%pesign -s -i %{fwup_efi_fn} -o %{fwup_efi_fn}.signed -a %{sb_ca} -c %{sb_cer} -n %{sb_key}
rm -vf %{fwup_efi_fn}.tmp

%check
pesigcheck -i %{fwup_efi_fn}.signed -n0 -c %{sb_cer}

%files
%doc README.md AUTHORS
%license COPYING
%dir %{_libexecdir}/fwupd/efi
%{_libexecdir}/fwupd/efi/*.efi
%{_libexecdir}/fwupd/efi/*.efi.signed
%{_libdir}/pkgconfig/fwupd-efi.pc
