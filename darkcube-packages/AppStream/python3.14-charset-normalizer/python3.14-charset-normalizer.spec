
%global python3_pkgversion 3.14

Name:           python%{python3_pkgversion}-charset-normalizer
Version:        3.4.4
Release:        1%{?dist}
Summary:        The Real First Universal Charset Detector
License:        MIT
URL:            https://github.com/ousret/charset_normalizer
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python%{python3_pkgversion}-pytest
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
A library that helps you read text from an unknown charset encoding.
Motivated by chardet, trying to resolve the issue by taking
a new approach. All IANA character set names for which the Python core
library provides codecs are supported.

%prep
%autosetup -n charset_normalizer-%{version}
sed -i 's/"mypy.*"//' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires -r

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files charset_normalizer
mv %{buildroot}%{_bindir}/normalizer{,-%{python3_version}}

%check
%pytest

%files -n python%{python3_pkgversion}-charset-normalizer -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/normalizer-%{python3_pkgversion}
