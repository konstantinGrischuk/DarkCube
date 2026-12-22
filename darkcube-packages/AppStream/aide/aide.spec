Summary:        Intrusion detection environment
Name:           aide
Version:        0.19.2
Release:        7%{?dist}
URL:            https://github.com/aide/aide
License:        GPL-2.0-or-later
Source0:        %{url}/releases/download/v%{version}/%{name}-%{version}.tar.gz
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}.tar.gz.asc
Source2:        gpgkey-aide.gpg
Source3:        aide.conf
Source4:        README.quickstart
Source5:        aide.logrotate
Source6:        aide-tmpfiles.conf
Source7:        aide-migrate-config
Source8:        aide-check.service
Source9:        aide-check.timer
Patch0:         aide-0.19.2-syslog-format.patch
Patch1:         aide-include-permission-checks.patch

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  bison flex
BuildRequires:  pcre2-devel
BuildRequires:  libgpg-error-devel nettle-devel
BuildRequires:  zlib-devel
BuildRequires:  libcurl-devel
BuildRequires:  libacl-devel
BuildRequires:  pkgconfig(libselinux)
BuildRequires:  libattr-devel
BuildRequires:  e2fsprogs-devel
BuildRequires:  audit-libs-devel
BuildRequires:  autoconf autoconf-archive
BuildRequires:  automake libtool systemd-rpm-macros
BuildRequires:  gnupg2
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
AIDE (Advanced Intrusion Detection Environment) is a file integrity
checker and intrusion detection program.

%prep
%{gpgverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -p1
cp -a %{SOURCE4} .

%build
autoreconf -ivf
%configure  \
  --disable-static \
  --with-config_file=%{_sysconfdir}/aide.conf \
  --without-gcrypt \
  --with-nettle \
  --with-zlib \
  --with-curl \
  --with-posix-acl \
  --with-selinux \
  --with-xattr \
  --with-e2fsattrs \
  --with-audit
%make_build

%install
%make_install bindir=%{_sbindir}
install -Dpm0644 -t %{buildroot}%{_sysconfdir} %{SOURCE3}
install -Dpm0644 %{SOURCE5} %{buildroot}%{_sysconfdir}/logrotate.d/aide
mkdir -p %{buildroot}%{_localstatedir}/log/aide
mkdir -p -m0700 %{buildroot}%{_localstatedir}/lib/aide
install -Dpm0644 %{SOURCE6} %{buildroot}%{_tmpfilesdir}/aide.conf
install -Dpm0755 %{SOURCE7} %{buildroot}%{_sbindir}/aide-migrate-config
mkdir -p -m0700 %{buildroot}%{_sysconfdir}/aide.d
install -Dpm0644 %{SOURCE8} %{buildroot}%{_unitdir}/aide-check.service
install -Dpm0644 %{SOURCE9} %{buildroot}%{_unitdir}/aide-check.timer

%files
%license COPYING
%doc AUTHORS ChangeLog NEWS README
%doc README.quickstart
%{_sbindir}/aide
%{_sbindir}/aide-migrate-config
%{_mandir}/man1/*.1*
%{_mandir}/man5/*.5*
%config(noreplace) %attr(0600,root,root) %{_sysconfdir}/aide.conf
%config(noreplace) %{_sysconfdir}/logrotate.d/aide
%dir %attr(0700,root,root) %{_sysconfdir}/aide.d
%dir %attr(0700,root,root) %{_localstatedir}/lib/aide
%dir %attr(0700,root,root) %{_localstatedir}/log/aide
%{_tmpfilesdir}/aide.conf
%{_unitdir}/aide-check.service
%{_unitdir}/aide-check.timer

%post
%systemd_post aide-check.timer
if [ $1 -ge 2 ]; then
    /usr/sbin/aide-migrate-config /etc/aide.conf 2>&1 | \
        tee -a /var/log/aide/aide-migrate.log || :
fi

%preun
%systemd_preun aide-check.timer

%postun
%systemd_postun_with_restart aide-check.timer
