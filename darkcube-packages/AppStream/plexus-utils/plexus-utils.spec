%bcond_with bootstrap

Name:           plexus-utils
Version:        3.5.1
Release:        10%{?dist}
Summary:        Plexus Common Utilities
License:        Apache-1.1 AND Apache-2.0 AND xpp AND BSD-3-Clause AND Public-Domain
URL:            https://codehaus-plexus.github.io/plexus-utils/
BuildArch:      noarch
ExclusiveArch:  %{java_arches} noarch

Source0:        https://github.com/codehaus-plexus/%{name}/archive/%{name}-%{version}.tar.gz

Patch0:         CVE-2025-67030.patch

%if %{with bootstrap}
BuildRequires:  javapackages-bootstrap
%else
BuildRequires:  maven-local
BuildRequires:  mvn(org.codehaus.plexus:plexus:pom:)
%endif

BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%description
The Plexus project seeks to create end-to-end developer tools for
writing applications. At the core is the container, which can be
embedded or for a full scale application server. There are many
reusable components for hibernate, form processing, jndi, i18n,
velocity, etc. Plexus also includes an application server which
is like a J2EE application server, without all the baggage.

%{?javadoc_package}

%prep
%setup -q -n %{name}-%{name}-%{version}
%patch -P0 -p1

%mvn_file : plexus/utils
%mvn_alias : plexus:plexus-utils

%build
%mvn_build -f

%install
%mvn_install

%files -f .mfiles
%license NOTICE.txt LICENSE.txt
