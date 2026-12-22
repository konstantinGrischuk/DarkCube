Summary: A text-based modem control and terminal emulation program
Name: minicom
Version: 2.9
Release: 5%{?dist}
URL: https://salsa.debian.org/minicom-team/minicom
License: GPL-2.0-or-later AND LGPL-2.0-or-later AND Public-Domain

Source0: https://salsa.debian.org/minicom-team/minicom/-/archive/%{version}/%{name}-%{version}.tar.gz
Patch0: local_array_ptr_return_StrStr.patch
Patch1: memleaks_term_socket_connect_tcp.patch

Patch2: fix_baudrate_setting.patch

BuildRequires: make
BuildRequires: lockdev-devel ncurses-devel autoconf automake gettext-devel
BuildRequires: gcc
BuildRequires: git
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires: lockdev lrzsz

%description
Minicom is a simple text-based modem control and terminal emulation
program somewhat similar to MSDOS Telix. Minicom includes a dialing
directory, full ANSI and VT100 emulation, an (external) scripting
language, and other features.

%prep
%autosetup -S git

cp -pr doc doc_
rm -f doc_/Makefile*

%build
autoreconf --verbose --force --install

rm -f lib/snprintf.c

%configure
%make_build

%install
%make_install
mkdir -p %{buildroot}%{_sysconfdir}

%find_lang %{name}

%files -f %{name}.lang
%doc ChangeLog AUTHORS NEWS TODO doc_/*
%license COPYING
%{_bindir}/minicom
%{_bindir}/runscript
%{_bindir}/xminicom
%{_bindir}/ascii-xfr
%{_mandir}/man1/*
