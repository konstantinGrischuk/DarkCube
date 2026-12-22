%global srcname Markdown
%global pkgname markdown

Name:           python-%{pkgname}
Version:        3.5.1
Release:        7%{?dist}.1
Summary:        Markdown implementation in Python
License:        BSD-3-Clause
URL:            https://python-markdown.github.io/
Source0:        %{pypi_source}
Patch0:         python-markdown-3.5.1-fix-CVE-2025-69534.patch
Patch1:         python-markdown-3.5.1-fix-CVE-2019-25781.patch
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-PyYAML
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if ( 0%{?rhel} && 0%{?rhel} <= 9 )
BuildRequires:  python3-importlib-metadata >= 4.4
Requires:       python3-importlib-metadata >= 4.4
%endif

%global _description %{expand:
This is a Python implementation of John Gruber’s Markdown. It is
almost completely compliant with the reference implementation, though
there are a few very minor differences.}

%description %_description

%package -n python3-%{pkgname}
Summary:        %{summary}

%description -n python3-%{pkgname} %_description

%prep
%autosetup -p1 -n %{srcname}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files %{pkgname}

PYTHONPATH=%{buildroot}%{python3_sitelib} \
  %{buildroot}%{_bindir}/markdown_py \
  LICENSE.md > LICENSE.html

%check
%python3 -m unittest discover tests

%files -n python3-%{pkgname} -f %{pyproject_files}
%license LICENSE.html LICENSE.md
%{_bindir}/markdown_py
