%global debug_package %{nil}

Name:           ccache
Version:        4.9.1
Release:        1%{?dist}
Summary:        Caching compiler for C and C++
License:        GPL-3.0-or-later
URL:            https://ccache.dev/
Source0:        https://github.com/ccache/ccache/releases/download/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  libzstd-devel
BuildRequires:  zlib-devel
BuildRequires:  darkcube-rpm-config
BuildRequires:  darkcube-release

%description
ccache is a compiler cache. It speeds up recompilation by caching previous
compilations and detecting when the same compilation is being done again.

%prep
%autosetup -n %{name}-%{version}

%build
%cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=%{_prefix} \
       -DENABLE_TESTING=OFF -DENABLE_DEBUGGING=OFF
%cmake_build

%install
%cmake_install

%files
%{_bindir}/ccache

%changelog
* Tue Dec 29 2026 DarkCube Project <packaging@darkcube.ru> - 4.9.1-1
- Initial package
