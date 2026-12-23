%global pymodule_name openscap_report

Name:           openscap-report
Version:        0.2.9
Release:        3%{?dist}
Summary:        A tool for generating human-readable reports from (SCAP) XCCDF and ARF results

License:        LGPLv2+ and GPLv2+ and MIT and Public Domain
URL:            https://github.com/OpenSCAP/%{name}
Source0:        https://github.com/OpenSCAP/%{name}/releases/download/v%{version}/%{pymodule_name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  python3-sphinx
BuildRequires:  python3-sphinx_rtd_theme
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Provides:       bundled(patternfly) = 4

Requires:       python3-lxml
Recommends:     darkcube-display-fonts
Recommends:     darkcube-text-fonts

%global _description %{expand:
This package provides a command-line tool for generating
human-readable reports from SCAP XCCDF and ARF results.}

%description %_description

%prep
%autosetup -p1 -n %{pymodule_name}-%{version}

%generate_buildrequires
%pyproject_buildrequires
echo "%{py3_dist jsonschema}"

%build
%pyproject_wheel
sphinx-build -b man docs _build_docs

%install
%pyproject_install
%pyproject_save_files %{pymodule_name}
install -m 0644 -Dt %{buildroot}%{_mandir}/man1 _build_docs/oscap-report.1

%check
%pytest -k "not test_store_file"

%files -f %{pyproject_files}
%{_mandir}/man1/oscap-report.*
%{_bindir}/oscap-report
%exclude %{python3_sitelib}/tests/
%license LICENSE
