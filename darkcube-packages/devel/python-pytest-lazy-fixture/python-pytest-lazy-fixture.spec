
%bcond_without tests

Name:           python-pytest-lazy-fixture
Version:        0.6.3
Release:        17%{?dist}
Summary:        Use fixtures in pytest.mark.parametrize

License:        MIT
URL:            https://github.com/tvorog/pytest-lazy-fixture
Source0:        %{pypi_source pytest-lazy-fixture}

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _description %{expand:
Use fixtures in pytest.mark.parametrize.}

%description %_description

%package -n python3-pytest-lazy-fixture
Summary:        %{summary}

%description -n python3-pytest-lazy-fixture %_description

%prep
%autosetup -n pytest-lazy-fixture-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l pytest_lazyfixture

%check
%if %{with tests}
%pytest
%endif

%files -n python3-pytest-lazy-fixture -f %{pyproject_files}
%doc README.rst
