Summary: NFS-Ganesha 12 packages from the CentOS Storage SIG repository
Name: centos-release-nfs-ganesha12
Version: 1.0
Release: 1%{?dist}
License: GPLv2
URL: http://wiki.centos.org/SpecialInterestGroup/Storage
Source0: centos-release-nfs-ganesha-12.repo
BuildArch: noarch

# $contentdir for altarch support was added with CentOS-7.5
Requires: centos-release >= 7-5.1804.el8.centos.2
# This provides the public key to verify the RPMs
Requires: centos-release-storage-common

Provides: centos-release-nfs-ganesha = 12 

%description
yum configuration for NFS-Ganesha 12 packages from the CentOS Storage SIG.
NFS-Ganesha 12 will receive updates for approximately 12 months. For more
details about the release and maintenance schedule, see
https://github.com/nfs-ganesha/nfs-ganesha/wiki

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/CentOS-NFS-Ganesha-12.repo

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/yum.repos.d/CentOS-NFS-Ganesha-12.repo

%changelog
* Tue Jul 29 2026 Kaleb S KEITHLEY <kkeithle at redhat.com> - 1.0-1
- ganesha 12, Stream10
