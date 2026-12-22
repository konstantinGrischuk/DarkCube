Summary: RPM local_generator support
Name: rpm-local-generator-support
Version: 1
Release: 4%{?dist}

License: GPLv2+
URL: https://src.fedoraproject.org/rpms/rpm-local-generator-support
Source1: README.md
BuildArch: noarch

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
local_generator.attr file enabling RPM dependency generator to be used on .spec
files, which ships them.

%prep

%build

%install
install %{SOURCE1} %{basename %{SOURCE1}}

install -d %{buildroot}%{_fileattrsdir}
touch %{buildroot}%{_fileattrsdir}/local_generator.attr

%files
%doc README.md
%{_fileattrsdir}/local_generator.attr
