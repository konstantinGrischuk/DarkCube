
%global python3_pkgversion 3.14

Name:           python%{python3_pkgversion}-semantic_version
Version:        2.10.0
Release:        4%{?dist}
Summary:        Library implementing the 'SemVer' scheme

License:        BSD-2-Clause
URL:            https://github.com/rbarrois/python-semanticversion
Source:         %{url}/archive/%{version}/python-semanticversion-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  make
BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  python%{python3_pkgversion}-setuptools

BuildRequires:  python%{python3_pkgversion}-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{undefined rhel} || %{defined epel}
BuildRequires:  python3-django
%endif

%global _description %{expand:
This small python library provides a few tools to handle semantic versioning in
Python.}

%description %{_description}

%prep
%autosetup -p1 -n python-semanticversion-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l semantic_version

%check
%pytest

%files -n python%{python3_pkgversion}-semantic_version -f %{pyproject_files}
%doc README.rst ChangeLog CREDITS
