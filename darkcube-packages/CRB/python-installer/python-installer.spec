Name:           python-installer
Version:        0.7.0
Release:        7%{?dist}
Summary:        A library for installing Python wheels

License:        MIT
URL:            https://github.com/pypa/installer
Source:         %{pypi_source installer}

Patch:          Fix-removed-importlib.resources.read_binary-in-Pytho.patch

BuildArch:      noarch
BuildRequires:  python3-devel

BuildRequires:  python3-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
This is a low-level library for installing a Python package from
a wheel distribution. It provides basic functionality and abstractions
for handling wheels and installing packages from wheels.}

%description %_description

%package -n     python3-installer
Summary:        %{summary}

%description -n python3-installer %_description

%prep
%autosetup -p1 -n installer-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files installer

%check
%pyproject_check_import
%pytest

%files -n python3-installer -f %{pyproject_files}
%license LICENSE
%doc CONTRIBUTING.md README.md
