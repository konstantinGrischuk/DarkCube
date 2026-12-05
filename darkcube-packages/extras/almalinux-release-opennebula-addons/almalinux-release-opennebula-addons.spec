Name:           almalinux-release-opennebula-addons
Version:        10
Release:        1%{?dist}
Summary:        OpenNebula addons for AlmaLinux

License:        MIT
URL:            https://wiki.almalinux.org/sigs/Cloud
Source0:        almalinux-opennebula-addons.repo
Requires:       almalinux-release

%description
OpenNebula addons packages as delivered via the AlmaLinux Cloud SIG.

%prep

%build

%install
mkdir -p %{buildroot}%{_sysconfdir}/yum.repos.d
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/yum.repos.d %{S:0}

%ifarch x86_64_v2
sed -i "s/\$basearch/x86_64_v2/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i '/^mirrorlist=/ s|$|?arch=x86_64_v2|g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

%files
%config(noreplace) %{_sysconfdir}/yum.repos.d/almalinux-opennebula-addons.repo

%changelog
* Thu May 22 2025 Eduard Abdullin <eabdullin@almalinux.org> - 10-1
- Initial package
