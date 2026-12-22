
%global python3_pkgversion 3.14

%global debug_package %{nil}

%ifarch ppc64le
%global _lto_cflags %{nil}
%endif

%global __provides_exclude cmake|pkgconfig

%bcond tests 1

Name:    python%{python3_pkgversion}-pybind11
Version: 2.13.6
Release:        4%{?dist}
Summary: Seamless operability between C++11 and Python
License: BSD-3-Clause
URL:	 https://github.com/pybind/pybind11
Source0: https://github.com/pybind/pybind11/archive/v%{version}/pybind11-%{version}.tar.gz

Patch1:  pybind11-2.13.6-Use_usr_prefix.patch
Patch2:  pybind11-2.13.6-Drop_some_build-requires.patch
Patch3:  Adjust-test-for-python3.14.patch

BuildRequires: python%{python3_pkgversion}-devel
%if %{with tests}
BuildRequires: python%{python3_pkgversion}-pytest
BuildRequires: python%{python3_pkgversion}-numpy
BuildRequires: python%{python3_pkgversion}-scipy
%endif

BuildRequires: eigen3-devel
BuildRequires: gcc-c++
BuildRequires: cmake
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: %{name}-devel%{?_isa} = %{version}-%{release}

%global base_description \
pybind11 is a lightweight header-only library that exposes C++ types \
in Python and vice versa, mainly to create Python bindings of existing \
C++ code.

%description
%{base_description}

%package devel
Summary:  Development headers for pybind11

Conflicts:  pybind11-devel < %{version}-%{release}
Conflicts: python3.11-pybind11-devel < %{version}-%{release}
Conflicts: python3.12-pybind11-devel < %{version}-%{release}

Provides: %{name}-static = %{version}-%{release}

%description devel
%{base_description}

This package contains the development headers for pybind11.

%package -n     python%{python3_pkgversion}-%{name}
Summary:        %{summary}

Requires: %{name}-devel%{?_isa} = %{version}-%{release}

%description -n python%{python3_pkgversion}-%{name}
%{base_description}

This package contains the Python 3 files.

%prep
%autosetup -n pybind11-%{version} -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%cmake \
  -DCMAKE_BUILD_TYPE=Debug \
  %{?with_tests:-DPYBIND11_TEST=ON} \
  %{!?with_tests:-DPYBIND11_TEST=OFF} \
  -DUSE_PYTHON_INCLUDE_DIR=FALSE \
  -DPython_EXECUTABLE=/usr/bin/python%{python3_pkgversion} \
  -DPython_INCLUDE_DIR=/usr/include/python%{python3_pkgversion}
%cmake_build

%pyproject_wheel

%install
%cmake_install
%pyproject_install
%pyproject_save_files pybind11

rm -rf %{buildroot}%{python3_sitelib}/pybind11/include/
rm -rf %{buildroot}%{python3_sitelib}/pybind11/share/
sed -i '/pybind11\/include/d' %{pyproject_files}
sed -i '/pybind11\/share/d' %{pyproject_files}

%if %{with tests}
%check
%cmake_build --target check
%endif

%files devel
%license LICENSE
%doc README.rst
%{_includedir}/pybind11/
%{_datadir}/cmake/pybind11/
%{_bindir}/pybind11-config
%{_datadir}/pkgconfig/pybind11.pc

%files -n python%{python3_pkgversion}-pybind11 -f %{pyproject_files}
