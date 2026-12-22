Name:           relaxng-datatype-java
Version:        2011.1
Release:        6%{?dist}
Summary:        The relaxng datatype library for Java
License:        BSD-3-Clause
URL:            https://relaxng.org/
BuildArch:      noarch
ExclusiveArch:  %{java_arches} noarch

Source0:        https://github.com/java-schema-utilities/%{name}/archive/refs/tags/relaxngDatatype-%{version}.tar.gz
Source1:        copying.txt

BuildRequires:  maven-local
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Interface between RELAX NG validators and datatype libraries.

%package        javadoc
Summary:        API documentation for %{name}

%description    javadoc
This package provides %{summary}.

%prep
%setup -q -n %{name}-relaxngDatatype-%{version}
cp %{SOURCE1} .

%pom_remove_parent

%pom_xpath_remove 'pom:build/pom:extensions'

%mvn_alias com.github.relaxng:relaxngDatatype relaxngDatatype:relaxngDatatype

%build
%mvn_build -- -Dmaven.compiler.release=8

%install
%mvn_install

%files -f .mfiles
%license copying.txt

%files javadoc -f .mfiles-javadoc
%license copying.txt
