%global use_alternatives 1
%global lspp 1 

%global cups_serverbin %{_exec_prefix}/lib/cups

%if 0%{?rhel} >= 8 || 0%{?fedora}
%global __python %{__python3}
%else
%global __python /usr/bin/python2
%endif

%global VERSION %{version}

Summary: CUPS printing system
Name: cups
Epoch: 1
Version: 2.4.10
Release: 18%{?dist}
License: Apache-2.0 WITH LLVM-exception AND BSD-3-Clause AND Zlib AND BSD-2-Clause
Url: https://openprinting.github.io/cups/
Source0: https://github.com/OpenPrinting/cups/releases/download/v%{VERSION}/cups-%{VERSION}-source.tar.gz
Source1: cupsprinter.png
Source2: macros.cups
Source3: upgrade_get_document.py.in

Patch1: cups-multilib.patch
Patch2: cups-banners.patch
Patch3: cups-no-export-ssllibs.patch
Patch4: cups-direct-usb.patch
Patch5: cups-driverd-timeout.patch
Patch6: cups-usb-paperout.patch
Patch7: cups-uri-compat.patch
Patch8: cups-freebind.patch
Patch9: cups-ipp-multifile.patch
Patch10: cups-web-devices-timeout.patch
Patch11: cups-failover-backend.patch
Patch12: cups-dymo-deviceid.patch

%if %{lspp}
Patch100: cups-lspp.patch
%endif

Patch1000: 0001-cgi-Fix-checkbox-support-fixes-1008.patch
Patch1001: cups-fix-device-uri-in-webui.patch
Patch1002: 0001-Fix-IPP-everywhere-printer-setup-Issue-1033.patch
Patch1003: 0001-dest.c-Don-t-look-for-user-config-in-cupsGetNamedDes.patch
Patch1004: 0001-Fix-Coverity-discovered-issues.patch
Patch1005: 0001-mirror-ipp-everywhere-printer-changes-from-master.patch
Patch1006: 0001-refactor-make-and-model-code.patch
Patch1007: 0001-ppdize-preset-and-template-names.patch
Patch1008: 0001-quote-ppd-localized-strings.patch
Patch1009: 0001-fix-warnings-for-unused-vars.patch
Patch1010: 0001-Fix-make-and-model-whitespace-trimming-Issue-1096.patch
Patch1011: 0001-scheduler-Clean-up-failed-IPP-Everywhere-permanent-q.patch
Patch1012: 0001-tls-gnutls.c-Use-system-crypto-policy-if-available.patch
Patch1013: 0001-Add-NoSystem-SSLOptions-value.patch
Patch1014: CVE-2025-58060.patch
Patch1015: CVE-2025-58364.patch
Patch1016: 0001-Drop-non-keyword-characters-from-PPD-names-Issue-111.patch
Patch1017: 0001-_httpWait-s-usessl-parameter-wasn-t-being-used.patch
Patch1018: cups-CVE-2025-58436.patch
Patch1019: 0001-Fix-an-infinite-loop-issue-in-GTK-Issue-1439.patch
Patch1020: 0001-Fix-various-issues-in-cupsd.patch
Patch1021: 0001-conf.c-Fix-stopping-scheduler-on-unknown-directive.patch
Patch1022: 0001-scheduler-Fix-possible-use_after_free-in-cupsdReadCl.patch
Patch1023: 0001-tls-gnutls.c-Do-not-check-for-errno-after-I-O-operat.patch
Patch1024: 0001-Filter-out-control-characters-from-option-values.patch
Patch1025: 0001-Updated-cupsFileGetConf-and-cupsFilePutConf-to-escap.patch
Patch1026: 0001-Fix-get_options-regression-Issue-1532.patch
Patch1027: 0001-Fix-filter-PPD-keyword-processing-Issue-1562.patch

BuildRequires: automake
BuildRequires: gcc
Buildrequires: gcc-c++ 
BuildRequires: krb5-devel
BuildRequires: libacl-devel
BuildRequires: make
BuildRequires: openldap-devel
BuildRequires: pam-devel
BuildRequires: pkgconf-pkg-config
BuildRequires: pkgconfig(avahi-client)
BuildRequires: pkgconfig(dbus-1)
BuildRequires: pkgconfig(gnutls)
BuildRequires: pkgconfig(libsystemd)
BuildRequires: pkgconfig(libusb-1.0)
BuildRequires: python-srpm-macros
BuildRequires: python3-cups
BuildRequires: systemd
BuildRequires: systemd-rpm-macros
BuildRequires: zlib-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{lspp}
BuildRequires: libselinux-devel
BuildRequires: audit-libs-devel
%endif

Conflicts: %{name}-filesystem < 1:2.4.10-7
Conflicts: %{name}-ipptool < 1:2.4.3-1

%if 0%{?fedora}
Recommends: nss-mdns
%endif
Recommends: avahi
%if 0%{?fedora} >= 38 || 0%{?rhel} >= 9
Recommends: cups-browsed
Recommends: ipp-usb
%endif

%if 0%{?fedora} >= 40 || 0%{?rhel} >= 9
Recommends: cups-filters-driverless
%endif

Requires: acl
Requires: %{name}-client%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-filesystem = %{epoch}:%{version}-%{release}
Requires: cups-filters
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Requires: dbus
Requires: systemd

Requires(pre): systemd
Requires(post): systemd
Requires(post): grep, sed
Requires(preun): systemd
Requires(postun): systemd

Requires(post): %{__python}

%package client
Summary: CUPS printing system - client programs
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
%if %{use_alternatives}
Provides: /usr/bin/lpq /usr/bin/lpr /usr/bin/lp /usr/bin/cancel /usr/bin/lprm /usr/bin/lpstat
Requires: /usr/sbin/alternatives
%endif
Provides: lpr

%package devel
Summary: CUPS printing system - development environment
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Requires: gnutls-devel
Requires: krb5-devel
Requires: pkgconf-pkg-config
Requires: zlib-devel

%package libs
Summary: CUPS printing system - libraries
Requires: %{name}-filesystem = %{epoch}:%{version}-%{release}

%package filesystem
Summary: CUPS printing system - directory layout
BuildArch: noarch
Conflicts: %{name} < 1:2.4.10-7

%package lpd
Summary: CUPS printing system - lpd emulation
Requires: %{name}%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Provides: lpd

%package ipptool
Summary: CUPS printing system - tool for performing IPP requests
Conflicts: %{name} < 1:2.4.3-1
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Requires: avahi
%if 0%{?fedora}
Recommends: nss-mdns
%endif

%package printerapp
Summary: CUPS printing system - tools for printer application
Requires: %{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Requires: avahi
%if 0%{?fedora}
Recommends: nss-mdns
%endif

%description
CUPS printing system provides a portable printing layer for
UNIX® operating systems. It has been developed by Apple Inc.
to promote a standard printing solution for all UNIX vendors and users.
CUPS provides the System V and Berkeley command-line interfaces.

%description client
CUPS printing system provides a portable printing layer for
UNIX® operating systems. This package contains command-line client
programs.

%description devel
CUPS printing system provides a portable printing layer for
UNIX® operating systems. This is the development package for creating
additional printer drivers, and other CUPS services.

%description libs
CUPS printing system provides a portable printing layer for
UNIX® operating systems. It has been developed by Apple Inc.
to promote a standard printing solution for all UNIX vendors and users.
CUPS provides the System V and Berkeley command-line interfaces.
The cups-libs package provides libraries used by applications to use CUPS
natively, without needing the lp/lpr commands.

%description filesystem
CUPS printing system provides a portable printing layer for
UNIX® operating systems. This package provides some directories which are
required by other packages that add CUPS drivers (i.e. filters, backends etc.).

%description lpd
CUPS printing system provides a portable printing layer for
UNIX® operating systems. This is the package that provides standard
lpd emulation.

%description ipptool
Sends IPP requests to the specified URI and tests and/or displays the results.

%description printerapp
Provides IPP everywhere printer application ippeveprinter and tools for printing
PostScript and HP PCL document formats - ippevepcl and ippeveps. The printer
application enables older printers for IPP everywhere standard - so if older printer
is installed with a printer application, its print queue acts as IPP everywhere printer
to CUPS daemon. This solution will substitute printer drivers and raw queues in the future.

%prep
%setup -q -n cups-%{VERSION}
%patch -P 1 -p1 -b .multilib
%patch -P 2 -p1 -b .banners
%patch -P 3 -p1 -b .no-export-ssllibs
%patch -P 4 -p1 -b .direct-usb
%patch -P 5 -p1 -b .driverd-timeout
%patch -P 6 -p1 -b .usb-paperout
%patch -P 7 -p1 -b .uri-compat
%patch -P 8 -p1 -b .freebind
%patch -P 9 -p1 -b .ipp-multifile
%patch -P 10 -p1 -b .web-devices-timeout
%patch -P 11 -p1 -b .failover
%patch -P 12 -p1 -b .dymo-deviceid

%if %{lspp}
%patch -P 100 -p1 -b .lspp
%endif

%patch -P 1000 -p1 -b .cgi-checkbox
%patch -P 1001 -p1 -b .device-uri-webui
%patch -P 1002 -p1 -b .fix-ippeve-thread-uri
%patch -P 1003 -p1 -b .root-cupsgetnameddest
%patch -P 1004 -p1 -b .sast-fix
%patch -P 1005 -p1 -b .ipp-everywhere
%patch -P 1006 -p1 -b .refactor-make-model
%patch -P 1007 -p1 -b .ppdize-preset
%patch -P 1008 -p1 -b .quote-ppd-strings
%patch -P 1009 -p1 -b .unused-vars
%patch -P 1010 -p1 -b .trim-make-model
%patch -P 1011 -p1 -b .clean-failed-eve
%patch -P 1012 -p1 -b .tls-system-policy
%patch -P 1013 -p1 -b .nosystem-ssloption
%patch -P 1014 -p1 -b .cve-2025-58060
%patch -P 1015 -p1 -b .cve-2025-58364
%patch -P 1016 -p1 -b .drop-brackets
%patch -P 1017 -p1 -b .use-usessl
%patch -P 1018 -p1 -b .slow-client
%patch -P 1019 -p1 -b .gtk-infinite-loop
%patch -P 1020 -p1 -b .config-issues
%patch -P 1021 -p1 -b .ignore-unknown
%patch -P 1022 -p1 -b .osh-use-after-free
%patch -P 1023 -p1 -b .http-endless-poll-loop
%patch -P 1024 -p1 -b .cve-2026-34980-control-chars
%patch -P 1025 -p1 -b .cve-2026-34980-conf-escape
%patch -P 1026 -p1 -b .cve-2026-34980-get-options
%patch -P 1027 -p1 -b .cve-2026-34980-ppd-keyword

sed -i -e 's,^ErrorLog .*$,ErrorLog syslog,' conf/cups-files.conf.in
sed -i -e 's,^AccessLog .*$,AccessLog syslog,' conf/cups-files.conf.in
sed -i -e 's,^PageLog .*,PageLog syslog,' conf/cups-files.conf.in

perl -pi -e "s,^.SILENT:,," Makedefs.in

aclocal -I config-scripts
autoconf -f -I config-scripts

%build
export CC=%{__cc}
export CXX=%{__cxx}
export DSOFLAGS="$DSOFLAGS $RPM_LD_FLAGS"
export CFLAGS="$CFLAGS $RPM_OPT_FLAGS -DLDAP_DEPRECATED=1"
export CXXFLAGS="$CXXFLAGS $RPM_OPT_FLAGS -DLDAP_DEPRECATED=1"
%configure --with-docdir=%{_datadir}/%{name}/www \
  --enable-debug \
  --enable-gssapi \
%if %{lspp}
  --enable-lspp \
%endif
  --enable-page-logging \
  --enable-relro \
  --enable-sync-on-close \
  --enable-webif \
  --with-access-log-level=actions \
  --with-cupsd-file-perm=0755 \
  --with-dbusdir=%{_sysconfdir}/dbus-1 \
  --with-dnssd=avahi \
  --with-log-file-perm=0600 \
  --with-ondemand=systemd \
  --with-pkgconfpath=%{_libdir}/pkgconfig \
  --with-rundir=%{_rundir}/cups \
  --with-tls=gnutls \
  --with-xinetd=no \
%if 0%{?rhel}
  --without-idle-exit-timeout \
  --without-systemd-timeoutstartsec \
%endif
  --localedir=%{_datadir}/locale

%make_build

%install
make install DESTDIR=%{buildroot}

rm -rf	%{buildroot}%{_initddir} \
	%{buildroot}%{_sysconfdir}/init.d \
	%{buildroot}%{_sysconfdir}/rc?.d
mkdir -p %{buildroot}%{_unitdir}

find %{buildroot}%{_datadir}/cups/model -name "*.ppd" |xargs gzip -n9f

pushd %{buildroot}%{_datadir}/%{name}/ipptool
for file in color.jpg document-a4.pdf document-a4.ps document-letter.pdf document-letter.ps gray.jpg onepage-a4.pdf onepage-a4.ps onepage-letter.pdf onepage-letter.ps testfile.jpg testfile.pcl testfile.pdf testfile.ps testfile.txt
do
  mv $file{,.gz}
done
popd

%if %{use_alternatives}
pushd %{buildroot}%{_bindir}
for i in cancel lp lpq lpr lprm lpstat; do
	mv $i $i.cups
done
cd %{buildroot}%{_sbindir}
mv lpc lpc.cups
cd %{buildroot}%{_mandir}/man1
for i in cancel lp lpq lpr lprm lpstat; do
	mv $i.1 $i-cups.1
done
cd %{buildroot}%{_mandir}/man8
mv lpc.8 lpc-cups.8
popd
%endif

mkdir -p %{buildroot}%{_datadir}/pixmaps %{buildroot}%{_sysconfdir}/X11/sysconfig %{buildroot}%{_sysconfdir}/X11/applnk/System
install -p -m 644 %{SOURCE1} %{buildroot}%{_datadir}/pixmaps

mkdir -p %{buildroot}%{_rpmconfigdir}/macros.d
install -m 0644 %{SOURCE2} %{buildroot}%{_rpmconfigdir}/macros.d

touch %{buildroot}%{_sysconfdir}/cups/printers.conf
touch %{buildroot}%{_sysconfdir}/cups/classes.conf
touch %{buildroot}%{_sysconfdir}/cups/client.conf
touch %{buildroot}%{_sysconfdir}/cups/subscriptions.conf
touch %{buildroot}%{_sysconfdir}/cups/lpoptions

cat > %{buildroot}%{_sysconfdir}/cups/client.conf <<EOF
# MD5 Digest authentication is turned off by default
# because MD5 is marked as insecure for authentication.
#
# If you need MD5 Digest authentication and you are aware of
# potential security risk, turn MD5 Digest authentication on
# by changing the directive value to 'None'.

DigestOptions DenyMD5
EOF

mkdir -p %{buildroot}%{_datadir}/ppd

rm -rf %{buildroot}%{_mandir}/cat? %{buildroot}%{_mandir}/*/cat?
rm -f %{buildroot}%{_datadir}/applications/cups.desktop
rm -rf %{buildroot}%{_datadir}/icons
rm -rf %{buildroot}%{_datadir}/cups/banners
rm -f %{buildroot}%{_datadir}/cups/data/testprint

mkdir -p %{buildroot}%{_tmpfilesdir}
cat > %{buildroot}%{_tmpfilesdir}/cups.conf <<EOF
# See tmpfiles.d(5) for details

d %{_rundir}/cups 0755 root lp -
d %{_rundir}/cups/certs 0511 lp sys -

d /var/spool/cups/tmp - - - 30d

d /var/log/cups 0755 root lp -
EOF

cat > %{buildroot}%{_tmpfilesdir}/cups-lp.conf <<EOF
# Legacy parallel port character device nodes, to trigger the
# auto-loading of the kernel module on access.
#
# See tmpfiles.d(5) for details

c /dev/lp0 0660 root lp - 6:0
c /dev/lp1 0660 root lp - 6:1
c /dev/lp2 0660 root lp - 6:2
c /dev/lp3 0660 root lp - 6:3
EOF

find %{buildroot} -type f -o -type l | sed '
s:.*\('%{_datadir}'/\)\([^/_]\+\)\(.*\.po$\):%lang(\2) \1\2\3:
/^%lang(C)/d
/^\([^%].*\)/d
' > %{name}.lang

install -m 0755 %{SOURCE3} %{buildroot}%{_sbindir}/upgrade_get_document

sed -i 's,@PYTHON_SHEBANG@,#!%{__python},' %{buildroot}%{_sbindir}/upgrade_get_document

%post
sed -ne '/^\s*<Location \/admin>/ { :loop; /<\/Location>/ ! {N; b loop}; p }' %{_sysconfdir}/cups/cupsd.conf \
| grep -E '^\s*(AuthType|Require)' &> /dev/null || \
sed -i.rpmsave '/^\s*<Location \/admin>/a\  AuthType Default\n  Require user @SYSTEM' %{_sysconfdir}/cups/cupsd.conf

%{_sbindir}/upgrade_get_document

%systemd_post %{name}.path %{name}.socket %{name}.service

%post client
%if %{use_alternatives}
/usr/sbin/alternatives --install %{_bindir}/lpr print %{_bindir}/lpr.cups 40 \
	 --slave %{_bindir}/lp print-lp %{_bindir}/lp.cups \
	 --slave %{_bindir}/lpq print-lpq %{_bindir}/lpq.cups \
	 --slave %{_bindir}/lprm print-lprm %{_bindir}/lprm.cups \
	 --slave %{_bindir}/lpstat print-lpstat %{_bindir}/lpstat.cups \
	 --slave %{_bindir}/cancel print-cancel %{_bindir}/cancel.cups \
	 --slave %{_sbindir}/lpc print-lpc %{_sbindir}/lpc.cups \
	 --slave %{_mandir}/man1/cancel.1.gz print-cancelman %{_mandir}/man1/cancel-cups.1.gz \
	 --slave %{_mandir}/man1/lp.1.gz print-lpman %{_mandir}/man1/lp-cups.1.gz \
	 --slave %{_mandir}/man8/lpc.8.gz print-lpcman %{_mandir}/man8/lpc-cups.8.gz \
	 --slave %{_mandir}/man1/lpq.1.gz print-lpqman %{_mandir}/man1/lpq-cups.1.gz \
	 --slave %{_mandir}/man1/lpr.1.gz print-lprman %{_mandir}/man1/lpr-cups.1.gz \
	 --slave %{_mandir}/man1/lprm.1.gz print-lprmman %{_mandir}/man1/lprm-cups.1.gz \
	 --slave %{_mandir}/man1/lpstat.1.gz print-lpstatman %{_mandir}/man1/lpstat-cups.1.gz || :
%endif

%post lpd
%systemd_post cups-lpd.socket

%ldconfig_scriptlets libs

%preun
%systemd_preun %{name}.path %{name}.socket %{name}.service

%preun client
%if %{use_alternatives}
if [ $1 -eq 0 ] ; then
	/usr/sbin/alternatives --remove print %{_bindir}/lpr.cups || :
fi
%endif

%preun lpd
%systemd_preun cups-lpd.socket

%postun
%systemd_postun_with_restart %{name}.path %{name}.socket %{name}.service

%postun lpd
%systemd_postun_with_restart cups-lpd.socket

%triggerin -- samba-client
ln -sf %{_libexecdir}/samba/cups_backend_smb %{cups_serverbin}/backend/smb || :

%triggerun -- samba-client
[ $2 = 0 ] || exit 0
rm -f %{cups_serverbin}/backend/smb

%files -f %{name}.lang
%doc README.md CREDITS.md CHANGES.md
%{_bindir}/cupstestppd
%{_bindir}/ppdc
%{_bindir}/ppdhtml
%{_bindir}/ppdi
%{_bindir}/ppdmerge
%{_bindir}/ppdpo
%{_sbindir}/cupsaccept
%{_sbindir}/cupsctl
%{_sbindir}/cupsd
%{_sbindir}/cupsdisable
%{_sbindir}/cupsenable
%{_sbindir}/cupsfilter
%{_sbindir}/cupsreject
%{_sbindir}/lpadmin
%{_sbindir}/lpinfo
%{_sbindir}/lpmove
%{_sbindir}/upgrade_get_document
%dir %{cups_serverbin}/daemon
%{cups_serverbin}/daemon/cups-deviced
%{cups_serverbin}/daemon/cups-driverd
%{cups_serverbin}/daemon/cups-exec
%{cups_serverbin}/backend/dnssd
%{cups_serverbin}/backend/failover
%{cups_serverbin}/backend/http
%{cups_serverbin}/backend/https
%{cups_serverbin}/backend/ipp
%{cups_serverbin}/backend/ipps
%{cups_serverbin}/backend/lpd
%{cups_serverbin}/backend/snmp
%{cups_serverbin}/backend/socket
%{cups_serverbin}/backend/usb
%dir %{cups_serverbin}/cgi-bin
%{cups_serverbin}/cgi-bin/admin.cgi
%{cups_serverbin}/cgi-bin/classes.cgi
%{cups_serverbin}/cgi-bin/help.cgi
%{cups_serverbin}/cgi-bin/jobs.cgi
%{cups_serverbin}/cgi-bin/printers.cgi
%{cups_serverbin}/filter/commandtops
%{cups_serverbin}/filter/gziptoany
%{cups_serverbin}/filter/pstops
%{cups_serverbin}/filter/rastertoepson
%{cups_serverbin}/filter/rastertohp
%{cups_serverbin}/filter/rastertolabel
%{cups_serverbin}/filter/rastertopwg
%dir %{cups_serverbin}/monitor
%{cups_serverbin}/monitor/bcp
%{cups_serverbin}/monitor/tbcp
%dir %{cups_serverbin}/notifier
%{cups_serverbin}/notifier/dbus
%{cups_serverbin}/notifier/mailto
%{cups_serverbin}/notifier/rss
%{_datadir}/cups/drv/sample.drv
%dir %{_datadir}/cups/examples
%{_datadir}/cups/examples/*.drv
%{_datadir}/cups/mime/mime.types
%{_datadir}/cups/mime/mime.convs
%{_datadir}/cups/ppdc/*.defs
%{_datadir}/cups/ppdc/*.h
%dir %{_datadir}/cups/templates
%{_datadir}/cups/templates/*.tmpl
%dir %{_datadir}/cups/templates/da
%{_datadir}/cups/templates/da/*.tmpl
%dir %{_datadir}/cups/templates/de
%{_datadir}/cups/templates/de/*.tmpl
%dir %{_datadir}/cups/templates/es
%{_datadir}/cups/templates/es/*.tmpl
%dir %{_datadir}/cups/templates/fr
%{_datadir}/cups/templates/fr/*.tmpl
%dir %{_datadir}/cups/templates/ja
%{_datadir}/cups/templates/ja/*.tmpl
%dir %{_datadir}/cups/templates/pt_BR
%{_datadir}/cups/templates/pt_BR/*.tmpl
%dir %{_datadir}/cups/templates/ru
%{_datadir}/cups/templates/ru/*.tmpl
%dir %{_datadir}/%{name}/usb
%{_datadir}/%{name}/usb/org.cups.usb-quirks
%dir %{_datadir}/%{name}/www
%{_datadir}/%{name}/www/images
%{_datadir}/%{name}/www/*.css
%{_datadir}/%{name}/www/index.html
%{_datadir}/%{name}/www/help
%{_datadir}/%{name}/www/robots.txt
%{_datadir}/%{name}/www/da/index.html
%{_datadir}/%{name}/www/de/index.html
%{_datadir}/%{name}/www/es/index.html
%{_datadir}/%{name}/www/fr/index.html
%{_datadir}/%{name}/www/ja/index.html
%{_datadir}/%{name}/www/ru/index.html
%{_datadir}/%{name}/www/pt_BR/index.html
%{_datadir}/%{name}/www/apple-touch-icon.png
%dir %{_datadir}/%{name}/www/da
%dir %{_datadir}/%{name}/www/de
%dir %{_datadir}/%{name}/www/es
%dir %{_datadir}/%{name}/www/fr
%dir %{_datadir}/%{name}/www/ja
%dir %{_datadir}/%{name}/www/pt_BR
%dir %{_datadir}/%{name}/www/ru
%{_datadir}/pixmaps/cupsprinter.png
%ghost %dir %attr(0770,root,lp) %{_localstatedir}/cache/cups
%ghost %dir %attr(0775,root,lp) %{_localstatedir}/cache/cups/rss
%dir %attr(1770,root,lp) %{_localstatedir}/spool/cups/tmp
%dir %attr(0710,root,lp) %{_localstatedir}/spool/cups
%dir %attr(0755,root,lp) %{_localstatedir}/log/cups
%{_mandir}/man1/cups.1.gz
%{_mandir}/man1/cupstestppd.1.gz
%{_mandir}/man1/ppdc.1.gz
%{_mandir}/man1/ppdhtml.1.gz
%{_mandir}/man1/ppdi.1.gz
%{_mandir}/man1/ppdmerge.1.gz
%{_mandir}/man1/ppdpo.1.gz
%{_mandir}/man5/classes.conf.5.gz
%{_mandir}/man5/client.conf.5.gz
%{_mandir}/man5/cups-files.conf.5.gz
%{_mandir}/man5/cups-snmp.conf.5.gz
%{_mandir}/man5/cupsd-logs.5.gz
%{_mandir}/man5/cupsd.conf.5.gz
%{_mandir}/man5/mailto.conf.5.gz
%{_mandir}/man5/mime.convs.5.gz
%{_mandir}/man5/mime.types.5.gz
%{_mandir}/man5/ppdcfile.5.gz
%{_mandir}/man5/printers.conf.5.gz
%{_mandir}/man5/subscriptions.conf.5.gz
%{_mandir}/man7/backend.7.gz
%{_mandir}/man7/filter.7.gz
%{_mandir}/man7/notifier.7.gz
%{_mandir}/man8/cups-deviced.8.gz
%{_mandir}/man8/cups-driverd.8.gz
%{_mandir}/man8/cups-exec.8.gz
%{_mandir}/man8/cups-snmp.8.gz
%{_mandir}/man8/cupsaccept.8.gz
%{_mandir}/man8/cupsctl.8.gz
%{_mandir}/man8/cupsd-helper.8.gz
%{_mandir}/man8/cupsd.8.gz
%{_mandir}/man8/cupsdisable.8.gz
%{_mandir}/man8/cupsenable.8.gz
%{_mandir}/man8/cupsfilter.8.gz
%{_mandir}/man8/cupsreject.8.gz
%{_mandir}/man8/lpadmin.8.gz
%{_mandir}/man8/lpinfo.8.gz
%{_mandir}/man8/lpmove.8.gz
%dir %attr(0755,root,lp) %{_rundir}/cups
%dir %attr(0511,lp,sys) %{_rundir}/cups/certs
%attr(0640,root,lp) %{_sysconfdir}/cups/cupsd.conf.default
%verify(not md5 size mtime) %config(noreplace) %attr(0640,root,lp) %{_sysconfdir}/cups/cupsd.conf
%verify(not md5 size mtime) %config(noreplace) %attr(0640,root,lp) %{_sysconfdir}/cups/cups-files.conf
%attr(0640,root,lp) %{_sysconfdir}/cups/cups-files.conf.default
%verify(not md5 size mtime) %config(noreplace) %attr(0644,root,lp) %{_sysconfdir}/cups/client.conf
%verify(not md5 size mtime) %config(noreplace) %attr(0600,root,lp) %{_sysconfdir}/cups/classes.conf
%verify(not md5 size mtime) %config(noreplace) %attr(0600,root,lp) %{_sysconfdir}/cups/printers.conf
%verify(not md5 size mtime) %config(noreplace) %attr(0644,root,lp) %{_sysconfdir}/cups/snmp.conf
%attr(0640,root,lp) %{_sysconfdir}/cups/snmp.conf.default
%verify(not md5 size mtime) %config(noreplace) %attr(0640,root,lp) %{_sysconfdir}/cups/subscriptions.conf
%verify(not md5 size mtime) %config(noreplace) %attr(0644,root,lp) %{_sysconfdir}/cups/lpoptions
%dir %attr(0755,root,lp) %{_sysconfdir}/cups/ppd
%dir %attr(0700,root,lp) %{_sysconfdir}/cups/ssl
%config(noreplace) %{_sysconfdir}/dbus-1/system.d/cups.conf
%config(noreplace) %{_sysconfdir}/pam.d/cups
%{_tmpfilesdir}/cups.conf
%{_tmpfilesdir}/cups-lp.conf
%attr(0644, root, root)%{_unitdir}/%{name}.service
%attr(0644, root, root)%{_unitdir}/%{name}.socket
%attr(0644, root, root)%{_unitdir}/%{name}.path

%files client
%{_bindir}/cancel.cups
%{_bindir}/lp.cups
%{_bindir}/lpoptions
%{_bindir}/lpq.cups
%{_bindir}/lpr.cups
%{_bindir}/lprm.cups
%{_bindir}/lpstat.cups
%{_sbindir}/lpc.cups
%{_mandir}/man1/cancel-cups.1.gz
%{_mandir}/man1/lp*.1.gz
%{_mandir}/man8/lpc-cups.8.gz

%files libs
%{license} LICENSE
%{license} NOTICE
%{_libdir}/libcups.so.2
%{_libdir}/libcupsimage.so.2

%files filesystem
%dir %{cups_serverbin}
%dir %{cups_serverbin}/backend
%dir %{cups_serverbin}/driver
%dir %{cups_serverbin}/filter
%dir %{_datadir}/cups
%dir %{_datadir}/cups/data
%dir %{_datadir}/cups/drv
%dir %{_datadir}/cups/mime
%dir %{_datadir}/cups/model
%dir %{_datadir}/cups/ppdc
%dir %{_datadir}/ppd
%dir %attr(0755,root,lp) %{_sysconfdir}/cups
%dir %attr(0700,root,lp) %{_sysconfdir}/cups/ssl

%files devel
%{_bindir}/cups-config
%{_includedir}/cups
%{_libdir}/*.so
%{_libdir}/pkgconfig/cups.pc
%{_mandir}/man1/cups-config.1.gz
%{_rpmconfigdir}/macros.d/macros.cups

%files lpd
%{cups_serverbin}/daemon/cups-lpd
%{_mandir}/man8/cups-lpd.8.gz
%attr(0644, root, root)%{_unitdir}/cups-lpd.socket
%attr(0644, root, root)%{_unitdir}/cups-lpd@.service

%files ipptool
%{_bindir}/ippfind
%{_bindir}/ipptool
%dir %{_datadir}/cups/ipptool
%{_datadir}/cups/ipptool/*
%{_mandir}/man1/ippfind.1.gz
%{_mandir}/man1/ipptool.1.gz
%{_mandir}/man5/ipptoolfile.5.gz

%files printerapp
%{_bindir}/ippeveprinter
%dir %{cups_serverbin}/command
%{cups_serverbin}/command/ippevepcl
%{cups_serverbin}/command/ippeveps
%{_mandir}/man1/ippeveprinter.1.gz
%{_mandir}/man7/ippevepcl.7.gz
%{_mandir}/man7/ippeveps.7.gz
