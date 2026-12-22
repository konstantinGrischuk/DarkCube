
%global pypi_name prettytable

Name:           python-%{pypi_name}
Version:        3.6.0
Release:        10%{?dist}
Summary:        Python library to display tabular data in tables

License:        BSD-3-Clause
URL:            https://github.com/jazzband/prettytable
Source0:        %{pypi_source}
Patch0:         0001-Drop-depedency-on-hatch-vcs.patch

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  python3-setuptools_scm
BuildRequires:  sed
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-lazy-fixture)
BuildRequires:  python3dist(wcwidth)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
PrettyTable is a simple Python library designed to make it quick and easy to
represent tabular data in visually appealing ASCII tables. It was inspired by
the ASCII tables used in the PostgreSQL shell psql. PrettyTable allows for
selection of which columns are to be printed, independent alignment of columns
(left or right justified or centred) and printing of "sub-tables" by specifying
a row range.

%package -n python3-%{pypi_name}
Summary:	Python library to display tabular data in tables

%description -n python3-%{pypi_name}
PrettyTable is a simple Python library designed to make it quick and easy to
represent tabular data in visually appealing ASCII tables. It was inspired by
the ASCII tables used in the PostgreSQL shell psql. PrettyTable allows for
selection of which columns are to be printed, independent alignment of columns
(left or right justified or centred) and printing of "sub-tables" by specifying
a row range.

%prep
%autosetup -n %{pypi_name}-%{version} -p1
sed -i -e '/^*!\//, 1d' src/prettytable/*.py

%generate_buildrequires
%pyproject_buildrequires -r

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files prettytable

%check
%pytest

%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.md CHANGELOG.md
