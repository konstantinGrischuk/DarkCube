%undefine _package_note_flags

%global _lto_cflags %{nil}

%ifarch %{ocaml_native_compiler}
%global native_compiler 1
%else
%global native_compiler 0
%endif

%ifarch %{ocaml_natdynlink}
%global natdynlink 1
%else
%global natdynlink 0
%endif

ExcludeArch: %{ix86}

%global test_arches aarch64 %{power64} riscv64 s390x x86_64
%global test_arches_required NONE

%global rcver %{nil}

Name:           ocaml
Version:        5.2.0
Release:        5%{?dist}

Summary:        OCaml compiler and programming environment

License:        LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception

URL:            https://www.ocaml.org
VCS:            https://github.com/ocaml/ocaml

Source0:        %{vcs}/archive/%{version}%{rcver}/%{name}-%{version}%{rcver}.tar.gz
Source1:        macros.ocaml-rpm
Source2:        ocaml_files.py

Patch:          0001-Changes-synchronisation-and-consistency-with-trunk.patch
Patch:          0002-Changes-copy-editing.patch

Patch:          0003-Don-t-add-rpaths-to-libraries.patch
Patch:          0004-configure-Allow-user-defined-C-compiler-flags.patch

Patch:          0005-flambda-Improve-transitive-closure-in-invariant_para.patch

Patch:          0006-Reload-exception-pointer-register-in-caml_c_call.patch

Patch:          0007-Compute-more-accurate-instruction-sizes-for-branch-r.patch

Patch:          0001-Fix-memory-corruption-when-an-exception-is-raised-du.patch
Patch:          0002-robustify-intern.c.patch

BuildRequires:  make
BuildRequires:  git
BuildRequires:  gcc
BuildRequires:  autoconf
BuildRequires:  gawk
BuildRequires:  hardlink
BuildRequires:  perl-interpreter
BuildRequires:  util-linux
BuildRequires:  /usr/bin/annocheck
BuildRequires:  pkgconfig(libzstd)

BuildRequires:  asciidoc
BuildRequires:  python3-pygments

Requires:       gcc
Requires:       darkcube-rpm-config
Requires:       libzstd-devel%{?_isa}

Requires:       ocaml-runtime%{?_isa} = %{version}-%{release}

BuildRequires:  ocaml-srpm-macros >= 10
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       ocaml-srpm-macros >= 10

Provides:       bundled(md5-plumb)

Provides:       ocaml(compiler) = %{version}

%if %{native_compiler}
%global __ocaml_requires_opts -c -f '%{buildroot}%{_bindir}/ocamlrun %{buildroot}%{_bindir}/ocamlobjinfo.byte'
%else
%global __ocaml_requires_opts -c -f '%{buildroot}%{_bindir}/ocamlrun %{buildroot}%{_bindir}/ocamlobjinfo.byte' -i Backend_intf -i Inlining_decision_intf -i Simplify_boxed_integer_ops_intf
%endif
%global __ocaml_provides_opts -f '%{buildroot}%{_bindir}/ocamlrun %{buildroot}%{_bindir}/ocamlobjinfo.byte'

%description
OCaml is a high-level, strongly-typed, functional and object-oriented
programming language from the ML family of languages.

This package comprises two batch compilers (a fast bytecode compiler
and an optimizing native-code compiler), an interactive toplevel system,
parsing tools (Lex,Yacc), a replay debugger, a documentation generator,
and a comprehensive library.

%package runtime
License:        LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception AND Public-Domain
Summary:        OCaml runtime environment
Requires:       util-linux
Provides:       ocaml(runtime) = %{version}

%description runtime
OCaml is a high-level, strongly-typed, functional and object-oriented
programming language from the ML family of languages.

This package contains the runtime environment needed to run OCaml
bytecode.

%package source
Summary:        Source code for OCaml libraries
Requires:       ocaml%{?_isa} = %{version}-%{release}

%description source
Source code for OCaml libraries.

%package ocamldoc
License:        LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception AND Public-Domain
Summary:        Documentation generator for OCaml
Requires:       ocaml%{?_isa} = %{version}-%{release}
Provides:       ocamldoc = %{version}

%description ocamldoc
Documentation generator for OCaml.

%package docs
Summary:        Documentation for OCaml
BuildArch:      noarch
Requires:       ocaml = %{version}-%{release}

%description docs
OCaml is a high-level, strongly-typed, functional and object-oriented
programming language from the ML family of languages.

This package contains man pages.

%package compiler-libs
Summary:        Compiler libraries for OCaml
Requires:       ocaml%{?_isa} = %{version}-%{release}

%description compiler-libs
OCaml is a high-level, strongly-typed, functional and object-oriented
programming language from the ML family of languages.

This package contains some modules used internally by the OCaml
compilers, useful for the development of some OCaml applications.
Note that this exposes internal details of the OCaml compiler which
may not be portable between versions.

%package rpm-macros
License:        LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception AND BSD-3-Clause
Summary:        RPM macros for building OCaml packages
BuildArch:      noarch
Requires:       ocaml = %{version}-%{release}
Requires:       python3

%description rpm-macros
This package contains macros that are useful for building OCaml RPMs.

%prep
%autosetup -S git -n %{name}-%{version}%{rcver}
autoconf --force

%build
%ifnarch %{no_parallel_build_arches}
make="%make_build"
%else
unset MAKEFLAGS
make=make
%endif

sed -i '/ld_opts/s|\[\]|["%{build_ldflags}"]|' tools/ocamlmklib.ml

sed -i '/^EXTRACAMLFLAGS=/aLINKOPTS=-cclib -lm' otherlibs/unix/Makefile

./configure \
    --prefix=%{_prefix} \
    --sysconfdir=%{_sysconfdir} \
    --mandir=%{_mandir} \
    --libdir=%{_libdir}/ocaml \
    --enable-flambda \
%if %{native_compiler}
    --enable-native-compiler \
    --enable-native-toplevel \
%else
    --disable-native-compiler \
    --disable-native-toplevel \
%endif
%ifarch x86_64
%if 0%{?_include_frame_pointers}
    --enable-frame-pointers \
%endif
%endif
%ifarch %{test_arches}
    --enable-ocamltest \
%else
    --disable-ocamltest \
%endif
    OC_CFLAGS='%{build_cflags}' \
    OC_LDFLAGS='%{build_ldflags}' \
    %{nil}
$make world
%if %{native_compiler}
$make opt
$make opt.opt
%endif

asciidoc -d book README.adoc
for fil in CONTRIBUTING.md HACKING.adoc INSTALL.adoc README.win32.adoc; do
  sed -e "s,\"$fil\",\"https://github.com/ocaml/ocaml/blob/trunk/$fil\"," \
      -i README.html
done

%check
%ifarch %{ocaml_native_compiler}
echo 'print_endline "hello, world"' > hello.ml
./ocamlopt.opt -verbose -I stdlib hello.ml -o hello ||:
annocheck -v hello ||:
%endif

%ifarch %{test_arches}
%ifarch %{test_arches_required}
make -j1 tests
%else
make -j1 tests ||:
%endif
%endif

%install
%make_install
perl -pi -e "s|^$RPM_BUILD_ROOT||" $RPM_BUILD_ROOT%{_libdir}/ocaml/ld.conf

echo %{version} > $RPM_BUILD_ROOT%{_libdir}/ocaml/fedora-ocaml-release

rm -rf $RPM_BUILD_ROOT%{_docdir}/ocaml

mkdir -p $RPM_BUILD_ROOT%{rpmmacrodir}
install -m 0644 %{SOURCE1} $RPM_BUILD_ROOT%{rpmmacrodir}/macros.ocaml-rpm

mkdir -p $RPM_BUILD_ROOT%{_rpmconfigdir}/redhat
install -m 0644 %{SOURCE2} $RPM_BUILD_ROOT%{_rpmconfigdir}/redhat

hardlink -t $RPM_BUILD_ROOT%{_libdir}/ocaml/stublibs

%files
%license LICENSE
%{_bindir}/ocaml

%{_bindir}/ocamlcmt
%{_bindir}/ocamlcp
%{_bindir}/ocamldebug
%{_bindir}/ocamlmklib
%{_bindir}/ocamlmktop
%{_bindir}/ocamlprof
%{_bindir}/ocamlyacc

%{_bindir}/ocamlc
%{_bindir}/ocamldep
%{_bindir}/ocamllex
%{_bindir}/ocamlobjinfo

%{_bindir}/ocamlc.byte
%{_bindir}/ocamldep.byte
%{_bindir}/ocamllex.byte
%{_bindir}/ocamlobjinfo.byte

%if %{native_compiler}
%{_bindir}/ocamlc.opt
%{_bindir}/ocamldep.opt
%{_bindir}/ocamllex.opt
%{_bindir}/ocamlobjinfo.opt
%endif

%if %{native_compiler}
%{_bindir}/ocamlnat
%{_bindir}/ocamlopt
%{_bindir}/ocamlopt.byte
%{_bindir}/ocamlopt.opt
%{_bindir}/ocamloptp
%endif

%{_libdir}/ocaml/expunge
%{_libdir}/ocaml/ld.conf
%{_libdir}/ocaml/Makefile.config

%{_libdir}/ocaml/*.a
%if %{native_compiler}
%{_libdir}/ocaml/*.cmxa
%{_libdir}/ocaml/*.cmx
%{_libdir}/ocaml/*.o
%{_libdir}/ocaml/libasmrun_shared.so
%endif
%{_libdir}/ocaml/*.mli
%{_libdir}/ocaml/sys.ml.in
%{_libdir}/ocaml/libcamlrun_shared.so

%{_libdir}/ocaml/{dynlink,runtime_events,str,threads,unix}/*.mli
%if %{native_compiler}
%{_libdir}/ocaml/{dynlink,runtime_events,str,threads,unix}/*.a
%{_libdir}/ocaml/{dynlink,runtime_events,str,threads,unix}/*.cmxa
%{_libdir}/ocaml/{dynlink,profiling,runtime_events,str,threads,unix}/*.cmx
%{_libdir}/ocaml/profiling/*.o
%endif
%if %{natdynlink}
%{_libdir}/ocaml/{runtime_events,str,unix}/*.cmxs
%endif

%{_libdir}/ocaml/caml

%files runtime
%doc README.html Changes
%license LICENSE
%{_bindir}/ocamlrun
%{_bindir}/ocamlrund
%{_bindir}/ocamlruni
%dir %{_libdir}/ocaml
%{_libdir}/ocaml/*.cmo
%{_libdir}/ocaml/*.cmi
%{_libdir}/ocaml/*.cma
%{_libdir}/ocaml/stublibs
%dir %{_libdir}/ocaml/dynlink
%{_libdir}/ocaml/dynlink/META
%{_libdir}/ocaml/dynlink/*.cmi
%{_libdir}/ocaml/dynlink/*.cma
%dir %{_libdir}/ocaml/profiling
%{_libdir}/ocaml/profiling/*.cmo
%{_libdir}/ocaml/profiling/*.cmi
%dir %{_libdir}/ocaml/runtime_events
%{_libdir}/ocaml/runtime_events/META
%{_libdir}/ocaml/runtime_events/*.cmi
%{_libdir}/ocaml/runtime_events/*.cma
%{_libdir}/ocaml/runtime-launch-info
%{_libdir}/ocaml/stdlib
%dir %{_libdir}/ocaml/str
%{_libdir}/ocaml/str/META
%{_libdir}/ocaml/str/*.cmi
%{_libdir}/ocaml/str/*.cma
%dir %{_libdir}/ocaml/threads
%{_libdir}/ocaml/threads/META
%{_libdir}/ocaml/threads/*.cmi
%{_libdir}/ocaml/threads/*.cma
%dir %{_libdir}/ocaml/unix
%{_libdir}/ocaml/unix/META
%{_libdir}/ocaml/unix/*.cmi
%{_libdir}/ocaml/unix/*.cma
%{_libdir}/ocaml/fedora-ocaml-release

%files source
%license LICENSE
%{_libdir}/ocaml/*.ml
%{_libdir}/ocaml/*.cmt*
%{_libdir}/ocaml/*/*.cmt*

%files ocamldoc
%license LICENSE
%doc ocamldoc/Changes.txt
%{_bindir}/ocamldoc*
%{_libdir}/ocaml/ocamldoc

%files docs
%{_mandir}/man1/*
%{_mandir}/man3/*

%files compiler-libs
%license LICENSE
%{_libdir}/ocaml/compiler-libs

%files rpm-macros
%{rpmmacrodir}/macros.ocaml-rpm
%{_rpmconfigdir}/redhat/ocaml_files.py
