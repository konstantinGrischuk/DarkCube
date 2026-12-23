Summary: Utilities for manipulating .desktop files
Name: desktop-file-utils
Version: 0.26
Release: 15%{?dist}
URL: https://www.freedesktop.org/software/desktop-file-utils
Source0: https://www.freedesktop.org/software/desktop-file-utils/releases/%{name}-%{version}.tar.xz
Patch0:  desktop-file-utils-0.26-support-1.5.patch
Patch1:  desktop-file-utils-0.26-validate.patch
License: GPL-2.0-or-later

BuildRequires: gcc
BuildRequires: glib2-devel
BuildRequires: meson
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
.desktop files are used to describe an application for inclusion in
GNOME or KDE menus.  This package contains desktop-file-validate which
checks whether a .desktop file complies with the specification at
http://www.freedesktop.org/standards/, and desktop-file-install
which installs a desktop file to the standard directory, optionally
fixing it up in the process.

%prep
%autosetup -p1

%build
%meson
%meson_build

%install
%meson_install
rm -f %{buildroot}%{_datadir}/emacs/site-lisp/desktop-entry-mode.el

%transfiletriggerin -- %{_datadir}/applications
update-desktop-database &> /dev/null || :

%transfiletriggerpostun -- %{_datadir}/applications
update-desktop-database &> /dev/null || :

%files
%doc AUTHORS README NEWS
%license COPYING
%{_bindir}/*
%{_mandir}/man1/desktop-file-install.1*
%{_mandir}/man1/desktop-file-validate.1*
%{_mandir}/man1/update-desktop-database.1*
%{_mandir}/man1/desktop-file-edit.1*
