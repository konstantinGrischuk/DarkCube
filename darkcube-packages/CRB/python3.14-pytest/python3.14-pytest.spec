
%global python3_pkgversion 3.14

Name:           python%{python3_pkgversion}-pytest
Version:        8.3.5
Release:        3%{?dist}
Summary:        Simple powerful testing with Python
License:        MIT
URL:            https://pytest.org
Source:         %{pypi_source pytest %{version}}

Patch:          https://github.com/pytest-dev/pytest/pull/13291.patch

Patch:          13440.patch

Patch:          13502.patch

Patch:          https://github.com/pytest-dev/pytest/pull/13548.patch

%undefine _py3_shebang_s

%bcond tests %{undefined rhel}

%bcond optional_tests %{with tests}

%bcond timeout %{with tests}

%bcond docs %{undefined rhel}

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  pyproject-rpm-macros >= 0-51

%if %{with tests}
BuildRequires:  python%{python3_pkgversion}-attrs >= 19.2
BuildRequires:  python%{python3_pkgversion}-hypothesis >= 3.56
BuildRequires:  python%{python3_pkgversion}-pygments >= 2.7.2
BuildRequires:  python%{python3_pkgversion}-xmlschema
%if %{with optional_tests}
BuildRequires:  python%{python3_pkgversion}-argcomplete
BuildRequires:  python%{python3_pkgversion}-decorator
BuildRequires:  python%{python3_pkgversion}-jinja2
BuildRequires:  python%{python3_pkgversion}-mock
BuildRequires:  python%{python3_pkgversion}-numpy
BuildRequires:  python%{python3_pkgversion}-pexpect
BuildRequires:  python%{python3_pkgversion}-pytest-xdist
BuildRequires:  python%{python3_pkgversion}-twisted
BuildRequires:  /usr/bin/lsof
%endif
%if %{with timeout}
BuildRequires:  python%{python3_pkgversion}-pytest-timeout
%endif
%endif

BuildRequires:  %{_bindir}/rst2html
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

BuildArch:      noarch

%description
The pytest framework makes it easy to write small tests, yet scales to support
complex functional testing for applications and libraries.

%prep
%autosetup -p1 -n pytest-%{version}

sed -i '/sphinxcontrib-towncrier/d' doc/en/requirements.txt
sed -i '/sphinxcontrib\.towncrier/d' doc/en/conf.py
sed -i '/sphinx_issues/d' doc/en/conf.py
sed -i '/sphinx-issues/d' doc/en/requirements.txt

%generate_buildrequires
%pyproject_buildrequires -r

%build
%pyproject_wheel

for f in README CHANGELOG CONTRIBUTING ; do
  rst2html ${f}.rst > ${f}.html
done

%install
%pyproject_install
%pyproject_save_files _pytest pytest py

mv %{buildroot}%{_bindir}/pytest %{buildroot}%{_bindir}/pytest-%{python3_version}
mv %{buildroot}%{_bindir}/py.test %{buildroot}%{_bindir}/py.test-%{python3_version}

find %{buildroot}%{python3_sitelib} \
     -name '*.py' \
     -exec sed -i -e '1{/^#!/d}' {} \;

%check
%if %{with tests}
%global __pytest %{buildroot}%{_bindir}/pytest
%pytest testing %{?with_timeout:--timeout=30} %{?with_optional_tests:-n auto} -rs
%else
%pyproject_check_import
%endif

%files -n python%{python3_pkgversion}-pytest -f %{pyproject_files}
%doc CHANGELOG.html
%doc README.html
%doc CONTRIBUTING.html
%{_bindir}/pytest-%{python3_version}
%{_bindir}/py.test-%{python3_version}
