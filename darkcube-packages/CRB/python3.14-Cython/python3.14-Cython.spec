## START: Set by rpmautospec
## (rpmautospec version 0.8.1)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 2;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

%global python3_pkgversion 3.14

%bcond tests 0

# This bcond allows to ship a non-compiled version
# Slower, but sometimes necessary with alpha Python versions
%bcond cython_compile 1

Name:           python%{python3_pkgversion}-Cython
Version:        3.2.4
Release:        %autorelease
Summary:        Language for writing Python extension modules

License:        Apache-2.0
URL:            http://www.cython.org
Source:         https://github.com/cython/cython/archive/%{version}/Cython-%{version}.tar.gz

# Fix pointer use after buffer deallocation in double conversion (GH-7465)
# The __Pyx_PyUnicode_AsDouble_WithSpaces() and __Pyx__PyBytes_AsDouble()
# functions compared pointers after freeing/exiting the buffer they pointed into.
# This triggered static analyzer warnings and could be misoptimized by compilers.
#
# Save the comparison result before buffer deallocation to ensure pointer
# operations only occur while memory is valid.
# Upstream commit: https://github.com/cython/cython/commit/11e94c7
Patch:          Fix-pointer-use-after-buffer-deallocation-in-double-conversion.patch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with tests}
BuildRequires:  gcc-c++
BuildRequires:  gdb
# optionally uses Python's test.support for some test
BuildRequires:  python3-test
# the Python tests requirements are curated manually
# the test-requirements*.txt files mix in coverage and optional deps
BuildRequires:  python3-numpy
%if %{undefined rhel}
# We don't want to pull in the following deps to RHEL just to run more tests.
# The tests use IPython.testing.globalipapp:
BuildRequires:  python3-ipython+test
BuildRequires:  python3-pythran
# The tests requiring jedi are optional and skipped when jedi is not installed.
# Note that the jedi tests were forcefully disabled a long time ago,
# in https://github.com/cython/cython/issues/1845 far, far away.
# We keep the dependency here so we don't forget to re-add it once the balance is restored.
BuildRequires:  python3-jedi
%endif
%endif

%if %{with cython_compile}
BuildRequires:  gcc
%else
BuildArch:      noarch
%endif

%py_provides    python%{python3_pkgversion}-cython

# A small templating library is bundled in Cython/Tempita
# Upstream version 0.5.2 is available from https://pypi.org/project/Tempita
# but the bundled copy is patched and reorganized.
# Upstream homepage is inaccessible.
Provides:       bundled(python%{python3_pkgversion}dist(tempita))

%global _description %{expand:
The Cython language makes writing C extensions for the Python language as easy
as Python itself. Cython is a source code translator based on Pyrex,
but supports more cutting edge functionality and optimizations.

The Cython language is a superset of the Python language (almost all Python
code is also valid Cython code), but Cython additionally supports optional
static typing to natively call C functions, operate with C++ classes and
declare fast C types on variables and class attributes.
This allows the compiler to generate very efficient C code from Cython code.

This makes Cython the ideal language for writing glue code for external C/C++
libraries, and for fast C modules that speed up the execution of Python code.}

%description %{_description}


%prep
%autosetup -n cython-%{version} -p1


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel %{!?with_cython_compile:-C--global-option=--no-cython-compile}


%install
%pyproject_install
%pyproject_save_files Cython cython pyximport

# Rename unversioned binaries
mv %{buildroot}%{_bindir}/cython{,-%{python3_version}}
mv %{buildroot}%{_bindir}/cygdb{,-%{python3_version}}
mv %{buildroot}%{_bindir}/cythonize{,-%{python3_version}}


%if %{with tests}
%check
%if 0%{?__isa_bits} < 64
# On 32-bit platforms, with their inherent ~4GB/process address space
# limitation, at least test_many_expressions fails due to memory exhaustion
# unless we reduce the debuginfo level (RHBZ#2339845).
export CFLAGS="${CFLAGS} -g1"
%endif

# run.pstats_profile_test* fails on Python 3.12
#   https://github.com/cython/cython/issues/5470
# run.numpy_parallel fails on i686
#   https://github.com/cython/cython/issues/6200
# run.parallel fails on i686
#   https://github.com/cython/cython/issues/2807
%{python3} runtests.py -vv --no-pyregr %{?_smp_mflags} \
  --exclude 'run.pstats_profile_test*' \
  %ifarch %{ix86}
  --exclude run.parallel \
  --exclude run.numpy_parallel \
  %endif

%endif


%files -n python%{python3_pkgversion}-Cython -f %{pyproject_files}
%doc README.rst CHANGES.rst USAGE.txt Demos Doc Tools
%{_bindir}/cython-%{python3_version}
%{_bindir}/cygdb-%{python3_version}
%{_bindir}/cythonize-%{python3_version}


%changelog
## START: Generated by rpmautospec
* Tue Jan 20 2026 Tomáš Hrnčiar <thrnciar@redhat.com> - 3.2.4-2
- CI: call pip3.14 instead of pip

* Tue Jan 20 2026 Tomáš Hrnčiar <thrnciar@redhat.com> - 3.2.4-1
- Update to 3.2.4
- Fixes: rhbz#2427014

* Tue Dec 16 2025 Charalampos Stratakis <cstratak@redhat.com> - 3.2.1-1
- Update to 3.2.1
- Fixes: rhbz#2414622

* Tue Dec 16 2025 Charalampos Stratakis <cstratak@redhat.com> - 3.1.6-1
- Update to 3.1.6
- Fixes: rhbz#2405056

* Fri Nov 28 2025 Tomáš Hrnčiar <thrnciar@redhat.com> - 3.1.4-1
- Update to 3.1.4 - taken from Fedora d26d9ef

* Fri Nov 28 2025 Lukáš Zachar <lzachar@redhat.com> - 3.1.3-3
- Add gating.yaml

* Fri Nov 28 2025 Tomáš Hrnčiar <thrnciar@redhat.com> - 3.1.3-2
- Convert from Fedora for the Python 3.14 stack in RHEL

* Fri Nov 28 2025 Tomáš Hrnčiar <thrnciar@redhat.com> - 3.1.3-1
- RHEL: Rename SPEC to python3.14-Cython.spec
## END: Generated by rpmautospec
