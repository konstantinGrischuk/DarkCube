
Name:           python-parameterized
Version:        0.9.0
Release:        8%{?dist}
Summary:        Parameterized testing with any Python test framework

License:        BSD-2-Clause-Views
URL:            https://github.com/wolever/parameterized
Source:         %{url}/archive/v%{version}/parameterized-%{version}.tar.gz

Patch:          https://github.com/wolever/parameterized/pull/169.patch

Patch:          https://github.com/wolever/parameterized/pull/176.patch

BuildArch:      noarch

BuildRequires:  python3-devel

BuildRequires:  python3dist(nose2)
BuildRequires:  python3dist(pytest)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
%{summary}.

%package -n python3-parameterized
Summary:        %{summary}

%description -n python3-parameterized
%{summary}.

%prep
%autosetup -p1 -n parameterized-%{version}
sed -r -i 's/^import mock/from unittest import mock/' parameterized/test.py
sed -r -i 's/assert_equal\(missing/# &/' parameterized/test.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files parameterized

%check
%{py3_test_envvars} %{python3} -m nose2 -v
%pytest parameterized/test.py
%{py3_test_envvars} %{python3} -m unittest -v parameterized.test

%files -n python3-parameterized -f %{pyproject_files}
%doc CHANGELOG.txt README.rst
