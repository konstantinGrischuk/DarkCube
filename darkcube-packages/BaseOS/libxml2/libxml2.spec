Name:           libxml2
Version:        2.12.5
Release:        15%{?dist}.2
Summary:        Library providing XML and HTML support

License:        MIT AND ISC-Veillard AND W3C
URL:            https://gitlab.gnome.org/GNOME/libxml2/-/wikis/home
Source0:        https://download.gnome.org/sources/%{name}/2.12/%{name}-%{version}.tar.xz
Source1:        https://www.w3.org/XML/Test/xmlts20080827.tar.gz
Source2:        https://www.w3.org/XML/2004/xml-schema-test-suite/xmlschema2002-01-16/xsts-2002-01-16.tar.gz
Source3:        https://www.w3.org/XML/2004/xml-schema-test-suite/xmlschema2004-01-14/xsts-2004-01-14.tar.gz
Patch0:         libxml2-multilib.patch
Patch1:         libxml2-2.12.0-python3-unicode-errors.patch
Patch2:         libxml2-2.12.5-CVE-2024-40896.patch
Patch3:         libxml2-2.12.5-CVE-2024-56171.patch
Patch4:         libxml2-2.12.5-CVE-2025-24928.patch
Patch5:         libxml2-2.12.5-CVE-2025-6021.patch
Patch6:         libxml2-2.12.5-CVE-2025-49794.patch
Patch7:         libxml2-2.12.5-CVE-2025-49795.patch
Patch8:         libxml2-2.12.5-CVE-2025-7425.patch
Patch9:         libxml2-2.12.5-CVE-2025-32415.patch
Patch10:        libxml2-2.12.5-CVE-2025-32414.patch
Patch11:        libxml2-2.12.5-xmllint-error-code.patch
Patch12:        libxml2-2.12.5-CVE-2024-34459.patch
Patch13:        libxml2-2.12.5-CVE-2025-6170.patch
Patch14:        libxml2-2.12.5-fix-SAST-warnings.patch
Patch15:        libxml2-2.12.5-CVE-2026-86144.patch
Patch16:        libxml2-2.12.5-CVE-2026-86143.patch
Patch17:        libxml2-2.12.5-CVE-2026-86142.patch
Patch18:        libxml2-2.12.5-CVE-2026-86140.patch
Patch19:        libxml2-2.12.5-CVE-2026-74860.patch
Patch20:        libxml2-2.12.5-CVE-2026-11979.patch

BuildRequires:  cmake-rpm-macros
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(liblzma)

%description
This library allows to manipulate XML files. It includes support
to read, modify and write XML and HTML files. There is DTDs support
this includes parsing and validation even with complex DtDs, either
at parse time or later once the document has been modified. The output
can be a simple SAX stream or and in-memory DOM like representations.
In this case one can use the built-in XPath and XPointer implementation
to select sub nodes or ranges. A flexible Input/Output mechanism is
available, with existing HTTP and FTP modules and combined to an
URI library.

%package devel
Summary:        Libraries, includes, etc. to develop XML and HTML applications
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       zlib-devel%{?_isa}
Requires:       xz-devel%{?_isa}

%description devel
Libraries, include files, etc you can use to develop XML applications.
This library allows to manipulate XML files. It includes support
to read, modify and write XML and HTML files. There is DTDs support
this includes parsing and validation even with complex DtDs, either
at parse time or later once the document has been modified. The output
can be a simple SAX stream or and in-memory DOM like representations.
In this case one can use the built-in XPath and XPointer implementation
to select sub nodes or ranges. A flexible Input/Output mechanism is
available, with existing HTTP and FTP modules and combined to an
URI library.

%package static
Summary:        Static library for libxml2

%description static
Static library for libxml2 provided for specific uses or shaving a few
microseconds when parsing, do not link to them for generic purpose packages.

%package -n python3-%{name}
Summary:        Python 3 bindings for the libxml2 library
BuildRequires:  python3-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:       %{name}%{?_isa} = %{version}-%{release}
Obsoletes:      %{name}-python3 < %{version}-%{release}
Provides:       %{name}-python3 = %{version}-%{release}

%description -n python3-%{name}
The libxml2-python3 package contains a Python 3 module that permits
applications written in the Python programming language, version 3, to use the
interface supplied by the libxml2 library to manipulate XML files.

This library allows to manipulate XML files. It includes support
to read, modify and write XML and HTML files. There is DTDs support
this includes parsing and validation even with complex DTDs, either
at parse time or later once the document has been modified.

%prep
%autosetup -p1
find doc -type f -executable -print -exec chmod 0644 {} ';'

%build
%configure \
    --enable-static \
    --with-legacy \
    --with-ftp \
    --with-python=%{__python3}
%make_build

%install
%make_install

touch -m --reference=%{buildroot}%{_includedir}/libxml2/libxml/parser.h %{buildroot}%{_bindir}/xml2-config

find %{buildroot} -type f -name '*.la' -print -delete
rm -vf %{buildroot}{%{python2_sitearch},%{python3_sitearch}}/*.a
rm -vrf %{buildroot}%{_datadir}/doc/
gzip -9 -c doc/libxml2-api.xml > doc/libxml2-api.xml.gz

%check
tar -xzvf %{SOURCE1}
%make_build check
rm -rf xmlconf
cp %{SOURCE2} %{SOURCE3} xstc/
pushd xstc
mkdir Tests
%make_build tests
popd
(cd doc/examples ; make clean ; rm -rf .deps Makefile)

%ldconfig_scriptlets

%files
%license Copyright
%doc NEWS README.md
%{_libdir}/libxml2.so.2*
%{_bindir}/xmlcatalog
%{_bindir}/xmllint
%{_mandir}/man1/xmlcatalog.1*
%{_mandir}/man1/xmllint.1*

%files devel
%doc doc/*.html
%doc doc/tutorial doc/libxml2-api.xml.gz
%doc doc/examples
%dir %{_datadir}/gtk-doc
%dir %{_datadir}/gtk-doc/html
%{_datadir}/aclocal/libxml.m4
%{_datadir}/gtk-doc/html/libxml2/
%{_includedir}/libxml2/
%{_libdir}/libxml2.so
%{_libdir}/pkgconfig/libxml-2.0.pc
%{_libdir}/cmake/libxml2/
%{_bindir}/xml2-config
%{_mandir}/man1/xml2-config.1*

%files static
%license Copyright
%{_libdir}/libxml2.a

%files -n python3-%{name}
%doc doc/*.py
%{python3_sitearch}/libxml2mod.so
%{python3_sitelib}/libxml2.py
%{python3_sitelib}/__pycache__/libxml2.*
%{python3_sitelib}/drv_libxml2.py
%{python3_sitelib}/__pycache__/drv_libxml2.*
