
Name:           python-lxml
Version:        5.2.1
Release:        4%{?dist}
Summary:        XML processing library combining libxml2/libxslt with the ElementTree API

License:        BSD-3-Clause AND MIT-CMU AND MIT
URL:            https://github.com/lxml/lxml

Source0:        lxml-%{version}-no-isoschematron-rng.tar.gz
Source1:        get-lxml-source.sh

Patch:          https://github.com/lxml/lxml/pull/417.patch

BuildRequires:  gcc
BuildRequires:  libxml2-devel
BuildRequires:  libxslt-devel
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%bcond extras %{undefined rhel}

%global _description \
lxml is a Pythonic, mature binding for the libxml2 and libxslt libraries. It\
provides safe and convenient access to these libraries using the ElementTree It\
extends the ElementTree API significantly to offer support for XPath, RelaxNG,\
XML Schema, XSLT, C14N and much more.

%description %{_description}

%package -n     python3-lxml
Summary:        %{summary}
%if %{with extras}
Suggests:       python3-lxml+cssselect
Suggests:       python3-lxml+html5
Suggests:       python3-lxml+htmlsoup
Suggests:       python3-lxml+html_clean
%endif

%description -n python3-lxml %{_description}

Python 3 version.

%if %{with extras}
%pyproject_extras_subpkg -n python3-lxml cssselect html5 htmlsoup html_clean
%endif

%prep
%autosetup -n lxml-%{version} -p1
%{!?without_extras:rm src/lxml/html/tests/test_html5parser.py}

sed -i "s/Cython.*/Cython/" requirements.txt
sed -i 's/"Cython.*",/"Cython",/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires -x source%{?with_extras:,cssselect,html5,htmlsoup,html_clean}

%build
find -type f -name '*.c' -print -delete >&2
export WITH_CYTHON=true
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files lxml

%check
cp -a build/lib.%{python3_platform}-*/* src/
%{python3} test.py -vuf

%files -n python3-lxml -f %{pyproject_files}
%license doc/licenses/BSD.txt doc/licenses/elementtree.txt
%doc README.rst
