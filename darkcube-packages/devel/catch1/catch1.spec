%global debug_package %{nil}

Name:           catch1
Version:        1.12.2
Release:        17%{?dist}
Summary:        A modern, C++-native, header-only, framework for unit-tests, TDD and BDD

License:        BSL-1.0
URL:            https://github.com/catchorg/Catch2
Source0:        https://github.com/catchorg/Catch2/archive/v%{version}/%{name}-%{version}.tar.gz
Patch0:         catch1-sigstksz.patch

BuildRequires:  cmake make gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Catch stands for C++ Automated Test Cases in Headers and is a
multi-paradigm automated test framework for C++ and Objective-C (and,
maybe, C). It is implemented entirely in a set of header files, but
is packaged up as a single header for extra convenience.

%package        devel
Summary:        Development files for %{name}
Provides:       %{name}-static = %{version}-%{release}

%description    devel
Catch stands for C++ Automated Test Cases in Headers and is a
multi-paradigm automated test framework for C++ and Objective-C (and,
maybe, C). It is implemented entirely in a set of header files, but
is packaged up as a single header for extra convenience.

%prep
%autosetup -p 1 -n Catch2-%{version}

%build
%cmake
%cmake_build

%install
mkdir -p %{buildroot}%{_includedir}
cp -pr include  %{buildroot}%{_includedir}/catch

%check
%ctest

%files devel
%doc README.md catch-logo-small.png docs
%license LICENSE.txt
%{_includedir}/catch
