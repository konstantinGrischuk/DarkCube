
%bcond tests 1

Name:           python-setuptools_scm
Version:        8.0.4
Release:        7%{?dist}
Summary:        Blessed package to manage your versions by SCM tags

License:        MIT
URL:            https://github.com/pypa/setuptools_scm/
Source:         %{pypi_source setuptools-scm}

BuildArch:      noarch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with tests}
BuildRequires:  git-core
%if %{undefined rhel}
BuildRequires:  mercurial
%endif
BuildRequires:  python%{python3_pkgversion}dist(pytest)
BuildRequires:  python%{python3_pkgversion}dist(setuptools) >= 45
BuildRequires:  python%{python3_pkgversion}dist(wheel)
%if %{undefined rhel}
BuildRequires:  python%{python3_pkgversion}dist(build)
%endif
%endif

%description
Setuptools_scm handles managing your Python package versions in SCM metadata.
It also handles file finders for the supported SCMs.

%package -n python%{python3_pkgversion}-setuptools_scm
Summary:        %{summary}

%description -n python%{python3_pkgversion}-setuptools_scm
Setuptools_scm handles managing your Python package versions in SCM metadata.
It also handles file finders for the supported SCMs.

%pyproject_extras_subpkg -n python%{python3_pkgversion}-setuptools_scm toml%{!?rhel:,rich}

%prep
%autosetup -p1 -n setuptools-scm-%{version}
%if %{defined rhel}
sed -i '0,/VERSION_PKGS/{s/, "build"//}' testing/conftest.py
%endif

%generate_buildrequires
%pyproject_buildrequires %{?with_tests:%{!?rhel:-x rich}}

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
