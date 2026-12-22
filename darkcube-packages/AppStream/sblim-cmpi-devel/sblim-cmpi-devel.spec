
Name:           sblim-cmpi-devel
Version:        2.0.3
Release:        33%{?dist}
Summary:        SBLIM CMPI Provider Development Support

License:        EPL-1.0
URL:            http://sblim.wiki.sourceforge.net/
Source0:        http://downloads.sourceforge.net/sblim/%{name}-%{version}.tar.bz2
Source1: macros.sblim-cmpi-devel

Patch0:         sblim-cmpi-devel-2.0.3-docdir.patch
BuildRequires: make
BuildRequires:  gcc

%description
This packages provides the C and C++ CMPI header files needed by
provider developers and can be used standalone. If used for
C++ provider development it is also necessary to have
tog-pegasus-devel installed.

%package -n libcmpiCppImpl0
License:        EPL-1.0
Summary:        CMPI C++ wrapper library
Conflicts:      tog-pegasus-libs
BuildRequires:  gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description -n libcmpiCppImpl0
This packages provides the C++ wrapper library for CMPI development

%prep
%setup -q
%patch0 -p1 -b .docdir

%build
%configure
%make_build

%install
%make_install
rm -f $RPM_BUILD_ROOT/%{_libdir}/*a
mkdir -p $RPM_BUILD_ROOT%{_rpmconfigdir}/macros.d
cp %{SOURCE1} $RPM_BUILD_ROOT%{_rpmconfigdir}/macros.d

%ldconfig_scriptlets -n libcmpiCppImpl0

%files
%doc AUTHORS COPYING README
%{_includedir}/cmpi
%{_rpmconfigdir}/macros.d/macros.sblim-cmpi-devel

%files -n libcmpiCppImpl0
%{_libdir}/libcmpiCppImpl.so*
