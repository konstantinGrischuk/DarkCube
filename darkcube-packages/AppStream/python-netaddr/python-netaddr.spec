%bcond docs %{undefined rhel}

Name:           python-netaddr
Version:        1.3.0
Release:        2%{?dist}
Summary:        A pure Python network address representation and manipulation library

License:        BSD-3-Clause
URL:            https://github.com/drkjam/netaddr
Source0:        https://pypi.python.org/packages/source/n/netaddr/netaddr-%{version}.tar.gz

BuildArch:      noarch
%if %{with docs}
BuildRequires:  python3-sphinx
BuildRequires:  python3-furo
%endif

%global desc A network address manipulation library for Python\
\
Provides support for:\
\
Layer 3 addresses\
\
 * IPv4 and IPv6 addresses, subnets, masks, prefixes\
 * iterating, slicing, sorting, summarizing and classifying IP networks\
 * dealing with various ranges formats (CIDR, arbitrary ranges and globs, nmap)\
 * set based operations (unions, intersections etc) over IP addresses and\
   subnets\
 * parsing a large variety of different formats and notations\
 * looking up IANA IP block information\
 * generating DNS reverse lookups\
 * supernetting and subnetting\
\
Layer 2 addresses\
\
 * representation and manipulation MAC addresses and EUI-64 identifiers\
 * looking up IEEE organisational information (OUI, IAB)\
 * generating derived IPv6 addresses

%global _description\
%{desc}

%description %_description

%package -n python3-netaddr
Summary: A pure Python network address representation and manipulation library
BuildRequires:  python3-devel

BuildRequires:  python3-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description -n python3-netaddr
%{desc}

%prep
%autosetup -n netaddr-%{version} -p1

find netaddr -name "*.py" | \
  xargs sed -i -e '1 {/^#!\//d}'

chmod 0644 README.rst AUTHORS.rst CHANGELOG.rst COPYRIGHT.rst LICENSE.rst PKG-INFO

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%if %{with docs}
pushd docs
PYTHONPATH='../' sphinx-build-%{python3_version} -b html -d build/doctrees source python3/html
rm -f python3/html/.buildinfo
popd
%endif

%install
%pyproject_install
%pyproject_save_files netaddr

%check
py.test-%{python3_version}

%files -n python3-netaddr
%license COPYRIGHT.rst
%doc AUTHORS.rst CHANGELOG.rst README.rst
%if %{with docs}
%doc docs/python3/html
%endif
%{python3_sitelib}/*
%{_bindir}/netaddr
