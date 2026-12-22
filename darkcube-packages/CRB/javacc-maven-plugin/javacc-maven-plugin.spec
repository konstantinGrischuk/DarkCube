%bcond_with bootstrap

%if %{with bootstrap} || 0%{?rhel}
%bcond_with maven_reporting
%else
%bcond_without maven_reporting
%endif

Name:           javacc-maven-plugin
Version:        3.0.1
Release:        9%{?dist}
Summary:        JavaCC Maven Plugin

License:        Apache-2.0
BuildArch:      noarch
ExclusiveArch:  %{java_arches} noarch
URL:            https://github.com/mojohaus/javacc-maven-plugin
Source0:        %{url}/archive/%{name}-%{version}.tar.gz
Source1:        https://www.apache.org/licenses/LICENSE-2.0.txt

%if %{with bootstrap}
BuildRequires:  javapackages-bootstrap
%else
BuildRequires:  maven-local
BuildRequires:  mvn(junit:junit)
BuildRequires:  mvn(net.java.dev.javacc:javacc)
BuildRequires:  mvn(org.apache.maven:maven-model)
BuildRequires:  mvn(org.apache.maven:maven-plugin-api)
BuildRequires:  mvn(org.apache.maven.plugin-tools:maven-plugin-annotations)
BuildRequires:  mvn(org.apache.maven.plugins:maven-plugin-plugin)
BuildRequires:  mvn(org.codehaus.mojo:mojo-parent:pom:)
BuildRequires:  mvn(org.codehaus.plexus:plexus-utils)
%endif

%if %{with maven_reporting}
BuildRequires:  mvn(org.apache.maven.doxia:doxia-sink-api)
BuildRequires:  mvn(org.apache.maven.doxia:doxia-site-renderer)
BuildRequires:  mvn(org.apache.maven.reporting:maven-reporting-api)
BuildRequires:  mvn(org.apache.maven.reporting:maven-reporting-impl)
%endif

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
Maven Plugin for processing JavaCC grammar files.

%javadoc_package

%prep
%autosetup -n %{name}-%{name}-%{version}
cp -p %{SOURCE1} .

%pom_remove_dep edu.ucla.cs.compilers:jtb

%pom_remove_plugin org.apache.maven.plugins:maven-invoker-plugin
rm -fr src/it

rm -fr src/site

%if %{without maven_reporting}
%pom_remove_dep org.apache.maven.doxia:
%pom_remove_dep org.apache.maven.reporting:
rm src/main/java/org/codehaus/mojo/javacc/JJDocMojo.java
%pom_add_dep org.apache.maven:maven-core:3.8.6
%endif

%build
%mvn_build

%install
%mvn_install

%files -f .mfiles
%license LICENSE-2.0.txt src/main/resources/NOTICE
