%global pypi_name fonttools
%global desc \
fontTools is a library for manipulating fonts, written in Python. The project \
includes the TTX tool, that can convert TrueType and OpenType fonts to and \
from an XML text format, which is also called TTX. It supports TrueType, \
OpenType, AFM and to an extent Type 1 and some Mac-specific formats.

Name:           fonttools
Version:        4.51.0
Release:        3%{?dist}
Summary:        Tools to manipulate font files

License:        MIT
URL:            https://github.com/fonttools/fonttools/
Source0:        https://github.com/%{name}/%{name}/archive/%{version}/%{name}-%{version}.tar.gz#/%{pypi_name}-%{version}.tar.gz

Requires:       python3-fonttools
Requires:       python3-setuptools
Provides:       ttx = %{version}-%{release}

%description
%{desc}

%package -n python3-fonttools
Summary:        Python 3 fonttools library
%{?python_provide:%python_provide python3-%{name}}
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  python3-setuptools_scm

BuildRequires:  python3-Cython
BuildRequires:  gcc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       python3-brotli
Requires:       python3-lxml
Requires:       python3-scipy
Requires:       python3-fs

%bcond_without tests
%if %{with tests}
BuildRequires:  python3-pytest
BuildRequires:  python3-brotli
BuildRequires:  python3-scipy
BuildRequires:  python3-fs
BuildRequires:  python3-lxml
%if %{undefined rhel}
BuildRequires:  python3-ufoLib2
BuildRequires:  python3-zopfli
%endif
%endif

Obsoletes: python3-ufolib <= 2.1.1-11

%description -n python3-fonttools
%{desc}

%if 0%{?fedora}
%{?python_extras_subpkg:%python_extras_subpkg -n python3-fonttools -i %{python3_sitearch}/%{name}-%{version}-py%{python3_version}.egg-info graphite interpolatable lxml plot symfont type1 ufo unicode woff}
%endif

%prep
%autosetup -p1
rm -rf *.egg-info

sed -i '1d' Lib/fontTools/mtiLib/__init__.py

sed -i 's/"lxml >=.*",/"lxml",/' setup.py
sed -i 's/lxml==.*/lxml/' requirements.txt

%build
export FONTTOOLS_WITH_CYTHON=1
%py3_build

%install
%{__python3} setup.py install --skip-build --root %{buildroot}

%if %{with tests}
%check
PYTHONPATH=%{buildroot}%{python3_sitearch} %{python3} -m pytest --ignore Tests/otlLib/optimize_test.py --ignore Tests/varLib/merger_test.py --ignore Tests/varLib/varLib_test.py --ignore Tests/svgLib/path/path_test.py
%endif

%files
%{_bindir}/pyftmerge
%{_bindir}/pyftsubset
%{_bindir}/ttx
%{_bindir}/fonttools
%{_mandir}/man1/ttx.1*

%files -n python3-fonttools
%license LICENSE
%doc NEWS.rst README.rst
%{python3_sitearch}/fontTools
%{python3_sitearch}/%{name}-%{version}-py%{python3_version}.egg-info
