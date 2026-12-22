%{!?postgresql_default:%global postgresql_default 1}

%global sname postgis
%global pgversion 16

%global __requires_exclude ^perl\\(Pg\\)$

%{!?javabuild:%global javabuild 0}
%{!?utils:%global utils 1}
%{!?gcj_support:%global gcj_support 0}
%{!?upgrade:%global upgrade 1}
%{!?upgrade_prev:%global upgrade_prev 0}
%{!?runselftest:%global runselftest 1}
%{!?llvmjit:%global llvmjit 0}

%global        majorversion 3.5
%global        soversion 3
%global        prevmajorversion 2.5
%global        prevversion %{prevmajorversion}.5
%global        so_files postgis postgis_topology rtpostgis
%global        configure_opts --disable-rpath --enable-raster

%global        __provides_exclude_from %{_libdir}/pgsql

Name:          postgresql%{pgversion}-%{sname}
Version:       3.5.3
Release:       4%{?dist}.1
Summary:       Geographic Information Systems Extensions to PostgreSQL
License:       GPL-2.0-or-later

URL:           https://www.postgis.net
Source0:       https://download.osgeo.org/%{sname}/source/%{sname}-%{version}.tar.gz
Source2:       https://download.osgeo.org/%{sname}/docs/%{sname}-%{version}-en.pdf
%if %upgrade_prev
Source3:       https://download.osgeo.org/%{sname}/source/%{sname}-%{prevversion}.tar.gz

Patch1:        postgis2-proj8.patch
Patch2:        postgis-c99.patch
Patch3:        postgis-c99-2.patch
%endif

Patch4:        postgresql16-postgis-3.5.3-CVE-2026-73515.patch

%if %?postgresql_default
%global pkgname %{sname}
%package -n %{pkgname}
Summary: Geographic Information Systems Extensions to PostgreSQL
%else
%global pkgname %name
%endif

%if 0%{?fedora}
BuildRequires: SFCGAL-devel
BuildRequires: gtk2-devel
%endif

BuildRequires: make
BuildRequires: autoconf
BuildRequires: automake
BuildRequires: byacc
BuildRequires: clang
BuildRequires: desktop-file-utils
BuildRequires: docbook-dtds
BuildRequires: flex
BuildRequires: gcc-c++
BuildRequires: gdal-devel >= 1.10.0
BuildRequires: geos-devel >= 3.7.1
BuildRequires: json-c-devel
BuildRequires: libtool
BuildRequires: libxml2-devel
BuildRequires: libxslt
BuildRequires: llvm
BuildRequires: pcre2-devel
BuildRequires: perl-generators
BuildRequires: proj-devel >= 5.2.0
BuildRequires: protobuf-c-devel

BuildRequires: postgresql%{pgversion}-server-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %upgrade
BuildRequires: postgresql%{pgversion}-upgrade-devel
%endif

%if %runselftest
BuildRequires: postgresql-test-rpm-macros
%endif

%if %llvmjit
Requires: clang-devel llvm-devel
%endif

%if %?postgresql_default
%define postgresqlXX_if_default() %{expand:\
Provides: postgresql%{pgversion}-%{sname}%{?1:-%{1}} = %precise_version\
Provides: postgresql%{pgversion}-%{sname}%{?1:-%{1}}%{?_isa} = %precise_version\
Obsoletes: postgresql%{pgversion}-%{sname}%{?1:-%{1}}\
}
%else
%define postgresqlXX_if_default() %{nil}
%endif

%define conflict_with_other_streams() %{expand:\
Provides: %{sname}%{?1:-%{1}}-any\
Conflicts: %{sname}%{?1:-%{1}}-any\
}

%define virtual_conflicts_and_provides() %{expand:\
%conflict_with_other_streams %{**}\
%postgresqlXX_if_default %{**}\
}

%global precise_version %{?epoch:%epoch:}%version-%release

Provides: %{pkgname}%{?_isa} = %precise_version
Provides: %{pkgname} = %precise_version

%virtual_conflicts_and_provides

%description
PostGIS adds support for geographic objects to the PostgreSQL object-relational
database. In effect, PostGIS "spatially enables" the PostgreSQL server,
allowing it to be used as a backend spatial database for geographic information
systems (GIS), much like ESRI's SDE or Oracle's Spatial extension. PostGIS
follows the OpenGIS "Simple Features Specification for SQL" and has been
certified as compliant with the "Types and Functions" profile.

%description -n %{pkgname}
PostGIS adds support for geographic objects to the PostgreSQL object-relational
database. In effect, PostGIS "spatially enables" the PostgreSQL server,
allowing it to be used as a backend spatial database for geographic information
systems (GIS), much like ESRI's SDE or Oracle's Spatial extension. PostGIS
follows the OpenGIS "Simple Features Specification for SQL" and has been
certified as compliant with the "Types and Functions" profile.

%if %llvmjit
%package -n %{pkgname}-llvmjit
Summary:       Just-in-time compilation support for PostGIS
Requires:      %{name}%{?_isa} = %{version}-%{release}

%virtual_conflicts_and_provides llvmjit

%description -n %{pkgname}-llvmjit
Just-in-time compilation support for PostGIS.
%endif

%package -n %{pkgname}-docs
Summary:       Extra documentation for PostGIS

%virtual_conflicts_and_provides docs

%description -n %{pkgname}-docs
The postgis-docs package includes PDF documentation of PostGIS.

%if %javabuild
%package -n %{pkgname}-jdbc
Summary:       The JDBC driver for PostGIS
License:       LicenseRef-Callaway-LGPLv2+
Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      postgresql-jdbc
BuildRequires: ant >= 0:1.6.2
BuildRequires: java-devel
BuildRequires: junit >= 0:3.7
BuildRequires: postgresql-jdbc

%if %{gcj_support}
BuildRequires: gcc-java
BuildRequires: java-1.5.0-gcj-devel
Requires(post): %{_bindir}/rebuild-gcj-db
Requires(postun): %{_bindir}/rebuild-gcj-db
%endif

%virtual_conflicts_and_provides jdbc

%description -n %{pkgname}-jdbc
The postgis-jdbc package provides the essential jdbc driver for PostGIS.
%endif

%if %utils
%package -n %{pkgname}-utils
Summary:       The utils for PostGIS
Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      perl-DBD-Pg

%virtual_conflicts_and_provides utils

%description -n %{pkgname}-utils
The postgis-utils package provides the utilities for PostGIS.
%endif

%if %upgrade
%package -n %{pkgname}-upgrade
Summary:       Support for upgrading Postgis
Requires:      %{name}%{?_isa} = %{version}-%{release}
Requires:      postgresql-upgrade
Provides:      bundled(postgis) = %prevversion

%virtual_conflicts_and_provides upgrade

%description -n %{pkgname}-upgrade
%if %upgrade_prev
The postgis-upgrade package contains the previous version of Postgis as well as
the current version of Postgis built against the previous version of PostgreSQL
necessary for correct dump of schema from previous version of PostgreSQL.
%else
The postgis-upgrade package contains the current version of Postgis built
against the previous version of PostgreSQL necessary for correct dump of schema
from the previous version of PostgreSQL.
%endif
%endif

%if 0%{?fedora}
%package -n %{pkgname}-gui
Summary:       The shp2pgsql-gui utility for PostGIS
Requires:      %{name}%{?_isa} = %{version}-%{release}

%virtual_conflicts_and_provides gui

%description -n %{pkgname}-gui
The gui package provides shp2pgsql-gui for PostGIS.
%endif

%package -n %{pkgname}-client
Summary:       The CLI clients for PostGIS
Requires:      %{name}%{?_isa} = %{version}-%{release}

%virtual_conflicts_and_provides client

%description -n %{pkgname}-client
The client package provides shp2pgsql, raster2pgsql and pgsql2shp for PostGIS.

%prep
%if %upgrade_prev
%setup -q -n %{sname}-%{version} -a 3
%else
%setup -q -n %{sname}-%{version}
%endif

%if %upgrade
(
tar xf %{SOURCE0}

%if %upgrade_prev
cd %{sname}-%{prevversion}
%patch -P 1 -p1
%patch -P 2 -p2
%patch -P 3 -p1
./autogen.sh
%endif
)
%endif
cp -p %{SOURCE2} .

%patch -P 4 -p1

%build
%configure %configure_opts --with-pgconfig=%{_bindir}/pg_server_config \
%if %llvmjit
  --with-llvm \
%endif
%if 0%{?fedora}
  --with-sfcgal \
  --with-gui
%endif

sed -i 's| -fstack-clash-protection | |' postgis/Makefile
sed -i 's| -fstack-clash-protection | |' raster/rt_pg/Makefile
sed -i 's| -fstack-clash-protection | |' topology/Makefile
sed -i 's| -fstack-clash-protection | |' extensions/address_standardizer/Makefile
sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool
%make_build

%if %javabuild
export BUILDXML_DIR=%{_builddir}/%{sname}-%{version}/java/jdbc
JDBC_VERSION_RPM=`rpm -ql postgresql-jdbc| grep 'jdbc2.jar$'|awk -F '/' '{print $5}'`
sed 's/postgresql.jar/'${JDBC_VERSION_RPM}'/g' $BUILDXML_DIR/build.xml > $BUILDXML_DIR/build.xml.new
mv -f $BUILDXML_DIR/build.xml.new $BUILDXML_DIR/build.xml
pushd java/jdbc
ant
popd
%endif

%if %utils
%make_build -C utils
%endif

%if %upgrade
(
cd %{sname}-%{version}

./configure %configure_opts \
  --with-pgconfig=%postgresql_upgrade_prefix/bin/pg_config \
  --bindir=%postgresql_upgrade_prefix/bin \
  --libdir=%postgresql_upgrade_prefix/lib \
  --includedir=%postgresql_upgrade_prefix/include \
  --datadir=%postgresql_upgrade_prefix/share \
  --mandir=%postgresql_upgrade_prefix/share/man
sed -i 's| -fstack-clash-protection | |' postgis/Makefile
sed -i 's| -fstack-clash-protection | |' raster/rt_pg/Makefile
sed -i 's| -fstack-clash-protection | |' topology/Makefile
sed -i 's| -fstack-clash-protection | |' extensions/address_standardizer/Makefile
%make_build
)

%if %upgrade_prev
(
cd %{sname}-%{prevversion}

%configure %configure_opts
sed -i 's| -fstack-clash-protection | |' postgis/Makefile
sed -i 's| -fstack-clash-protection | |' raster/rt_pg/Makefile
sed -i 's| -fstack-clash-protection | |' topology/Makefile
sed -i 's| -fstack-clash-protection | |' extensions/address_standardizer/Makefile
%make_build
mkdir ../compat-build
for so in %so_files; do
    find -name $so.so -exec cp {} ../compat-build/$so-%{prevmajorversion}.so \;
    find -name $so-%{prevmajorversion}.so -exec cp -t ../compat-build/ {} +
done

./configure %configure_opts \
  --with-pgconfig=%postgresql_upgrade_prefix/bin/pg_config \
  --libdir=%postgresql_upgrade_prefix/lib \
  --includedir=%postgresql_upgrade_prefix/include
sed -i 's| -fstack-clash-protection | |' postgis/Makefile
sed -i 's| -fstack-clash-protection | |' raster/rt_pg/Makefile
sed -i 's| -fstack-clash-protection | |' topology/Makefile
sed -i 's| -fstack-clash-protection | |' extensions/address_standardizer/Makefile
%make_build
)
%endif
%endif

%install
%make_install
%make_install -C utils
%make_install -C extensions

%if %upgrade
(cd %{sname}-%{version} && %make_install)
%if %upgrade_prev
(cd %{sname}-%{prevversion} && %make_install)
%endif

/bin/rm -rf %buildroot%postgresql_upgrade_prefix/bin
/bin/rm -rf %buildroot%postgresql_upgrade_prefix/lib/lib*
/bin/rm -rf %buildroot%postgresql_upgrade_prefix/share

%if %upgrade_prev
for so in %so_files; do
%{__install} -m 644 compat-build/$so-%{prevmajorversion}.so %{buildroot}/%{_libdir}/pgsql
done
%endif
%endif

rm -f  %{buildroot}%{_datadir}/*.sql

%if %javabuild
install -d %{buildroot}%{_javadir}
install -m 755 java/jdbc/%{sname}-%{version}.jar %{buildroot}%{_javadir}/%{sname}.jar
%if %{gcj_support}
aot-compile-rpm
%endif
strip %{buildroot}/%{_libdir}/gcj/%{sname}/*.jar.so
%endif

%if %utils
pushd utils
install -d %{buildroot}%{_datadir}/%{sname}
install -m 755 create_*.pl repo_revision.pl \
    %{sname}_restore.pl read_scripts_version.pl \
%if 0%{?fedora}
    profile_intersects.pl test_*.pl \
%endif
    %{buildroot}%{_datadir}/%{sname}
popd
%endif

find %buildroot \( -name '*.la' -or -name '*.a' \) -delete

%check
%if 0%{?fedora}
desktop-file-validate %{buildroot}/%{_datadir}/applications/shp2pgsql-gui.desktop
%endif
%if %runselftest
%postgresql_tests_run
export PGIS_REG_TMPDIR=`mktemp -d`
if ! LD_LIBRARY_PATH=%{buildroot}%_libdir make check %{_smp_mflags} ; then
    for file in $(find $PGIS_REG_TMPDIR -name '*_diff'); do
  echo "== $file =="
  cat "$file"
    done
fi
%endif

%if %javabuild
%if %gcj_support
%post   jdbc -p %{_bindir}/rebuild-gcj-db
%postun jdbc -p %{_bindir}/rebuild-gcj-db
%endif
%endif

%files -n %{pkgname}
%license COPYING
%doc CREDITS NEWS TODO README.%{sname} loader/README.* doc/%{sname}.xml doc/ZMSgeoms.txt

%{_libdir}/pgsql/%{sname}-%{soversion}.so
%{_datadir}/pgsql/contrib/postgis-%{majorversion}/*.sql
%{_datadir}/pgsql/extension/address_standardizer*.sql
%{_datadir}/pgsql/extension/address_standardizer*.control
%{_datadir}/pgsql/extension/postgis-*.sql
%{_datadir}/pgsql/extension/postgis_raster*.sql
%if 0%{?fedora}
%{_datadir}/pgsql/extension/postgis_sfcgal*.sql
%endif
%{_datadir}/pgsql/extension/postgis_topology*.sql
%{_datadir}/pgsql/extension/postgis.control
%{_datadir}/pgsql/extension/postgis_raster.control
%if 0%{?fedora}
%{_datadir}/pgsql/extension/postgis_sfcgal.control
%endif
%{_datadir}/pgsql/extension/postgis_topology.control
%{_datadir}/pgsql/extension/postgis_tiger_geocoder*.sql
%{_datadir}/pgsql/extension/postgis_tiger_geocoder.control
%{_datadir}/postgis/create_unpackaged.pl
%{_datadir}/postgis/create_skip_signatures.pl
%{_datadir}/postgis/create_spatial_ref_sys_config_dump.pl
%{_datadir}/postgis/create_uninstall.pl
%{_datadir}/postgis/repo_revision.pl
%{_libdir}/pgsql/address_standardizer-%{soversion}.so
%{_libdir}/pgsql/postgis_raster-%{soversion}.so
%if 0%{?fedora}
%{_libdir}/pgsql/postgis_sfcgal-%{soversion}.so
%endif
%{_libdir}/pgsql/postgis_topology-%{soversion}.so

%files -n %{pkgname}-client
%{_bindir}/postgis
%{_bindir}/postgis_restore
%{_bindir}/pgsql2shp
%{_bindir}/raster2pgsql
%{_bindir}/shp2pgsql
%{_bindir}/pgtopo_export
%{_bindir}/pgtopo_import
%{_mandir}/man1/pgsql2shp.1*
%{_mandir}/man1/pgtopo_export.1*
%{_mandir}/man1/pgtopo_import.1*
%{_mandir}/man1/postgis.1*
%{_mandir}/man1/postgis_restore.1*
%{_mandir}/man1/shp2pgsql.1*

%if 0%{?fedora}
%files -n %{pkgname}-gui
%{_bindir}/shp2pgsql-gui
%{_datadir}/applications/shp2pgsql-gui.desktop
%{_datadir}/icons/hicolor/*/apps/shp2pgsql-gui.png
%endif

%if %llvmjit
%files -n %{pkgname}-llvmjit
%{_libdir}/pgsql/bitcode/address_standardizer-*
%{_libdir}/pgsql/bitcode/postgis-*
%{_libdir}/pgsql/bitcode/postgis_raster-*
%if 0%{?fedora}
%{_libdir}/pgsql/bitcode/postgis_sfcgal-*
%endif
%{_libdir}/pgsql/bitcode/postgis_topology-*
%endif

%if %javabuild
%files -n %{pkgname}-jdbc
%license java/jdbc/COPYING_LGPL
%doc java/jdbc/README
%{_javadir}/%{sname}.jar
%if %{gcj_support}
%dir %{_libdir}/gcj/%{sname}
%{_libdir}/gcj/%{sname}/*.jar.so
%{_libdir}/gcj/%{sname}/*.jar.db
%endif
%endif

%if %upgrade
%files -n %{pkgname}-upgrade
%postgresql_upgrade_prefix/*
%if %upgrade_prev
%{_libdir}/pgsql/*-%{prevmajorversion}.so
%endif
%endif

%if %utils
%files -n %{pkgname}-utils
%doc utils/README
%dir %{_datadir}/%{sname}/
%doc %{_datadir}/doc/pgsql/extension/README.address_standardizer
%{_datadir}/%{sname}/create_extension_unpackage.pl
%{_datadir}/%{sname}/create_or_replace_to_create.pl
%{_datadir}/%{sname}/create_upgrade.pl
%{_datadir}/%{sname}/%{sname}_restore.pl
%{_datadir}/%{sname}/read_scripts_version.pl
%if 0%{?fedora}
%{_datadir}/%{sname}/profile_intersects.pl
%{_datadir}/%{sname}/test_estimation.pl
%{_datadir}/%{sname}/test_geography_estimation.pl
%{_datadir}/%{sname}/test_geography_joinestimation.pl
%{_datadir}/%{sname}/test_joinestimation.pl
%endif
%endif

%files -n %{pkgname}-docs
%doc postgis*.pdf
