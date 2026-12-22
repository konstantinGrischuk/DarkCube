%if 0%{?rhel}
%bcond_with tests
%bcond_with extras
%else
%bcond_without tests
%bcond_without extras
%endif

Name:           python-urllib3
Version:        1.26.19
Release:        4%{?dist}.2
Summary:        HTTP library with thread-safe connection pooling, file post, and more

License:        MIT
URL:            https://github.com/urllib3/urllib3
Source:         %{url}/archive/%{version}/urllib3-%{version}.tar.gz
Patch:          CVE-2025-66471.patch
Patch:          CVE-2025-66418.patch
Patch:          CVE-2026-21441.patch
Patch:          CVE-2026-44431.patch
Patch:          CVE-2026-44432.patch
Patch:          CVE-2026-97687.patch
Patch:          CVE-2026-97689.patch

BuildArch:      noarch

BuildRequires:  python3-devel

%if %{with tests}
BuildRequires:  %{py3_dist tornado} >= 6.1
BuildRequires:  %{py3_dist PySocks} >= 1.7.1
BuildRequires:  %{py3_dist pytest} >= 6.2.4
BuildRequires:  %{py3_dist pytest-timeout} >= 1.4.2
BuildRequires:  %{py3_dist pytest-freezegun} >= 0.4.2
BuildRequires:  %{py3_dist trustme} >= 0.7
BuildRequires:  %{py3_dist python-dateutil} >= 2.8.1
%endif

%global _description %{expand:
urllib3 is a powerful, user-friendly HTTP client for Python. urllib3 brings
many critical features that are missing from the Python standard libraries:

  • Thread safety.
  • Connection pooling.
  • Client-side SSL/TLS verification.
  • File uploads with multipart encoding.
  • Helpers for retrying requests and dealing with HTTP redirects.
  • Support for gzip, deflate, brotli, and zstd encoding.
  • Proxy support for HTTP and SOCKS.
  • 100% test coverage.}

%description %{_description}

%package -n python3-urllib3
Summary:        %{summary}

BuildRequires:  ca-certificates
Requires:       ca-certificates

BuildRequires:  %{py3_dist idna}
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       %{py3_dist idna}

Provides:       bundled(python3dist(six)) = 1.16.0

%if %{with extras}
Recommends:     python3-urllib3+socks
%endif

%description -n python3-urllib3 %{_description}

%if %{with extras}
%pyproject_extras_subpkg -n python3-urllib3 brotli socks
%endif

%prep
%autosetup -p1 -n urllib3-%{version}
recent_date=$(date --date "7 month ago" +"%Y, %_m, %_d")
sed -i "s/^RECENT_DATE = datetime.date(.*)/RECENT_DATE = datetime.date($recent_date)/" src/urllib3/connection.py

sed -i -e 's/^import mock/from unittest import mock/' \
       -e 's/^from mock import /from unittest.mock import /' \
    test/*.py docs/conf.py

%generate_buildrequires
%pyproject_buildrequires %{?with_extras:-x brotli,socks}

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files urllib3

%check
%{pyproject_check_import %{!?with_extras:-e urllib3.contrib.socks}
                         -e urllib3.contrib.ntlmpool
                         -e urllib3.contrib.securetransport
                         -e urllib3.contrib.pyopenssl}
%if %{with tests}
ignore="${ignore-} --ignore=test/with_dummyserver/"
ignore="${ignore-} --ignore=test/appengine/"
ignore="${ignore-} --ignore=test/contrib/"
ignore="${ignore-} --ignore=test/test_no_ssl.py"
%pytest -v ${ignore-}
%endif

%files -n python3-urllib3 -f %{pyproject_files}
%doc CHANGES.rst README.rst
