%bcond_with bootstrap

Name:           plexus-xml
Version:        3.0.0
Release:        4%{?dist}
Summary:        Plexus XML Utilities
License:        Apache-1.1 AND Apache-2.0 AND xpp
URL:            https://codehaus-plexus.github.io/plexus-xml/
BuildArch:      noarch
ExclusiveArch:  %{java_arches} noarch

Source0:        https://github.com/codehaus-plexus/%{name}/archive/%{name}-%{version}.tar.gz

%if %{with bootstrap}
BuildRequires:  javapackages-bootstrap
%else
BuildRequires:  maven-local
BuildRequires:  mvn(org.codehaus.plexus:plexus:pom:)
%endif

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
A collection of various utility classes to ease working with XML.

%{?javadoc_package}

%prep
%setup -q -n %{name}-%{name}-%{version}

%build
%mvn_build -f

%install
%mvn_install

%files -f .mfiles
%doc README.md
%license NOTICE.txt LICENSE.txt
