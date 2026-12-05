Summary: Samba 4.25 packages from the CentOS Storage SIG repository
Name: centos-release-samba425
Version: 1.0
Release: 1%{?dist}.alma.1
License: GPLv2
URL: http://wiki.centos.org/SpecialInterestGroup/Storage
Source0: CentOS-Samba-425.repo
%if 0%{?centos} >= 8
BuildRequires: systemd
%endif
BuildArch: noarch

%if 0%{?centos} >= 8
Requires: centos-release >= 8.1
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
%endif
# This provides the public key to verify the RPMs
Requires: centos-release-storage-common

Provides: centos-release-samba = 425

%description
yum configuration for Samba 4.25 packages from the CentOS Storage SIG. For more
details about the release and maintenance schedule, see
https://wiki.samba.org/index.php/Samba_Release_Planning

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/CentOS-Samba-425.repo

%if 0%{?centos} >= 8
%post
%systemd_post smb.service

%preun
%systemd_preun smb.service

%postun
%systemd_postun smb.service
%endif

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/yum.repos.d/CentOS-Samba-425.repo

%changelog
* Tue Nov 24 2026 Andrew Lukoshko <alukoshko@almalinux.org> - 1.0-1.alma.1
- Replace $stream with $releasever-stream

* Thu Oct 01 2026 Anoop C S <anoopcs@samba.org> - 1.0-1
- Initial version
