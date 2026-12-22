Name:           pyproject-rpm-macros
Summary:        RPM macros for PEP 517 Python packages
License:        MIT

%bcond tests 1
%bcond pytest_xdist %[%{undefined rhel} || %{defined epel}]
%bcond tox_tests %[%{undefined rhel} || %{defined epel}]

Version:        1.23.2
Release:        1%{?dist}

Source:         macros.pyproject
Source:         macros.aaa-pyproject-srpm

Source:         pyproject_buildrequires.py
Source:         pyproject_convert.py
Source:         pyproject_dependency_overrides.py
Source:         pyproject_patch_metadata.py
Source:         pyproject_preprocess_record.py
Source:         pyproject_requirements_txt.py
Source:         pyproject_save_files.py
Source:         pyproject_wheel.py

Source:         pyproject_getopt.lua

Source:         compare_mandata.py
Source:         test_dependency_overrides.py
Source:         test_pyproject_buildrequires.py
Source:         test_pyproject_getopt.lua
Source:         test_pyproject_getopt_consistency.py
Source:         test_pyproject_getopt_parser.py
Source:         test_pyproject_requirements_txt.py
Source:         test_pyproject_save_files.py

Source:         pyproject_buildrequires_testcases.yaml
Source:         pyproject_save_files_test_data.yaml
Source:         test_RECORD

Source:         README.md
Source:         LICENSE

URL:            https://src.fedoraproject.org/rpms/pyproject-rpm-macros

BuildArch:      noarch

%if %{with tests}
BuildRequires:  python3dist(pytest)
%if %{with pytest_xdist}
BuildRequires:  python3dist(pytest-xdist)
%endif
BuildRequires:  python3dist(pyyaml)
BuildRequires:  python3dist(packaging)
BuildRequires:  python3dist(pip)
BuildRequires:  python3dist(setuptools)
%if %{with tox_tests}
BuildRequires:  python3dist(tox-current-env) >= 0.0.16
%endif
BuildRequires:  (python3dist(wheel) if python3dist(setuptools) < 71)
BuildRequires:  (python3dist(tomli) if python3 < 3.11)
%endif

BuildRequires:  python-rpm-macros
BuildRequires:  python-srpm-macros
BuildRequires:  python3-rpm-macros
Requires:       python-rpm-macros
Requires:       python-srpm-macros
Requires:       python3-rpm-macros
Requires:       pyproject-srpm-macros = %{?epoch:%{epoch}:}%{version}-%{release}

Requires:       /usr/bin/find
Requires:       /usr/bin/sed

Requires:       ((rpm-build >= 4.14.90 with (rpm-build < 4.19.90 or rpm-build >= 4.19.91-8)) if rpm-build)
BuildRequires:  rpm-build >= 4.14.90
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
These macros allow projects that follow the Python packaging specifications
to be packaged as RPMs.

They work for:

* traditional Setuptools-based projects that use the setup.py file,
* newer Setuptools-based projects that have a setup.cfg file,
* general Python projects that use the PEP 517 pyproject.toml file
  (which allows using any build system, such as setuptools, flit or poetry).

These macros replace %%py3_build and %%py3_install,
which only work with setup.py.

%package -n pyproject-srpm-macros
Summary:        Minimal implementation of %%pyproject_buildrequires
Requires:       (pyproject-rpm-macros = %{?epoch:%{epoch}:}%{version}-%{release} if pyproject-rpm-macros)
Requires:       (rpm-build >= 4.14.90 if rpm-build)

%description -n pyproject-srpm-macros
This package contains a minimal implementation of %%pyproject_buildrequires.
When used in %%generate_buildrequires, it will generate BuildRequires
for pyproject-rpm-macros. When both packages are installed, the full version
takes precedence.

%prep
%setup -c -T
cp -p %{sources} .

%generate_buildrequires

%build

%install
mkdir -p %{buildroot}%{_rpmmacrodir}
mkdir -p %{buildroot}%{_rpmconfigdir}/redhat
mkdir -p %{buildroot}%{_rpmluadir}/fedora/rpm
install -pm 644 macros.pyproject %{buildroot}%{_rpmmacrodir}/
install -pm 644 macros.aaa-pyproject-srpm %{buildroot}%{_rpmmacrodir}/
install -pm 644 pyproject_getopt.lua %{buildroot}%{_rpmluadir}/fedora/rpm/
install -pm 644 pyproject_buildrequires.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_convert.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_save_files.py  %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_preprocess_record.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_requirements_txt.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_wheel.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_patch_metadata.py %{buildroot}%{_rpmconfigdir}/redhat/
install -pm 644 pyproject_dependency_overrides.py %{buildroot}%{_rpmconfigdir}/redhat/

%if %{with tests}
%check
export HOSTNAME="rpmbuild"  # to speedup tox in network-less mock, see rhbz#1856356
%pytest -vv --doctest-modules %{?with_pytest_xdist:-n auto} %{!?with_tox_tests:-k "not tox"}

%{python3} compare_mandata.py -f %{_rpmconfigdir}/brp-compress
%endif

%files
%{_rpmmacrodir}/macros.pyproject
%{_rpmconfigdir}/redhat/pyproject_buildrequires.py
%{_rpmconfigdir}/redhat/pyproject_convert.py
%{_rpmconfigdir}/redhat/pyproject_save_files.py
%{_rpmconfigdir}/redhat/pyproject_preprocess_record.py
%{_rpmconfigdir}/redhat/pyproject_requirements_txt.py
%{_rpmconfigdir}/redhat/pyproject_wheel.py
%{_rpmconfigdir}/redhat/pyproject_patch_metadata.py
%{_rpmconfigdir}/redhat/pyproject_dependency_overrides.py
%{_rpmluadir}/fedora/rpm/pyproject_getopt.lua

%doc README.md
%license LICENSE

%files -n pyproject-srpm-macros
%{_rpmmacrodir}/macros.aaa-pyproject-srpm
%license LICENSE
