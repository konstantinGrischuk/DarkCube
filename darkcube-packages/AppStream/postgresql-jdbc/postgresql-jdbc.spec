

%{!?runselftest:%global runselftest 1}

%global section devel
%global source_path pgjdbc/src/main/java/org/postgresql

Summary:        JDBC driver for PostgreSQL
Name:           postgresql-jdbc
Version:        42.7.2
Release:        2%{?dist}
License:        BSD-2-Clause
URL:            https://jdbc.postgresql.org/
BuildArch:      noarch
ExclusiveArch:  %{java_arches} noarch

Source0:        https://repo1.maven.org/maven2/org/postgresql/postgresql/%{version}/postgresql-%{version}-jdbc-src.tar.gz

Patch0:         CVE-2026-42198.patch
Patch1:         CVE-2026-42198-tests.patch

Provides:       pgjdbc = %version-%release

BuildRequires:  maven-local
BuildRequires:  mvn(com.ongres.scram:client)
BuildRequires:  mvn(junit:junit)
BuildRequires:  mvn(org.apache.maven.plugins:maven-dependency-plugin)
BuildRequires:  mvn(org.apache.maven.plugins:maven-shade-plugin)
BuildRequires:  mvn(org.junit.jupiter:junit-jupiter-api)
BuildRequires:  mvn(se.jiderhamn:classloader-leak-test-framework)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %runselftest
BuildRequires:  postgresql-contrib
BuildRequires:  postgresql-test-rpm-macros
%endif

Obsoletes:      %{name}-parent-poms < 42.2.2-2

Provides:       bundled(mvn(com.ongres.stringprep:saslprep)) = 1.1
Provides:       bundled(mvn(com.ongres.stringprep:stringprep)) = 1.1
Provides:       bundled(mvn(com.ongres.scram:common)) = 2.1
Provides:       bundled(mvn(com.ongres.scram:client)) = 2.1

%description
PostgreSQL is an advanced Object-Relational database management
system. The postgresql-jdbc package includes the .jar files needed for
Java programs to access a PostgreSQL database.

%package javadoc
Summary:        API docs for %{name}

%description javadoc
This package contains the API Documentation for %{name}.

%prep
%setup -c -q

mv postgresql-%{version}-jdbc-src/* .

%patch -P0 -p1
%patch -P1 -p1

find -type f \( -name "*.jar" -or -name "*.class" \) | xargs rm -f

%mvn_file org.postgresql:postgresql %{name}/postgresql %{name} postgresql

%mvn_alias org.postgresql:postgresql postgresql:postgresql

%pom_remove_dep uk.org.webcompere:system-stubs-jupiter

rm src/test/java/org/postgresql/test/jdbc2/DriverTest.java \
   src/test/java/org/postgresql/util/OSUtilTest.java \
   src/test/java/org/postgresql/jdbcurlresolver/PgServiceConfParserTest.java \
   src/test/java/org/postgresql/jdbcurlresolver/PgPassParserTest.java \
   src/test/java/org/postgresql/util/StubEnvironmentAndProperties.java

rm src/test/java/org/postgresql/test/jdbc2/ConnectTimeoutTest.java

%build

%if %runselftest
%postgresql_tests_init

PGTESTS_LOCALE=C.UTF-8

cat <<EOF > build.local.properties
server=localhost
port=$PGTESTS_PORT
database=test
username=test
password=test
privilegedUser=$PGTESTS_ADMIN
privilegedPassword=$PGTESTS_ADMINPASS
preparethreshold=5
loglevel=0
protocolVersion=0
EOF

%postgresql_tests_start
%else
opts="-f"
%endif

%mvn_build $opts --xmvn-javadoc

%install
%mvn_install

%files -f .mfiles
%license LICENSE
%doc README.md

%files javadoc -f .mfiles-javadoc
%license LICENSE
