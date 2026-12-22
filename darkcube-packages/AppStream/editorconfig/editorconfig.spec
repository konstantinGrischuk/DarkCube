%bcond system_uthash %[0%{?fedora} || 0%{?epel}]

%global _smp_mflags -j1

%global srcname editorconfig-core-c

%global common_description %{expand:
EditorConfig makes it easy to maintain the correct coding style when
switching between different text editors and between different projects.
The EditorConfig project maintains a file format and plugins for various
text editors which allow this file format to be read and used by those
editors.}

Name:           editorconfig
Summary:        Parser for EditorConfig files written in C
Version:        0.12.9
Release:        3%{?dist}

License:        BSD-2-Clause AND BSD-3-Clause AND BSD-1-Clause
URL:            https://github.com/editorconfig/editorconfig-core-c
Source0:        %{url}/archive/v%{version}/%{srcname}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  doxygen
BuildRequires:  gcc
BuildRequires:  pcre2-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with system_uthash}
BuildRequires:  uthash-static
%endif

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description %common_description

%package        libs
Summary:        Parser library for EditorConfig files (shared library)

Provides:       bundled(inih) = 0^20110627git328c3d4
%if %{without system_uthash}
Provides:       bundled(uthash) = 2.1.0
%endif

%description    libs %common_description

This package contains the shared library.

%package        devel
Summary:        Parser library for EditorConfig files (development files)

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       cmake

%description    devel %common_description

This package contains the files needed for development.

%prep
%autosetup -n %{srcname}-%{version} -p1
%if %{with system_uthash}
rm -vf src/lib/utarray.h
%endif

%build
%cmake
%cmake_build

%install
%cmake_install

rm %{buildroot}/%{_libdir}/libeditorconfig_static.a

%files
%doc README.md
%license LICENSE

%{_bindir}/editorconfig
%{_bindir}/editorconfig-%{version}

%{_mandir}/man1/editorconfig.1*

%files libs
%doc README.md
%license LICENSE

%{_libdir}/libeditorconfig.so.0*

%{_mandir}/man3/editorconfig*
%{_mandir}/man5/editorconfig*

%files devel
%{_includedir}/editorconfig/

%{_libdir}/libeditorconfig.so
%{_libdir}/cmake/EditorConfig/
%{_libdir}/pkgconfig/editorconfig.pc
