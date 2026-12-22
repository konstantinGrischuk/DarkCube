

%global _hardened_build 1

%global _docdir_fmt     %{name}

%global version_short %%(echo "%{version}" | tr -d '.')

%global google_droid_fontpath %%(dirname $(fc-list : file | grep "DroidSansFallback"))

%global jbig2dec_version 0.20

Name:             ghostscript
Summary:          Interpreter for PostScript language & PDF
Version:          10.02.1
Release:          16%{?dist}

License:          AGPL-3.0-or-later

URL:              https://ghostscript.com/
Source:           https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/gs%{version_short}/ghostscript-%{version}.tar.xz

Requires:         libgs%{?_isa} = %{version}-%{release}
Requires:         jbig2dec-libs = %{jbig2dec_version}
Requires:         %{name}-tools-fonts = %{version}-%{release}
Requires:         %{name}-tools-printing = %{version}-%{release}

Provides:         ghostscript-core = %{version}-%{release}
Obsoletes:        ghostscript-core < 9.53.3-6
Provides:         ghostscript-x11 = %{version}-%{release}
Obsoletes:        ghostscript-x11 < 10.01.0-1

BuildRequires:    automake
BuildRequires:    gcc
BuildRequires:    git

BuildRequires:    adobe-mappings-cmap-devel
BuildRequires:    adobe-mappings-pdf-devel
BuildRequires:    google-droid-sans-fonts
BuildRequires:    urw-base35-fonts-devel

BuildRequires:    cups-devel
BuildRequires:    dbus-devel
BuildRequires:    fontconfig
BuildRequires:    fontconfig-devel
BuildRequires:    freetype-devel
BuildRequires:    jbig2dec-devel = %{jbig2dec_version}
BuildRequires:    jbig2dec-libs = %{jbig2dec_version}
BuildRequires:    lcms2-devel
BuildRequires:    libidn2-devel
BuildRequires:    libijs-devel
BuildRequires:    libjpeg-turbo-devel
BuildRequires:    libpng-devel
BuildRequires:    libpaper-devel
BuildRequires:    libtiff-devel
BuildRequires:    openjpeg2-devel
BuildRequires:    zlib-devel

BuildRequires:    gtk3-devel
BuildRequires:    libXt-devel
BuildRequires:    make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch: ghostscript-10.02.1-txtwrite-device-needs-to-countdown-the-device-on-tex.patch
Patch: ghostscript-10.02.1-PostScript-Fix-selectdevice.patch
Patch: 0001-Bug-707130-Cast-to-void-to-avoid-compiler-warning.patch
Patch: 0001-X-device-fix-compiler-warning.patch
Patch: 0001-OPVP-device-prevent-unsafe-parameter-change-with-SAF.patch
Patch: 0001-Bug-707686.patch
Patch: 0001-Bug-707510-don-t-use-strlen-on-passwords.patch
Patch: 0001-Bug-707510-review-printing-of-pointers.patch
Patch: 0001-Bug-707510-3-Bounds-checks-when-using-CIDFont-relate.patch
Patch: 0001-Bug-707510-don-t-allow-PDF-files-with-bad-Filters-to.patch
Patch: 0001-Uniprint-device-prevent-string-configuration-changes.patch
Patch: 0001-Bug-707691.patch
Patch: 0001-PS-interpreter-check-the-type-of-the-Pattern-Impleme.patch
Patch: 0001-PDF-interpreter-sanitise-W-array-values-in-Xref-stre.patch
Patch: 0001-Bug-707788-Fix-decode_utf8-to-forbid-overlong-encodi.patch
Patch: 0001-Bug-707793-Check-for-overflow-validating-format-stri.patch
Patch: 0001-PostScript-interpreter-fix-buffer-length-check.patch
Patch: 0001-Bug-708133-Avoid-integer-overflow-leading-to-buffer-.patch
Patch: 0001-OpenJPEG-Fix-overreading-bytes-in-some-conditions.patch
Patch: 0001-PostScript-interpreter-don-t-permit-local-inside-glo.patch
Patch: 0001-graphics-library-Shadings-with-arrays-of-Functions-v.patch
Patch: 0001-PostScript-interpreter-procedural-data-sink-filter-d.patch
Patch: 0001-pdfwrite-bound-check-control-stack-in-type-1-2-font-.patch

Patch1000: 1000-PS-interpreter-validate-operands-to-.putgstringcopy.patch

%if %{defined rhel} || %{defined centos}
%endif

%description
This package provides useful conversion utilities based on Ghostscript software,
for converting PS, PDF and other document formats between each other.

Ghostscript is a suite of software providing an interpreter for Adobe Systems'
PostScript (PS) and Portable Document Format (PDF) page description languages.
Its primary purpose includes displaying (rasterization & rendering) and printing
of document pages, as well as conversions between different document formats.

%package -n libgs
Summary:          Library providing Ghostcript's core functionality
Requires:         adobe-mappings-cmap
Requires:         adobe-mappings-cmap-deprecated
Requires:         adobe-mappings-pdf
Requires:         google-droid-sans-fonts
Requires:         urw-base35-fonts

%description -n libgs
This library provides Ghostscript's core functionality, based on Ghostscript's
API, which is useful for many packages that are build on top of Ghostscript.

It also provides an X11-based driver for Ghostscript, which enables displaying
of various document files (including PS and PDF).

%package -n libgs-devel
Summary:          Development files for Ghostscript's library
Requires:         libgs%{?_isa} = %{version}-%{release}

Provides:         %{name}-devel         = %{version}-%{release}
Provides:         %{name}-devel%{?_isa} = %{version}-%{release}

%description -n libgs-devel
This package contains development files that are useful for building packages
against Ghostscript's library, which provides Ghostscript's core functionality.

%package tools-dvipdf
Summary:          Ghostscript's 'dvipdf' utility
BuildArch:        noarch
Requires:         %{name} = %{version}-%{release}
Requires:         %{_bindir}/dvips

%description tools-dvipdf
This package provides the utility 'dvipdf' for converting of TeX DVI files into
PDF files using Ghostscript and dvips.

%package tools-fonts
Summary:          Ghostscript's font utilities
BuildArch:        noarch
Requires:         %{name} = %{version}-%{release}

%description tools-fonts
This package provides utilities which are useful when you are working with AFM,
PFB or PFA files, mostly for conversion purposes.

%package tools-printing
Summary:          Ghostscript's printing utilities
BuildArch:        noarch
Requires:         %{name} = %{version}-%{release}

%description tools-printing
This package provides utilities for formatting and printing text files using
either Ghostscript, or BubbleJet, DeskJet, DeskJet 500, and LaserJet printers.

It also provides the utility 'pphs', which is useful for printing of Primary
Hint Stream of a linearized PDF file.

%package gtk
Summary:          Ghostscript's GTK-based document renderer
Requires:         libgs%{?_isa} = %{version}-%{release}

%description gtk
This package provides GTK-based utility 'gsx', which can be used for displaying
of various document files (including PS and PDF).

%package doc
Summary:          Documentation files for Ghostscript
Requires:         %{name} = %{version}-%{release}
BuildArch:        noarch

%description doc
This package provides detailed documentation files for Ghostscript software.

%prep
%autosetup -N -S git

rm -rf cups/libs freetype ijs jbig2dec jpeg lcms2* leptonica libpng openjpeg tesseract tiff windows zlib
git add --all --force .
git commit --all --amend --no-edit > /dev/null
%autopatch -p1

%build

%if %{defined rhel} || %{defined centos}
%configure --without-x --disable-compile-inits --without-versioned-path \
           --with-fontpath="%{urw_base35_fontpath}:%{google_droid_fontpath}:%{_datadir}/%{name}/conf.d/"
%else
%configure --disable-compile-inits --without-versioned-path \
           --with-fontpath="%{urw_base35_fontpath}:%{google_droid_fontpath}"
%endif
%make_build so %{?flatpak:XCFLAGS=-I%{_includedir} XTRALIBS=-L%{_libdir}}

%install
make DESTDIR=%{buildroot} soinstall

rm -f %{buildroot}%{_bindir}/{lprsetup.sh,unix-lpr.sh}

mv -f %{buildroot}%{_bindir}/{gsc,gs}

rm -f %{buildroot}%{_docdir}/%{name}/{AUTHORS,COPYING,*.tex,*.hlp,*.txt}
rm -f %{buildroot}%{_datadir}/%{name}/doc

install -m 0755 -d %{buildroot}%{_docdir}/%{name}/html
mv -f %{buildroot}%{_docdir}/%{name}/{*.htm*,html}

ln -s %{_bindir}/gs %{buildroot}%{_bindir}/ghostscript

ln -s %{_mandir}/man1/gs.1 %{buildroot}%{_mandir}/man1/ghostscript.1

ln -fs %{google_droid_fontpath}/DroidSansFallbackFull.ttf %{buildroot}%{_datadir}/%{name}/Resource/CIDFSubst/DroidSansFallback.ttf

for font in $(basename --multiple %{buildroot}%{_datadir}/%{name}/Resource/Font/*); do
  ln -fs %{urw_base35_fontpath}/${font}.t1 %{buildroot}%{_datadir}/%{name}/Resource/Font/${font}
done

for file in $(basename --multiple %{buildroot}%{_datadir}/%{name}/Resource/CMap/*); do
  find %{adobe_mappings_rootpath} -type f -name ${file} -exec ln -fs {} %{buildroot}%{_datadir}/%{name}/Resource/CMap/${file} \;
done

%if %{defined rhel} || %{defined centos}
  install -m 0755 -d %{buildroot}%{_datadir}/%{name}/conf.d/
%endif

%ldconfig_scriptlets -n libgs

%files -n libgs
%license LICENSE doc/COPYING

%{_libdir}/libgs.so.*
%{_datadir}/%{name}/

%if %{defined rhel} || %{defined centos}
  %dir %{_datadir}/%{name}/conf.d/
%endif

%files -n libgs-devel
%{_libdir}/libgs.so
%{_includedir}/%{name}/

%files
%{_bindir}/gs
%{_bindir}/gsnd
%{_bindir}/ghostscript

%{_bindir}/eps2*
%{_bindir}/pdf2*
%{_bindir}/ps2*

%{_mandir}/man1/gs.1*
%{_mandir}/man1/gsnd*
%{_mandir}/man1/ghostscript*
%{_mandir}/man1/eps2*
%{_mandir}/man1/pdf2*
%{_mandir}/man1/ps2*

%files tools-dvipdf
%{_bindir}/dvipdf

%{_mandir}/man1/dvipdf*

%files tools-fonts
%{_bindir}/pf2afm
%{_bindir}/pfbtopfa
%{_bindir}/printafm

%{_mandir}/man1/pf2afm*
%{_mandir}/man1/pfbtopfa*
%{_mandir}/man1/printafm*

%files tools-printing
%{_bindir}/gsbj
%{_bindir}/gsdj
%{_bindir}/gsdj500
%{_bindir}/gslj
%{_bindir}/gslp
%{_bindir}/pphs

%{_mandir}/man1/gsbj*
%{_mandir}/man1/gsdj*
%{_mandir}/man1/gslj*
%{_mandir}/man1/gslp*

%files gtk
%{_bindir}/gsx

%files doc
%doc %{_docdir}/%{name}/
