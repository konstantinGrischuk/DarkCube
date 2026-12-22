%bcond_with     bootstrap

%if %{without bootstrap} && 0%{?rhel} == 0
%bcond_without  doctest
%else
%bcond_with     doctest
%endif

Name:           python-networkx
Version:        3.2.1
Release:        6%{?dist}
Summary:        Creates and Manipulates Graphs and Networks
License:        BSD-3-Clause
URL:            https://networkx.org/
Source0:        https://github.com/networkx/networkx/archive/networkx-%{version}.tar.gz
Patch0:         %{name}-doc.patch
Patch1:         %{name}-test.patch
Patch2:         %{name}-unpin-nbconvert.patch

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with doctest}
BuildRequires:  %{py3_dist pytest-mpl}

BuildRequires:  python-pygraphviz-doc
BuildRequires:  python3-docs
BuildRequires:  python3-numpy-doc
BuildRequires:  %{py3_dist geopandas}
BuildRequires:  %{py3_dist libpysal}
BuildRequires:  sympy-doc
BuildRequires:  tex(latex)
BuildRequires:  tex-preview
%endif

%description
NetworkX is a Python package for the creation, manipulation, and
study of the structure, dynamics, and functions of complex networks.

%package -n python3-networkx
Summary:        Creates and Manipulates Graphs and Networks
Recommends:     xdg-utils

%description -n python3-networkx
NetworkX is a Python 3 package for the creation, manipulation, and
study of the structure, dynamics, and functions of complex networks.

%if %{with doctest}
%package doc
License:        BSD-3-Clause AND BSD-2-Clause AND MIT
Summary:        Documentation for networkx
Requires:       fontawesome-fonts-all
Provides:       bundled(js-jquery)
Provides:       bundled(js-underscore)

%description doc
Documentation for networkx

%pyproject_extras_subpkg -n python3-networkx extra
%endif

%prep
%autosetup -p0 -n networkx-networkx-%{version}

%if %{with doctest}
sed -e 's|\("https://docs\.python\.org/3/", \)None|\1"%{_docdir}/python3-docs/html/objects.inv"|' \
    -e 's|\("https://numpy\.org/doc/stable/", \)None|\1"%{_docdir}/python3-numpy-doc/objects.inv"|' \
    -e 's|\("https://pygraphviz.github.io/documentation/stable/", \)None|\1"%{_docdir}/python-pygraphviz/html/objects.inv"|' \
    -e 's|\("https://docs.sympy.org/latest/", \)None|\1"%{_docdir}/sympy-doc/html/objects.inv"|' \
    -i doc/conf.py
%endif

sed -e 's/\(sphinx-gallery>=\)0\.14/\10.11.1/' \
    -i pyproject.toml requirements/doc.txt

sed -i '/osmnx/d;/momepy/d' requirements/example.txt

%generate_buildrequires
%pyproject_buildrequires %{?with_doctest:-x doc,extra,test requirements/example.txt}

%build
%pyproject_wheel

%if %{with doctest}
PYTHONPATH=$PWD/build/lib make -C doc html
rst2html --no-datestamp README.rst README.html
%endif

%install
%pyproject_install
%pyproject_save_files networkx

%if %{with doctest}
for fil in $(find doc/build -name \*.zip); do
  mkdir zip
  cd zip
  unzip ../$fil
  zip -9r ../$fil .
  cd ..
  rm -fr zip
done
%endif

%check
export FLEXIBLAS=NETLIB
%if %{with doctest}
%pytest
%else
%pyproject_check_import -e '*.tests.*' -e '*.conftest'
%endif

%files -n python3-networkx -f %{pyproject_files}
%if %{with doctest}
%doc README.html
%endif

%if %{with doctest}
%files doc
%doc doc/build/html/*
%endif
