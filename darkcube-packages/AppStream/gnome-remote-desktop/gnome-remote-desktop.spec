
%global systemd_unit_handover gnome-remote-desktop-handover.service
%global systemd_unit_headless gnome-remote-desktop-headless.service
%global systemd_unit_system gnome-remote-desktop.service
%global systemd_unit_user gnome-remote-desktop.service

%global tarball_version %%(echo %{version} | tr '~' '.')

%bcond rdp %[0%{?fedora} || 0%{?rhel} >= 10]
%bcond vnc %[0%{?fedora} || 0%{?rhel} < 10]

%global libei_version 1.3.901
%global pipewire_version 1.2.0

Name:           gnome-remote-desktop
Version:        49.3
Release:        18%{?dist}
Summary:        GNOME Remote Desktop screen share service

ExcludeArch: i686

License:        GPL-2.0-or-later
URL:            https://gitlab.gnome.org/GNOME/gnome-remote-desktop
Source0:        https://download.gnome.org/sources/%{name}/49/%{name}-%{tarball_version}.tar.xz

Patch0:         gnutls-anontls.patch

Patch1:         connection-throttling.patch

Patch2:         0001-Patch-out-multi-touch-support.patch

Patch3:         0001-daemon-system-Use-timeout_add_seconds_once-on-abort_.patch
Patch4:         0001-daemon-handover-Move-callback-definitions-earlier-in.patch
Patch5:         0001-daemon-system-Respect-existing-remote_id-from-third-.patch

Patch6:         add-smartcard-redirection-support.patch
Patch7:         pcscd-pid-reuse.patch

Patch8:         kerberos-support.patch
Patch9:         0001-Switch-to-dedicated-downstream-GDM-API.patch
Patch10:        0001-systemd-Set-KRB5RCACHEDIR-in-system-service.patch

Patch11:        0001-session-rdp-Allow-none-authentication.patch
Patch12:        0001-session-rdp-Only-retrieve-credentials-when-needed.patch

Patch13:        throttler-timeout.patch

BuildRequires:  asciidoc

BuildRequires:  gcc
BuildRequires:  git
BuildRequires:  meson >= 1.4.0
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(epoxy) >= 1.4
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(ffnvcodec) >= 11.1.5.0
%if %{with rdp}
BuildRequires:  pkgconfig(fdk-aac)
BuildRequires:  pkgconfig(freerdp3) >= 3.28.0
BuildRequires:  pkgconfig(fuse3) >= 3.9.1
BuildRequires:  pkgconfig(opus)
BuildRequires:  pkgconfig(polkit-gobject-1) >= 122
BuildRequires:  pkgconfig(winpr3) >= 3.10.0
%endif
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(glib-2.0) >= 2.75.0
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(gudev-1.0)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libei-1.0) >= %{libei_version}
BuildRequires:  pkgconfig(libnotify)
BuildRequires:  pkgconfig(libpipewire-0.3) >= %{pipewire_version}
BuildRequires:  pkgconfig(libsecret-1)
%if %{with vnc}
BuildRequires:  pkgconfig(libvncserver) >= 0.9.11-7
%endif
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(xkbcommon) >= 1.0.0
BuildRequires:  pkgconfig(tss2-esys)
BuildRequires:  pkgconfig(tss2-mu)
BuildRequires:  pkgconfig(tss2-rc)
BuildRequires:  pkgconfig(tss2-tctildr)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(vulkan) >= 1.2.0
BuildRequires:  glslc
BuildRequires:  spirv-tools
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       libei%{?_isa} >= %{libei_version}
Requires:       pipewire%{?_isa} >= %{pipewire_version}

Obsoletes:      vino < 3.22.0-21

%description
GNOME Remote Desktop is a remote desktop and screen sharing service for the
GNOME desktop environment.

%prep
%autosetup -p1 -S git -n %{name}-%{tarball_version}

%build
%meson \
%if %{with rdp}
    -Drdp=true \
%else
    -Drdp=false \
%endif
%if %{with vnc}
    -Dvnc=true \
%else
    -Dvnc=false \
%endif
    -Dsystemd=true \
    -Dtests=false
%meson_build

%install
%meson_install

%find_lang %{name}

%post
%systemd_post %{systemd_unit_system}
%systemd_post gnome-remote-desktop-pcscd.service
%systemd_user_post %{systemd_unit_handover}
%systemd_user_post %{systemd_unit_headless}
%systemd_user_post %{systemd_unit_user}

%preun
%systemd_preun %{systemd_unit_system}
%systemd_preun gnome-remote-desktop-pcscd.service
%systemd_user_preun %{systemd_unit_handover}
%systemd_user_preun %{systemd_unit_headless}
%systemd_user_preun %{systemd_unit_user}

%postun
%systemd_postun_with_restart %{systemd_unit_system}
%systemd_postun_with_restart gnome-remote-desktop-pcscd.service
%systemd_user_postun_with_restart %{systemd_unit_handover}
%systemd_user_postun_with_restart %{systemd_unit_headless}
%systemd_user_postun_with_restart %{systemd_unit_user}

%files -f %{name}.lang
%license COPYING
%doc README.md
%{_bindir}/grdctl
%{_libexecdir}/gnome-remote-desktop-daemon
%{_libexecdir}/gnome-remote-desktop-enable-service
%{_libexecdir}/gnome-remote-desktop-configuration-daemon
%{_libexecdir}/grd-pcscd
%{_libdir}/libgrdpcsc.so
%{_libdir}/libgrdpcsc.so.0*
%{_userunitdir}/%{systemd_unit_user}
%{_userunitdir}/%{systemd_unit_headless}
%{_userunitdir}/%{systemd_unit_handover}
%{_unitdir}/%{systemd_unit_system}
%{_unitdir}/gnome-remote-desktop-configuration.service
%{_unitdir}/gnome-remote-desktop-pcscd.service
%{_datadir}/applications/org.gnome.RemoteDesktop.Handover.desktop
%{_datadir}/dbus-1/system-services/org.gnome.RemoteDesktop.Configuration.service
%{_datadir}/dbus-1/system-services/org.gnome.RemoteDesktop.Pcscd.service
%{_datadir}/dbus-1/system.d/org.gnome.RemoteDesktop.conf
%{_datadir}/dbus-1/system.d/org.gnome.RemoteDesktop.Pcscd.conf
%{_datadir}/glib-2.0/schemas/org.gnome.desktop.remote-desktop.gschema.xml
%{_datadir}/glib-2.0/schemas/org.gnome.desktop.remote-desktop.enums.xml
%{_datadir}/polkit-1/actions/org.gnome.remotedesktop.configure-system-daemon.policy
%{_datadir}/polkit-1/actions/org.gnome.remotedesktop.enable-system-daemon.policy
%{_datadir}/polkit-1/actions/org.gnome.remotedesktop.use-grd-pcscd.policy
%{_datadir}/polkit-1/rules.d/20-gnome-remote-desktop.rules
%{_sysusersdir}/gnome-remote-desktop-sysusers.conf
%{_tmpfilesdir}/gnome-remote-desktop-tmpfiles.conf

%if %{with rdp}
%{_datadir}/gnome-remote-desktop/
%endif
%{_mandir}/man1/grdctl.1*
