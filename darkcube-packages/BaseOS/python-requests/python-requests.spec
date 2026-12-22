%bcond tests    %{undefined rhel}
%bcond extras   %{undefined rhel}

Name:           python-requests
Version:        2.32.4
Release:        1%{?dist}
Summary:        HTTP library, written in Python, for human beings

License:        Apache-2.0
URL:            https://pypi.io/project/requests
Source:         https://github.com/requests/requests/archive/v%{version}/requests-v%{version}.tar.gz

Patch:          system-certs.patch

Patch:          support_IPv6_CIDR_in_no_proxy.patch

BuildArch:      noarch
BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with tests}
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-httpbin)
BuildRequires:  python3dist(pytest-mock)
BuildRequires:  python3dist(trustme)
%endif

%description
Most existing Python modules for sending HTTP requests are extremely verbose and
cumbersome. Python’s built-in urllib2 module provides most of the HTTP
capabilities you should need, but the API is thoroughly broken. This library is
designed to make HTTP requests easy for developers.

%package -n python%{python3_pkgversion}-requests
Summary:        %{summary}

%description -n python%{python3_pkgversion}-requests
Most existing Python modules for sending HTTP requests are extremely verbose and
cumbersome. Python’s built-in urllib2 module provides most of the HTTP
capabilities you should need, but the API is thoroughly broken. This library is
designed to make HTTP requests easy for developers.

%if %{with extras}
%pyproject_extras_subpkg -n python%{python3_pkgversion}-requests security socks
%endif

%generate_buildrequires
%pyproject_buildrequires %{?with_extras:-x security,socks}

%prep
%autosetup -p1 -n requests-%{version}

sed -i '/#!\/usr\/.*python/d' src/requests/certs.py

sed -i 's/ --doctest-modules//' pyproject.toml

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l requests

%check
%pyproject_check_import
%if %{with tests}
%pytest -v tests -k "not test_unicode_header_name %{!?with_extras:and not test_use_proxy_from_environment}"
%endif

%files -n python%{python3_pkgversion}-requests -f %{pyproject_files}
%doc README.md HISTORY.md
