Name: fxload
Version: 2008_10_13
Release: 30%{?dist}
Summary: A helper program to download firmware into FX and FX2 EZ-USB devices

License: GPL-2.0-or-later
URL: http://linux-hotplug.sourceforge.net/
Source0: fxload-%{version}-noa3load.tar.gz
Source1: fxload-generate-tarball.sh
Patch0: fxload-noa3load.patch
Patch1: fxload-ldflags.patch

BuildRequires: gcc kernel-headers make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires: udev
Conflicts: hotplug-gtk hotplug

%description 
This program is conveniently able to download firmware into FX and FX2
EZ-USB devices, as well as the original AnchorChips EZ-USB.  It is
intended to be invoked by udev scripts when the unprogrammed device
appears on the bus.

%prep
%setup -q 
%patch0 -p1 -b .fxload-noa3load
%patch1 -p1 -b .ldflags

%build 
%{make_build} CFLAGS="$RPM_OPT_FLAGS" LDFLAGS="$RPM_LD_FLAGS -pie"

%install
mkdir -p -m 755 %{buildroot}/usr/sbin
install -m 755 fxload %{buildroot}/usr/sbin
mkdir -p -m 755 %{buildroot}/%{_mandir}/man8/
install -m 644 fxload.8 %{buildroot}/%{_mandir}/man8/

%files
%doc COPYING
%doc README.txt
%attr(0755, root, root) /usr/sbin/fxload
%{_mandir}/*/*
