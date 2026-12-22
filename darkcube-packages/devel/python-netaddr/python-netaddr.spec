%bcond docs %{undefined rhel}

Name:           python-netaddr
Version:        0.10.1
Release:        5%{?dist}
Summary:        A pure Python network address representation and manipulation library

License:        BSD-3-Clause
URL:            https://github.com/drkjam/netaddr
Source0:        https://pypi.python.org/packages/source/n/netaddr/netaddr-%{version}.tar.gz
Source1:	THANKS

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

BuildRequires:  python3-setuptools
BuildRequires:  python3-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description -n python3-netaddr
%{desc}

%package -n python3-netaddr-shell
Summary: An IPython-based shell environment for the netaddr library
Requires:  python3-netaddr = %{version}-%{release}
Requires:  python3-ipython

%description -n python3-netaddr-shell
An IPython-based shell environment for the netaddr library

%prep
%autosetup -n netaddr-%{version} -p1

find netaddr -name "*.py" | \
  xargs sed -i -e '1 {/^#!\//d}'

chmod 0644 README.rst AUTHORS CHANGELOG COPYRIGHT LICENSE PKG-INFO

mv %{SOURCE1} .

%build
%py3_build

%if %{with docs}
pushd docs
PYTHONPATH='../' sphinx-build-%{python3_version} -b html -d build/doctrees source python3/html
rm -f python3/html/.buildinfo
popd
%endif

%install
%py3_install

%check
py.test-%{python3_version}

%files -n python3-netaddr
%license COPYRIGHT
%doc AUTHORS CHANGELOG README.rst
%if %{with docs}
%doc docs/python3/html
%endif
%{python3_sitelib}/*

%files -n python3-netaddr-shell
%{_bindir}/netaddr
