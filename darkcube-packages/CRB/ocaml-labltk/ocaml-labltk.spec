%undefine _package_note_flags

ExcludeArch: %{ix86}

Name:          ocaml-labltk
Version:       8.06.13
Release:       14%{?dist}

Summary:       Tcl/Tk interface for OCaml

License:       LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception

URL:           https://garrigue.github.io/labltk/
VCS:           https://github.com/garrigue/labltk
Source0:       %{vcs}/archive/%{version}/labltk-%{version}.tar.gz

Patch1:        labltk-8.06.11-enable-debugging.patch

Patch2:        labltk-8.06.12-use-fpic-configure.patch

Patch3:        ocaml-labltk-configure-c99.patch

BuildRequires: make
BuildRequires: ocaml
BuildRequires: ocaml-ocamldoc
BuildRequires: ocaml-rpm-macros
BuildRequires: tcl-devel, tk-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%global _desc %{expand:
labltk or mlTk is a library for interfacing OCaml with the scripting
language Tcl/Tk (all versions since 8.0.3, but no betas).}

%description %_desc

%package devel
Summary:       Tcl/Tk interface for OCaml

Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      tcl-devel%{?_isa}
Requires:      tk-devel%{?_isa}

%description devel %_desc

This package contains the development files.

%package doc
Summary:       Documentation for labltk
BuildArch:     noarch

%description doc %_desc

This package contains the API reference.

%prep
%autosetup -n labltk-%{version} -p1

find -name .gitignore -delete

mv browser browser.old
mkdir browser
echo -e 'all:\ninstall:\n' > browser/Makefile

sed -i 's/^cclibs=.*/cclibs=/' configure

%build
./configure -verbose

unset MAKEFLAGS

%ifarch %{ocaml_native_compiler}
make all opt \
     SHAREDCCCOMPOPTS='%{build_cflags} -fPIC' \
     TK_LINK="%{build_ldflags} $(pkg-config --libs tk)"
%else
make byte
%endif

MLIS=$(ls -1d labltk/*.mli | grep -Fv _tkgen.mli)
mkdir apiref
/usr/bin/ocamldoc -I +unix -I +threads -I support -I labltk -I camltk \
  support/fileevent.mli support/support.mli support/textvariable.mli \
  support/timer.mli support/tkthread.mli support/widget.mli $MLIS \
  labltk/tk.ml -sort -d apiref -html

%install
mkdir -p $RPM_BUILD_ROOT%{_bindir}
mkdir -p $RPM_BUILD_ROOT%{_libdir}/ocaml/labltk
mkdir -p $RPM_BUILD_ROOT%{_libdir}/ocaml/stublibs
make install \
    BINDIR=$RPM_BUILD_ROOT%{_bindir} \
    INSTALLDIR=$RPM_BUILD_ROOT%{_libdir}/ocaml/labltk \
    STUBLIBDIR=$RPM_BUILD_ROOT%{_libdir}/ocaml/stublibs \
    RANLIB=:

sed 's/8\.06\.6/%{version}/' support/META > \
    $RPM_BUILD_ROOT%{ocamldir}/labltk/META

%ocaml_files

%files -f .ofiles
%doc Changes README.mlTk

%files devel -f .ofiles-devel
%doc README.mlTk

%files doc
%doc examples_camltk
%doc examples_labltk
%doc apiref
