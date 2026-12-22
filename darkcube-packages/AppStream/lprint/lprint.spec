%global _hardened_build 1

Name: lprint
Version: 1.3.1
Release: 8%{?dist}
Summary: A Label Printer Application

License: Apache-2.0
URL: https://www.msweet.org/lprint
Source0: https://github.com/michaelrsweet/%{name}/releases/download/v%{version}/%{name}-%{version}.tar.gz
Source1: lprint.conf

Patch001: 0001-Update-state-filename-to-current-PAPPL-standard-rena.patch
Patch002: 0001-lprint.c-Enable-TLS-support-in-Web-UI.patch

BuildRequires: pkgconfig(avahi-client) >= 0.7
BuildRequires: pkgconfig(cups) >= 2.4.0
BuildRequires: gcc
BuildRequires: git-core
BuildRequires: make
BuildRequires: pkgconfig(pappl) >= 1.2
BuildRequires: pkgconf-pkg-config
BuildRequires: systemd-rpm-macros
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: filesystem
Requires: avahi

%description
LPrint is a label printer application for macOS and Linux. Basically,
LPrint is a print spooler optimized for label printing. It accepts
"raw" print data as well as PNG images (like those used for shipping
labels by most shippers' current web APIs) and has built-in "drivers"
to send the print data to USB and network-connected label printers.

%prep
%autosetup -S git

%build
export CC=%{__cc}

%set_build_flags

%configure

%make_build

%install
%make_install DESTDIR=''

install -p -D -m 0644 %{SOURCE1} %{buildroot}/%{_sysconfdir}/lprint.conf

%pre
if [ $1 -gt 1 ]
then
    if test -f /var/lib/lprint.state
    then
        ! grep -q "^server-options" /var/lib/lprint.state || mv -f /var/lib/lprint.state /etc/lprint.conf
    fi

    if test ! -f /var/lib/lprint.state -a -f /etc/lprint.conf
    then
        grep -q "^server-options" /etc/lprint.conf || mv -f /etc/lprint.conf /var/lib/lprint.state
    fi
fi

%post
if test ! -f /var/lib/lprint.state
then
  touch /var/lib/lprint.state
fi

%systemd_post lprint.service

%preun
%systemd_preun lprint.service

%postun
%systemd_postun_with_restart lprint.service

%files
%doc README.md DOCUMENTATION.md CONTRIBUTING.md CHANGES.md
%license LICENSE NOTICE
%config(noreplace) %{_sysconfdir}/lprint.conf
%{_bindir}/lprint
%{_mandir}/man1/lprint-add.1*
%{_mandir}/man1/lprint-cancel.1*
%{_mandir}/man1/lprint-default.1*
%{_mandir}/man1/lprint-delete.1*
%{_mandir}/man1/lprint-devices.1*
%{_mandir}/man1/lprint-drivers.1*
%{_mandir}/man1/lprint-jobs.1*
%{_mandir}/man1/lprint-modify.1*
%{_mandir}/man1/lprint-options.1*
%{_mandir}/man1/lprint-printers.1*
%{_mandir}/man1/lprint-server.1*
%{_mandir}/man1/lprint-shutdown.1*
%{_mandir}/man1/lprint-status.1*
%{_mandir}/man1/lprint-submit.1*
%{_mandir}/man1/lprint.1*
%{_mandir}/man5/lprint.conf.5*
%{_unitdir}/lprint.service
%ghost %verify(not mode) %{_sharedstatedir}/lprint.state
