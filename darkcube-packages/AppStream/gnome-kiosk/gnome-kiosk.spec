## START: Set by rpmautospec
## (rpmautospec version 0.8.1)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 14;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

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
Release:        %{autorelease}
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

# https://issues.redhat.com/browse/RHEL-36521
Patch: 0001-search-app-Use-firefox-from-flatpak.patch

# https://issues.redhat.com/browse/RHEL-153240
Patch: 0001-a11y-Add-accessibility-panel.patch
Patch: 0002-doc-Document-accessibility-settings.patch
Patch: 0003-Only-show-Accessibility-Panel-app-in-GNOME-Kiosk.patch

# https://issues.redhat.com/browse/RHEL-153241
Patch: 0001-accessibility-panel-Add-cursor-size.patch

# https://issues.redhat.com/browse/RHEL-153242
Patch: 0001-magnifier-Add-a-magnifier-for-accessibility.patch

# https://issues.redhat.com/browse/RHEL-153244
Patch: 0001-compositor-Expose-whether-animations-are-enabled.patch
Patch: 0002-compositor-Add-new-command-line-option-to-force-anim.patch
Patch: 0003-compositor-Disable-animations-w-out-HW-acceleration.patch

# https://issues.redhat.com/browse/RHEL-153245
Patch: 0001-systemd-sessions-Start-accessibility-settings.patch

# https://issues.redhat.com/browse/RHEL-153248
Patch: 0001-sessions-Do-not-pretend-we-register-the-session.patch

# https://issues.redhat.com/browse/RHEL-153249
Patch: 0001-compositor-Add-new-option-to-hide-the-cursor.patch

# https://issues.redhat.com/browse/RHEL-153250
Patch: 0001-window-config-Add-window-description-to-debug-messag.patch
Patch: 0002-window-config-Check-for-fullscreen-only-on-normal-wi.patch
Patch: 0003-window-config-Maximized-or-fullscreen-windows-may-be.patch
Patch: 0004-window-config-Do-not-check-our-own-window.patch
Patch: 0005-window-config-Do-not-use-meta_window_config_get_is_i.patch
Patch: 0006-window-config-Move-the-checks-for-fullscreen.patch
Patch: 0007-window-config-Ensure-initial-window-state-size-and-p.patch

# https://issues.redhat.com/browse/RHEL-153691
Patch: 0001-dbus-utils-Drop-unused-functions.patch
Patch: 0002-input-source-manager-Fix-compiler-warnings.patch
Patch: 0003-window-tracker-Fix-compiler-warnings.patch
Patch: 0004-window-config-Fix-compiler-warnings.patch
Patch: 0005-screenshot-Fix-compiler-conversion-warning.patch
Patch: 0006-input-source-manager-Fix-some-more-compiler-warnings.patch

# https://issues.redhat.com/browse/RHEL-155377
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

# https://redhat.atlassian.net/browse/RHEL-238700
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
# Adapt to keymap API changes
# https://redhat.atlassian.net/browse/RHEL-106779
Patch: 0001-input-source-group-Adapt-to-MetaKeymapDescription-us.patch
Patch: 0002-input-source-manager-Don-t-change-active-input-sourc.patch
# https://redhat.atlassian.net/browse/RHEL-243230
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

%changelog
## START: Generated by rpmautospec
* Tue Aug 18 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-14
- Backport fixes raised by OpenScanHub

* Fri Aug 14 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-13
- Backport configuration options from GNOME Kiosk 51

* Wed May 20 2026 Jonas Ådahl <jadahl@redhat.com> - 49.0-12
- Adapt to keymap API changes

* Mon Mar 16 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-11
- Backport the lock-on-monitor feature

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-10
- Backport fixes for compiler warnings

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-9
- Backport fix for initial window state, size and position

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-8
- Backport no-cursor option

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-7
- Fix session registration

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-6
- Backport screen reader support

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-5
- Backport disable animations

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-4
- Backport zoom / screen magnifier

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-3
- Backport configurable cursor size

* Thu Mar 05 2026 Olivier Fourdan <ofourdan@redhat.com> - 49.0-2
- Add accessibility panel

* Tue Nov 11 2025 Florian Müllner <fmuellner@redhat.com> - 49.0-1
- Update to 49.0

* Tue Oct 07 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-13
- Add Xwayland and dbus-daemon as weak dependencies

* Thu Jul 31 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-12
- Enable the screen reader for accessibility

* Wed Jul 16 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-11
- Enable remote sessions via GDM login

* Thu Apr 03 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-10
- Add window configurability

* Wed Mar 26 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-9
- Fix crash on missing systemd files

* Thu Mar 06 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-8
- search-app: Add systemd session files

* Thu Feb 13 2025 Olivier Fourdan <ofourdan@redhat.com> - 47.0-7
- Enable screenshots support

* Fri Dec 20 2024 Olivier Fourdan <ofourdan@redhat.com> - 47.0-6
- Copy and run the script from XDG_RUNTIME_DIR

* Thu Dec 19 2024 Olivier Fourdan <ofourdan@redhat.com> - 47.0-5
- Add dependency on flatpak

* Wed Dec 18 2024 Olivier Fourdan <ofourdan@redhat.com> - 47.0-4
- Use firefox from flatpak

* Tue Oct 29 2024 Troy Dawson <tdawson@redhat.com> - 47.0-3
- Bump release for October 2024 mass rebuild:

* Mon Oct 07 2024 Ray Strode <rstrode@redhat.com> - 47.0-2
- Fix introspection for programs with proper app association data

* Tue Oct 01 2024 Fedora Release Engineering <releng@fedoraproject.org> - 47.0-1
- Update to 47.0

* Thu Aug 01 2024 Tomas Pelka <tpelka@redhat.com> - 47~alpha-2
- Add gating.yaml via API

* Mon Jul 22 2024 Ray Strode <rstrode@redhat.com> - 47~alpha-1
- Update to 47.alpha

* Mon Jun 24 2024 Troy Dawson <tdawson@redhat.com> - 46.0-3
- Bump release for June 2024 mass rebuild

* Tue May 14 2024 Ray Strode <rstrode@redhat.com> - 46.0-2
- Make firefox dependency software

* Thu Apr 25 2024 Ray Strode <rstrode@redhat.com> - 46.0-1
- Update to 46.0

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 45.0-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 45.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Tue Jan 09 2024 Kalev Lember <klember@redhat.com> - 45.0-2
- Build against mutter API version 14

* Tue Sep 19 2023 Kalev Lember <klember@redhat.com> - 45.0-1
- Update to 45.0

* Tue Sep 19 2023 Kalev Lember <klember@redhat.com> - 45~rc-3
- Fix the build

* Sun Sep 10 2023 Ray Strode <rstrode@redhat.com> - 45~rc-2
- Update gnome-desktop buildreq

* Sun Sep 10 2023 Ray Strode <rstrode@redhat.com> - 45~rc-1
- Update to 45.rc

* Tue Aug 08 2023 Kalev Lember <klember@redhat.com> - 44.0-3
- Build against mutter 45

* Wed Jul 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 44.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Tue Mar 21 2023 David King <amigadave@amigadave.com> - 44.0-1
- Update to 44.0

* Mon Mar 06 2023 David King <amigadave@amigadave.com> - 44~rc-1
- Update to 44.rc

* Thu Feb 16 2023 Kevin Fenzi <kevin@scrye.com> - 44~beta-3
- Add BuildRequires on dconf and add 2 profile files produced.

* Thu Feb 16 2023 Adam Williamson <awilliam@redhat.com> - 44~beta-2
- Update sources (sigh)

* Thu Feb 16 2023 Adam Williamson <awilliam@redhat.com> - 44~beta-1
- Update to 44-beta, rebuild against new libmutter

* Thu Jan 19 2023 Fedora Release Engineering <releng@fedoraproject.org> - 43.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Tue Sep 20 2022 Kalev Lember <klember@redhat.com> - 43.0-1
- Update to 43.0

* Thu Jul 21 2022 Fedora Release Engineering <releng@fedoraproject.org> - 42.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Wed Jul 20 2022 Adam Williamson <awilliam@redhat.com> - 42.0-2
- Bump mutter requirements and rebuild against mutter 43

* Tue Mar 22 2022 David King <amigadave@amigadave.com> - 42.0-1
- Update to 42.0

* Mon Jan 24 2022 David King <amigadave@amigadave.com> - 42~alpha-1
- Update to 42.alpha

* Thu Jan 20 2022 Fedora Release Engineering <releng@fedoraproject.org> - 41.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Mon Jan 17 2022 David King <amigadave@amigadave.com> - 41.0-2
- Build against mutter 42 (#2040955)

* Thu Sep 23 2021 Kalev Lember <klember@redhat.com> - 41.0-1
- Update to 41.0

* Wed Aug 18 2021 Ray Strode <rstrode@redhat.com> - 41~beta-2
- Update mutter dep

* Wed Aug 18 2021 Ray Strode <rstrode@redhat.com> - 41~beta-1
- Update to 41.beta

* Thu Jul 22 2021 Fedora Release Engineering <releng@fedoraproject.org> - 40.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Mon May 17 2021 Ray Strode <rstrode@redhat.com> - 40.0-1
- Update to 40.0

* Wed May 12 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-12
- Fix crash

* Thu May 06 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-11
- Fix window ordering bug

* Wed Apr 28 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-10
- Fix desktop file

* Fri Apr 23 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-9
- Remove duplicate vprovides

* Fri Apr 23 2021 Radek Vykydal <rvykydal@redhat.com> - 40~alpha-8
- Add vprovides so initial-setup can use this

* Fri Apr 23 2021 Radek Vykydal <rvykydal@redhat.com> - 40~alpha-7
- Add gnome-kiosk among window managers usable by initial-setup

* Wed Apr 21 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-6
- Fix keyboard layouts getting out of sync in anaconda

* Tue Apr 20 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-5
- Fix typos in last patch

* Tue Apr 20 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-4
- Fix infinite loop

* Mon Apr 19 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-3
- Fix crash

* Mon Apr 19 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-2
- Make work better with Anaconda
- Work with 3rd party keyboard layout selectors
- Be less aggressive about fullscreening windows

* Tue Apr 13 2021 Ray Strode <rstrode@redhat.com> - 40~alpha-1
- Initial import
## END: Generated by rpmautospec
