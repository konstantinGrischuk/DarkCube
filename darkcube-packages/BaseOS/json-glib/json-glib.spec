%define glib2_version 2.54.0

Name:		json-glib
Version:	1.8.0
Release:	6%{?dist}
Summary:	Library for JavaScript Object Notation format

License:	LGPL-2.1-or-later
URL:		https://wiki.gnome.org/Projects/JsonGlib
Source0:	https://download.gnome.org/sources/%{name}/1.8/%{name}-%{version}.tar.xz

Patch0:         0001-path-Don-t-accept-a-slice-of-zero.patch
Patch1:         0002-tests-Check-zero-step-slices.patch
Patch2:         0001-Fix-JSONPath-slice-handling-for-negative-steps-and-i.patch
Patch3:         0002-json-path-Reject-double-negatives-in-slice-and-index.patch
Patch4:         0003-json-path-Allow-omitted-step-value-in-slice-expressi.patch
Patch5:         0004-json-path-Treat-step-of-0-as-empty-result-instead-of.patch

BuildRequires:	docbook-style-xsl
BuildRequires:	gettext
BuildRequires:	gi-docgen
BuildRequires:	glib2-devel >= %{glib2_version}
BuildRequires:	gobject-introspection-devel
BuildRequires:	meson
BuildRequires:	/usr/bin/xsltproc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:	glib2%{?_isa} >= %{glib2_version}

%description
%{name} is a library providing serialization and deserialization support
for the JavaScript Object Notation (JSON) format.

%package devel
Summary:	Development files for %{name}
Requires:	%{name}%{_isa} = %{version}-%{release}

%description devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package tests
Summary: Tests for the json-glib package
Requires: %{name}%{?_isa} = %{version}-%{release}

%description tests
The json-glib-tests package contains tests that can be used to verify
the functionality of the installed json-glib package.

%prep
%autosetup -p1 -n %{name}-%{version}

%build
%meson -Dgtk_doc=enabled -Dman=true
%meson_build

%install
%meson_install

%find_lang json-glib-1.0

%files -f json-glib-1.0.lang
%doc NEWS
%license COPYING
%{_libdir}/libjson-glib-1.0.so.0*
%dir %{_libdir}/girepository-1.0
%{_libdir}/girepository-1.0/Json-1.0.typelib

%files devel
%{_includedir}/json-glib-1.0/
%{_libdir}/libjson-glib-1.0.so
%{_libdir}/pkgconfig/json-glib-1.0.pc
%{_datadir}/doc/json-glib-1.0/
%dir %{_datadir}/gir-1.0
%{_datadir}/gir-1.0/Json-1.0.gir
%{_bindir}/json-glib-format
%{_bindir}/json-glib-validate
%{_mandir}/man1/json-glib-format.1*
%{_mandir}/man1/json-glib-validate.1*

%files tests
%{_libexecdir}/installed-tests/
%{_datadir}/installed-tests/
