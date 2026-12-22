Name:           libocxl
Version:        1.2.1
Release:        11%{?dist}
Summary:        Allows to implement a user-space driver for an OpenCAPI accelerator

License:        Apache-2.0
URL:            https://github.com/OpenCAPI/libocxl
Source0:        https://github.com/OpenCAPI/libocxl/archive/%{version}/%{name}-%{version}.tar.gz
Patch0:         libocxl-1.2.1-doxygen.patch

ExclusiveArch:  ppc64le

BuildRequires:  gcc
BuildRequires:  doxygen
BuildRequires:  make
BuildRequires:  perl(English)
BuildRequires:  fuse-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Access library which allows to implement a user-space
driver for an OpenCAPI accelerator.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Recommends:     %{name}-docs

%package        docs
Summary:        Documentation files for %{name}
BuildArch:      noarch

%description    devel
The *-devel package contains header file and man pages for
developing applications that use %{name}.

%description    docs
The *-docs package contains doxygen pages for
developing applications that use %{name}.

%prep
%autosetup -p1

%build
%set_build_flags
%make_build

%install
%make_install PREFIX=%{_prefix}

%check
%undefine _auto_set_build_flags
make testobj/unittests V=1

%files
%license COPYING
%doc README.md
%{_libdir}/libocxl.so.*

%files devel
%{_includedir}/*
%{_libdir}/libocxl.so
%{_mandir}/man3/*

%files docs
%{_pkgdocdir}
