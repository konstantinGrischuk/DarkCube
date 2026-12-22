Name:           mozilla-filesystem
Version:        1.9
Release:        35%{?dist}
Summary:        Mozilla filesytem layout
License:        MPL-1.1

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package provides some directories required by packages which use
Mozilla technologies such as native messaging extensions.

%prep

%install
rm -rf $RPM_BUILD_ROOT

mkdir -p $RPM_BUILD_ROOT/usr/{lib,%{_lib}}/mozilla/{plugins,extensions,native-messaging-hosts}
mkdir -p $RPM_BUILD_ROOT/%{_datadir}/mozilla/extensions
mkdir -p $RPM_BUILD_ROOT/etc/skel/.mozilla/{plugins,extensions}

%files
/usr/lib*/mozilla
%{_datadir}/mozilla
/etc/skel/.mozilla
