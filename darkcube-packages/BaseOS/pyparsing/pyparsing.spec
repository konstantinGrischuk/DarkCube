
Summary:        Python package with an object-oriented approach to text processing
Name:           pyparsing
Version:        3.1.1
Release:        7%{?dist}

License:        MIT
URL:            https://github.com/pyparsing/pyparsing
Source0:        https://github.com/%{name}/%{name}/archive/%{version}/%{name}-%{version}.tar.gz
Patch1:         pyparsing-0001-Avoid-assigning-an-empty-error-message-to-delegated-.patch
BuildArch:      noarch
BuildRequires:  dos2unix

BuildRequires:  python3-rpm-generators
%bcond doc      1
%bcond tests    1

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with doc}
BuildRequires:  python%{python3_pkgversion}-sphinx
%endif
%if %{with tests}
BuildRequires:  python%{python3_pkgversion}-pytest
%endif

%description
pyparsing is a module that can be used to easily and directly configure syntax
definitions for any number of text parsing applications.

%package -n python%{python3_pkgversion}-pyparsing
Summary:        %{summary}

%description -n python%{python3_pkgversion}-pyparsing
pyparsing is a module that can be used to easily and directly configure syntax
definitions for any number of text parsing applications.

%if %{with doc}
%package        doc
Summary:        Documentation for %{name}

License:        MIT AND MIT-CMU AND GPL-2.0-or-later AND GPL-3.0-or-later AND BSD-3-Clause AND BSD-2-Clause

%description    doc
The package contains documentation for pyparsing.
%endif

%prep
%autosetup -p1

dos2unix -k examples/*

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%if %{with doc}
pushd docs
sed -i '/alabaster/d' conf.py
sphinx-build -b html . html
popd
%endif

%install
%pyproject_install
%pyproject_save_files pyparsing

%check
%pyproject_check_import -e pyparsing.diagram
%if %{with tests}
%pytest -v -k 'not test_range_check and not testEmptyExpressionsAreHandledProperly' --ignore tests/test_diagram.py
%endif

%files -n python%{python3_pkgversion}-pyparsing -f %{pyproject_files}
%license LICENSE
%doc CHANGES README.rst

%if %{with doc}
%files doc
%license LICENSE
%doc CHANGES README.rst docs/html examples
%endif
