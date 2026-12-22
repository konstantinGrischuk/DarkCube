%global with_test_subpackage 0

Name:           sblim-cmpi-base
Version:        1.6.4
Release:        30%{?dist}
Summary:        SBLIM CMPI Base Providers

License:        EPL-1.0
URL:            https://sourceforge.net/projects/sblim/
Source0:        http://downloads.sourceforge.net/sblim/%{name}-%{version}.tar.bz2
Patch0:         sblim-cmpi-base-1.6.0-missing-fclose.patch
Patch1:         sblim-cmpi-base-1.6.0-methods-enable.patch
Patch2:         sblim-cmpi-base-1.6.1-double-fclose.patch
Patch3:         sblim-cmpi-base-1.6.2-docdir.patch
Patch4:         sblim-cmpi-base-1.6.2-pegasus-interop.patch
Patch5:         sblim-cmpi-base-1.6.4-prov-reg-sfcb-systemd.patch
Patch6:         sblim-cmpi-base-1.6.4-list-lib-dependencies.patch
Patch7:         sblim-cmpi-base-1.6.4-dont-install-license.patch
Patch8:         sblim-cmpi-base-1.6.4-fix-get-os-install-date.patch
Patch9:         sblim-cmpi-base-1.6.4-fix-possible-null-dereference.patch
Patch10:        sblim-cmpi-base-1.6.4-image-mode.patch
Requires:       cim-server sblim-indication_helper
BuildRequires: make
BuildRequires:  perl-generators
BuildRequires:  sblim-cmpi-devel sblim-indication_helper-devel
BuildRequires:  autoconf automake libtool pkgconfig
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
SBLIM (Standards Based Linux Instrumentation for Manageability)
CMPI (Common Manageability Programming Interface) Base Providers
for System-Related CIM (Common Information Model) classes.

%package devel
Summary:        SBLIM CMPI Base Providers Development Header Files
Requires:       %{name} = %{version}-%{release}

%description devel
SBLIM (Standards Based Linux Instrumentation for Manageability)
CMPI (Common Manageability Programming Interface) Base Provider
development header files and link libraries.

%if 0%{?with_test_subpackage}
%package test
Summary:        SBLIM CMPI Base Providers Test Cases
Requires:       %{name} = %{version}-%{release}
Requires:       sblim-testsuite

%description test
SBLIM (Standards Based Linux Instrumentation for Manageability)
CMPI (Common Manageability Programming Interface) Base Provider
Testcase Files for the SBLIM Testsuite.
%endif

%prep
%setup -q
autoreconf --install --force
%patch -P 0 -p0 -b .missing-fclose
%patch -P 1 -p0 -b .methods-enable
%patch -P 2 -p1 -b .double-fclose
%patch -P 3 -p1 -b .docdir
%patch -P 4 -p1 -b .pegasus-interop
%patch -P 5 -p1 -b .prov-reg-sfcb-systemd
%patch -P 6 -p1 -b .list-lib-dependencies
%patch -P 7 -p1 -b .dont-install-license
%patch -P 8 -p1 -b .fix-get-os-install-date
%patch -P 9 -p1 -b .fix-possible-null-dereference
%patch -P 10 -p1 -b .image-mode

%build
%configure --disable-static \
%if 0%{?with_test_subpackage}
        TESTSUITEDIR=%{_datadir}/sblim-testsuite \
%endif

sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool
make

%install
make install DESTDIR=$RPM_BUILD_ROOT
cp -fp *OSBase_UnixProcess.h $RPM_BUILD_ROOT/%{_includedir}/sblim
chmod 644 $RPM_BUILD_ROOT/%{_includedir}/sblim/*OSBase_UnixProcess.h
rm -f $RPM_BUILD_ROOT/%{_libdir}/*a
rm -f $RPM_BUILD_ROOT/%{_libdir}/cmpi/*a

%files
%license COPYING
%doc AUTHORS DEBUG README README.INDICATION README.TEST README.tog-pegasus
%{_datadir}/%{name}
%{_libdir}/*.so.*
%{_libdir}/cmpi/*.so*

%files devel
%{_includedir}/*
%{_libdir}/*.so

%if 0%{?with_test_subpackage}
%files test
%dir %{_datadir}/sblim-testsuite/cim
%dir %{_datadir}/sblim-testsuite/system
%dir %{_datadir}/sblim-testsuite/system/linux
%{_datadir}/sblim-testsuite/test-cmpi-base.sh
%{_datadir}/sblim-testsuite/cim/*.cim
%{_datadir}/sblim-testsuite/system/linux/*.system
%{_datadir}/sblim-testsuite/system/linux/*.sh
%{_datadir}/sblim-testsuite/system/linux/*.pl
%endif

%global SCHEMA %{_datadir}/%{name}/Linux_Base.mof %{_datadir}/%{name}/Linux_BaseIndication.mof

%global REGISTRATION %{_datadir}/%{name}/Linux_BaseIndication.registration

%pre
%sblim_pre

%post
%sblim_post

%preun
%sblim_preun

%postun -p /sbin/ldconfig
