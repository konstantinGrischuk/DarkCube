%global source_name libwnck

Summary: Window Navigator Construction Kit
Name: libwnck3
Version: 43.0
Release: 10%{?dist}
URL: http://download.gnome.org/sources/%{source_name}/
Source0: http://download.gnome.org/sources/%{source_name}/40/%{source_name}-%{version}.tar.xz
License: LGPL-2.0-or-later

Patch2:        libwnck_0001-Expose-window-scaling-factor_43.patch
Patch3:        libwnck_0002-icons-Use-cairo-surfaces-to-render-icons_43.patch
Patch4:        libwnck_0003-xutils-Change-icons-to-being-cairo-surfaces_43.patch
Patch5:        libwnck_0004-icons-Mark-GdkPixbuf-icons-as-deprecated_43.patch
Patch6:        libwnck_0005-tasklist-Add-surface-loader-function_43.patch
Patch7:        libwnck_0001-Revert-xutils-Get-the-correct-PID-for-clients-inside.patch
Patch8:        libwnck3_handle_avoid_segfault_in_invalidate_icons.patch

BuildRequires: gcc
BuildRequires: meson
BuildRequires: gettext
BuildRequires: glib2-devel
BuildRequires: gobject-introspection-devel
BuildRequires: gtk3-devel
BuildRequires: gtk-doc
BuildRequires: libXres-devel
BuildRequires: pango-devel
BuildRequires: startup-notification-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:      startup-notification

%description
libwnck (pronounced "libwink") is used to implement pagers, tasklists,
and other such things. It allows applications to monitor information
about open windows, workspaces, their names/icons, and so forth.

%package devel
Summary: Libraries and headers for libwnck
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -n %{source_name}-%{version} -p1

%build
%meson -Dgtk_doc=true
%meson_build

%install
%meson_install

%find_lang %{source_name}-3.0 --with-gnome --all-name

%ldconfig_scriptlets

%files -f %{source_name}-3.0.lang
%license COPYING
%doc AUTHORS README NEWS
%{_libdir}/%{source_name}-3.so.0*
%{_bindir}/wnck-urgency-monitor
%{_libdir}/girepository-1.0/Wnck-3.0.typelib

%files devel
%{_bindir}/wnckprop
%{_libdir}/%{source_name}-3.so
%{_libdir}/pkgconfig/*
%{_includedir}/%{source_name}-3.0/
%{_datadir}/gir-1.0/Wnck-3.0.gir
%doc %{_datadir}/gtk-doc
