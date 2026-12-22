
%global python3_pkgversion 3.14

%bcond tests 0

Name:           python%{python3_pkgversion}-setuptools_scm
Version:        8.3.1
Release:        3%{?dist}
Summary:        Blessed package to manage your versions by SCM tags

License:        MIT
URL:            https://github.com/pypa/setuptools_scm/
Source:         %{pypi_source setuptools_scm}

BuildArch:      noarch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with tests}
BuildRequires:  git-core
%if %{undefined rhel}
BuildRequires:  mercurial
%endif
%endif

%description -n python%{python3_pkgversion}-setuptools_scm
Setuptools_scm handles managing your Python package versions in SCM metadata.
It also handles file finders for the supported SCMs.

%pyproject_extras_subpkg -n python%{python3_pkgversion}-setuptools_scm toml%{!?rhel:,rich}

%prep
%autosetup -p1 -n setuptools_scm-%{version}
%if %{defined rhel}
sed -Ei '/^test = \[/,/^\]/ { /"(rich|build|wheel)",/d }' pyproject.toml
sed -Ei '0,/VERSION_PKGS/{s/, "(build|wheel)"//g}' testing/conftest.py
%endif

%generate_buildrequires
%pyproject_buildrequires %{?with_tests:-x test %{!?rhel:-x rich}}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files setuptools_scm

%if %{with tests}
%check
%pytest -v -k 'not test_pip_download%{?rhel: and not test_pyproject_missing_setup_hook_works}'
%endif

%files -n python%{python3_pkgversion}-setuptools_scm -f %{pyproject_files}
%doc README.md
