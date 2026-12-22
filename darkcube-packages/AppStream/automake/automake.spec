%global api_version 1.16

%undefine _auto_set_build_flags

%global __brp_mangle_shebangs_exclude_from /usr/share/automake-%{api_version}

%bcond_without check
%bcond_without automake_enables_optional_test

%{!?_pkgdocdir: %global _pkgdocdir %{_docdir}/%{name}-%{version}}

Summary:    A GNU tool for automatically creating Makefiles
Name:       automake
Version:    %{api_version}.5
Release:    20%{?dist}

License:    GPL-2.0-or-later AND GPL-2.0-or-later WITH Autoconf-exception-generic AND GPL-3.0-or-later AND GPL-3.0-or-later WITH Autoconf-exception-generic-3.0 AND GPL-3.0-or-later WITH Texinfo-exception AND GFDL-1.3-or-later AND FSFAP AND FSFUL AND FSFULLR AND FSFULLRWD AND X11 AND Public-Domain

Source:     ftp://ftp.gnu.org/gnu/automake/automake-%{version}.tar.xz

Patch0: fort2.patch

Patch1: 0001-test-avoid-apostrophe-in-test-document.patch
Patch2: 0001-tests-Fix-type-defaults-error-in-link_cond-due-to-ma.patch
Patch3: v2-0002-tests-Fix-implicit-function-declaration-errors.patch
Patch4: v3-0003-tests-Fix-implicit-function-declaration-in-ax-dep.patch
Patch5: v2-0001-tests-Don-t-try-to-prevent-flex-to-include-unistd.patch

Patch6: 0001-tests-depcomp-ensure-make_ok-fails-when-run_make-fai.patch

Patch7: 0001-python-support-noinst_PYTHON-preceding-foo_PYTHON.patch

Patch8: 0001-test-another-check-for-PEP-3147-induced-by-Python-3..patch

URL:        http://www.gnu.org/software/automake/
Requires:   autoconf >= 2.65

Requires:   perl(Thread::Queue)
Requires:   perl(threads)

BuildRequires:  autoconf >= 2.65
BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  help2man
BuildRequires:  make
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  perl(Thread::Queue)
BuildRequires:  perl(threads)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

BuildArch:  noarch

%if %{with check}
%if %{with automake_enables_optional_test}
BuildRequires: automake
BuildRequires: bison
BuildRequires: cscope
BuildRequires: dejagnu
BuildRequires: emacs
BuildRequires: expect
BuildRequires: flex
BuildRequires: gcc-gfortran
BuildRequires: gettext-devel
BuildRequires: libtool
BuildRequires: sharutils
BuildREquires: texlive-dvips
BuildRequires: texinfo-tex
BuildRequires: vala
%if !0%{?rhel:1}
BuildRequires: gcc-objc
BuildRequires: gcc-objc++
BuildRequires: imake
BuildRequires: lzip
BuildRequires: ncompress
%endif
%endif
%endif

%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}^perl\\(Automake::
%global __provides_exclude %{?__provides_exclude:%__provides_exclude|}^perl\\(Automake::

%description
Automake is a tool for automatically generating `Makefile.in'
files compliant with the GNU Coding Standards.

You should install Automake if you are developing software and would
like to use its ability to automatically generate GNU standard
Makefiles.

%prep
%autosetup -p1
%if %{with check} && %{with automake_enables_optional_test}
autoreconf -iv
%endif

%build
%configure
%make_build
cp m4/acdir/README README.aclocal
cp contrib/multilib/README README.multilib

%install
%make_install

%check
%if %{with check}
make -k %{?_smp_mflags} check %{?TESTS_FLAGS: TESTS="%{TESTS_FLAGS}"} \
    || ( cat ./test-suite.log && false )
%endif

%files
%license COPYING*
%doc AUTHORS README THANKS NEWS README.aclocal README.multilib
%doc %{_pkgdocdir}/amhello-1.0.tar.gz
%exclude %{_infodir}/dir
%exclude %{_datadir}/aclocal
%{_bindir}/*
%{_infodir}/*.info*
%{_datadir}/automake-%{api_version}
%{_datadir}/aclocal-%{api_version}
%{_mandir}/man1/*
