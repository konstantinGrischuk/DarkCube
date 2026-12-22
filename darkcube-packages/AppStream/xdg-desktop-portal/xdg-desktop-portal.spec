
%bcond docs %{undefined rhel}

%global flatpak_version 1.5.0
%global geoclue_version 2.5.2
%global glib_version 2.72.0
%global libportal_version 0.9.0
%global low_memory_monitor_version 2.0
%global pipewire_version 0.2.90
%global xdg_native_messaging_proxy_version 0.1.0

Name:    xdg-desktop-portal
Version: 1.20.0
Release:        3%{?dist}
Summary: Portal frontend service to flatpak

License: LGPL-2.1-or-later
URL:     https://github.com/flatpak/xdg-desktop-portal/
Source0: https://github.com/flatpak/xdg-desktop-portal/releases/download/%{version}/%{name}-%{version}.tar.xz
Source1: https://github.com/swick/xdg-native-messaging-proxy/%{xdg_native_messaging_proxy_version}/xdg-native-messaging-proxy-%{xdg_native_messaging_proxy_version}.tar.xz

Patch0:  xdp-make-sure-host-registry-xdpappinfo-updates-become-visible.patch

Patch1:  xdp-shared-utils-add-xdp_is_valid_filename-for-validating-filenames.patch
Patch2:  xdp-document-portal-use-xdp_is_valid_filename-to-verify-filenames.patch
Patch3:  xdp-file-chooser-validate-files-option-in-savefiles.patch

BuildRequires: gcc
BuildRequires: gettext
BuildRequires: meson
BuildRequires: systemd-rpm-macros
BuildRequires: pkgconfig(flatpak) >= %{flatpak_version}
BuildRequires: pkgconfig(fuse3)
BuildRequires: pkgconfig(gdk-pixbuf-2.0)
BuildRequires: pkgconfig(gio-unix-2.0) >= %{glib_version}
BuildRequires: pkgconfig(gstreamer-pbutils-1.0)
BuildRequires: pkgconfig(json-glib-1.0)
BuildRequires: pkgconfig(libgeoclue-2.0) >= %{geoclue_version}
BuildRequires: pkgconfig(libpipewire-0.3) >= %{pipewire_version}
BuildRequires: pkgconfig(libportal) >= %{libportal_version}
BuildRequires: pkgconfig(libdex-1)
BuildRequires: pkgconfig(libsystemd)
BuildRequires: pkgconfig(umockdev-1.0)
BuildRequires: python3-dbusmock
BuildRequires: python3-gobject-base
BuildRequires: python3-pytest
%if %{undefined rhel}
BuildRequires: python3-pytest-xdist
%endif
%if %{with docs}
BuildRequires: python3-furo
BuildRequires: python3-sphinx-copybutton
BuildRequires: python3-sphinxext-opengraph
BuildRequires: /usr/bin/sphinx-build
%endif
BuildRequires: /usr/bin/gst-inspect-1.0
BuildRequires: gstreamer1-plugins-good
BuildRequires: /usr/bin/rst2man
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:      dbus
Requires:      geoclue2 >= %{geoclue_version}
Requires:      glib2%{?_isa} >= %{glib_version}
Requires:      libportal%{?_isa} >= %{libportal_version}
Recommends:    pipewire >= %{pipewire_version}
Requires:      pipewire-libs%{?_isa} >= %{pipewire_version}
Requires:      fuse3
Recommends:    low-memory-monitor >= %{low_memory_monitor_version}

%if 0%{?rhel} >= 10
ExcludeArch:    %{ix86}
%endif

%description
xdg-desktop-portal works by exposing a series of D-Bus interfaces known as
portals under a well-known name (org.freedesktop.portal.Desktop) and object
path (/org/freedesktop/portal/desktop). The portal interfaces include APIs for
file access, opening URIs, printing and others.

%package  devel
Summary:  Development files for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
The pkg-config file for %{name}.

%prep
%autosetup -p1

tar xJf %{SOURCE1}

%build
%meson %{!?with_docs:-Ddocumentation=disabled}
%meson_build

pushd xdg-native-messaging-proxy-%{xdg_native_messaging_proxy_version}
%meson
%meson_build
popd

%install
%meson_install
install -dm 755 %{buildroot}/%{_pkgdocdir}
install -pm 644 README.md %{buildroot}/%{_pkgdocdir}
install -dm 755 %{buildroot}/%{_datadir}/xdg-desktop-portal/portals

pushd xdg-native-messaging-proxy-%{xdg_native_messaging_proxy_version}
%meson_install --destdir=%{buildroot}
popd

%find_lang %{name}

%post
%systemd_user_post xdg-desktop-portal.service
%systemd_user_post xdg-document-portal.service
%systemd_user_post xdg-permission-store.service

%preun
%systemd_user_preun xdg-desktop-portal.service
%systemd_user_preun xdg-document-portal.service
%systemd_user_preun xdg-permission-store.service

%files -f %{name}.lang
%doc %{_pkgdocdir}
%license COPYING
%{_datadir}/dbus-1/interfaces/org.freedesktop.host.portal.Registry.xml
%{_datadir}/dbus-1/interfaces/org.freedesktop.portal.*.xml
%{_datadir}/dbus-1/interfaces/org.freedesktop.impl.portal.*.xml
%{_datadir}/dbus-1/services/org.freedesktop.portal.Desktop.service
%{_datadir}/dbus-1/services/org.freedesktop.portal.Documents.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.PermissionStore.service
%{_datadir}/xdg-desktop-portal/
%{_libexecdir}/xdg-desktop-portal
%{_libexecdir}/xdg-desktop-portal-rewrite-launchers
%{_libexecdir}/xdg-desktop-portal-validate-icon
%{_libexecdir}/xdg-desktop-portal-validate-sound
%{_libexecdir}/xdg-document-portal
%{_libexecdir}/xdg-permission-store
%{_mandir}/man5/portals.conf.5*
%{_userunitdir}/xdg-desktop-portal.service
%{_userunitdir}/xdg-desktop-portal-rewrite-launchers.service
%{_userunitdir}/xdg-document-portal.service
%{_userunitdir}/xdg-permission-store.service
%{_datadir}/dbus-1/interfaces/org.freedesktop.NativeMessagingProxy.xml
%{_datadir}/dbus-1/services/org.freedesktop.NativeMessagingProxy.service
%{_userunitdir}/xdg-native-messaging-proxy.service
%{_libexecdir}/xdg-native-messaging-proxy

%files devel
%{_datadir}/pkgconfig/xdg-desktop-portal.pc
