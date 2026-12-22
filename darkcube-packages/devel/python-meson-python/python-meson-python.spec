
%bcond tests 1
%bcond pytest_mock %{undefined rhel}
%bcond patchelf %{expr:%{undefined rhel} || %{defined epel}}

Name:           python-meson-python
Summary:        Meson Python build backend (PEP 517)
Version:        0.15.0
Release:        11%{?dist}

License:        MIT
URL:            https://github.com/mesonbuild/meson-python
Source:         %{pypi_source meson_python}

Patch100:         meson_python-remove-patchelf.patch

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with tests}
BuildRequires:  gcc
BuildRequires:  git-core
%endif

%global common_description %{expand:
meson-python is a Python build backend built on top of the Meson build system.
It enables to use Meson for the configuration and build steps of Python
packages. Meson is an open source build system meant to be both extremely fast,
and, even more importantly, as user friendly as possible. meson-python is best
suited for building Python packages containing extension modules implemented in
languages such as C, C++, Cython, Fortran, Pythran, or Rust. Consult the
documentation for more details.}

%description %{common_description}

%package -n     python3-meson-python
Summary:        %{summary}

%if %{with patchelf}
BuildRequires:  /usr/bin/patchelf
Requires:       /usr/bin/patchelf
%endif

%py_provides    python3-mesonpy

%description -n python3-meson-python %{common_description}

%prep
%autosetup -n meson_python-%{version} -N
%autopatch -M 99 -p1
%if %{without patchelf}
%patch 100 -p1
%endif
sed -r -i "s/^  '(build|pytest-cov)/#&/" pyproject.toml
%if %{without pytest_mock}
sed -r -i "s/^  '(pytest-mock)/#&/" pyproject.toml
%endif

%generate_buildrequires
%pyproject_buildrequires -w %{?with_tests:-x test}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files mesonpy

%check
%if %{with tests}

ignore="${ignore-} --ignore=tests/test_pep518.py"

%if %{without pytest_mock}
k="${k-}${k+ and }not test_invalid_build_dir"
k="${k-}${k+ and }not test_use_ansi_colors"
%endif
%if %{without patchelf}
k="${k-}${k+ and }not test_contents"
k="${k-}${k+ and }not test_local_lib"
k="${k-}${k+ and }not test_rpath"
k="${k-}${k+ and }not test_get_requires_for_build_wheel"
k="${k-}${k+ and }not test_uneeded_rpath"
%endif

%pytest ${ignore-} -k "${k-}"

%else
%pyproject_check_import
%endif

%files -n python3-meson-python -f %{pyproject_files}
%license LICENSES/*
%doc CHANGELOG.rst
%doc README.rst
