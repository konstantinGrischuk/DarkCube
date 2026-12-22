
%define VERSION %{version}

%define bind_name bind
%define bind_version 32:9.18.33-2

%if 0%{?fedora} >= 31 || 0%{?rhel} > 8
%if 0%{?fedora} >= 40 || 0%{?rhel} >= 10
    %global openssl_pkcs11_version 0.3
    %global openssl_pkcs11_name pkcs11-provider
    %global softhsm_version 2.6.1
%else
    %global openssl_pkcs11_version 0.4.10-6
    %global openssl_pkcs11_name openssl-pkcs11
    %global softhsm_version 2.5.0-4
%endif
%else
    %global with_bind_pkcs11 1
%endif

Name:           bind-dyndb-ldap
Version:        11.11
Release:        2%{?dist}
Summary:        LDAP back-end plug-in for BIND

License:        GPLv2+
URL:            https://releases.pagure.org/bind-dyndb-ldap
Source0:        https://releases.pagure.org/%{name}/%{name}-%{VERSION}.tar.bz2
Source1:        https://releases.pagure.org/%{name}/%{name}-%{VERSION}.tar.bz2.asc

%if "%{bind_name}" != "bind" && 0%{?rhel} == 9
Obsoletes: bind < 32:9.18
Obsoletes: bind-chroot <= 32:9.18
Obsoletes: bind-devel <= 32:9.18
Obsoletes: bind-dlz-filesystem <= 32:9.18
Obsoletes: bind-dlz-ldap <= 32:9.18
Obsoletes: bind-dlz-mysql <= 32:9.18
Obsoletes: bind-dlz-sqlite3 <= 32:9.18
Obsoletes: bind-dnssec-doc <= 32:9.18
Obsoletes: bind-dnssec-utils <= 32:9.18
Obsoletes: bind-doc <= 32:9.18
Obsoletes: bind-license <= 32:9.18
Obsoletes: bind-libs <= 32:9.18
Obsoletes: bind-utils <= 32:9.18
Obsoletes: python3-bind <= 32:9.18
%endif
%if "%{bind_name}" != "bind9.18" && 0%{?rhel} > 9
Obsoletes: bind9.18 <= 32:9.18
Obsoletes: bind9.18-chroot <= 32:9.18
Obsoletes: bind9.18-devel <= 32:9.18
Obsoletes: bind9.18-dnssec-doc <= 32:9.18
Obsoletes: bind9.18-dnssec-utils <= 32:9.18
Obsoletes: bind9.18-doc <= 32:9.18
Obsoletes: bind9.18-libs <= 32:9.18
Obsoletes: bind9.18-utils <= 32:9.18
%endif

BuildRequires:  %{bind_name}-devel >= %{bind_version}, %{bind_name}-lite-devel >= %{bind_version}
BuildRequires:  krb5-devel
BuildRequires:  openldap-devel
BuildRequires:  libuuid-devel
BuildRequires:  automake, autoconf, libtool
BuildRequires:  autoconf-archive
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Conflicts: bind9-next

%if %{with bind_pkcs11}
BuildRequires:  %{bind_name}-pkcs11-devel >= %{bind_version}
BuildRequires: make
Requires(pre): %{bind_name}-pkcs11 >= %{bind_version}
Requires: %{bind_name}-pkcs11 >= %{bind_version}
Requires: %{bind_name}-pkcs11-utils >= %{bind_version}
%else
Requires: softhsm >= %{softhsm_version}
Requires: %{openssl_pkcs11_name} >= %{openssl_pkcs11_version}
Requires(pre): %{bind_name} >= %{bind_version}
Requires: %{bind_name} >= %{bind_version}
%endif

%description
This package provides an LDAP back-end plug-in for BIND. It features
support for dynamic updates and internal caching, to lift the load
off of your LDAP server.

%prep
%autosetup -n %{name}-%{VERSION} -p1

%build
autoreconf -fiv
export BIND9_CFLAGS='-I /usr/include/bind9 -DHAVE_TLS -DHAVE_THREAD_LOCAL'
%configure
%make_build

%install
%make_install
mkdir -m 770 -p %{buildroot}/%{_localstatedir}/named/dyndb-ldap

rm %{buildroot}%{_libdir}/bind/ldap.la
rm -r %{buildroot}%{_datadir}/doc/%{name}

%post
[ -f /etc/named.conf ] || exit 0

PLATFORM=$(uname -m)

if [ $PLATFORM == "x86_64" ] ; then
    LIBPATH=/usr/lib64
else
    LIBPATH=/usr/lib
fi

while read -r PATTERN
do
    SEDSCRIPT+="$PATTERN"
done <<EOF
/^\s*dynamic-db/,/};/ {

  s/\(\s*\)arg\s\+\(["']\)\([a-zA-Z_]\+\s\)/\1\3\2/g;

  s/^dynamic-db/dyndb/;

  s@\(dyndb "[^"]\+"\)@\1 "$LIBPATH/bind/ldap.so"@;
  s@\(dyndb '[^']\+'\)@\1 '$LIBPATH/bind/ldap.so'@;

  /\s*library[^;]\+;/d;
  /\s*cache_ttl[^;]\+;/d;
  /\s*psearch[^;]\+;/d;
  /\s*serial_autoincrement[^;]\+;/d;
  /\s*zone_refresh[^;]\+;/d;
}
EOF

sed -i.bak -e "$SEDSCRIPT" /etc/named.conf

%files
%doc NEWS README.md COPYING doc/{example,schema}.ldif
%dir %attr(770, root, named) %{_localstatedir}/named/dyndb-ldap
%{_libdir}/bind/ldap.so
