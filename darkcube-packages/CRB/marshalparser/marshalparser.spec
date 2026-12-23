
Name:           marshalparser
Version:        0.4.0
Release:        5%{?dist}
Summary:        Parser for Python internal Marshal format

License:        MIT
URL:            https://github.com/darkcube-python/%{name}
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros

%if %{undefined rhel}
BuildRequires:  python3-pytest-xdist
BuildRequires:  python3.6
BuildRequires:  python3.8
BuildRequires:  python3.9
BuildRequires:  python3.10
BuildRequires:  python3.11
BuildRequires:  python3.13
%endif
BuildRequires:  python3.12
BuildRequires:  python3.14
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%generate_buildrequires
%pyproject_buildrequires -x test

%description
Parser for Python internal Marshal format which can fix pyc files
reproducibility.

%prep
%autosetup

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files %{name}

%check
%pytest %{?!rhel:-n auto}

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/%{name}
