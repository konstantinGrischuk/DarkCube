
%define gitdate 20250213
%global enable_epel 0

Summary:   Cached AppStream metadata
Name:      appstream-data
Epoch:     1
Version:   10
Release:   %{gitdate}.1%{?dist}
BuildArch: noarch
License:   CC0-1.0 AND CC-BY-1.0 AND CC-BY-SA-1.0 AND GFDL-1.1-or-later
URL:       https://repo.darkcube.ru/sources/appstream-data/
Source1:   https://repo.darkcube.ru/sources/appstream-data/darkcube-%{version}-%{gitdate}.xml.gz
Source2:   https://repo.darkcube.ru/sources/appstream-data/darkcube-%{version}-%{gitdate}-icons.tar.gz
Source3:   https://raw.githubusercontent.com/darkcube/darkcube-appstream/master/appstream-extra/adobe-flash.xml
Source4:   https://raw.githubusercontent.com/darkcube/darkcube-appstream/master/appstream-extra/gstreamer-non-free.xml
Source5:   https://raw.githubusercontent.com/darkcube/darkcube-appstream/master/appstream-extra/other-repos.xml

%if 0%{?enable_epel}
Source9:   https://repo.darkcube.ru/sources/appstream-data/darkcube-%{version}-%{gitdate}.xml.gz
Source10:  https://repo.darkcube.ru/sources/appstream-data/darkcube-%{version}-%{gitdate}-icons.tar.gz
%endif

BuildRequires: libappstream-glib
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
This package provides the distribution specific AppStream metadata required
for the GNOME and KDE software centers.

%install

DESTDIR=%{buildroot} appstream-util install-origin darkcube-%{version} %{SOURCE1} %{SOURCE2}
%if 0%{?enable_epel}
DESTDIR=%{buildroot} appstream-util install-origin epel-%{version} %{SOURCE9} %{SOURCE10}
%endif
DESTDIR=%{buildroot} appstream-util install %{SOURCE3} %{SOURCE4} %{SOURCE5}

mv %{buildroot}%{_datadir}/app-info %{buildroot}%{_datadir}/swcatalog
mv %{buildroot}%{_datadir}/swcatalog/xmls %{buildroot}%{_datadir}/swcatalog/xml

%files
%attr(0644,root,root) %{_datadir}/swcatalog/xml/*
%{_datadir}/swcatalog/icons/darkcube-%{version}/*/*.png
%if 0%{?enable_epel}
%{_datadir}/swcatalog/icons/epel-%{version}/*/*.png
%endif
%dir %{_datadir}/swcatalog
%dir %{_datadir}/swcatalog/icons
%dir %{_datadir}/swcatalog/icons/darkcube-%{version}/64x64
%dir %{_datadir}/swcatalog/icons/darkcube-%{version}/128x128
%if 0%{?enable_epel}
%dir %{_datadir}/swcatalog/icons/epel-%{version}/64x64
%dir %{_datadir}/swcatalog/icons/epel-%{version}/128x128
%endif
%dir %{_datadir}/swcatalog/xml
