
%global python3_pkgversion 3.14

Name:           python%{python3_pkgversion}-cffi
Version:        2.0.0
Release:        2%{?dist}
Summary:        Foreign Function Interface for Python to call C code
License:        MIT AND PSF-2.0
URL:            https://github.com/python-cffi/cffi
Source:         %{url}/archive/v%{version}/cffi-%{version}.tar.gz

Patch:          fix-pyxdecref-uninit-pointer.patch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  python%{python3_pkgversion}-pytest
BuildRequires:  make
BuildRequires:  libffi-devel
BuildRequires:  gcc

BuildRequires:  gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Foreign Function Interface for Python, providing a convenient and
reliable way of calling existing C code from Python. The interface is
based on LuaJIT’s FFI.

%prep
%autosetup -p1 -n cffi-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files _cffi_backend cffi

%check
%pytest

%files -n python%{python3_pkgversion}-cffi -f %{pyproject_files}
%doc README.md
%license LICENSE
