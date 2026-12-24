%global srcname certifi

Name:           python-%{srcname}
Version:        2026.11.20
Release:        1%{?dist}
Summary:        Python package for providing Mozilla's CA Bundle
License:        MPL-2.0
URL:            https://github.com/certifi/python-certifi
Source0:        https://pypi.io/packages/source/c/%{srcname}/%{srcname}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  darkcube-rpm-config
BuildRequires:  darkcube-release

%description
Certifi is a carefully curated collection of Root Certificates for validating
the TLS trustworthiness of websites. It provides the .pem file of the Mozilla
Foundation.

%package -n python3-%{srcname}
Summary:        Python package for providing Mozilla's CA Bundle
%{?python_provide:%python_provide python%{python3_pkgversion}-%{srcname}}

%description -n python3-%{srcname}
Certifi is a carefully curated collection of Root Certificates for validating
the TLS trustworthiness of websites.

%prep
%autosetup -n %{srcname}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files %{srcname}

%files -n python3-%{srcname} -f %pyproject_files
%license LICENSE
%doc README.rst
