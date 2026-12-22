
%bcond tests 1

%bcond cython_compile 1

Name:           Cython
Version:        3.0.9
Release:        8%{?dist}
Summary:        Language for writing Python extension modules

License:        Apache-2.0
URL:            http://www.cython.org
Source:         https://github.com/cython/cython/archive/%{version}/Cython-%{version}.tar.gz

BuildRequires:  python3-devel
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

%package -n python3-cython
Summary:        %{summary}
Provides:       Cython = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       Cython%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       cython = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       cython%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
%py_provides    python3-Cython
Obsoletes:      python3-Cython < 3~~

Provides:       bundled(python3dist(tempita))

%description -n python3-cython %{_description}

%prep
%autosetup -n cython-%{version} -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel %{!?with_cython_compile:-C--global-option=--no-cython-compile}

%install
%pyproject_install
%pyproject_save_files Cython cython pyximport

%if %{with tests}
%check
%{python3} runtests.py -vv --no-pyregr %{?_smp_mflags} \
  --exclude 'run.pstats_profile_test*' \
  %ifarch %{ix86}
  --exclude run.parallel \
  %endif

%endif

%files -n python3-cython -f %{pyproject_files}
%doc *.txt Demos Doc Tools
%{_bindir}/cython
%{_bindir}/cygdb
%{_bindir}/cythonize
