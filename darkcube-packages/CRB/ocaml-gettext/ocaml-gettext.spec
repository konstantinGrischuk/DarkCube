ExcludeArch: %{ix86}

%if !0%{?rhel}
%bcond_without camomile
%bcond_without tests
%else
%bcond_with    camomile
%bcond_with    tests
%endif

Name:           ocaml-gettext
Version:        0.4.2
Release:        23%{?dist}
Summary:        OCaml library for i18n

License:        LGPL-2.1-or-later with OCaml-LGPL-linking-exception
URL:            https://github.com/gildor478/ocaml-gettext

Source0:        https://github.com/gildor478/%{name}/archive/v%{version}.tar.gz

Patch0:         %{name}-ocaml5.patch
Patch1:         %{name}-camomile2.patch
Patch2:         %{name}-ocaml5.2.patch

BuildRequires:  ocaml >= 4.03.0
BuildRequires:  ocaml-fileutils-devel >= 0.4.4-4
BuildRequires:  ocaml-dune >= 1.11.0
BuildRequires:  ocaml-dune-configurator-devel
BuildRequires:  ocaml-cppo
BuildRequires:  docbook-style-xsl
BuildRequires:  libxslt
BuildRequires:  libxml2
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%if %{with tests}
BuildRequires:  ocaml-ounit-devel
%endif
%if %{with camomile}
BuildRequires:  ocaml-camomile-devel >= 0.8.6-3
BuildRequires:  ocaml-camomile-data
%endif

%if %{with camomile}
Requires:       ocaml-camomile-data
%endif

%description
Ocaml-gettext provides support for internationalization of Ocaml
programs.

Constraints :

* provides a pure Ocaml implementation,
* the API should be as close as possible to GNU gettext,
* provides a way to automatically extract translatable
  strings from Ocaml source code.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

Requires:       ocaml-fileutils-devel%{?_isa} >= 0.4.0

%description    devel
The %{name}-devel package contains libraries and signature files for
developing applications that use %{name}.

%if %{with camomile}
%package        camomile
Summary:        Parts of %{name} which depend on Camomile
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    camomile
The %{name}-camomile package contains the parts of %{name} which
depend on Camomile.

%package        camomile-devel
Summary:        Development files for %{name}-camomile
Requires:       %{name}-devel%{?_isa} = %{version}-%{release}
Requires:       %{name}-camomile%{?_isa} = %{version}-%{release}
Requires:       ocaml-camomile-devel%{?_isa}

%description    camomile-devel
The %{name}-camomile-devel package contains libraries and
signature files for developing applications that use
%{name}-camomile.
%endif

%prep
%autosetup -p1

%if %{without camomile}
rm -f gettext-camomile.opam
rm -r src/lib/gettext-camomile
rm -r test/test-camomile
sed -i -e 's/camomile//' `find -name dune`
%endif

%build
%dune_build

%install
%dune_install -s
sed -i '\@%{_bindir}@d;\@%{_mandir}@d' .ofiles-gettext
cat .ofiles-gettext-stub >> .ofiles-gettext
cat .ofiles-gettext-stub-devel >> .ofiles-gettext-devel

%if %{with tests}
%check
%dune_check
%endif

%files -f .ofiles-gettext
%license LICENSE.txt

%files devel -f .ofiles-gettext-devel
%doc README.md CHANGES.md THANKS TODO.md
%{_bindir}/ocaml-gettext
%{_bindir}/ocaml-xgettext
%{_mandir}/man1/ocaml-gettext.1*
%{_mandir}/man1/ocaml-xgettext.1*
%{_mandir}/man5/ocaml-gettext.5*

%if %{with camomile}
%files camomile -f .ofiles-gettext-camomile
%license LICENSE.txt

%files camomile-devel -f .ofiles-gettext-camomile-devel
%doc README.md
%endif
