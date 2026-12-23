

%global sap_script_prefix sap_cluster_connector
%global sap_script_hash ba8c22e

Name:       sap-cluster-connector
Summary:    SAP cluster connector script
Version:    3.0.1
Release:    10%{?rcver:%{rcver}}%{?numcomm:.%{numcomm}}%{?alphatag:.%{alphatag}}%{?dirty:.%{dirty}}%{?dist}.1
License:    GPLv2+
URL:        https://github.com/darkcube-sap/sap_cluster_connector
%if 0%{?fedora} || 0%{?centos_version} || 0%{?rhel}
%else
%endif
Source0:    %{sap_script_prefix}-%{sap_script_hash}.tar.gz

BuildArch:  noarch

BuildRequires: perl-generators
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:   resource-agents-sap >= 4.8.0
Requires:   perl-interpreter

%description
The SAP connector script interface with Pacemaker to allow SAP
instances to be managed in a cluster environment.

%prep
%setup -q -n %{sap_script_prefix}-%{sap_script_hash}

%build

%install
rm -rf %{buildroot}
test -d %{buildroot}/%{_bindir} || mkdir -p %{buildroot}/%{_bindir}
mkdir -p %{buildroot}/%{_datadir}/sap_cluster_connector
mkdir -p %{buildroot}/%{_mandir}/man8
cp sap_cluster_connector %{buildroot}/%{_bindir}
cp -rv {run_checks,checks} %{buildroot}/%{_datadir}/sap_cluster_connector
gzip man/*.8
cp man/*.8.gz %{buildroot}/%{_mandir}/man8

%files
%defattr(-,root,root)
%{_bindir}/sap_cluster_connector
%{_mandir}/man8/sap_cluster_connector*
%{_datadir}/sap_cluster_connector
