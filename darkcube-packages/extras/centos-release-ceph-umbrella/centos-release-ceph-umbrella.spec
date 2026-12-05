Summary: Ceph Umbrella packages from the CentOS Storage SIG repository
Name: centos-release-ceph-umbrella
Version: 1.0
Release: 1%{?dist}.alma.2
License: GPLv2
URL: http://wiki.centos.org/SpecialInterestGroup/Storage
Source0: CentOS-Ceph-Umbrella.repo
BuildArch: noarch

# This provides the public key to verify the RPMs
Requires: centos-release-storage-common
Requires(post): python3-dnf-plugins-core

Provides: centos-release-ceph = 21

%description
yum configuration for Ceph Umbrella packages from the CentOS Storage SIG.

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/CentOS-Ceph-Umbrella.repo

%post
dnf config-manager --set-enabled crb
dnf config-manager --set-enabled appstream


%files
%config %{_sysconfdir}/yum.repos.d/CentOS-Ceph-Umbrella.repo

%changelog
* Tue Dec 01 2026 Andrew Lukoshko <alukoshko@almalinux.org> - 1.0-1.alma.2
- Drop centos-stream-release dependency

* Tue Nov 24 2026 Andrew Lukoshko <alukoshko@almalinux.org> - 1.0-1.alma.1
- Replace $stream with $releasever-stream

* Mon Jul 20 2026 Kaleb S. KEITHLEY <kkeithle[at]redhat.com> - 1.0-1
- umbrella

