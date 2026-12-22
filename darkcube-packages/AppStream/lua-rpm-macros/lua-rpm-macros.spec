%if 0%{?el8}
%bcond_with rpm_macros
%else
%bcond_without rpm_macros
%endif

%if 0%{?fedora} >= 33 || 0%{?rhel} >= 9
%global lua_conflict 5.4.0-7
%endif

%if 0%{?fedora} >= 33 || 0%{?rhel} >= 9
%bcond_without requires_generator
%else
%bcond_with requires_generator
%endif

Name:           lua-rpm-macros
Version:        1
Release:        15%{?dist}
Summary:        The common Lua RPM macros

License:        MIT

Source101:      macros.lua
Source102:      macros.lua-srpm

Source103:      lua.attr

Source200:      LICENSE

BuildArch:      noarch

Requires:       lua-srpm-macros = %{version}-%{release}

%{?lua_conflict:Conflicts: lua-devel < %{lua_conflict}}

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package contains Lua RPM macros.

You should not need to install this package manually as lua-devel requires it.

%package -n lua-srpm-macros
Summary:        RPM macros for building Lua source packages

Requires:       rpm

%description -n lua-srpm-macros
RPM macros for building Lua source packages.

%prep
%autosetup -c -T
cp -a %{sources} .
%if %{without rpm_macros}
rm macros.lua
%endif

%build

%install
mkdir -p %{buildroot}%{rpmmacrodir}
install -pm 644 macros.* %{buildroot}%{rpmmacrodir}/
%if %{with requires_generator}
install -Dpm 0644 lua.attr %{buildroot}/%{_fileattrsdir}/lua.attr
%endif

%if %{with rpm_macros}
%files
%license LICENSE
%if %{with requires_generator}
%{_fileattrsdir}/lua.attr
%endif
%{rpmmacrodir}/macros.lua
%endif

%files -n lua-srpm-macros
%license LICENSE
%{rpmmacrodir}/macros.lua-srpm
