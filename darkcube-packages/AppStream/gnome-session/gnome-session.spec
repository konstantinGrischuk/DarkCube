
%define po_package gnome-session-46

%if 0%{?fedora}
%else
%global with_session_selector 1
%endif

%global tarball_version %%(echo %{version} | tr '~' '.')

Name:           gnome-session
Version:        46.0
Release:        11%{?dist}
Summary:        GNOME session manager

License:        GPL-2.0-or-later
URL:            https://gitlab.gnome.org/GNOME/gnome-session
Source:         https://download.gnome.org/sources/gnome-session/46/%{name}-%{tarball_version}.tar.xz

Patch:          gnome-session-3.3.92-nv30.patch
Patch:          gnome-session-3.6.2-swrast.patch
Patch:          0001-check-accelerated-gles-Use-eglGetPlatformDisplay-EXT.patch
Patch:          0001-darkcube-Set-grub-boot-flags-on-shutdown-reboot.patch
Patch:          0001-systemd-Drop-blocking-inhibitors-before-shutdown.patch
Patch:          0001-main-only-log-check-accelerated-errors-when-debuggin.patch
Patch:          ignore-gnome-shell-client.patch

Patch:          subscription-manager.patch

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(gnome-desktop-3.0)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(ice)
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(sm)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xau)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(xtrans)
BuildRequires:  pkgconfig(xtst)

BuildRequires:  usermode

BuildRequires:  gettext
BuildRequires:  intltool
BuildRequires:  xmlto
BuildRequires:  /usr/bin/xsltproc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: dconf

Requires: system-logos
Requires: control-center-filesystem

Requires: gsettings-desktop-schemas >= 0.1.7

Requires: dbus
Obsoletes: gnome-session-xsession <= 46.0

%if 0%{?rhel} >= 10
ExcludeArch:    %{ix86}
%endif

%description
gnome-session manages a GNOME desktop or GDM login session. It starts up
the other core GNOME components and handles logout and saving the session.

%package wayland-session
Summary: Desktop file for wayland based gnome session
Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: xorg-x11-server-Xwayland%{?_isa} >= 1.20.99.1
Requires: gnome-shell

%description wayland-session
Desktop file to add GNOME on wayland to display manager session menu.

%prep
%autosetup -p1 -n %{name}-%{tarball_version}

%if 0%{?centos}
patch -p1 -R < %{_sourcedir}/subscription-manager.patch
%endif

%build
%meson \
%if 0%{?with_session_selector}
    -Dsession_selector=true \
%endif
  %{nil}
%meson_build

%install
%meson_install

rm -rf $RPM_BUILD_ROOT%{_datadir}/xsessions

%find_lang %{po_package}

%ldconfig_scriptlets

%files wayland-session
%{_datadir}/wayland-sessions/*

%files -f %{po_package}.lang
%doc AUTHORS NEWS README
%license COPYING
%{_bindir}/gnome-session*
%{_libexecdir}/gnome-session-binary
%{_libexecdir}/gnome-session-check-accelerated
%{_libexecdir}/gnome-session-check-accelerated-gl-helper
%{_libexecdir}/gnome-session-check-accelerated-gles-helper
%{_libexecdir}/gnome-session-ctl
%{_libexecdir}/gnome-session-failed
%{_mandir}/man1/gnome-session*1.*
%{_datadir}/gnome-session/
%dir %{_datadir}/xdg-desktop-portal
%{_datadir}/xdg-desktop-portal/gnome-portals.conf
%{_datadir}/doc/gnome-session/
%{_datadir}/glib-2.0/schemas/org.gnome.SessionManager.gschema.xml
%{_userunitdir}/gnome-session*
%{_userunitdir}/gnome-launched-.scope.d/
