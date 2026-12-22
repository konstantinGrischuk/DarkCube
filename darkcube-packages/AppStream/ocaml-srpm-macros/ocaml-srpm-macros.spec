
Name:           ocaml-srpm-macros
Version:        10
Release:        4%{?dist}

Summary:        OCaml architecture macros
License:        GPL-2.0-or-later

BuildArch:      noarch

Source0:        macros.ocaml-srpm

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This package contains macros needed by RPM in order to build
SRPMS.  It does not pull in any other OCaml dependencies.

%prep

%build

%install
mkdir -p $RPM_BUILD_ROOT%{rpmmacrodir}
install -p -m 0644 %{SOURCE0} $RPM_BUILD_ROOT%{rpmmacrodir}/macros.ocaml-srpm

%files
%{rpmmacrodir}/macros.ocaml-srpm
