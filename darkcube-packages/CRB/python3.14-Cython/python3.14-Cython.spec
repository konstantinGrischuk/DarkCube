
%global python3_pkgversion 3.14

%bcond tests 0

%bcond cython_compile 1

Name:           python%{python3_pkgversion}-Cython
Version:        3.2.4
Release:        2%{?dist}
Summary:        Language for writing Python extension modules

License:        Apache-2.0
URL:            http://www.cython.org
Source:         https://github.com/cython/cython/archive/%{version}/Cython-%{version}.tar.gz

Patch:          Fix-pointer-use-after-buffer-deallocation-in-double-conversion.patch

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{with tests}
BuildRequires:  gcc-c++
BuildRequires:  gdb
BuildRequires:  python3-test
BuildRequires:  python3-numpy
%if %{undefined rhel}
BuildRequires:  python3-ipython+test
BuildRequires:  python3-pythran
BuildRequires:  python3-jedi
%endif
%endif

%if %{with cython_compile}
BuildRequires:  gcc
%else
BuildArch:      noarch
%endif

%py_provides    python%{python3_pkgversion}-cython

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

mv %{buildroot}%{_bindir}/cython{,-%{python3_version}}
mv %{buildroot}%{_bindir}/cygdb{,-%{python3_version}}
mv %{buildroot}%{_bindir}/cythonize{,-%{python3_version}}

%if %{with tests}
%check
%if 0%{?__isa_bits} < 64
export CFLAGS="${CFLAGS} -g1"
%endif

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
