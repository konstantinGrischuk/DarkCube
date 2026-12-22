ExcludeArch: %{ix86}

%global majorname mysql
%global package_version 8.4.11
%global majorversion %(echo %{package_version} | cut -d'.' -f1-2 )
%global pkgnamepatch mysql

%{!?mysql_default:%global mysql_default 0}

%{!?runselftest:%global runselftest 1}

%global ignore_testsuite_result 0

%global last_tested_version 8.4.11
%global force_run_testsuite 0

%global __requires_exclude ^perl\\((hostnames|lib::mtr|lib::v1|mtr_|My::)
%global __provides_exclude_from ^(%{_datadir}/(mysql|mysql-test)/.*|%{_libdir}/mysql/plugin/.*\\.so)$

%global skiplist platform-specific-tests.list

%global boost_bundled_version 1.84.0

%bcond clibrary 1
%bcond devel 1
%bcond client 1
%bcond common 1
%bcond errmsg 1
%bcond test 1

%bcond config 0

%if 0%{?fedora}
%bcond fido 1
%bcond kerberos 1
%bcond ldap 1
%else
%bcond fido 0
%bcond kerberos 0
%bcond ldap 0
%endif

%bcond debug 0

%bcond require_mysql_selinux 1

%global daemon_name       mysqld
%global daemon_no_prefix  mysqld

%global logrotateddir     %{_sysconfdir}/logrotate.d
%global logfiledir        %{_localstatedir}/log/mysql
%global logfile           %{logfiledir}/%{daemon_no_prefix}.log
%global pidfiledir        %{_rundir}/%{daemon_name}
%global dbdatadir         %{_localstatedir}/lib/mysql

%bcond conflicts_mariadb 1
%bcond provides_community_mysql %{?mysql_default}
%bcond obsoletes_community_mysql %{?mysql_default}
%global obsolete_community_mysql_version 8.0.35-10
%global community_mysql_version 8.0.36-1

%global sameevr   %{?epoch:%{epoch}:}%{version}-%{release}

Name:             %{majorname}%{majorversion}
Version:          %{package_version}
Release:          1%{?with_debug:.debug}%{?dist}
Summary:          MySQL client programs and shared libraries
URL:              http://www.mysql.com

License:          GPL-2.0-only AND ( GPL-2.0-only WITH Universal-FOSS-exception-1.0 ) AND GPL-2.0-or-later AND ( LGPL-2.0-only WITH Universal-FOSS-exception-1.0 ) AND ( GPL-3.0-or-later WITH Bison-exception-2.2 ) AND ( GPL-2.0-only OR BSD-2-Clause ) AND BSD-2-Clause AND BSL-1.0 AND Apache-2.0 AND MIT

Source0:          https://cdn.mysql.com/Downloads/MySQL-8.4/mysql-%{version}.tar.gz
Source2:          mysql_config_multilib.sh
Source3:          my.cnf.in
Source6:          README.mysql-docs
Source7:          README.mysql-license
Source10:         mysql.tmpfiles.d.in
Source11:         mysql.service.in
Source12:         mysql-prepare-db-dir.sh
Source14:         mysql-check-socket.sh
Source15:         mysql-scripts-common.sh
Source17:         mysql-wait-stop.sh
Source18:         mysql@.service.in
Source30:         %{name}.rpmlintrc
Source31:         server.cnf.in
Source50:         rh-skipped-tests-list-base.list
Source51:         rh-skipped-tests-list-arm.list
Source52:         rh-skipped-tests-list-s390.list
Source53:         rh-skipped-tests-list-ppc.list

Patch1:           %{pkgnamepatch}-install-test.patch
Patch3:           %{pkgnamepatch}-file-contents.patch
Patch4:           %{pkgnamepatch}-scripts.patch
Patch5:           %{pkgnamepatch}-paths.patch

Patch51:          %{pkgnamepatch}-sharedir.patch
Patch52:          %{pkgnamepatch}-rpath.patch
Patch56:          %{pkgnamepatch}-flush-logrotate.patch

Patch112:         boost-1.57.0-mpl-print.patch

%if %?mysql_default
%global pkgname %{majorname}
%package -n %{pkgname}
Summary:          MySQL client programs and shared libraries
%else
%global pkgname %{name}
%endif

BuildRequires:    cmake
BuildRequires:    gcc-c++
BuildRequires:    libaio-devel
BuildRequires:    libedit-devel
BuildRequires:    libevent-devel
BuildRequires:    libicu-devel
BuildRequires:    lz4-devel
BuildRequires:    mecab-devel
BuildRequires:    bison
BuildRequires:    libzstd-devel
BuildRequires:    libcurl-devel
%ifnarch aarch64 s390x riscv64
BuildRequires:    numactl-devel
BuildRequires:    libquadmath-devel
%endif
BuildRequires:    openssl
BuildRequires:    openssl-devel

BuildRequires:    perl-interpreter
BuildRequires:    perl-generators
BuildRequires:    rpcgen
BuildRequires:    libtirpc-devel
BuildRequires:    protobuf-lite-devel
BuildRequires:    zlib-devel
BuildRequires:    multilib-rpm-config
BuildRequires:    procps
BuildRequires:    time
BuildRequires:    perl(base)
BuildRequires:    perl(Carp)
BuildRequires:    perl(Cwd)
BuildRequires:    perl(Digest::file)
BuildRequires:    perl(Digest::MD5)
BuildRequires:    perl(English)
BuildRequires:    perl(Env)
BuildRequires:    perl(Errno)
BuildRequires:    perl(Exporter)
BuildRequires:    perl(Fcntl)
BuildRequires:    perl(File::Basename)
BuildRequires:    perl(File::Compare)
BuildRequires:    perl(File::Copy)
BuildRequires:    perl(File::Find)
BuildRequires:    perl(File::Spec)
BuildRequires:    perl(File::Spec::Functions)
BuildRequires:    perl(File::Temp)
BuildRequires:    perl(FindBin)
BuildRequires:    perl(Data::Dumper)
BuildRequires:    perl(Getopt::Long)
BuildRequires:    perl(if)
BuildRequires:    perl(IO::File)
BuildRequires:    perl(IO::Handle)
BuildRequires:    perl(IO::Select)
BuildRequires:    perl(IO::Socket::INET)
BuildRequires:    perl(IPC::Open3)
BuildRequires:    perl(JSON)
BuildRequires:    perl(lib)
BuildRequires:    perl(LWP::Simple)
BuildRequires:    perl(Memoize)
BuildRequires:    perl(Net::Ping)
BuildRequires:    perl(POSIX)
BuildRequires:    perl(Socket)
BuildRequires:    perl(strict)
BuildRequires:    perl(Sys::Hostname)
BuildRequires:    perl(Test::More)
BuildRequires:    perl(Time::HiRes)
BuildRequires:    perl(Time::localtime)
BuildRequires:    perl(warnings)
BuildRequires:    systemd
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%{?with_fido:BuildRequires:    libfido2-devel}

%{?with_kerberos:BuildRequires:    krb5-devel}
%{?with_ldap:BuildRequires:    openldap-devel cyrus-sasl-devel cyrus-sasl-scram}

Requires:         bash coreutils grep
Requires:         %{pkgname}-common = %{sameevr}

Provides:         bundled(boost) = %{boost_bundled_version}

Provides:         bundled(rapidjson)

Provides:         bundled(unordered_dense)

%{?with_conflicts_mariadb:Conflicts: mariadb-any}
%{?with_conflicts_mariadb:Conflicts: mariadb-server-any}
%{?with_provides_community_mysql:Provides: community-mysql = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql%{?_isa} = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql <= %obsolete_community_mysql_version}

%define conflict_with_other_streams() %{expand:\
Provides: %{majorname}%{?1:-%{1}}-any\
Conflicts: %{majorname}%{?1:-%{1}}-any\
}

%if %?mysql_default
%define mysqlX_if_default_arched() %{expand:\
Obsoletes: mysql%{?1:-%{1}} < %{sameevr}\
Obsoletes: mysql%{majorversion}%{?1:-%{1}} < %{sameevr}\
Provides: mysql%{majorversion}%{?1:-%{1}} = %{sameevr}\
Provides: mysql%{majorversion}%{?1:-%{1}}%{?_isa} = %{sameevr}\
}
%define mysqlX_if_default_noarch() %{expand:\
Obsoletes: mysql%{?1:-%{1}} < %{sameevr}\
Obsoletes: mysql%{majorversion}%{?1:-%{1}} < %{sameevr}\
Provides: mysql%{majorversion}%{?1:-%{1}} = %{sameevr}\
}
%else
%define mysqlX_if_default_arched() %{nil}
%define mysqlX_if_default_noarch() %{nil}
%endif

%define add_metadata_arched() %{expand:\
%conflict_with_other_streams %{**}\
%mysqlX_if_default_arched %{**}\
}
%define add_metadata_noarch() %{expand:\
%conflict_with_other_streams %{**}\
%mysqlX_if_default_noarch %{**}\
}

%add_metadata_arched

%description
MySQL is a multi-user, multi-threaded SQL database server. MySQL is a
client/server implementation consisting of a server daemon (mysqld)
and many different client programs and libraries. The base package
contains the standard MySQL client programs and generic MySQL files.

%if %?mysql_default
%description -n %{pkgname}
MySQL is a multi-user, multi-threaded SQL database server. MySQL is a
client/server implementation consisting of a server daemon (mysqld)
and many different client programs and libraries. The base package
contains the standard MySQL client programs and generic MySQL files.
%endif

%if %{with clibrary}
%package          -n %{pkgname}-libs
Summary:          The shared libraries required for MySQL clients
Requires:         %{pkgname}-common = %{sameevr}
%{?with_provides_community_mysql:Provides: community-mysql-libs = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql-libs%{?_isa}= %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-libs <= %obsolete_community_mysql_version}

%add_metadata_arched libs

%description      -n %{pkgname}-libs
The mysql-libs package provides the essential shared libraries for any
MySQL client program or interface. You will need to install this package
to use any other MySQL package or any clients that need to connect to a
MySQL server.
%endif

%if %{with config}
%package          -n %{pkgname}-config
Summary:          The config files required by server and client
%{?with_provides_community_mysql:Provides: community-mysql-config = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql-config%{?_isa} = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-config <= %obsolete_community_mysql_version}

%add_metadata_arched config

%description      -n %{pkgname}-config
The package provides the config file my.cnf and my.cnf.d directory used by any
MariaDB or MySQL program. You will need to install this package to use any
other MariaDB or MySQL package if the config files are not provided in the
package itself.
%endif

%if %{with common}
%package          -n %{pkgname}-common
Summary:          The shared files required for MySQL server and client
BuildArch:        noarch
%if 0%{?flatpak}
Requires:         mariadb-connector-c-config
%else
Requires:         %{_sysconfdir}/my.cnf
%endif
%{?with_provides_community_mysql:Provides: community-mysql-common = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-common <= %obsolete_community_mysql_version}

%add_metadata_noarch common

%description      -n %{pkgname}-common
The mysql-common package provides the essential shared files for any
MySQL program. You will need to install this package to use any other
MySQL package.
%endif

%if %{with errmsg}
%package          -n %{pkgname}-errmsg
Summary:          The error messages files required by MySQL server
BuildArch:        noarch
Requires:         %{pkgname}-common = %{sameevr}
%{?with_provides_community_mysql:Provides: community-mysql-errmsg = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-errmsg <= %obsolete_community_mysql_version}

%add_metadata_noarch errmsg

%description      -n %{pkgname}-errmsg
The package provides error messages files for the MySQL daemon
%endif

%package          -n %{pkgname}-server
Summary:          The MySQL server and related files

Requires:         %{pkgname}%{?_isa} = %{sameevr}

Requires:         %{pkgname}-common = %{sameevr}
%if 0%{?flatpak}
Requires:         mariadb-connector-c-config
%else
Requires:         %{_sysconfdir}/my.cnf
Requires:         %{_sysconfdir}/my.cnf.d
%endif
Requires:         %{pkgname}-errmsg = %{sameevr}
%{?mecab:Requires: mecab-ipadic}
Requires:         coreutils
Requires(pre):    /usr/sbin/useradd
Requires:         systemd
%{?systemd_requires: %systemd_requires}
Recommends:       libcap
Requires(post):   policycoreutils-python-utils

%if %{with require_mysql_selinux}
Requires:         (mysql-selinux if selinux-policy-targeted)
%endif

Suggests:         logrotate

%{?with_conflicts_mariadb:Conflicts: mariadb-server-any}
%{?with_conflicts_mariadb:Conflicts: mariadb-server-utils-any}
%{?with_conflicts_mariadb:Conflicts: mariadb-server-galera-any}
%{?with_conflicts_mariadb:Conflicts: mariadb-any}
%{?with_provides_community_mysql:Provides: community-mysql-server = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql-server%{?_isa} = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-server <= %obsolete_community_mysql_version}

%add_metadata_arched server

%description      -n %{pkgname}-server
MySQL is a multi-user, multi-threaded SQL database server. MySQL is a
client/server implementation consisting of a server daemon (mysqld)
and many different client programs and libraries. This package contains
the MySQL server and some accompanying files and directories.

%if %{with devel}
%package          -n %{pkgname}-devel
Summary:          Files for development of MySQL applications
%{?with_clibrary:Requires:         %{pkgname}-libs%{?_isa} = %{sameevr}}
Requires:         openssl-devel
Requires:         zlib-devel
Requires:         libzstd-devel
%{?with_conflicts_mariadb:Conflicts: mariadb-devel-any}
%{?with_conflicts_mariadb:Conflicts: mariadb-connector-c-devel}
%{?with_provides_community_mysql:Provides: community-mysql-devel = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql-devel%{?_isa} = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-devel <= %obsolete_community_mysql_version}

%add_metadata_arched devel

%description      -n %{pkgname}-devel
MySQL is a multi-user, multi-threaded SQL database server. This
package contains the libraries and header files that are needed for
developing MySQL client applications.
%endif

%if %{with test}
%package          -n %{pkgname}-test
Summary:          The test suite distributed with MySQL
Requires:         %{pkgname}-test-data = %{sameevr}
Requires:         %{pkgname}%{?_isa} = %{sameevr}
Requires:         %{pkgname}-common = %{sameevr}
Requires:         %{pkgname}-server%{?_isa} = %{sameevr}
Requires:         gzip
Requires:         lz4
Requires:         openssl
Requires:         perl(Digest::file)
Requires:         perl(Digest::MD5)
Requires:         perl(Env)
Requires:         perl(Exporter)
Requires:         perl(Fcntl)
Requires:         perl(File::Temp)
Requires:         perl(FindBin)
Requires:         perl(Data::Dumper)
Requires:         perl(Getopt::Long)
Requires:         perl(IPC::Open3)
Requires:         perl(JSON)
Requires:         perl(LWP::Simple)
Requires:         perl(Memoize)
Requires:         perl(Socket)
Requires:         perl(Sys::Hostname)
Requires:         perl(Test::More)
Requires:         perl(Time::HiRes)
Requires:         perl(File::Compare)

%{?with_conflicts_mariadb:Conflicts: mariadb-test-any}
%{?with_provides_community_mysql:Provides: community-mysql-test = %community_mysql_version}
%{?with_provides_community_mysql:Provides: community-mysql-test%{?_isa} = %community_mysql_version}
%{?with_obsoletes_community_mysql:Obsoletes: community-mysql-test <= %obsolete_community_mysql_version}

%add_metadata_arched test

%description      -n %{pkgname}-test
MySQL is a multi-user, multi-threaded SQL database server. This
package contains the architecture specific files for the
regression test suite distributed with the MySQL sources.

%package          -n %{pkgname}-test-data
Summary:          The test suite distributed with MySQL
BuildArch:        noarch
Requires:         %{pkgname}-test = %{sameevr}

%add_metadata_noarch test-data

%description      -n %{pkgname}-test-data
MySQL is a multi-user, multi-threaded SQL database server. This
package contains the architecture independent data for the
regression test suite distributed with the MySQL sources.
%endif

%prep
%setup -q -n mysql-%{version}
%patch -P1 -p1
%patch -P3 -p1
%patch -P4 -p1
%patch -P5 -p1
%patch -P51 -p1
%patch -P52 -p1
%patch -P56 -p1

pushd extra/boost/boost_$(echo %{boost_bundled_version}| tr . _)
%patch -P112 -p4
popd

rm -r extra/curl
rm -r extra/icu
rm -r extra/libcbor
rm -r extra/libedit
rm -r extra/libfido2
rm -r extra/protobuf
rm -r extra/tirpc
rm -r extra/zlib
rm -r extra/zstd
find extra/lz4 -type f ! \( -name 'xxhash.c' -o -name 'xxhash.h' -o -name 'my_xxhash.h' \) -delete
rm -r extra/googletest
rm -r extra/abseil

cat %{SOURCE50} | tee -a mysql-test/%{skiplist}

%ifarch aarch64
cat %{SOURCE51} | tee -a mysql-test/%{skiplist}
%endif

%ifarch s390x
cat %{SOURCE52} | tee -a mysql-test/%{skiplist}
%endif

%ifarch ppc64le
cat %{SOURCE53} | tee -a mysql-test/%{skiplist}
%endif

cp %{SOURCE2} %{SOURCE3} %{SOURCE10} %{SOURCE11} %{SOURCE12} \
   %{SOURCE14} %{SOURCE15} %{SOURCE17} %{SOURCE18} %{SOURCE31} scripts

%build
%if %runselftest
    if [ x"$(id -u)" = "x0" ]; then
        echo "mysql's regression tests fail if run as root."
        echo "If you really need to build the RPM as root, use"
        echo "--nocheck to skip the regression tests."
        exit 1
    fi
%endif

%cmake \
         -DBUILD_CONFIG=mysql_release \
         -DINSTALL_LAYOUT=RPM \
         -DDAEMON_NAME="%{daemon_name}" \
         -DDAEMON_NO_PREFIX="%{daemon_no_prefix}" \
         -DLOGFILE_RPM="%{logfile}" \
         -DPID_FILE_DIR="%{pidfiledir}" \
         -DNICE_PROJECT_NAME="MySQL" \
         -DCMAKE_INSTALL_PREFIX="%{_prefix}" \
         -DSYSCONFDIR="%{_sysconfdir}" \
         -DSYSCONF2DIR="%{_sysconfdir}/my.cnf.d" \
         -DINSTALL_DOCDIR="share/doc/%{majorname}" \
         -DINSTALL_DOCREADMEDIR="share/doc/%{majorname}" \
         -DINSTALL_INCLUDEDIR=include/mysql \
         -DINSTALL_INFODIR=share/info \
         -DINSTALL_LIBEXECDIR=libexec \
         -DINSTALL_LIBDIR="%{_lib}/mysql" \
         -DRPATH_LIBDIR="%{_libdir}" \
         -DINSTALL_MANDIR=share/man \
         -DINSTALL_MYSQLSHAREDIR=share/%{majorname} \
         -DINSTALL_MYSQLTESTDIR=share/mysql-test \
         -DINSTALL_PLUGINDIR="%{_lib}/mysql/plugin" \
         -DINSTALL_SBINDIR=bin \
         -DINSTALL_SUPPORTFILESDIR=share/%{majorname} \
         -DMYSQL_DATADIR="%{dbdatadir}" \
         -DMYSQL_UNIX_ADDR="/var/lib/mysql/mysql.sock" \
         -DENABLED_LOCAL_INFILE=ON \
         -DWITH_SYSTEMD=1 \
         -DSYSTEMD_SERVICE_NAME="%{daemon_name}" \
         -DSYSTEMD_PID_DIR="%{pidfiledir}" \
         -DWITH_INNODB_MEMCACHED=ON \
%ifnarch aarch64 s390x riscv64
         -DWITH_NUMA=ON \
%endif
%ifarch s390x riscv64
         -DUSE_LD_GOLD=OFF \
%endif
         -DWITH_ROUTER=OFF \
         -DWITH_SYSTEM_LIBS=ON \
         -DWITH_ZLIB=system \
         -DWITH_RAPIDJSON=bundled \
         -DWITH_MECAB=system \
         -DWITH_FIDO=%{?with_fido:system}%{!?with_fido:none} \
         -DWITH_AUTHENTICATION_FIDO=%{?with_fido:ON}%{!?with_fido:OFF} \
         -DWITH_AUTHENTICATION_KERBEROS=%{?with_kerberos:ON}%{!?with_kerberos:OFF} \
         -DWITH_AUTHENTICATION_LDAP=%{?with_ldap:ON}%{!?with_ldap:OFF} \
         -DWITH_BOOST=boost \
         -DREPRODUCIBLE_BUILD=OFF \
         -DCMAKE_C_FLAGS="%{optflags}%{?with_debug: -fno-strict-overflow -Wno-unused-result -Wno-unused-function -Wno-unused-but-set-variable}" \
         -DCMAKE_CXX_FLAGS="%{optflags}%{?with_debug: -fno-strict-overflow -Wno-unused-result -Wno-unused-function -Wno-unused-but-set-variable}" \
         -DCMAKE_EXE_LINKER_FLAGS="-pie %{build_ldflags}" \
         -DWITH_LTO=ON \
%{?with_debug: -DWITH_DEBUG=1} \
%{?with_debug: -DMYSQL_MAINTAINER_MODE=0} \
         -DTMPDIR=/var/tmp \
         -DCMAKE_C_LINK_FLAGS="%{build_ldflags}" \
         -DCMAKE_CXX_LINK_FLAGS="%{build_ldflags}" \
         -DCMAKE_SKIP_INSTALL_RPATH=YES \
         -DWITH_UNIT_TESTS=0

cmake -B %{_vpath_builddir} -LAH

%cmake_build

%install
%cmake_install

if %multilib_capable; then
mv %{buildroot}%{_bindir}/mysql_config %{buildroot}%{_bindir}/mysql_config-%{__isa_bits}
install -p -m 0755 %{_vpath_builddir}/scripts/mysql_config_multilib %{buildroot}%{_bindir}/mysql_config
fi

install -p -m 0644 %{_vpath_builddir}/Docs/INFO_SRC %{buildroot}%{_libdir}/mysql/
install -p -m 0644 %{_vpath_builddir}/Docs/INFO_BIN %{buildroot}%{_libdir}/mysql/

mkdir -p %{buildroot}%{logfiledir}

mkdir -p %{buildroot}%{pidfiledir}
install -p -m 0755 -d %{buildroot}%{dbdatadir}
install -p -m 0750 -d %{buildroot}%{_localstatedir}/lib/mysql-files
install -p -m 0700 -d %{buildroot}%{_localstatedir}/lib/mysql-keyring

%if %{with config}
install -D -p -m 0644 %{_vpath_builddir}/scripts/my.cnf %{buildroot}%{_sysconfdir}/my.cnf
%endif

install -D -p -m 644 %{_vpath_builddir}/scripts/mysql.service %{buildroot}%{_unitdir}/%{daemon_name}.service
install -D -p -m 644 %{_vpath_builddir}/scripts/mysql@.service %{buildroot}%{_unitdir}/%{daemon_name}@.service
install -D -p -m 0644 %{_vpath_builddir}/scripts/mysql.tmpfiles.d %{buildroot}%{_tmpfilesdir}/%{daemon_name}.conf
rm -r %{buildroot}%{_tmpfilesdir}/mysql.conf

mkdir -p %{buildroot}%{_sysusersdir}
cat > %{buildroot}%{_sysusersdir}/%{name}.conf << EOF
u mysql 27 'MariaDB and MySQL Server' %{dbdatadir} -
EOF

install -D -p -m 755 %{_vpath_builddir}/scripts/mysql-prepare-db-dir %{buildroot}%{_libexecdir}/mysql-prepare-db-dir
install -p -m 755 %{_vpath_builddir}/scripts/mysql-wait-stop %{buildroot}%{_libexecdir}/mysql-wait-stop
install -p -m 755 %{_vpath_builddir}/scripts/mysql-check-socket %{buildroot}%{_libexecdir}/mysql-check-socket
install -p -m 644 %{_vpath_builddir}/scripts/mysql-scripts-common %{buildroot}%{_libexecdir}/mysql-scripts-common
install -D -p -m 0644 %{_vpath_builddir}/scripts/server.cnf %{buildroot}%{_sysconfdir}/my.cnf.d/%{majorname}-server.cnf

rm %{buildroot}%{_libdir}/mysql/*.a
rm %{buildroot}%{_mandir}/man1/comp_err.1*

mkdir -p %{buildroot}%{logrotateddir}
rm %{buildroot}%{_datadir}/%{majorname}/mysql-log-rotate
install -D -m 0644 %{_vpath_builddir}/packaging/rpm-common/mysql.logrotate %{buildroot}%{logrotateddir}/%{daemon_name}

mkdir -p %{buildroot}%{_sysconfdir}/ld.so.conf.d
echo "%{_libdir}/mysql" > %{buildroot}%{_sysconfdir}/ld.so.conf.d/%{name}-%{_arch}.conf

mv %{buildroot}%{_bindir}/mysqld %{buildroot}%{_libexecdir}/mysqld
mkdir -p %{buildroot}%{_sbindir}
ln -s ../libexec/mysqld %{buildroot}%{_sbindir}/mysqld

%if %{with debug}
mv %{buildroot}%{_bindir}/mysqld-debug %{buildroot}%{_libexecdir}/mysqld
%endif

install -p -m 0644 %{SOURCE6} %{_vpath_srcdir}/%{basename:%{SOURCE6}}
install -p -m 0644 %{SOURCE7} %{_vpath_srcdir}/%{basename:%{SOURCE7}}

install -p -m 0644 %{_vpath_srcdir}/mysql-test/%{skiplist} %{buildroot}%{_datadir}/mysql-test

%if ! %{with clibrary}
unlink %{buildroot}%{_libdir}/mysql/libmysqlclient.so
rm -r %{buildroot}%{_libdir}/mysql/libmysqlclient*.so.*
rm -r %{buildroot}%{_sysconfdir}/ld.so.conf.d
%endif

%if ! %{with devel}
rm %{buildroot}%{_bindir}/mysql_config*
rm -r %{buildroot}%{_includedir}/mysql
rm %{buildroot}%{_datadir}/aclocal/mysql.m4
rm %{buildroot}%{_libdir}/pkgconfig/mysqlclient.pc
rm %{buildroot}%{_libdir}/mysql/libmysqlclient*.so
rm %{buildroot}%{_mandir}/man1/mysql_config.1*
%endif

%if ! %{with client}
rm %{buildroot}%{_bindir}/{mysql,mysql_config_editor,\
mysqladmin,mysqlbinlog,\
mysqlcheck,mysqldump,mysqlimport,mysqlshow,mysqlslap}
rm %{buildroot}%{_mandir}/man1/{mysql,mysql_config_editor,\
mysqladmin,mysqlbinlog,\
mysqlcheck,mysqldump,mysqlimport,mysqlshow,mysqlslap}.1*
%endif

%if %{with config}
mkdir -p %{buildroot}%{_sysconfdir}/my.cnf.d
%else
%endif

%if ! %{with common}
rm -r %{buildroot}%{_datadir}/%{majorname}/charsets
%endif

%if ! %{with errmsg}
rm %{buildroot}%{_datadir}/%{majorname}/{messages_to_error_log.txt,messages_to_clients.txt}
rm -r %{buildroot}%{_datadir}/%{majorname}/{english,bulgarian,czech,danish,dutch,estonian,\
french,german,greek,hungarian,italian,japanese,korean,norwegian,norwegian-ny,\
polish,portuguese,romanian,russian,serbian,slovak,spanish,swedish,ukrainian}
%endif

%if ! %{with test}
rm %{buildroot}%{_bindir}/{mysql_client_test,mysqlxtest,mysqltest_safe_process}
rm -r %{buildroot}%{_datadir}/mysql-test
%endif

%check
%if %{with test}
%if %runselftest
pushd %_vpath_builddir
pushd mysql-test
cp ../../mysql-test/%{skiplist} .
(
  set -ex
  cd %{buildroot}%{_datadir}/mysql-test

  export MTR_MAX_PARALLEL=16

  export common_testsuite_arguments=" %{?with_debug:--debug-server} \
                                     --force --skip-combinations --report-unstable-tests --clean-vardir --nocheck-testcases \
                                     --suite-timeout=900 --testcase-timeout=30 --port-base=$(( $(date +%s) % 20000 + 10000 )) \
                                     --parallel=auto --retry=3 --max-test-fail=30 \
                                     --mysqld=--skip-innodb-use-native-aio "

  if [[ "%{last_tested_version}" == "%{version}" ]] && [[ %{force_run_testsuite} -eq 0 ]]
  then
    echo "running only base testsuite"
    perl ./mysql-test-run.pl $common_testsuite_arguments --suite=main --skip-test-list=%{skiplist}
  fi

  if [[ "%{last_tested_version}" != "%{version}" ]] || [[ %{force_run_testsuite} -ne 0 ]]
  then
    echo "running advanced testsuite"
    perl ./mysql-test-run.pl $common_testsuite_arguments \
    %if %{ignore_testsuite_result}
      --max-test-fail=9999 || :
    %else
      --skip-test-list=%{skiplist}
    %endif
  fi

  rm -r var $(readlink var)
)

popd
popd

%endif
%endif

%pre -n %{pkgname}-server
/usr/sbin/groupadd -g 27 -o -r mysql >/dev/null 2>&1 || :
/usr/sbin/useradd -M -N -g mysql -o -r -d %{dbdatadir} -s /sbin/nologin \
  -c "MySQL Server" -u 27 mysql >/dev/null 2>&1 || :

%post -n %{pkgname}-server
%systemd_post %{daemon_name}.service

%preun -n %{pkgname}-server
%systemd_preun %{daemon_name}.service

%postun -n %{pkgname}-server
%systemd_postun_with_restart %{daemon_name}.service

%if %{with client}
%files -n %{pkgname}
%{_bindir}/mysql
%{_bindir}/mysqladmin
%{_bindir}/mysqlbinlog
%{_bindir}/mysqlcheck
%{_bindir}/mysql_config_editor
%{_bindir}/mysqldump
%{_bindir}/mysqlimport
%{_bindir}/mysqlshow
%{_bindir}/mysqlslap

%{_mandir}/man1/mysql.1*
%{_mandir}/man1/mysqladmin.1*
%{_mandir}/man1/mysqlbinlog.1*
%{_mandir}/man1/mysqlcheck.1*
%{_mandir}/man1/mysql_config_editor.1*
%{_mandir}/man1/mysqldump.1*
%{_mandir}/man1/mysqlimport.1*
%{_mandir}/man1/mysqlshow.1*
%{_mandir}/man1/mysqlslap.1*
%endif

%if %{with clibrary}
%files -n %{pkgname}-libs
%dir %{_libdir}/mysql
%{_libdir}/mysql/libmysqlclient*.so.*
%config(noreplace) %{_sysconfdir}/ld.so.conf.d/*
%endif

%if %{with config}
%files -n %{pkgname}-config
%dir %{_sysconfdir}/my.cnf.d
%config(noreplace) %{_sysconfdir}/my.cnf
%endif

%if %{with common}
%files -n %{pkgname}-common
%license LICENSE storage/innobase/COPYING.Percona storage/innobase/COPYING.Google
%doc README README.mysql-license README.mysql-docs
%dir %{_datadir}/%{majorname}
%{_datadir}/%{majorname}/charsets
%endif

%if %{with errmsg}
%files -n %{pkgname}-errmsg
%{_datadir}/%{majorname}/messages_to_error_log.txt
%{_datadir}/%{majorname}/messages_to_clients.txt
%{_datadir}/%{majorname}/english
%lang(bg) %{_datadir}/%{majorname}/bulgarian
%lang(cs) %{_datadir}/%{majorname}/czech
%lang(da) %{_datadir}/%{majorname}/danish
%lang(nl) %{_datadir}/%{majorname}/dutch
%lang(et) %{_datadir}/%{majorname}/estonian
%lang(fr) %{_datadir}/%{majorname}/french
%lang(de) %{_datadir}/%{majorname}/german
%lang(el) %{_datadir}/%{majorname}/greek
%lang(hu) %{_datadir}/%{majorname}/hungarian
%lang(it) %{_datadir}/%{majorname}/italian
%lang(ja) %{_datadir}/%{majorname}/japanese
%lang(ko) %{_datadir}/%{majorname}/korean
%lang(no) %{_datadir}/%{majorname}/norwegian
%lang(no) %{_datadir}/%{majorname}/norwegian-ny
%lang(pl) %{_datadir}/%{majorname}/polish
%lang(pt) %{_datadir}/%{majorname}/portuguese
%lang(ro) %{_datadir}/%{majorname}/romanian
%lang(ru) %{_datadir}/%{majorname}/russian
%lang(sr) %{_datadir}/%{majorname}/serbian
%lang(sk) %{_datadir}/%{majorname}/slovak
%lang(es) %{_datadir}/%{majorname}/spanish
%lang(sv) %{_datadir}/%{majorname}/swedish
%lang(uk) %{_datadir}/%{majorname}/ukrainian
%endif

%files -n %{pkgname}-server
%{_bindir}/ibd2sdi
%{_bindir}/innochecksum
%{_bindir}/myisamchk
%{_bindir}/myisam_ftdump
%{_bindir}/myisamlog
%{_bindir}/myisampack
%{_bindir}/my_print_defaults
%{_bindir}/mysqld_pre_systemd
%{_bindir}/mysqldumpslow
%{_bindir}/mysql_migrate_keyring
%{_bindir}/mysql_secure_installation
%{_bindir}/mysql_tzinfo_to_sql
%{_bindir}/perror

%config(noreplace) %{_sysconfdir}/my.cnf.d/%{majorname}-server.cnf

%{_sbindir}/mysqld
%caps(cap_sys_nice=ep) %{_libexecdir}/mysqld

%{_libdir}/mysql/INFO_SRC
%{_libdir}/mysql/INFO_BIN
%if ! %{with common}
%dir %{_datadir}/%{majorname}
%endif

%dir %{_libdir}/mysql
%dir %{_libdir}/mysql/plugin
%{_libdir}/mysql/plugin/adt_null.so
%{_libdir}/mysql/plugin/auth_socket.so
%{_libdir}/mysql/plugin/component_audit_api_message_emit.so
%{_libdir}/mysql/plugin/component_keyring_file.so
%{_libdir}/mysql/plugin/component_log_filter_dragnet.so
%{_libdir}/mysql/plugin/component_log_sink_json.so
%{_libdir}/mysql/plugin/component_log_sink_syseventlog.so
%{_libdir}/mysql/plugin/component_mysqlbackup.so
%{_libdir}/mysql/plugin/component_query_attributes.so
%{_libdir}/mysql/plugin/component_reference_cache.so
%{_libdir}/mysql/plugin/component_validate_password.so
%{_libdir}/mysql/plugin/conflicting_variables.so
%{_libdir}/mysql/plugin/connection_control.so
%{_libdir}/mysql/plugin/daemon_example.ini
%{_libdir}/mysql/plugin/ddl_rewriter.so
%{_libdir}/mysql/plugin/group_replication.so
%{_libdir}/mysql/plugin/ha_example.so
%{_libdir}/mysql/plugin/ha_mock.so
%{_libdir}/mysql/plugin/keyring_udf.so
%{_libdir}/mysql/plugin/libpluginmecab.so
%{_libdir}/mysql/plugin/locking_service.so
%{_libdir}/mysql/plugin/mypluglib.so
%{_libdir}/mysql/plugin/mysql_clone.so
%{_libdir}/mysql/plugin/mysql_no_login.so
%{_libdir}/mysql/plugin/rewrite_example.so
%{_libdir}/mysql/plugin/rewriter.so
%{_libdir}/mysql/plugin/semisync_master.so
%{_libdir}/mysql/plugin/semisync_replica.so
%{_libdir}/mysql/plugin/semisync_slave.so
%{_libdir}/mysql/plugin/semisync_source.so
%{_libdir}/mysql/plugin/validate_password.so
%{_libdir}/mysql/plugin/version_token.so
%{?with_fido:%{_libdir}/mysql/plugin/authentication_webauthn_client.so}
%{?with_fido:%{_libdir}/mysql/plugin/authentication_oci_client.so}
%{?with_kerberos:%{_libdir}/mysql/plugin/authentication_kerberos_client.so}
%{?with_ldap:%{_libdir}/mysql/plugin/authentication_ldap_sasl_client.so}

%{_mandir}/man1/ibd2sdi.1*
%{_mandir}/man1/innochecksum.1*
%{_mandir}/man1/myisamchk.1*
%{_mandir}/man1/myisam_ftdump.1*
%{_mandir}/man1/myisamlog.1*
%{_mandir}/man1/myisampack.1*
%{_mandir}/man1/my_print_defaults.1*
%{_mandir}/man1/mysqldumpslow.1*
%{_mandir}/man1/mysqlman.1*
%{_mandir}/man1/mysql_secure_installation.1*
%{_mandir}/man1/mysql_tzinfo_to_sql.1*
%{_mandir}/man1/perror.1*
%{_mandir}/man8/mysqld.8*

%{_datadir}/%{majorname}/dictionary.txt
%{_datadir}/%{majorname}/*.sql

%{_unitdir}/%{daemon_name}*
%{_libexecdir}/mysql-prepare-db-dir
%{_libexecdir}/mysql-wait-stop
%{_libexecdir}/mysql-check-socket
%{_libexecdir}/mysql-scripts-common

%{_tmpfilesdir}/%{daemon_name}.conf
%{_sysusersdir}/%{name}.conf

%attr(0755,mysql,mysql) %dir %{dbdatadir}
%attr(0750,mysql,mysql) %dir %{_localstatedir}/lib/mysql-files
%attr(0700,mysql,mysql) %dir %{_localstatedir}/lib/mysql-keyring
%attr(0755,mysql,mysql) %dir %{pidfiledir}
%attr(0750,mysql,mysql) %dir %{logfiledir}

%config(noreplace) %{logrotateddir}/%{daemon_name}

%if %{with devel}
%files -n %{pkgname}-devel
%{_bindir}/mysql_config*
%exclude %{_bindir}/mysql_config_editor
%{_includedir}/mysql
%{_datadir}/aclocal/mysql.m4
%dir %{_libdir}/mysql
%if %{with clibrary}
%{_libdir}/mysql/libmysqlclient.so
%endif
%{_libdir}/pkgconfig/mysqlclient.pc
%{_mandir}/man1/mysql_config.1*
%endif

%if %{with test}
%files -n %{pkgname}-test
%{_bindir}/comp_err
%{_bindir}/mysql_client_test
%{_bindir}/mysqld_safe
%{_bindir}/mysql_keyring_encryption_test
%{_bindir}/mysqltest
%{_bindir}/mysql_test_event_tracking
%{_bindir}/mysqltest_safe_process
%{_bindir}/mysqlxtest

%dir %attr(-,mysql,mysql) %{_datadir}/mysql-test
%attr(-,mysql,mysql) %{_datadir}/mysql-test/%{skiplist}

%dir %{_libdir}/mysql
%dir %{_libdir}/mysql/plugin
%{_libdir}/mysql/plugin/auth.so
%{_libdir}/mysql/plugin/auth_test_plugin.so
%{_libdir}/mysql/plugin/component_example_component1.so
%{_libdir}/mysql/plugin/component_example_component2.so
%{_libdir}/mysql/plugin/component_example_component3.so
%{_libdir}/mysql/plugin/component_log_sink_test.so
%{_libdir}/mysql/plugin/component_mysqlx_global_reset.so
%{_libdir}/mysql/plugin/component_pfs_example_component_population.so
%{_libdir}/mysql/plugin/component_pfs_example.so
%{_libdir}/mysql/plugin/component_test_audit_api_message.so
%{_libdir}/mysql/plugin/component_test_backup_lock_service.so
%{_libdir}/mysql/plugin/component_test_component_deinit.so
%{_libdir}/mysql/plugin/component_test_event_tracking_consumer_a.so
%{_libdir}/mysql/plugin/component_test_event_tracking_consumer_b.so
%{_libdir}/mysql/plugin/component_test_event_tracking_consumer_c.so
%{_libdir}/mysql/plugin/component_test_event_tracking_consumer.so
%{_libdir}/mysql/plugin/component_test_event_tracking_producer_a.so
%{_libdir}/mysql/plugin/component_test_event_tracking_producer_b.so
%{_libdir}/mysql/plugin/component_test_execute_prepared_statement.so
%{_libdir}/mysql/plugin/component_test_execute_regular_statement.so
%{_libdir}/mysql/plugin/component_test_host_application_signal.so
%{_libdir}/mysql/plugin/component_test_mysql_command_services.so
%{_libdir}/mysql/plugin/component_test_mysql_current_thread_reader.so
%{_libdir}/mysql/plugin/component_test_mysql_runtime_error.so
%{_libdir}/mysql/plugin/component_test_mysql_signal_handler.so
%{_libdir}/mysql/plugin/component_test_mysql_system_variable_set.so
%{_libdir}/mysql/plugin/component_test_mysql_thd_store_service.so
%{_libdir}/mysql/plugin/component_test_pfs_notification.so
%{_libdir}/mysql/plugin/component_test_pfs_resource_group.so
%{_libdir}/mysql/plugin/component_test_sensitive_system_variables.so
%{_libdir}/mysql/plugin/component_test_server_telemetry_metrics.so
%{_libdir}/mysql/plugin/component_test_server_telemetry_traces.so
%{_libdir}/mysql/plugin/component_test_server_telemetry_logs_client.so
%{_libdir}/mysql/plugin/component_test_server_telemetry_logs_export.so
%{_libdir}/mysql/plugin/component_test_status_var_reader.so
%{_libdir}/mysql/plugin/component_test_status_var_service_int.so
%{_libdir}/mysql/plugin/component_test_status_var_service_reg_only.so
%{_libdir}/mysql/plugin/component_test_status_var_service.so
%{_libdir}/mysql/plugin/component_test_status_var_service_str.so
%{_libdir}/mysql/plugin/component_test_status_var_service_unreg_only.so
%{_libdir}/mysql/plugin/component_test_string_service_charset.so
%{_libdir}/mysql/plugin/component_test_string_service_long.so
%{_libdir}/mysql/plugin/component_test_string_service.so
%{_libdir}/mysql/plugin/component_test_system_variable_source.so
%{_libdir}/mysql/plugin/component_test_sys_var_service_int.so
%{_libdir}/mysql/plugin/component_test_sys_var_service_same.so
%{_libdir}/mysql/plugin/component_test_sys_var_service.so
%{_libdir}/mysql/plugin/component_test_sys_var_service_str.so
%{_libdir}/mysql/plugin/component_test_table_access.so
%{_libdir}/mysql/plugin/component_test_udf_registration.so
%{_libdir}/mysql/plugin/component_test_udf_services.so
%{_libdir}/mysql/plugin/component_udf_reg_3_func.so
%{_libdir}/mysql/plugin/component_udf_reg_avg_func.so
%{_libdir}/mysql/plugin/component_udf_reg_int_func.so
%{_libdir}/mysql/plugin/component_udf_reg_int_same_func.so
%{_libdir}/mysql/plugin/component_udf_reg_only_3_func.so
%{_libdir}/mysql/plugin/component_udf_reg_real_func.so
%{_libdir}/mysql/plugin/component_udf_unreg_3_func.so
%{_libdir}/mysql/plugin/component_udf_unreg_int_func.so
%{_libdir}/mysql/plugin/component_udf_unreg_real_func.so
%{_libdir}/mysql/plugin/libdaemon_example.so
%{_libdir}/mysql/plugin/libtest_framework.so
%{_libdir}/mysql/plugin/libtest_services.so
%{_libdir}/mysql/plugin/libtest_services_threaded.so
%{_libdir}/mysql/plugin/libtest_session_attach.so
%{_libdir}/mysql/plugin/libtest_session_detach.so
%{_libdir}/mysql/plugin/libtest_session_info.so
%{_libdir}/mysql/plugin/libtest_session_in_thd.so
%{_libdir}/mysql/plugin/libtest_sql_2_sessions.so
%{_libdir}/mysql/plugin/libtest_sql_all_col_types.so
%{_libdir}/mysql/plugin/libtest_sql_cmds_1.so
%{_libdir}/mysql/plugin/libtest_sql_commit.so
%{_libdir}/mysql/plugin/libtest_sql_complex.so
%{_libdir}/mysql/plugin/libtest_sql_errors.so
%{_libdir}/mysql/plugin/libtest_sql_lock.so
%{_libdir}/mysql/plugin/libtest_sql_processlist.so
%{_libdir}/mysql/plugin/libtest_sql_replication.so
%{_libdir}/mysql/plugin/libtest_sql_reset_connection.so
%{_libdir}/mysql/plugin/libtest_sql_shutdown.so
%{_libdir}/mysql/plugin/libtest_sql_sleep_is_connected.so
%{_libdir}/mysql/plugin/libtest_sql_sqlmode.so
%{_libdir}/mysql/plugin/libtest_sql_stmt.so
%{_libdir}/mysql/plugin/libtest_sql_stored_procedures_functions.so
%{_libdir}/mysql/plugin/libtest_sql_views_triggers.so
%{_libdir}/mysql/plugin/libtest_x_sessions_deinit.so
%{_libdir}/mysql/plugin/libtest_x_sessions_init.so
%{_libdir}/mysql/plugin/pfs_example_plugin_employee.so
%{_libdir}/mysql/plugin/qa_auth_client.so
%{_libdir}/mysql/plugin/qa_auth_interface.so
%{_libdir}/mysql/plugin/qa_auth_server.so
%{_libdir}/mysql/plugin/replication_observers_example_plugin.so
%{_libdir}/mysql/plugin/test_security_context.so
%{_libdir}/mysql/plugin/test_services_command_services.so
%{_libdir}/mysql/plugin/test_services_host_application_signal.so
%{_libdir}/mysql/plugin/test_services_plugin_registry.so
%{_libdir}/mysql/plugin/test_udf_services.so
%{_libdir}/mysql/plugin/udf_example.so

%files -n %{pkgname}-test-data
%attr(-,mysql,mysql) %{_datadir}/mysql-test
%exclude %{_datadir}/mysql-test/%{skiplist}

%endif
