Name: pyusb
Version: 1.2.1
Release: 11%{?dist}
Summary: Python bindings for libusb
License: BSD-3-Clause
URL: https://github.com/pyusb/pyusb/
Source0: %{pypi_source}
BuildRequires: libusb1
BuildArch: noarch

%global _description\
PyUSB provides easy USB access to python. The module contains classes and\
methods to support most USB operations.

%description %_description

%package -n python3-pyusb
Summary:       %summary
%{?python_provide:%python_provide python3-pyusb}
BuildRequires: python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  python3-setuptools_scm
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       libusb1

%description -n python3-pyusb
PyUSB provides easy USB access to python. The module contains classes and 
methods to support most USB operations.

%prep
%autosetup
sed -i -e 's/\r//g' README.rst

%build
%py3_build

%install
%py3_install

%check
cd tests
%{py3_test_envvars} %{python3} ./testall.py

%files -n python3-pyusb
%license LICENSE
%doc README.rst
%{python3_sitelib}/*
