
%global modname dateutil
 
Name:           python-%{modname}
Version:        2.9.0.post0
Release:        1%{?dist}
Epoch:          1
Summary:        Powerful extensions to the standard datetime module
 
License:        (Apache-2.0 AND BSD-3-Clause) OR BSD-3-Clause
 
URL:            https://github.com/dateutil/dateutil
Source:         %{pypi_source python-dateutil}
 
%bcond tests %{undefined rhel}
 
BuildArch:      noarch
BuildRequires:  python3-devel
 
BuildRequires:  make
BuildRequires:  python3dist(sphinx)
BuildRequires:  python3dist(sphinx-rtd-theme)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
 
%if %{with tests}
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(freezegun)
BuildRequires:  python3dist(hypothesis)
BuildRequires:  python3dist(six)
%endif
 
%global _description \
The dateutil module provides powerful extensions to the standard datetime\
module available in Python.
 
%description %_description
 
%package -n python3-%{modname}
Summary:        %summary
Requires:       tzdata
 
%description -n python3-%{modname}  %_description
 
%package doc
Summary: API documentation for python-dateutil
%description doc
This package contains %{summary}.
 
%prep
%autosetup -p1 -n %{name}-%{version}

sed -i 's/setuptools_scm<8\.0/setuptools_scm/' pyproject.toml
sed -i "s|os.path.abspath('../')|os.path.abspath('../src/')|" docs/conf.py
 
iconv --from=ISO-8859-1 --to=UTF-8 NEWS > NEWS.new
mv NEWS.new NEWS
 
 
%generate_buildrequires
%pyproject_buildrequires
 
%build
%pyproject_wheel
make -C docs html
 
 
%install
%pyproject_install
%pyproject_save_files %{modname} -l
 
 
%check
%pyproject_check_import -e dateutil.tz.win -e dateutil.tzwin
 
%if %{with tests}
%pytest -W ignore::pytest.PytestUnknownMarkWarning
%endif
 
 
%files -n python3-%{modname} -f %{pyproject_files}
%doc NEWS README.rst
 
 
%files doc
%license LICENSE
%doc docs/_build/html
