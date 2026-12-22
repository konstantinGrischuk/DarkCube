
%global desc %{expand:
Python bindings for the AWS Common Runtime}

Name:           python-awscrt
Version:        0.31.1
Release:        1%{?dist}

Summary:        Python bindings for the AWS Common Runtime
License:        Apache-2.0 AND MIT AND BSD-3-Clause
URL:            https://github.com/awslabs/aws-crt-python

Source0:        %{pypi_source awscrt}

Patch0:         skip-tests-requiring-network.patch
Patch1:         skip-SHA1-in-test_crypto.patch
Patch2:         websockets.patch
Patch3:         s2n-remove-fips-version-check.patch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  openssl-devel
BuildRequires:  python%{python3_pkgversion}-websockets
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
%{desc}

%package -n python%{python3_pkgversion}-awscrt
Summary:        %{summary}

%description -n python%{python3_pkgversion}-awscrt
%{desc}

%prep
%autosetup -p1 -n awscrt-%{version}

sed -i -e 's/"setuptools>=75\.3\.1",/"setuptools",\n  "wheel",/' pyproject.toml
sed -i -e 's/from setuptools\.command\.bdist_wheel import bdist_wheel/from wheel.bdist_wheel import bdist_wheel/' setup.py

%generate_buildrequires
%pyproject_buildrequires

%build
export AWS_CRT_BUILD_USE_SYSTEM_LIBCRYPTO=1
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files _awscrt awscrt

%check
%{py3_test_envvars} %{python3} -m unittest

%files -n python%{python3_pkgversion}-awscrt -f %{pyproject_files}
%doc README.md
