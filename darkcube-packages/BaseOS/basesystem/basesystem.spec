%global distroname %(source /etc/os-release; echo ${REDHAT_SUPPORT_PRODUCT})

Summary: The skeleton package which defines a simple %{distroname} system
Name: basesystem
Version: 11
Release: 22%{?dist}
License: Public-Domain
Requires(pre): setup filesystem
BuildArch: noarch

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Basesystem defines the components of a basic %{distroname} system 
(for example, the package installation order to use during bootstrapping).
Basesystem should be in every installation of a system, and it
should never be removed. As the package has no content, it is Public Domain.

%prep

%build

%install

%files
