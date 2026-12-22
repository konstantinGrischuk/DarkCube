Summary: A DSSSL implementation
Name: openjade
Version: 1.3.2
Release: 82%{?dist}
Requires: sgml-common
URL: http://openjade.sourceforge.net/
Source: http://download.sourceforge.net/openjade/openjade-%{version}.tar.gz

Source2: config.guess
Source3: config.sub

Patch0: openjade-ppc64.patch

Patch1: openjade-1.3.1-nsl.patch

Patch2: openjade-deplibs.patch

Patch3: openjade-nola.patch

Patch4: openjade-1.3.2-gcc46.patch

Patch5: openjade-getoptperl.patch

Patch6: openjade-configure-c99.patch
License: LicenseRef-DMIT

Provides: jade = %{version}-%{release}

BuildRequires: make
BuildRequires: gcc-c++
BuildRequires: opensp-devel

BuildRequires: perl-interpreter
BuildRequires: perl-POSIX
BuildRequires: perl-Getopt-Std
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
OpenJade is an implementation of the ISO/IEC 10179:1996 standard DSSSL
(Document Style Semantics and Specification Language). OpenJade is
based on James Clark's Jade implementation of DSSSL. OpenJade is a
command-line application and a set of components. The DSSSL engine
inputs an SGML or XML document and can output a variety of formats:
XML, RTF, TeX, MIF (FrameMaker), SGML, or XML.

%prep
%autosetup -n %{name}-%{version} -p1

%build
cp -p %{SOURCE2} %{SOURCE3} config/
export CXXFLAGS="%optflags -fno-lifetime-dse"
%configure --disable-static --datadir=%{_datadir}/sgml/%{name}-%{version} \
	--enable-splibdir=%{_libdir}
make

%install
rm -rf %{buildroot}

make install install-man DESTDIR=%{buildroot}

ln -s openjade %{buildroot}/%{_bindir}/jade
echo ".so man1/openjade.1" > %{buildroot}/%{_mandir}/man1/jade.1

cp dsssl/catalog %{buildroot}/%{_datadir}/sgml/%{name}-%{version}/
cp dsssl/{dsssl,style-sheet,fot}.dtd %{buildroot}/%{_datadir}/sgml/%{name}-%{version}/

mkdir -p %{buildroot}/etc/sgml
pushd %{buildroot}/etc/sgml
touch %{name}-%{version}-%{release}.soc
ln -s %{name}-%{version}-%{release}.soc %{name}.soc
popd

rm -f %{buildroot}%{_libdir}/*.so %{buildroot}%{_libdir}/*.la

export QA_RPATHS=0x0001

%post
%{?ldconfig}
%{_bindir}/install-catalog --add %{_sysconfdir}/sgml/%{name}-%{version}-%{release}.soc \
    %{_datadir}/sgml/%{name}-%{version}/catalog >/dev/null 2>/dev/null || :

%preun
%{_bindir}/install-catalog --remove %{_sysconfdir}/sgml/%{name}-%{version}-%{release}.soc \
    %{_datadir}/sgml/%{name}-%{version}/catalog >/dev/null 2>/dev/null || :

touch %{_sysconfdir}/sgml/%{name}-%{version}-%{release}.soc 

%files
%doc jadedoc/* dsssl/README.jadetex
%doc README COPYING VERSION

%verify(not size filedigest mtime) %{_sysconfdir}/sgml/%{name}-%{version}-%{release}.soc
%{_sysconfdir}/sgml/%{name}.soc
%{_bindir}/*
%{_libdir}/*.so.*
%{_mandir}/*/*
%{_datadir}/sgml/%{name}-%{version}
