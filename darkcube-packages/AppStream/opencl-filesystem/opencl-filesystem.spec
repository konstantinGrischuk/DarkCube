Name:		opencl-filesystem
Version:	1.0
Release:	22%{?dist}
Summary:	OpenCL filesystem layout

License:	LicenseRef-Not-Copyrightable
URL:		http://www.khronos.org/registry/cl/

BuildArch:	noarch

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package provides some directories required by packages which use OpenCL.

%prep

%install
mkdir -p %{buildroot}/%{_sysconfdir}/OpenCL/vendors/

%files
%{_sysconfdir}/OpenCL/
