%global oname targetcli-fb

Name:           targetcli
License:        ASL 2.0
Summary:        An administration shell for storage targets
Version:        2.1.58
Release:        5%{?dist}
URL:            https://github.com/open-iscsi/%{oname}
Source:         %{url}/archive/v%{version}/%{oname}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel, python3-setuptools, systemd-rpm-macros
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       python3-rtslib, target-restore, python3-configshell, python3-six, python3-dbus
Requires:       python3-gobject-base
Patch0:         regex.patch
Patch1:         0002-restoreconfig-do-not-return-success.patch

%description
An administration shell for configuring iSCSI, FCoE, and other
SCSI targets, using the TCM/LIO kernel target subsystem. FCoE
users will also need to install and use fcoe-utils.

%prep
%setup -q -n %{oname}-%{version}
%patch0 -p1
%patch1 -p1

%build
%py3_build

%install
%py3_install
mkdir -p %{buildroot}%{_sysconfdir}/target/backup
mkdir -p %{buildroot}%{_mandir}/man8/
install -m 644 targetcli*.8 %{buildroot}%{_mandir}/man8/
mkdir -p %{buildroot}%{_unitdir}/
install -m 644 systemd/* %{buildroot}%{_unitdir}/

%files
%doc README.md
%license COPYING
%{python3_sitelib}/targetcli*
%{_bindir}/targetcli
%{_bindir}/targetclid
%{_mandir}/man8/targetcli*.8*
%{_unitdir}/*
%dir %{_sysconfdir}/target
%dir %{_sysconfdir}/target/backup
