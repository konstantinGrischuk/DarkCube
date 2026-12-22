Summary: A library for editing typed command lines
Name: readline
Version: 8.2
Release: 11%{?dist}

License: GPL-3.0-or-later AND GPL-2.0-or-later AND GFDL-1.3-no-invariants-or-later

URL: https://tiswww.case.edu/php/chet/readline/rltop.html
Source: ftp://ftp.gnu.org/gnu/readline/readline-%{version}.tar.gz

Patch1: readline-8.2-patch-1.patch
Patch2: readline-8.2-patch-2.patch
Patch3: readline-8.2-patch-3.patch
Patch4: readline-8.2-patch-4.patch
Patch5: readline-8.2-patch-5.patch
Patch6: readline-8.2-patch-6.patch
Patch7: readline-8.2-patch-7.patch
Patch8: readline-8.2-patch-8.patch
Patch9: readline-8.2-patch-9.patch
Patch10: readline-8.2-patch-10.patch
Patch11: readline-8.3-sast.patch

Patch101: readline-8.0-shlib.patch

BuildRequires: make
BuildRequires: gcc
BuildRequires: ncurses-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
The Readline library provides a set of functions that allow users to
edit command lines. Both Emacs and vi editing modes are available. The
Readline library includes additional functions for maintaining a list
of previously-entered command lines for recalling or editing those
lines, and for performing csh-like history expansion on previous
commands.

%package devel
Summary: Files needed to develop programs which use the readline library
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
The Readline library provides a set of functions that allow users to
edit typed command lines. If you want to develop programs that will
use the readline library, you need to have the readline-devel package
installed. You also need to have the readline package installed.

%package static
Summary: Static libraries for the readline library
Requires: %{name}-devel%{?_isa} = %{version}-%{release}

%description static
The readline-static package contains the static version of the readline
library.

%prep
%autosetup -p1

%build
%configure --with-curses --disable-install-examples
%make_build

%install
%make_install

rm -vrf %{buildroot}%{_docdir}/readline
rm -vf %{buildroot}%{_infodir}/dir*

%ldconfig_scriptlets

%files
%license COPYING USAGE
%{_libdir}/libreadline.so.*
%{_libdir}/libhistory.so.*
%{_infodir}/history.info*
%{_infodir}/rluserman.info*

%files devel
%doc CHANGES NEWS README
%doc examples/*.c examples/*.h examples/rlfe
%{_includedir}/readline/
%{_libdir}/libreadline.so
%{_libdir}/libhistory.so
%{_libdir}/pkgconfig/%{name}.pc
%{_libdir}/pkgconfig/history.pc
%{_mandir}/man3/readline.3*
%{_mandir}/man3/history.3*
%{_infodir}/readline.info*

%files static
%{_libdir}/libreadline.a
%{_libdir}/libhistory.a
