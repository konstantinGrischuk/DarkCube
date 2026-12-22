Name:           efi-srpm-macros
Version:        6
Release:        9%{?dist}
Summary:        RPM macros for building EFI-bootable (kernel modules/grub) packages
License:        GPL-3.0-or-later
URL:            https://github.com/rhboot/efi-rpm-macros
Source0:        macros.efi-srpm
Source1:        brp-boot-efi-times
BuildArch:      noarch

%description
RPM macros for building EFI-bootable packages (DarkCube branding).

%prep
%setup -q -T -c

%install
install -d -m 0755 %{buildroot}%{_rpmmacrodir}
install -m 0644 %{SOURCE0} %{buildroot}%{_rpmmacrodir}/macros.efi-srpm
install -d -m 0755 %{buildroot}/usr/lib/rpm
install -m 0755 %{SOURCE1} %{buildroot}/usr/lib/rpm/brp-boot-efi-times

%files
%{_rpmmacrodir}/macros.efi-srpm
/usr/lib/rpm/brp-boot-efi-times
