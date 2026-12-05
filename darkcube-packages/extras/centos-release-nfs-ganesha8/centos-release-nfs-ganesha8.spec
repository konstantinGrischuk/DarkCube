Summary: NFS-Ganesha 8 packages from the CentOS Storage SIG repository
Name: centos-release-nfs-ganesha8
Version: 1.0
Release: 1%{?dist}.alma.1
License: GPLv2
URL: http://wiki.centos.org/SpecialInterestGroup/Storage
Source0: centos-release-nfs-ganesha-8.repo
BuildArch: noarch

%if 0%{?centos} >= 8
# $contentdir for altarch support was added with CentOS-7.5
Requires: centos-release >= 7-5.1804.el8.centos.2
%endif
# This provides the public key to verify the RPMs
Requires: centos-release-storage-common

Provides: centos-release-nfs-ganesha = 8

%description
yum configuration for NFS-Ganesha 8 packages from the CentOS Storage SIG.
NFS-Ganesha 8 will receive updates for approximately 12 months. For more
details about the release and maintenance schedule, see
https://github.com/nfs-ganesha/nfs-ganesha/wiki

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/CentOS-NFS-Ganesha-8.repo
%if 0%{?centos} < 8
sed -i 's/i\$contentdir/centos/g' %{buildroot}%{_sysconfdir}/yum.repos.d/CentOS-NFS-Ganesha-8.repo
%endif

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/yum.repos.d/CentOS-NFS-Ganesha-8.repo

%changelog
* Tue Nov 24 2026 Andrew Lukoshko <alukoshko@almalinux.org> - 1.0-1.alma.1
- Replace $stream with $releasever-stream
- Fix source repo baseurl: drop $contentdir, use mirror.stream.centos.org

* Wed Oct 29 2025 Kaleb S KEITHLEY <kkeithle at redhat.com> - 1.0-1
- ganesha 8, Stream9
