ExcludeArch: %{ix86}

%ifnarch %{ocaml_native_compiler}
%global debug_package %{nil}
%endif

Name:          ocaml-ocamlbuild
Version:       0.14.3
Release:       7%{?dist}

Summary:       Build tool for OCaml libraries and programs

License:       LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception

URL:           https://github.com/ocaml/ocamlbuild
Source0:       %{url}/archive/%{version}/ocamlbuild-%{version}.tar.gz

BuildRequires: make
BuildRequires: ocaml >= 4.04.0
BuildRequires: ocaml-rpm-macros
BuildRequires: ncurses
BuildRequires: asciidoc
BuildRequires: python3-pygments
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:      ncurses

Obsoletes:     %{name}-devel < 0.14.0-37
Provides:      %{name}-devel = %{version}-%{release}

%description
OCamlbuild is a build tool for building OCaml libraries and programs.

%package doc
Summary:       Documentation for %{name}
License:       CC0
BuildArch:     noarch

%description doc
This package contains the manual for %{name}.

%prep
%autosetup -n ocamlbuild-%{version}

%build
make configure \
  OCAMLBUILD_PREFIX=%{_prefix} \
  OCAMLBUILD_BINDIR=%{_bindir} \
  OCAMLBUILD_LIBDIR=%{_libdir}/ocaml \
  OCAMLBUILD_MANDIR=%{_mandir} \
%ifarch %{ocaml_native_compiler}
  OCAML_NATIVE=true \
  OCAML_NATIVE_TOOLS=true
%else
  OCAML_NATIVE=false \
  OCAML_NATIVE_TOOLS=false
%endif

make \
%ifarch %{ocaml_native_compiler}
     OCAMLC="ocamlc.opt -g" \
     OCAMLOPT="ocamlopt.opt -g"
%else
     OCAMLC="ocamlc -g" \
     OCAMLOPT="ocamlopt -g"
%endif

asciidoc manual/manual.adoc

%install
%make_install CHECK_IF_PREINSTALLED=false

pushd $RPM_BUILD_ROOT/usr/bin
%ifarch %{ocaml_native_compiler}
ln -sf ocamlbuild.native ocamlbuild
%else
ln -sf ocamlbuild.byte ocamlbuild
%endif
popd

%ocaml_files -n

%files -f .ofiles
%doc Changes Readme.md VERSION
%license LICENSE

%files doc
%license manual/LICENSE
%doc manual/manual.html
