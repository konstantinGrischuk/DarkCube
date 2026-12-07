Name:           al-signing-client
Version:        0.1
Release:        3%{?dist}
Summary:        DarkCube signing client for Secure Boot artifacts

License:        GPLv2+
URL:            https://git.darkcube.org/rpms/al-signing-client
Source0:        rpm-sign

BuildArch:      noarch

Requires:       curl
Requires:       coreutils



BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
A wrapper around the DarkCube remote signing service, providing
an rpm-sign compatible interface for signing kernel modules and
bootloader images with Secure Boot keys.

%install
mkdir -p %{buildroot}%{_bindir}
install -m 0755 %{SOURCE0} %{buildroot}%{_bindir}/rpm-sign

%files
%{_bindir}/rpm-sign

%changelog
* Fri Mar 06 2026 Andrew Lukoshko <alukoshko@almalinux.org> - 0.1-3
- Make package noarch
- Add rsadgstsign support

* Tue Mar 04 2025 Andrew Lukoshko <alukoshko@almalinux.org> - 0.1-2
- Only install rpm-sign on s390x and ppc64le

* Tue Mar 04 2025 Andrew Lukoshko <alukoshko@almalinux.org> - 0.1-1
- Initial package
