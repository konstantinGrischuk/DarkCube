%bcond_with bootstrap

Name:             fusesource-pom
Version:          1.12
Release:          19%{?dist}
Summary:          Parent POM for FuseSource Maven projects
License:          Apache-2.0
URL:              http://fusesource.com/

Source0:          http://repo1.maven.org/maven2/org/fusesource/fusesource-pom/%{version}/fusesource-pom-%{version}.pom
Source1:          http://www.apache.org/licenses/LICENSE-2.0.txt

BuildArch:        noarch
ExclusiveArch:    %{java_arches} noarch

%if %{with bootstrap}
BuildRequires:  javapackages-bootstrap
%else
BuildRequires:    maven-local
%endif

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
This is a shared POM parent for FuseSource Maven projects

%prep
%setup -c -T
cp %{SOURCE0} pom.xml
cp -p %{SOURCE1} LICENSE

%pom_remove_plugin :maven-scm-plugin

%pom_xpath_remove "pom:extension[pom:artifactId[text()='wagon-webdav-jackrabbit']]"

%build
%mvn_build

%install
%mvn_install

%files -f .mfiles
%license LICENSE
