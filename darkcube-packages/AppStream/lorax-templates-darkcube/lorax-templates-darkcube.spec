Name:           lorax-templates-darkcube
Version:        10.3
Release:        4%{?dist}
Summary:        DarkCube build templates for lorax and livemedia-creator

License:        GPLv2+
URL:            https://gitlab.com/darkcube/rpms/lorax-templates-darkcube/
BuildArch:      noarch

Source0:        lorax-templates-darkcube-10.3-4.tar.gz

Requires:       lorax >= 34.9.1

Provides: lorax-templates = %{version}-%{release}

%define templatedir %{_datadir}/lorax/templates.d/
%define almatemplate 70-darkcube
%define alma64ktemplate 60-darkcube-64k

Patch1001:      Add-x86_64_v2-support.patch
Patch1002:      Add-risv64-support.patch
Patch1003:      Add-darkcube-64k-support.patch

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
RHEL-specific Lorax templates for creating the boot.iso and live isos are
placed in %{templatedir}/80-rhel

%package -n lorax-templates-darkcube
Summary:        DarkCube build templates for lorax and livemedia-creator
Requires:       lorax >= 34.9.1
Provides:       lorax-templates = %{version}-%{release}

%description -n lorax-templates-darkcube
DarkCube-specific Lorax templates for creating the boot.iso and live isos are
placed in %{templatedir}/%{almatemplate}

%package -n lorax-templates-darkcube-64k
Summary:        DarkCube build templates for lorax and livemedia-creator using the aarch64 64k kernel
Requires:       lorax >= 40.5.16

%description -n lorax-templates-darkcube-64k
DarkCube-specific Lorax templates that install kernel-64k on aarch64. All other arches
are identical to lorax-templates-darkcube. Templates are placed in %{templatedir}/%{alma64ktemplate}

%prep
%setup

mkdir -p 70-darkcube
cp -a 80-rhel/* 70-darkcube/

for f in $(find 70-darkcube/ -type f \( -name "*.cfg" -o -name "*.in" \)); do
    sed -i "s/Rescue a @PRODUCT@/Rescue an @PRODUCT@/g" "$f"
done

%patch -P 1001 -p1
%patch -P 1002 -p1
sed -i '/libreport-rhel-anaconda-bugzilla/d' 70-darkcube/runtime-install.tmpl
sed -i '/redhat-release-eula/d' 70-darkcube/runtime-install.tmpl

cp -a 70-darkcube 60-darkcube-64k
%patch -P 1003 -p1

%build

%install
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT/%{templatedir}
cp -a 80-rhel $RPM_BUILD_ROOT/%{templatedir}
cp -a 70-64k $RPM_BUILD_ROOT/%{templatedir}

mkdir -p $RPM_BUILD_ROOT/%{templatedir}/%{almatemplate}
cp -a %{almatemplate}/* $RPM_BUILD_ROOT/%{templatedir}/%{almatemplate}

mkdir -p $RPM_BUILD_ROOT/%{templatedir}/%{alma64ktemplate}
cp -a %{alma64ktemplate}/* $RPM_BUILD_ROOT/%{templatedir}/%{alma64ktemplate}

%files
%dir %{templatedir}
%dir %{templatedir}/80-rhel
%{templatedir}/80-rhel/*

%files -n lorax-templates-darkcube
%dir %{templatedir}/%{almatemplate}
%{templatedir}/%{almatemplate}/*

%files -n lorax-templates-darkcube-64k
%dir %{templatedir}/%{alma64ktemplate}
%{templatedir}/%{alma64ktemplate}/*

%package 64k
Summary:        DarkCube build templates for lorax and livemedia-creator using the aarch64 64k kernel
Requires:       lorax >= 40.5.16

%description 64k
Lorax templates that install kernel-64k on aarch64. All other arches are identical to
lorax-templates-darkcube. Templates are placed in %{templatedir}/70-64k

%files 64k
%dir %{templatedir}
%dir %{templatedir}/70-64k
%{templatedir}/70-64k/*
