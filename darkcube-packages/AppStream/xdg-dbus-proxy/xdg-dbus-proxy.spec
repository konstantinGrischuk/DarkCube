Name:           xdg-dbus-proxy
Version:        0.1.5
Release:        4%{?dist}.1
Summary:        Filtering proxy for D-Bus connections

License:        LGPL-2.1-or-later
URL:            https://github.com/flatpak/xdg-dbus-proxy/
Source0:        https://github.com/flatpak/xdg-dbus-proxy/releases/download/%{version}/%{name}-%{version}.tar.xz

Patch0:         CVE-2026-94422-1-proxy-don-t-assume-that-only-returns-and-errors-have-a-reply-serial.patch
Patch1:         CVE-2026-94422-2-proxy-make-it-clearer-which-direction-messages-are-going-in.patch
Patch2:         CVE-2026-94422-3-proxy-only-allow-replies-to-go-to-the-correct-destination.patch

BuildRequires:  meson
BuildRequires:  docbook-style-xsl
BuildRequires:  gcc
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  /usr/bin/xsltproc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       dbus

%description
xdg-dbus-proxy is a filtering proxy for D-Bus connections. It was originally
part of the flatpak project, but it has been broken out as a standalone module
to facilitate using it in other contexts.

%prep
%autosetup -p1

%build
%meson
%meson_build

%install
%meson_install

%files
%license COPYING
%{_bindir}/xdg-dbus-proxy
%{_mandir}/man1/xdg-dbus-proxy.1*
