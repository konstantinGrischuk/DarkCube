Name:		darkcube-release-nvidia-driver
Summary:	DarkCube NVIDIA driver & CUDA repository configuration
Version:	%{?rhel}
Release:	5%{?dist}
License:	GPL-2.0-only
URL:		https://darkcube.org/
ExclusiveArch:  x86_64 %{arm64}
Source0:	darkcube-nvidia.repo

Requires:       darkcube-release
Requires(post): darkcube-release
Provides:	darkcube-release-nvidia-driver = %{version}
Conflicts:	darkcube-nvidia

Source109:      https://developer.download.nvidia.com/compute/cuda/repos/rhel9/x86_64/D42D0685.pub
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
