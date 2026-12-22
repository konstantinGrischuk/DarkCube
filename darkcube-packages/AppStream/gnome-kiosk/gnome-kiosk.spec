
%global tarball_version %%(echo %{version} | tr '~' '.')
%global major_version %(echo -n %{tarball_version} | sed 's/[.].*//')

%global gettext_version                         0.19.6
%global gnome_desktop_version                   44.0
%global glib2_version                           2.68.0
%global gtk4_version                            3.24.27
%global mutter_version                          49.4-4
%global gsettings_desktop_schemas_version       40~rc
%global ibus_version                            1.5.24
%global gnome_settings_daemon_version           40~rc

Name:           gnome-kiosk
Version:        49.0
Release:        14%{?dist}
Summary:        Window management and application launching for GNOME

License:        GPL-2.0-or-later
URL:            https://gitlab.gnome.org/GNOME/gnome-kiosk
Source0:        https://download.gnome.org/sources/%{name}/%{major_version}/%{name}-%{tarball_version}.tar.xz

Provides:       firstboot(windowmanager) = %{name}

BuildRequires:  dconf
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  gettext >= %{gettext_version}
BuildRequires:  git
BuildRequires:  mesa-libEGL-devel
BuildRequires:  mesa-libGL-devel
BuildRequires:  meson
BuildRequires:  pkgconfig(glib-2.0) >= %{glib2_version}
BuildRequires:  pkgconfig(gobject-2.0) >= %{glib2_version}
BuildRequires:  pkgconfig(gio-2.0) >= %{glib2_version}
BuildRequires:  pkgconfig(gnome-desktop-4) >= %{gnome_desktop_version}
BuildRequires:  pkgconfig(gtk4) >= %{gtk4_version}
BuildRequires:  pkgconfig(ibus-1.0) >= %{ibus_version}
BuildRequires:  pkgconfig(libmutter-17) >= %{mutter_version}
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)

Requires:       gnome-settings-daemon%{?_isa} >= %{gnome_settings_daemon_version}
Requires:       gsettings-desktop-schemas%{?_isa} >= %{gsettings_desktop_schemas_version}
Requires:       mutter%{?_isa} >= %{mutter_version}
Recommends:     xorg-x11-server-Xwayland
Recommends:     dbus-daemon

Patch: 0001-search-app-Use-firefox-from-flatpak.patch

Patch: 0001-a11y-Add-accessibility-panel.patch
Patch: 0002-doc-Document-accessibility-settings.patch
Patch: 0003-Only-show-Accessibility-Panel-app-in-GNOME-Kiosk.patch

Patch: 0001-accessibility-panel-Add-cursor-size.patch

Patch: 0001-magnifier-Add-a-magnifier-for-accessibility.patch

Patch: 0001-compositor-Expose-whether-animations-are-enabled.patch
Patch: 0002-compositor-Add-new-command-line-option-to-force-anim.patch
Patch: 0003-compositor-Disable-animations-w-out-HW-acceleration.patch

Patch: 0001-systemd-sessions-Start-accessibility-settings.patch

Patch: 0001-sessions-Do-not-pretend-we-register-the-session.patch

Patch: 0001-compositor-Add-new-option-to-hide-the-cursor.patch

Patch: 0001-window-config-Add-window-description-to-debug-messag.patch
Patch: 0002-window-config-Check-for-fullscreen-only-on-normal-wi.patch
Patch: 0003-window-config-Maximized-or-fullscreen-windows-may-be.patch
Patch: 0004-window-config-Do-not-check-our-own-window.patch
Patch: 0005-window-config-Do-not-use-meta_window_config_get_is_i.patch
Patch: 0006-window-config-Move-the-checks-for-fullscreen.patch
Patch: 0007-window-config-Ensure-initial-window-state-size-and-p.patch

Patch: 0001-dbus-utils-Drop-unused-functions.patch
Patch: 0002-input-source-manager-Fix-compiler-warnings.patch
Patch: 0003-window-tracker-Fix-compiler-warnings.patch
Patch: 0004-window-config-Fix-compiler-warnings.patch
Patch: 0005-screenshot-Fix-compiler-conversion-warning.patch
Patch: 0006-input-source-manager-Fix-some-more-compiler-warnings.patch

Patch: 0001-window-config-Move-initial-window-configuration.patch
Patch: 0002-window-config-Move-window-handlers.patch
Patch: 0003-window-config-Keep-the-monitor-manager-around.patch
Patch: 0004-window-config-Optimize-window-on-monitor.patch
Patch: 0005-window-config-Account-for-monitor-set-but-not-found.patch
Patch: 0006-compositor-Add-API-to-retrieve-the-KioskWindowConfig.patch
Patch: 0007-monitor-constraint-Add-MetaExternalContraint-for-mon.patch
Patch: 0008-window-config-Add-lock-on-monitor-option.patch
Patch: 0009-area-constraint-Add-area-constraint-implementation.patch
Patch: 0010-window-config-Add-lock-on-monitor-area-option.patch
Patch: 0011-area-constraint-Add-support-for-absolute-relative-ar.patch
Patch: 0012-window-config-Add-lock-on-area-option.patch

Patch: 0001-Set-nick-blurb-to-NULL.patch
Patch: 0002-Always-set-a-source-tag-for-GTasks.patch
Patch: 0003-Prefer-typed-GVariant-constructors.patch
Patch: 0004-Prefer-using-g_set_str.patch
Patch: 0005-Always-initialize-GError-as-NULL.patch
Patch: 0006-Mark-final-types-as-such.patch
Patch: 0007-Prfer-using-notify_by_pspec.patch
Patch: 0008-Prefer-g_string_free_and_steal-over-g_string_free-wh.patch
Patch: 0009-Add-a-semincolon-at-the-end-of-G_DECLARE_-G_DEFINE_.patch
Patch: 0010-Use-autoptr-autofree-where-possible.patch
Patch: 0011-Fix-various-style-issues.patch
Patch: 0012-window-config-Add-a-new-option-lock-move.patch
Patch: 0013-window-config-Add-the-lock-resize-option.patch
Patch: 0014-window-config-Add-a-set-strut-option.patch
Patch: 0015-window-config-Apply-struts-last-in-initial-config.patch
Patch: 0016-window-config-Only-apply-set-strut-to-dock-windows.patch
Patch: 0017-window-config-Add-a-new-match-window-type-filter.patch
Patch: 0001-input-source-group-Adapt-to-MetaKeymapDescription-us.patch
Patch: 0002-input-source-manager-Don-t-change-active-input-sourc.patch
Patch: 0001-input-source-manager-Fix-uninitialized-variable.patch
Patch: 0002-window-config-Fix-output_name-leak.patch

%description
GNOME Kiosk provides a desktop enviroment suitable for fixed purpose, or
single application deployments like wall displays and point-of-sale systems.

%package search-appliance
Summary:        Example search application application that uses GNOME Kiosk
Requires:       %{name} = %{version}-%{release}
Recommends:     firefox
Requires:       gnome-session
Requires:       flatpak
BuildArch:      noarch

%description search-appliance
This package provides a full screen firefox window pointed to google.

%package script-session
Summary:        Basic session used for running kiosk application from shell script
Requires:       %{name} = %{version}-%{release}
Recommends:     gedit
Requires:       gnome-session
BuildArch:      noarch

%description script-session
This package generates a shell script and the necessary scaffolding to start that shell script within a kiosk session.

%package a11y
Summary:        Accessibility panel for gnome-kiosk
Requires:       %{name} = %{version}-%{release}
Requires:       python3-gobject
Requires:       gtk4
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
BuildArch:      noarch

%description a11y
Accessibility panel for gnome-kiosk to control accessibility features.

%prep
%autosetup -S git -n %{name}-%{tarball_version}

%build
%meson -Daccessibility-panel=true
%meson_build

%install
%meson_install

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.gnome.Kiosk.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/org.gnome.Kiosk.SearchApp.desktop

%files
%license COPYING
%doc NEWS README.md CONFIG.md
%{_bindir}/gnome-kiosk
%{_datadir}/applications/org.gnome.Kiosk.desktop
%{_datadir}/dconf/profile/gnomekiosk
%{_datadir}/gnome-kiosk/gnomekiosk.dconf.compiled
%{_userunitdir}/org.gnome.Kiosk.target
%{_userunitdir}/org.gnome.Kiosk@wayland.service
%{_userunitdir}/org.gnome.Kiosk@x11.service

%files -n gnome-kiosk-search-appliance
%{_userunitdir}/gnome-session@org.gnome.Kiosk.SearchApp.target.d/session.conf
%{_userunitdir}/org.gnome.Kiosk.SearchApp.service
%{_datadir}/applications/org.gnome.Kiosk.SearchApp.desktop
%{_datadir}/gnome-session/sessions/org.gnome.Kiosk.SearchApp.session
%{_datadir}/xsessions/org.gnome.Kiosk.SearchApp.Session.desktop
%{_datadir}/wayland-sessions/org.gnome.Kiosk.SearchApp.Session.desktop

%files -n gnome-kiosk-script-session
%{_bindir}/gnome-kiosk-script
%{_userunitdir}/gnome-session@gnome-kiosk-script.target.d/session.conf
%{_userunitdir}/org.gnome.Kiosk.Script.service
%{_datadir}/applications/org.gnome.Kiosk.Script.desktop
%{_datadir}/gnome-session/sessions/gnome-kiosk-script.session
%{_datadir}/wayland-sessions/gnome-kiosk-script-wayland.desktop
%{_datadir}/xsessions/gnome-kiosk-script-xorg.desktop

%files -n gnome-kiosk-a11y
%{_bindir}/gnome-kiosk-accessibility-panel
%{_datadir}/applications/org.gnome.Kiosk.AccessibilityPanel.desktop
