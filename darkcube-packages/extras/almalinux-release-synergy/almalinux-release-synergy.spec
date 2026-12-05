Summary: AlmaLinux Synergy repository configuration
Name:    almalinux-release-synergy
Version: 10
Release: 1%{?dist}
License: GPLv2
URL:     https://almalinux.org/
Source0: almalinux-synergy.repo

Requires:       epel-release
Requires(post): epel-release
Provides: almalinux-release-synergy = 10

%description
DNF configuration for AlmaLinux Synergy repo

%install
install -D -m 644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/almalinux-synergy.repo

%ifarch x86_64_v2
sed -i "s/\$basearch/x86_64_v2/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i '/^mirrorlist=/ s|$|?arch=x86_64_v2|g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

%post
if [ -x /usr/bin/crb ]; then
  /usr/bin/crb enable
fi

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/yum.repos.d/almalinux-synergy.repo

%changelog
* Thu May 22 2025 Eduard Abdullin <eabdullin@almalinux.org> - 10-1
- Initial release
