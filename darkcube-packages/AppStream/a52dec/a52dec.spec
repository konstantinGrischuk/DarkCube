Summary:    Small test program for liba52
Name:       a52dec
Version:    0.7.4
Release:    50%{?dist}
License:    GPL-2.0-only
URL:        http://liba52.sourceforge.net
Source0:    %{url}/files/%{name}-%{version}.tar.gz
Patch0:     a52dec-configure-optflags.patch
Patch1:     a52dec-0.7.4-rpath64.patch
Patch2:     liba52-silence.patch
Patch3:     a52dec-configure-c99.patch

BuildRequires: gcc
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:   liba52%{?_isa} = %{version}-%{release}
Obsoletes:  %{name} < 0.7.4-25

%package -n liba52
Summary:    A free ATSC A/52 stream decoder, also known as AC-3 or AC3
Obsoletes:  a52dec < 0.7.4-25
Obsoletes:  a52dec-libs < 0.7.4-25
Provides:   a52dec-libs = %{version}-%{release}

%package -n liba52-devel
Summary:    Development files for liba52
Requires:   liba52%{?_isa} = %{version}-%{release}
Provides:   %{name}-devel = %{version}-%{release}
Obsoletes:  %{name}-devel < 0.7.4-25

%description
Small test program for liba52.

%description -n liba52
liba52 is a free library for decoding ATSC A/52 streams. The A/52
standard is used in a variety of applications, including digital
television and DVD. It is also known as AC-3 or AC3

%description -n liba52-devel
The liba52-devel package contains libraries and header files for
developing applications that use liba52-devel.

%prep
%autosetup -p1

sed -i -e 's/-prefer-non-pic/-prefer-pic/' \
  configure liba52/configure.incl

for file in AUTHORS; do
    iconv -f ISO-8859-1 -t UTF-8 -o $file.new $file && \
    touch -r $file $file.new && \
    mv $file.new $file
done

%build
%configure --enable-shared --disable-static
%make_build

%install
%make_install

%ldconfig_scriptlets -n liba52

%files
%exclude %{_libdir}/liba52.la
%doc AUTHORS ChangeLog HISTORY NEWS TODO
%{_bindir}/%{name}
%{_bindir}/extract_a52
%{_mandir}/man1/a52dec.1*
%{_mandir}/man1/extract_a52.1*

%files -n liba52
%license COPYING
%{_libdir}/liba52.so.*

%files -n liba52-devel
%doc doc/liba52.txt
%{_includedir}/%{name}
%{_libdir}/liba52.so
