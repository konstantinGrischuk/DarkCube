Name:		xdg-user-dirs-gtk
Version:	0.11
Release:	6%{?dist}
Summary:	Gnome integration of special directories

License:	GPL-2.0-or-later
URL:		https://gitlab.gnome.org/GNOME/xdg-user-dirs-gtk
Source0:	https://download.gnome.org/sources/xdg-user-dirs-gtk/%{version}/%{name}-%{version}.tar.xz

Patch0: show-in-mate.patch

BuildRequires:	desktop-file-utils
BuildRequires:  gcc
BuildRequires:	gettext
BuildRequires:	intltool
BuildRequires:  make
BuildRequires:	xdg-user-dirs
BuildRequires:	pkgconfig(gtk+-3.0)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:	xdg-user-dirs

%description
Contains some integration of xdg-user-dirs with the gnome
desktop, including creating default bookmarks and detecting
locale changes.

%prep
%autosetup -p1

%build
%configure
%make_build

%install
%make_install

%find_lang %name

desktop-file-validate $RPM_BUILD_ROOT%{_sysconfdir}/xdg/autostart/user-dirs-update-gtk.desktop

%files -f %{name}.lang
%doc NEWS AUTHORS README ChangeLog
%license COPYING
%{_bindir}/*
%config(noreplace) %{_sysconfdir}/xdg/autostart/user-dirs-update-gtk.desktop
