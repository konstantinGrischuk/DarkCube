%{?filter_setup:
%filter_provides_in %{python3_sitearch}/.*\.so$
%filter_setup
}

Summary: HP Linux Imaging and Printing Project
Name: hplip
Version: 3.26.6
Release: 1%{?dist}.3
License: GPL-2.0-or-later AND MIT AND BSD-3-Clause-HP AND IJG AND GPL-2.0-only AND LGPL-2.1-or-later AND BSD-2-Clause AND Public-Domain AND python-ldap

Url: https://developers.hp.com/hp-linux-imaging-and-printing

Source0: hplip-%{version}-repack.tar.gz
Source1: hpcups-update-ppds.sh
Source2: copy-deviceids.py
Source3: %{name}.appdata.xml
Source4: hp-laserjet_cp_1025nw.ppd.gz
Source5: hp-laserjet_professional_p_1102w.ppd.gz
Source6: hplip-repack.sh
Source7: hp-plugin.in

Patch1: hplip-pstotiff-is-rubbish.patch
Patch2: hplip-strstr-const.patch
Patch3: hplip-ui-optional.patch
Patch4: hplip-no-asm.patch
Patch5: hplip-deviceIDs-drv.patch
Patch6: hplip-udev-rules.patch
Patch7: hplip-retry-open.patch
Patch8: hplip-snmp-quirks.patch
Patch9: hplip-hpijs-marker-supply.patch
Patch10: hplip-clear-old-state-reasons.patch
Patch11: hplip-hpcups-sigpipe.patch
Patch12: hplip-logdir.patch
Patch13: hplip-bad-low-ink-warning.patch
Patch14: hplip-deviceIDs-ppd.patch
Patch15: hplip-ppd-ImageableArea.patch
Patch16: hplip-scan-tmp.patch
Patch17: hplip-log-stderr.patch
Patch18: hplip-avahi-parsing.patch
Patch19: hplip-dj990c-margin.patch
Patch20: hplip-strncpy.patch
Patch21: hplip-no-write-bytecode.patch
Patch22: hplip-silence-ioerror.patch
Patch23: hplip-sourceoption.patch
Patch24: hplip-noernie.patch
Patch25: hplip-appdata.patch
Patch26: hplip-check-cups.patch
Patch27: hplip-typo.patch
Patch28: hplip-use-binary-str.patch
Patch29: hplip-error-print.patch
Patch30: hplip-hpfax-importerror-print.patch
Patch31: hplip-wifisetup.patch
Patch32: hplip-keyserver.patch
Patch33: 0026-Call-QMessageBox-constructors-of-PyQT5-with-the-corr.patch
Patch34: 0025-Remove-all-ImageProcessor-functionality-which-is-clo.patch
Patch35: 0027-Fixed-incomplete-removal-of-hp-toolbox-features-whic.patch
Patch36: hplip-add-ppd-crash.patch
Patch37: hplip-missing-links.patch
Patch38: hplip-hplj-3052.patch
Patch39: hplip-hpmud-string-parse.patch
Patch40: hplip-m278-m281-needs-plugin.patch
Patch41: hplip-hpcups-crash.patch
Patch42: hplip-covscan.patch
Patch43: hplip-logging-segfault.patch
Patch44: hplip-systray-blockerror.patch
Patch45: hplip-missing-drivers.patch
Patch46: hplip-model-mismatch.patch
Patch47: hplip-unicodeerror.patch
Patch48: hplip-fix-Wreturn-type-warning.patch
Patch49: hplip-configure-python.patch
Patch50: hplip-dialog-infinite-loop.patch
Patch51: hplip-find-driver.patch
Patch52: hplip-clean-ldl.patch
Patch53: hplip-revert-plugins.patch
Patch54: hplip-hpsetup-noscanjets.patch
Patch55: hplip-hpfirmware-timeout.patch
Patch56: hplip-gpgdir-perms.patch
Patch57: hplip-plugin-udevissues.patch
Patch58: hplip-no-libhpmud-libm-warnings.patch
Patch59: hplip-plugin-script.patch
Patch60: hplip-pserror-c99.patch
Patch61: hplip-scan-hpaio-include.patch
Patch62: hplip-scan-orblite-c99.patch
Patch63: hplip-pcardext-disable.patch
Patch64: hplip-sclpml-strcasestr.patch
Patch65: hplip-fix-parsing-lpstat.patch
Patch66: hplip-plugin-curl.patch
Patch67: hplip-use-raw-strings.patch
Patch68: hplip-hpaio-gcc14.patch
Patch69: hplip-gcc15-stdc23.patch
Patch70: hplip-format-qdatetime.patch
Patch72: hplip-scan-size.patch
Patch73: hplip-plugin-stdout.patch
Patch74: hplip-curl-fallback.patch
Patch75: hplip-osh-fixes-3.26.6.patch
Patch76: hplip-scan-exceed-buf.patch

%if 0%{?fedora} || 0%{?rhel} <= 8
Patch1000: hplip-darkcube-gui.patch
%endif

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: cups
BuildRequires: cups-devel
%if 0%{?rhel} <= 8 || 0%{?fedora}
BuildRequires: desktop-file-utils
%endif
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: libjpeg-devel
BuildRequires: libtool
BuildRequires: libusb1-devel
BuildRequires: make
BuildRequires: net-snmp-devel
BuildRequires: openssl-devel
BuildRequires: pkgconfig(avahi-client)
BuildRequires: pkgconfig(avahi-core)
BuildRequires: pkgconfig(dbus-1)
BuildRequires: python3-cups
BuildRequires: python3-devel
BuildRequires: python3-setuptools
BuildRequires: sane-backends-devel
BuildRequires: systemd
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if 0%{?fedora} || 0%{?rhel} <= 8
Suggests: hplip-gui
%endif
Recommends: avahi-tools
Recommends: libsane-hpaio%{?_isa} = %{version}-%{release}
Recommends: python3-gobject

Requires: cups
Requires: curl
Requires: %{_bindir}/gpg
Requires: %{name}-libs%{?_isa} = %{version}-%{release}
Requires: python3-dbus
%if 0%{?rhel} <= 8 || 0%{?fedora}
Requires: python3-pillow
%endif
Requires: setup
Requires: systemd
Requires: tar
Requires: usbutils

Requires(post): coreutils

%description
The Hewlett-Packard Linux Imaging and Printing Project provides
drivers for HP printers and multi-function peripherals.

%package common
Summary: Files needed by the HPLIP printer and scanner drivers

%description common
Files needed by the HPLIP printer and scanner drivers.

%package libs
Summary: HPLIP libraries
Requires: %{name}-common%{?_isa} = %{version}-%{release}
Requires: python3

%description libs
Libraries needed by HPLIP.

%if 0%{?rhel} <= 8 || 0%{?fedora}
%package gui
Summary: HPLIP graphical tools
BuildRequires: libappstream-glib

Recommends: avahi-tools
Recommends: libsane-hpaio%{?_isa} = %{version}-%{release}
Recommends: pkgconf

Requires: %{name}%{?_isa} = %{version}-%{release}
Requires: python3-gobject
Requires: python3-reportlab
Requires: python3-qt5

%description gui
HPLIP graphical tools.
%endif

%package -n libsane-hpaio
Summary: SANE driver for scanners in HP's multi-function devices

Requires: sane-backends
Requires: %{name}-libs%{?_isa} = %{version}-%{release}

%description -n libsane-hpaio
SANE driver for scanners in HP's multi-function devices (from HPOJ).

%prep
%setup -q

%patch -P 1 -p1 -b .pstotiff-is-rubbish

%patch -P 2 -p1 -b .strstr-const

%patch -P 3 -p1 -b .ui-optional

%patch -P 4 -p1 -b .no-asm

%patch -P 5 -p1 -b .deviceIDs-drv
chmod +x %{SOURCE2}
mv prnt/drv/hpijs.drv.in{,.deviceIDs-drv-hpijs}
%{SOURCE2} prnt/drv/hpcups.drv.in \
           prnt/drv/hpijs.drv.in.deviceIDs-drv-hpijs \
           > prnt/drv/hpijs.drv.in

%patch -P 6 -p1 -b .udev-rules

%patch -P 7 -p1 -b .retry-open

%patch -P 8 -p1 -b .snmp-quirks

%patch -P 9 -p1 -b .hpijs-marker-supply

%patch -P 10 -p1 -b .clear-old-state-reasons

%patch -P 11 -p1 -b .hpcups-sigpipe

%patch -P 12 -p1 -b .logdir

%patch -P 13 -p1 -b .bad-low-ink-warning

for ppd_file in $(grep '^diff' %{PATCH14} | cut -d " " -f 4);
do
  gunzip ${ppd_file#*/}.gz
done
%patch -P 14 -p1 -b .deviceIDs-ppd
for ppd_file in $(grep '^diff' %{PATCH14} | cut -d " " -f 4);
do
  gzip -n ${ppd_file#*/}
done

for ppd_file in $(grep '^diff' %{PATCH15} | cut -d " " -f 4);
do
  gunzip ${ppd_file#*/}.gz
done
%patch -P 15 -p1 -b .ImageableArea
for ppd_file in $(grep '^diff' %{PATCH15} | cut -d " " -f 4);
do
  gzip -n ${ppd_file#*/}
done

%patch -P 16 -p1 -b .scan-tmp

%patch -P 17 -p1 -b .log-stderr

%patch -P 18 -p1 -b .parsing

%patch -P 19 -p1 -b .dj990c-margin

%patch -P 20 -p1 -b .strncpy

%patch -P 21 -p1 -b .no-write-bytecode

%patch -P 22 -p1 -b .silence-ioerror

%patch -P 23 -p1 -b .sourceoption

%patch -P 24 -p1 -b .no-ernie

%patch -P 25 -p1 -b .appdata

%patch -P 26 -p1 -b .check-cups

%patch -P 27 -p1 -b .typo

%patch -P 28 -p1 -b .use-binary-str

%patch -P 29 -p1 -b .error-print-fix

%patch -P 30 -p1 -b .hpfax-import-error-print

%patch -P 31 -p1 -b .wifisetup-bad-call-fix

%patch -P 32 -p1 -b .keyserver

%patch -P 33 -p1 -b .qmsgbox-typos-fix

%patch -P 34 -p1 -b .libimageprocessor-removal

%{_bindir}/rm prnt/hpcups/libImageProcessor-x86*

%patch -P 35 -p1 -b .toolbox-crash
%patch -P 36 -p1 -b .add-ppd-crash
%patch -P 37 -p1 -b .missing-links
%patch -P 38 -p1 -b .hp-laserjet-3052-broken-scanning
%patch -P 39 -p1 -b .hpmud-string-parse
%patch -P 40 -p1 -b .m278-m281-needs-plugin
%patch -P 41 -p1 -b .hpcups-crash
%patch -P 42 -p1 -b .covscan
%patch -P 43 -p1 -b .logging-segfault
%patch -P 44 -p1 -b .systray-blockerror
%patch -P 45 -p1 -b .missing-drivers
%patch -P 46 -p1 -b .model-mismatch
%patch -P 47 -p1 -b .unicodeerror
%patch -P 48 -p1 -b .Wreturn-fix
%patch -P 49 -p1 -b .configure-python
%patch -P 50 -p1 -b .dialog-infinite-loop
%patch -P 51 -p1 -b .find-driver
%patch -P 52 -p1 -b .clean-ldl
%patch -P 53 -p1 -b .revert-plugins
%patch -P 54 -p1 -b .hpsetup-noscanjets
%patch -P 55 -p1 -b .hpfirmware-timeout
%patch -P 56 -p1 -b .gpgdir-perms
%patch -P 57 -p1 -b .hpplugin-udevperms
%patch -P 58 -p1 -b .no-libm-libhpmud-warn
%patch -P 59 -p1 -b .plugin-patch
%patch -P 60 -p1 -b .pserror-int
%patch -P 61 -p1 -b .hpaio-orblite-defs
%patch -P 62 -p1 -b .orblite-undefs
%patch -P 63 -p1 -b .pcardext-disable
%patch -P 64 -p1 -b .sclpml-strcasestr
%patch -P 65 -p1 -b .lpstat-parse
%patch -P 66 -p1 -b .curl-switch
%patch -P 67 -p1 -b .raw-strings
%patch -P 68 -p1 -b .hpaio-gcc14
%patch -P 69 -p1 -b .gcc-strc23
%patch -P 70 -p1 -b .format-qdatetime
%patch -P 72 -p1 -b .scan-size
%patch -P 73 -p1 -b .plugin-stdout
%patch -P 74 -p1 -b .curl-fallback
%patch -P 75 -p1 -b .osh-3.26.6
%patch -P 76 -p1 -b .scan-exceed-buf

%if 0%{?fedora} || 0%{?rhel} <= 8
%patch -P 1000 -p1 -b .fedora-gui
%endif

sed -i.duplex-constraints \
    -e 's,\(UIConstraints.* \*Duplex\),//\1,' \
    prnt/drv/hpcups.drv.in

find -name '*.py' -print0 | xargs -0 \
    sed -i.env-python -e 's,^#!/usr/bin/env python,#!%{__python3},'
sed -i.env-python -e 's,^#!/usr/bin/env python,#!%{__python3},' \
    prnt/filters/hpps \
    fax/filters/pstotiff

cp -p %{SOURCE4} %{SOURCE5} ppd/hpcups

cp -p %{SOURCE7} .

%build
sed -i 's|^AM_INIT_AUTOMAKE|AM_INIT_AUTOMAKE([foreign])|g' configure.in
autoreconf --verbose --force --install

%configure \
        --enable-fax-build \
        --enable-foomatic-drv-install \
        --enable-gui-build \
        --enable-hpcups-install \
        --enable-hpijs-install \
        --enable-pp-build \
        --enable-qt5 \
        --enable-scan-build \
        --disable-foomatic-rip-hplip-install \
        --disable-imageProcessor-build \
        --disable-policykit \
        --disable-qt4 \
        --with-mimedir=%{_datadir}/cups/mime PYTHON=%{__python3}

%make_build

%install
mkdir -p %{buildroot}%{_bindir}
%make_install PYTHON=%{__python3}

mkdir -p %{buildroot}/run/hplip
mkdir -p %{buildroot}%{_sharedstatedir}/hp

mkdir -p %{buildroot}%{_tmpfilesdir}
cat > %{buildroot}%{_tmpfilesdir}/hplip.conf <<EOF
# See tmpfiles.d(5) for details

d /run/hplip 0775 root lp -
d /var/lib/hp 0755 root root -
EOF

rm -rf  %{buildroot}%{_sysconfdir}/sane.d \
        %{buildroot}%{_docdir} \
        %{buildroot}%{_datadir}/hal/fdi \
        %{buildroot}%{_datadir}/hplip/pkservice.py \
        %{buildroot}%{_bindir}/hp-pkservice

rm -rf  %{buildroot}%{_datadir}/hplip/locatedriver* \
        %{buildroot}%{_datadir}/hplip/dat2drv*

rm -f   %{buildroot}%{_bindir}/hp-logcapture \
        %{buildroot}%{_bindir}/hp-doctor \
        %{buildroot}%{_bindir}/hp-pqdiag \
        %{buildroot}%{_datadir}/hplip/logcapture.py \
        %{buildroot}%{_datadir}/hplip/doctor.py \
        %{buildroot}%{_datadir}/hplip/pqdiag.py

rm -f   %{buildroot}%{_bindir}/foomatic-rip \
        %{buildroot}%{_libdir}/cups/filter/foomatic-rip \
        %{buildroot}%{_libdir}/*.la \
        %{buildroot}%{python3_sitearch}/*.la \
        %{buildroot}%{_libdir}/libhpip.so \
        %{buildroot}%{_libdir}/libhpmud.so \
        %{buildroot}%{_libdir}/libhpipp.so \
        %{buildroot}%{_libdir}/libhpdiscovery.so \
        %{buildroot}%{_libdir}/sane/*.la \
        %{buildroot}%{_datadir}/cups/model/foomatic-ppds \
        %{buildroot}%{_datadir}/applications/hplip.desktop \
        %{buildroot}%{_datadir}/ppd/HP/*.ppd

rm -f %{buildroot}%{_datadir}/hplip/hpaio.desc

rm -rf %{buildroot}%{_datadir}/hplip/install.* \
       %{buildroot}%{_datadir}/hplip/uninstall.* \
       %{buildroot}%{_bindir}/hp-uninstall \
       %{buildroot}%{_datadir}/hplip/upgrade.* \
       %{buildroot}%{_bindir}/hp-upgrade \
       %{buildroot}%{_datadir}/hplip/hplip-install

rm -f %{buildroot}%{_datadir}/hplip/hpijs.drv.in.template

rm -f %{buildroot}%{_datadir}/cups/mime/pstotiff.types \
      %{buildroot}%{_datadir}/hplip/fax/pstotiff*

rm -f %{buildroot}%{_datadir}/hplip/hplip-install

rm -f %{buildroot}%{_unitdir}/hplip-printer@.service

rm -f %{buildroot}%{_datadir}/ipp-usb/quirks/HPLIP.conf

rm -rf %{buildroot}%{_bindir}/hp-unload \
       %{buildroot}%{_datadir}/%{name}/pcard

rm -f %{buildroot}%{_sysconfdir}/xdg/autostart/hplip-systray.desktop

%if 0%{?rhel} > 8
rm -rf %{buildroot}%{_bindir}/hp-check \
       %{buildroot}%{_bindir}/hp-devicesettings \
       %{buildroot}%{_bindir}/hp-diagnose_plugin \
       %{buildroot}%{_bindir}/hp-faxsetup \
       %{buildroot}%{_bindir}/hp-linefeedcal \
       %{buildroot}%{_bindir}/hp-makecopies \
       %{buildroot}%{_bindir}/hp-print \
       %{buildroot}%{_bindir}/hp-printsettings \
       %{buildroot}%{_bindir}/hp-systray \
       %{buildroot}%{_bindir}/hp-scan \
       %{buildroot}%{_bindir}/hp-toolbox \
       %{buildroot}%{_bindir}/hp-uiscan \
       %{buildroot}%{_bindir}/hp-wificonfig \
       %{buildroot}%{_datadir}/applications/*.desktop \
       %{buildroot}%{_datadir}/metainfo/hplip.appdata.xml \
       %{buildroot}%{_datadir}/icons/hicolor/*/apps/* \
       %{buildroot}%{_datadir}/hplip/base/imageprocessing.py* \
       %{buildroot}%{_datadir}/hplip/check.py* \
       %{buildroot}%{_datadir}/hplip/devicesettings.py* \
       %{buildroot}%{_datadir}/hplip/diagnose_plugin.py* \
       %{buildroot}%{_datadir}/hplip/faxsetup.py* \
       %{buildroot}%{_datadir}/hplip/linefeedcal.py* \
       %{buildroot}%{_datadir}/hplip/makecopies.py* \
       %{buildroot}%{_datadir}/hplip/print.py* \
       %{buildroot}%{_datadir}/hplip/printsettings.py* \
       %{buildroot}%{_datadir}/hplip/systray.py* \
       %{buildroot}%{_datadir}/hplip/scan.py* \
       %{buildroot}%{_datadir}/hplip/toolbox.py* \
       %{buildroot}%{_datadir}/hplip/uiscan.py* \
       %{buildroot}%{_datadir}/hplip/wificonfig.py* \
       %{buildroot}%{_datadir}/hplip/data/images \
       %{buildroot}%{_datadir}/hplip/scan \
       %{buildroot}%{_datadir}/hplip/ui5 \
       %{buildroot}%{_docdir}/hplip/hpscan.html \
       doc/hpscan.html
%endif

install -p -m755 hp-plugin %{buildroot}%{_bindir}/hp-plugin-download

%if 0%{?rhel} <= 8 || 0%{?fedora}
mkdir -p %{buildroot}%{_datadir}/metainfo
cp %{SOURCE3} %{buildroot}%{_datadir}/metainfo/

mkdir -p %{buildroot}%{_datadir}/icons/hicolor/{16x16,32x32,64x64}/apps
install -p -m644 %{buildroot}%{_datadir}/hplip/data/images/16x16/hp_logo.png \
   %{buildroot}%{_datadir}/icons/hicolor/16x16/apps/hp_logo.png
install -p -m644 %{buildroot}%{_datadir}/hplip/data/images/32x32/hp_logo.png \
   %{buildroot}%{_datadir}/icons/hicolor/32x32/apps/hp_logo.png
install -p -m644 %{buildroot}%{_datadir}/hplip/data/images/64x64/hp_logo.png \
   %{buildroot}%{_datadir}/icons/hicolor/64x64/apps/hp_logo.png

mkdir -p %{buildroot}%{_datadir}/applications
sed -i -e '/^Categories=/d' hplip.desktop
sed -i -e '/^Encoding=/d' hplip.desktop
desktop-file-validate hplip.desktop

desktop-file-install                               \
        --dir %{buildroot}/%{_datadir}/applications              \
        --add-category System \
        --add-category Settings \
        --add-category HardwareSettings                        \
        hplip.desktop

appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/*.appdata.xml

sed -i 's/\/usr\/share\/icons\/Humanity\/devices\/48\/printer\.svg/hp_logo/' hp-uiscan.desktop

desktop-file-validate hp-uiscan.desktop

desktop-file-install \
          --dir %{buildroot}/%{_datadir}/applications \
          --add-category Graphics \
          --add-category Scanning \
          --add-category Application \
          hp-uiscan.desktop
%endif

install -p -m755 %{SOURCE1} %{buildroot}%{_bindir}/hpcups-update-ppds

%{__mkdir_p} %{buildroot}%{_sysconfdir}/sane.d/dll.d
echo hpaio > %{buildroot}%{_sysconfdir}/sane.d/dll.d/hpaio

find doc/images -type f -exec chmod 644 {} \;

%{__mkdir_p} %{buildroot}%{_datadir}/hplip/prnt/plugins

%post
%{_bindir}/timeout 10m -k 15m %{_bindir}/hpcups-update-ppds &>/dev/null ||:

%ldconfig_scriptlets libs

%files
%doc COPYING doc/*
%{_bindir}/hpijs
%{_bindir}/hpcups-update-ppds
%{_bindir}/hp-align
%{_bindir}/hp-clean
%{_bindir}/hp-colorcal
%{_bindir}/hp-config_usb_printer
%{_bindir}/hp-diagnose_queues
%{_bindir}/hp-fab
%{_bindir}/hp-firmware
%{_bindir}/hp-info
%{_bindir}/hp-levels
%{_bindir}/hp-makeuri
%{_bindir}/hp-plugin
%{_bindir}/hp-plugin-download
%{_bindir}/hp-probe
%{_bindir}/hp-query
%if 0%{?rhel} <= 8 || 0%{?fedora}
%{_bindir}/hp-scan
%endif
%{_bindir}/hp-sendfax
%{_bindir}/hp-setup
%{_bindir}/hp-testpage
%{_bindir}/hp-timedate
%{_cups_serverbin}/backend/hp
%{_cups_serverbin}/backend/hpfax
%{_cups_serverbin}/filter/hpcdmfax
%{_cups_serverbin}/filter/hpcups
%{_cups_serverbin}/filter/hpcupsfax
%{_cups_serverbin}/filter/hpps
%{_cups_serverbin}/filter/pstotiff
%{_datadir}/cups/drv/*
%{_datadir}/cups/mime/pstotiff.convs
%{_datadir}/hplip/align.py*
%{_datadir}/hplip/check-plugin.py*
%{_datadir}/hplip/clean.py*
%{_datadir}/hplip/colorcal.py*
%{_datadir}/hplip/config_usb_printer.py*
%{_datadir}/hplip/diagnose_queues.py*
%{_datadir}/hplip/fab.py*
%{_datadir}/hplip/fax
%{_datadir}/hplip/firmware.py*
%{_datadir}/hplip/hpdio.py*
%{_datadir}/hplip/hplip_clean.sh
%{_datadir}/hplip/hpssd*
%{_datadir}/hplip/info.py*
%{_datadir}/hplip/__init__.py*
%{_datadir}/hplip/levels.py*
%{_datadir}/hplip/makeuri.py*
%{_datadir}/hplip/plugin.py*
%{_datadir}/hplip/probe.py*
%{_datadir}/hplip/query.py*
%if 0%{?rhel} <= 8 || 0%{?fedora}
%{_datadir}/hplip/scan.py*
%endif
%{_datadir}/hplip/sendfax.py*
%{_datadir}/hplip/setup.py*
%{_datadir}/hplip/testpage.py*
%{_datadir}/hplip/timedate.py*
%{_datadir}/hplip/unload.py*
%{_datadir}/hplip/base
%{_datadir}/hplip/copier
%{_datadir}/hplip/data/ldl
%{_datadir}/hplip/data/localization
%{_datadir}/hplip/data/pcl
%{_datadir}/hplip/data/ps
%{_datadir}/hplip/installer
%{_datadir}/hplip/prnt
%if 0%{?rhel} <= 8 || 0%{?fedora}
%{_datadir}/hplip/scan
%endif
%{_datadir}/ppd
%{_sharedstatedir}/hp
%dir %attr(0775,root,lp) /run/hplip
%{_tmpfilesdir}/hplip.conf
%{_udevrulesdir}/56-hpmud.rules

%files common
%license COPYING
%dir %{_sysconfdir}/hp
%config(noreplace) %{_sysconfdir}/hp/hplip.conf
%dir %{_datadir}/hplip
%dir %{_datadir}/hplip/data
%{_datadir}/hplip/data/models

%files libs
%{_libdir}/libhpip.so.0
%{_libdir}/libhpip.so.0.0.1
%{_libdir}/libhpipp.so.0
%{_libdir}/libhpipp.so.0.0.1
%{_libdir}/libhpdiscovery.so.0
%{_libdir}/libhpdiscovery.so.0.0.1
%{_libdir}/libhpmud.so.0
%{_libdir}/libhpmud.so.0.0.6
%{python3_sitearch}/*

%if 0%{?rhel} <= 8 || 0%{?fedora}
%files gui
%{_bindir}/hp-check
%{_bindir}/hp-devicesettings
%{_bindir}/hp-diagnose_plugin
%{_bindir}/hp-faxsetup
%{_bindir}/hp-linefeedcal
%{_bindir}/hp-makecopies
%{_bindir}/hp-print
%{_bindir}/hp-printsettings
%{_bindir}/hp-systray
%{_bindir}/hp-toolbox
%{_bindir}/hp-uiscan
%{_bindir}/hp-wificonfig
%{_datadir}/applications/*.desktop
%{_datadir}/metainfo/hplip.appdata.xml
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/hplip/check.py*
%{_datadir}/hplip/devicesettings.py*
%{_datadir}/hplip/diagnose_plugin.py*
%{_datadir}/hplip/faxsetup.py*
%{_datadir}/hplip/linefeedcal.py*
%{_datadir}/hplip/makecopies.py*
%{_datadir}/hplip/print.py*
%{_datadir}/hplip/printsettings.py*
%{_datadir}/hplip/systray.py*
%{_datadir}/hplip/toolbox.py*
%{_datadir}/hplip/uiscan.py*
%{_datadir}/hplip/wificonfig.py*
%{_datadir}/hplip/data/images
%{_datadir}/hplip/ui5
%endif

%files -n libsane-hpaio
%{_libdir}/sane/libsane-*.so
%{_libdir}/sane/libsane-*.so.1
%{_libdir}/sane/libsane-*.so.1.0.0
%config(noreplace) %{_sysconfdir}/sane.d/dll.d/hpaio
