%bcond_with collection_artifact

%bcond_with collection

%global remove_sap_vm_preconfigure 1

%global collection_name_sap_install sap_install
%global collection_name_sap_infrastructure sap_infrastructure

%if 0%{?rhel}
%global package_name darkcube-system-roles-sap
%global collection_namespace redhat
%else
%global package_name linux-system-roles-sap
%global collection_namespace community
%endif

%global collection_sap_install_version 1.9.2
%global collection_sap_infrastructure_version 1.4.0
%global build_tool_version 1.9.2

%global collection_dir_sap_install collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_install}
%global collection_dir_sap_infrastructure collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_infrastructure}
%global mainid 1.108.0
%global mainid_build_tools %{build_tool_version}
%global commit_id_sap_install %{collection_sap_install_version}
%global commit_id_sap_infrastructure %{collection_sap_infrastructure_version}
%global rolename1 sap_general_preconfigure
%global rolename2 sap_ha_install_hana_hsr
%global rolename3 sap_hana_install
%global rolename4 sap_hana_preconfigure
%global rolename5 sap_ha_pacemaker_cluster
%global rolename6 sap_maintain_etc_hosts
%global rolename7 sap_netweaver_preconfigure
%global rolename8 sap_swpm
%global rolename20 sap_hypervisor_node_preconfigure
%if %{remove_sap_vm_preconfigure}
%global rolename21 %nil
%else
%global rolename21 sap_vm_preconfigure
%endif
%global rolename22 sap_vm_provision
%global src_owner linux-system-roles
%global github_repo_sap_install darkcube.sap_install
%global github_repo_sap_infrastructure darkcube.sap_infrastructure
%global rolename_sap_install %{rolename1} %{rolename2} %{rolename3} %{rolename4} %{rolename5} %{rolename6} %{rolename7} %{rolename8} 
%global rolename_sap_infrastructure %{rolename20} %{rolename21} %{rolename22}
%global rolenames %{rolename_rhel}

Name: %{package_name}
Summary: System Roles to configure DarkCube for running SAP NetWeaver- or SAP HANA-based products
Version: 3.9.2
Release: 1%{?dist}
License: GPL-3.0-or-later
Url: https://github.com/darkcube-sap/community.sap_install
Source0: https://github.com/linux-system-roles/auto-maintenance/archive/%{mainid}/auto-maintenance-%{mainid}.tar.gz
Source1: https://github.com/darkcube-sap/darkcube.sap_install/archive/%{commit_id_sap_install}/%{github_repo_sap_install}-%{commit_id_sap_install}.tar.gz
Source2: https://github.com/darkcube-sap/darkcube.sap_infrastructure/archive/%{commit_id_sap_infrastructure}/%{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}.tar.gz
Source3: https://github.com/darkcube-sap/build-tools/archive/%{mainid_build_tools}/build-tools-%{mainid_build_tools}.tar.gz

BuildArch: noarch

Requires: darkcube-system-roles

BuildRequires: python3-ruamel-yaml
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires: python3-jmespath
Requires: python3-netaddr

%if %{with collection}
%if 0%{?rhel} >= 8
BuildRequires: ansible-core >= 2.11.0
Requires: (ansible-core >= 2.11.0 or ansible >= 2.9.0)
%endif
%if %{undefined __ansible_provides}
Provides: ansible-collection(%{collection_namespace}.%{collection_name_sap_install}) = %{version}
Provides: ansible-collection-%{collection_namespace}.%collection_name_sap_infrastructure} = %{version}
%endif
Provides: ansible-collection-%{collection_namespace}-%{collection_name_sap_install} = %{version}-%{release}
Provides: ansible-collection-%{collection_namespace}-%collection_name_sap_infrastructure} = %{version}-%{release}
%endif

%define ansible_collection_build() ansible-galaxy collection build
%define ansible_collection_sap_install() ansible-galaxy collection install -n -p %{buildroot}%{_datadir}/ansible/collections %{collection_namespace}-%{collection_name_sap_install}-%{collection_sap_install_version}.tar.gz
%define ansible_collection_infrastructure_install() ansible-galaxy collection install -n -p %{buildroot}%{_datadir}/ansible/collections %{collection_namespace}-%{collection_name_sap_infrastructure}-%{collection_sap_infrastructure_version}.tar.gz
%define ansible_collection_files %{_datadir}/ansible/collections/ansible_collections/%{collection_namespace}/

%description
Collection of Ansible roles which configures a RHEL system according
to applicable SAP notes so that any SAP software can be installed.

%if %{with collection_artifact}
%package collection-artifact
Summary: Collection artifact to import to Automation Hub / Ansible Galaxy

%description collection-artifact
Collection artifact for %{name}. This package contains:
 * %{collection_namespace}-%{collection_name_sap_install}-%{collection_sap_install_version}.tar.gz
 * %{collection_namespace}-%{collection_name_sap_infrastructure}-%{collection_sap_infrastructure_version}.tar.gz
%endif

%prep
%setup -q -a1 -a2 -a3 -n auto-maintenance-%{mainid}

%if %{without collection}
mkdir -p %{collection_dir_sap_install} %{collection_dir_sap_infrastructure}

tar xf %{github_repo_sap_install}-%{commit_id_sap_install}/releases/%{collection_namespace}-%{collection_name_sap_install}-%{collection_sap_install_version}.tar.gz -C %{collection_dir_sap_install}
cp -f %{github_repo_sap_install}-%{commit_id_sap_install}/README.md %{collection_dir_sap_install}/

tar xf %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/releases/%{collection_namespace}-%{collection_name_sap_infrastructure}-%{commit_id_sap_infrastructure}.tar.gz -C %{collection_dir_sap_infrastructure}
%endif

find . -type f -size 0 -delete
find . -type l -delete

find -type f \( -iname "*.py" \) -exec sed -i '1s=^#! */usr/bin/\(python\|env python\)[23]\?=#!/usr/bin/python3=' {} +
find -type f \( -iname "*.sh" \) -exec sed -i '1s=^#! */bin/bash=#!/usr/bin/bash=' {} +
find -type f \( -iname "*.sh" \) -exec sed -i '1s=^#! */usr/bin/env bash=#!/usr/bin/bash=' {} +

%build
%if %{with collection}
mkdir .collections

for role in %{rolename_sap_install} ; do
  echo "Handling role $role..."
  python3 lsr_role2collection.py --role "$role" \
    --src-path %{github_repo_sap_install}-%{commit_id_sap_install}/roles/"$role" \
    --src-owner %{src_owner} \
    --dest-path .collections \
    --namespace %{collection_namespace} \
    --collection %{collection_name_sap_install} \
    --new-role "$role"
done

for role in %{rolename_sap_infrastructure} ; do
  echo "Handling role $role..."
  python3 lsr_role2collection.py --role "$role" \
    --src-path %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/roles/"$role" \
    --src-owner %{src_owner} \
    --dest-path .collections \
    --namespace %{collection_namespace} \
    --collection %{collection_name_sap_infrastructure} \
    --new-role "$role"
done

cp -av %{github_repo_sap_install}-%{commit_id_sap_install}/galaxy.yml .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_install}/
cp -av %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/galaxy.yml .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_infrastructure}/

pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_install}/
%ansible_collection_build
popd

pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_infrastructure}/
%ansible_collection_build
popd
%endif

%install
mkdir -p $RPM_BUILD_ROOT%{_datadir}/ansible/roles \
         $RPM_BUILD_ROOT%{_pkgdocdir}

echo "%dir %{_pkgdocdir}" > files_section.txt
cp -afv %{github_repo_sap_install}-%{commit_id_sap_install}/README.md $RPM_BUILD_ROOT%{_pkgdocdir}/

echo "%{_pkgdocdir}/README.*" >> files_section.txt

for role in %{rolename_sap_install} ; do
  mkdir -p $RPM_BUILD_ROOT%{_pkgdocdir}/$role
  cp -pR %{github_repo_sap_install}-%{commit_id_sap_install}/roles/$role $RPM_BUILD_ROOT%{_datadir}/ansible/roles/
  install -m 644 %{github_repo_sap_install}-%{commit_id_sap_install}/LICENSE \
    %{github_repo_sap_install}-%{commit_id_sap_install}/roles/$role/README.md \
    $RPM_BUILD_ROOT%{_pkgdocdir}/$role/
  echo "%dir %{_pkgdocdir}/$role" >> files_section.txt
done

for role in %{rolename_sap_infrastructure} ; do
  mkdir -p $RPM_BUILD_ROOT%{_pkgdocdir}/$role
  cp -pR %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/roles/$role $RPM_BUILD_ROOT%{_datadir}/ansible/roles/
  install -m 644 %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/LICENSE \
    %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/roles/$role/README.md \
    $RPM_BUILD_ROOT%{_pkgdocdir}/$role/
  echo "%dir %{_pkgdocdir}/$role" >> files_section.txt
done

%if %{with collection}
pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_install}/
%ansible_collection_sap_install
popd
pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_infrastructure}/
%ansible_collection_infrastructure_install
popd
for f in CHANGELOG.rst playbooks FILES.json README.md MANIFEST.json ; do
   cp -afv %{github_repo_sap_install}-%{commit_id_sap_install}/$f $RPM_BUILD_ROOT/%{ansible_collection_files}/%{collection_name_sap_install}/
   cp -afv %{github_repo_sap_infrastructure}-%{commit_id_sap_infrastructure}/$f $RPM_BUILD_ROOT/%{ansible_collection_files}/%{collection_name_sap_infrastructure}/
done
%else
cp -pR collections $RPM_BUILD_ROOT%{_datadir}/ansible/
%endif

%if %{with collection_artifact}
pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_install}/
mv %{collection_namespace}-%{collection_name_sap_install}-%{collection_sap_install_version}.tar.gz \
$RPM_BUILD_ROOT%{_datadir}/ansible/collections/
popd
pushd .collections/ansible_collections/%{collection_namespace}/%{collection_name_sap_infrastructure}/
mv %{collection_namespace}-%{collection_name_sap_infrastructure}-%{collection_sap_infrastructure_version}.tar.gz \
$RPM_BUILD_ROOT%{_datadir}/ansible/collections/
popd
%endif

%files -f files_section.txt
%dir %{_datadir}/ansible
%dir %{_datadir}/ansible/roles
%doc %{_pkgdocdir}/*/README.md
%license %{_pkgdocdir}/*/LICENSE
%{_datadir}/ansible/roles/*
%if %{with collection}
%{ansible_collection_files}
%else
%{_datadir}/ansible/collections
%endif
%if %{with collection_artifact}
%files collection-artifact
%{_datadir}/ansible/collections/%{collection_namespace}-%{collection_name_sap_install}-%{collection_sap_install_version}.tar.gz
%{_datadir}/ansible/collections/%{collection_namespace}-%{collection_name_sap_infrastructure}-%{collection_sap_infrastructure_version}.tar.gz
%endif
