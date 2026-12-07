Summary: DarkCube devel repository configuration
Name:    darkcube-release-devel
Version: 10
Release: 1%{?dist}
License: GPLv2
URL:     https://darkcube.org/
Source0: darkcube-devel.repo

Provides: darkcube-release-devel = 10



BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
DNF configuration for DarkCube devel repo
Not for production. For buildroot use only

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/darkcube-devel.repo

%ifarch x86_64_v2
sed -i "s/\$basearch/x86_64_v2/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i '/^mirrorlist=/ s|$|?arch=x86_64_v2|g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-devel.repo

%changelog
* Thu May 22 2025 Eduard Abdullin <eabdullin@almalinux.org> - 10-1
- Initial version
