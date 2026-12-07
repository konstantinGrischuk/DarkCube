Name:		darkcube-release-nvidia-driver
Summary:	DarkCube NVIDIA driver & CUDA repository configuration
Version:	%{?rhel}
Release:	5%{?dist}
License:	GPL-2.0-only
URL:		https://darkcube.org/
ExclusiveArch:  x86_64 %{arm64}
Source0:	darkcube-nvidia.repo

Requires:       epel-release
Requires(post): epel-release
Provides:	darkcube-release-nvidia-driver = %{version}
Conflicts:	epel-nvidia

# nvidia rhel9 key.  URL reflects x86_64 but it is used by all arches
Source109:      https://developer.download.nvidia.com/compute/cuda/repos/rhel9/x86_64/D42D0685.pub
# nvidia rhel10 key. URL reflects x86_64 but it is used by all arches
Source110:      https://developer.download.nvidia.com/compute/cuda/repos/rhel10/x86_64/CDF6BA43.pub



BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
DNF configuration for DarkCube NVIDIA driver repository


%install
install -D -m 0644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/darkcube-nvidia.repo
%if %{?rhel} == 9
install -D -m 0644 %{SOURCE109} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-NVIDIA-CUDA-9
%elif %{?rhel} == 10
install -D -m 0644 %{SOURCE110} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-NVIDIA-CUDA-10
%endif


%post
if [ -x /usr/bin/crb ]; then
  /usr/bin/crb enable
fi


%files
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-nvidia.repo
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-NVIDIA-CUDA-%{?rhel}


%changelog
* Wed Mar 11 2026 Jonathan Wright <jonathan@almalinux.org> - %{?rhel}-5
- Add NVIDIA GPG key in package
- Use local path to NVIDIA GPG key instead of URL
- Explicitly set leading 0 in repo file permissions
- Update URL of CUDA repo

* Thu Feb 26 2026 Jonathan Wright <jonathan@almalinux.org> - %{?rhel}-4
- Update mirror URLs/names to DarkCube-hosted CUDA repo
- Remove x86_64_v2 code/macros

* Wed Aug 06 2025 Jonathan Wright <jonathan@almalinux.org> - %{?rhel}-3
- Update mirror URLs/names

* Mon Aug 04 2025 Jonathan Wright <jonathan@almalinux.org> - %{?rhel}-2
- Rebase to official NVIDIA CUDA repo

* Mon May 26 2025 Jonathan Wright <jonathan@almalinux.org> - %{?rhel}-1
- Initial release
