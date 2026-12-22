
%global python3_pkgversion 3.14

%bcond tests %{undefined rhel}
%bcond extras %[%{undefined rhel} || %{defined eln}]
%bcond extradeps %{undefined rhel}

Name:           python%{python3_pkgversion}-urllib3
Version:        2.6.3
Release:        6%{?dist}
Summary:        HTTP library with thread-safe connection pooling, file post, and more

License:        MIT
URL:            https://github.com/urllib3/urllib3
Source0:        %{url}/archive/%{version}/urllib3-%{version}.tar.gz

Patch:          Replace-hatchling-with-setuptools-build-backend.patch

%global hypercorn_url https://github.com/urllib3/hypercorn
%global hypercorn_commit d1719f8c1570cbd8e6a3719ffdb14a4d72880abb
Source1:        %{hypercorn_url}/archive/%{hypercorn_commit}/hypercorn-%{hypercorn_commit}.tar.gz

Patch:          CVE-2026-44431.patch
Patch:          CVE-2026-44432.patch

Patch:          CVE-2026-97687.patch

Patch:          CVE-2026-97689.patch

Patch:          %{url}/commit/be5a3f30aae8e0ee89759083b8ec01cfe8d60195.patch

Patch:          %{url}/commit/48113e7a5fa3b98a61467afa6bcbb0f9b7ca7207.patch

BuildArch:      noarch

BuildRequires:  python%{python3_pkgversion}-devel
%if %{with tests}
BuildRequires:  tomcli
%endif

BuildRequires:  ca-certificates
Requires:       ca-certificates

BuildRequires:  %{py3_dist idna}
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       %{py3_dist idna}

%if %{with extradeps}
Recommends:     python%{python3_pkgversion}-urllib3+socks
%endif

%description
urllib3 is a powerful, user-friendly HTTP client for Python. urllib3 brings
many critical features that are missing from the Python standard libraries:

  • Thread safety.
  • Connection pooling.
  • Client-side SSL/TLS verification.
  • File uploads with multipart encoding.
  • Helpers for retrying requests and dealing with HTTP redirects.
  • Support for gzip, deflate, brotli, and zstd encoding.
  • Proxy support for HTTP and SOCKS.
  • 100% test coverage.

%if %{with extras}
%pyproject_extras_subpkg -n python%{python3_pkgversion}-urllib3 brotli zstd socks h2
%endif

%prep
%autosetup -p1 -n urllib3-%{version}
%setup -q -n urllib3-%{version} -T -D -b 1

recent_date=$(date --date "7 month ago" +"%Y, %_m, %_d")
sed -i "s/^RECENT_DATE = datetime.date(.*)/RECENT_DATE = datetime.date($recent_date)/" src/urllib3/connection.py

%if %{with tests}
remove_from_dev() {
  tomcli set pyproject.toml lists delitem 'dependency-groups.dev' "($1)\b.*"
}
remove_from_dev 'coverage|pytest-memray'
remove_from_dev 'build|towncrier'
remove_from_dev 'pytest-socket'
remove_from_dev 'hypercorn'

tomcli set pyproject.toml lists replace --type regex_search \
    'dependency-groups.dev' '[>=]=.*' ''
%endif

%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'
%pyproject_buildrequires %{?with_extradeps:-x brotli,zstd,socks,h2} %{?with_tests:-g dev}

%build
export SETUPTOOLS_SCM_PRETEND_VERSION='%{version}'
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files -l urllib3

%check
%{pyproject_check_import %{!?with_extradeps:-e urllib3.contrib.socks -e urllib3.http2*}
                         -e urllib3.contrib.emscripten*
                         -e urllib3.contrib.ntlmpool
                         -e urllib3.contrib.securetransport
                         -e urllib3.contrib.pyopenssl}

export CI=1
hypercorndir="${PWD}/../hypercorn-%{hypercorn_commit}/src"
export PYTHONPATH="${hypercorndir}:%{buildroot}%{python3_sitelib}"

%if %{with tests}
k="${k-}${k+ and }not (TestHTTPProxyManager and test_tunneling_proxy_request_timeout[https-https])"

%pytest -v -rs ${ignore-} -k "${k-}"
%pytest -v -rs ${ignore-} -k "${k-}" --integration
%endif

%files -n python%{python3_pkgversion}-urllib3 -f %{pyproject_files}
%doc CHANGES.rst README.md
