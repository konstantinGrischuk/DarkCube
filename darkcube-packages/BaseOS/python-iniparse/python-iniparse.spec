%global _docdir_fmt %{name}

Name:           python-iniparse
Version:        0.5
Release:        10%{?dist}
Summary:        Accessing and Modifying INI files

License:        MIT and Python
URL:            https://github.com/candlepin/python-iniparse
Source0:        %{url}/archive/%{version}/%{name}-%{version}.tar.gz
Patch6:         0006-Fix-compatibility-issues-with-Python-3.11.patch
Patch7:         0001-Fix-tests-with-python-3.12.1.patch

BuildArch: noarch

BuildRequires:  python3-devel
BuildRequires:  python3-test
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand: \
iniparse is an INI parser for Python which is API compatible with the standard
library’s ConfigParser, preserves structure of INI files (order of sections &
options, indentation, comments, and blank lines are preserved when data is
updated), and is more convenient to use.}

%description
%{_description}

%package -n python3-iniparse
Summary:        %{summary}

%description -n python3-iniparse
%{_description}

%prep
%autosetup -p1
chmod -c -x html/index.html

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
rm -vfr %{buildroot}%{_docdir}/*
%pyproject_save_files iniparse

%check
%{py3_test_envvars} %{python3} ./runtests.py

%files -n python3-iniparse -f %{pyproject_files}
%doc README.md Changelog html/
