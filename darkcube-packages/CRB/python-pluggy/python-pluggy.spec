%bcond tests 1

Name:           python-pluggy
Version:        1.3.0
Release:        5%{?dist}
Summary:        The plugin manager stripped of pytest specific details

License:        MIT
URL:            https://github.com/pytest-dev/pluggy
Source:         %{pypi_source pluggy}

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with tests}
BuildRequires:  python3-pytest
%endif

%global _description\
The plugin manager stripped of pytest specific details.

%description %_description

%package -n python3-pluggy
Summary:  %summary

%description -n python3-pluggy %_description

%prep
%autosetup -p1 -n pluggy-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files pluggy

%if %{with tests}
%check
%pytest
%endif

%files -n python3-pluggy -f %{pyproject_files}
%doc README.rst
