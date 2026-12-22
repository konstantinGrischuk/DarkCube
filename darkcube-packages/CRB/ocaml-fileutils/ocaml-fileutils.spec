ExcludeArch: %{ix86}

%ifnarch %{ocaml_native_compiler}
%global debug_package %{nil}
%endif

Name:           ocaml-fileutils
Version:        0.6.4
Release:        12%{?dist}
Summary:        OCaml library for common file and filename operations

License:        LGPL-2.1-or-later WITH OCaml-LGPL-linking-exception
URL:            https://gildor478.github.io/ocaml-fileutils/
VCS:            https://github.com/gildor478/ocaml-fileutils
Source0:        %{vcs}/releases/download/v%{version}/fileutils-%{version}.tbz
Patch0:         ocaml-fileutils-0.6.4-forward-compat.patch
Patch1:         ocaml-fileutils-0.6.4-cmp.patch

BuildRequires:  ocaml >= 4.03.0
BuildRequires:  ocaml-dune >= 1.11.0
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if 0%{?fedora} || 0%{?rhel} <= 6
BuildRequires:  ocaml-ounit-devel >= 2.0.0
%endif

%description
This library is intended to provide a basic interface to the most
common file and filename operations.  It provides several different
filename functions: reduce, make_absolute, make_relative...  It also
enables you to manipulate real files: cp, mv, rm, touch...

It is separated into two modules: SysUtil and SysPath.  The first one
manipulates real files, the second one is made for manipulating
abstract filenames.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and signature files for
developing applications that use %{name}.

%prep
%autosetup -n fileutils-%{version} -p1

%build
%dune_build

%install
%dune_install

%if 0%{?fedora} || 0%{?rhel} <= 6
%check
%dune_check
%endif

%files -f .ofiles
%license LICENSE.txt

%files devel -f .ofiles-devel
%doc README.md CHANGES.md
%license LICENSE.txt
