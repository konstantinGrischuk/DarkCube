%bcond_with collection_artifact

Name: ansible-collection-darkcube-leapp
Version: 1.7.6
Release: 1%{?dist}
Summary: DarkCube Ansible collection that handles system upgrades
License: MIT
URL: https://github.com/darkcube-cop/infra.leapp

%global github_name infra.leapp

%global sourceid %%{version}
%global source_path %{github_name}-%{sourceid}
Source: %{url}/archive/%{sourceid}/%{source_path}.tar.gz

%global collection_namespace redhat
%global collection_name leapp
%global collection_version %{version}
%global collection_dest_path .collections
%global collection_build_path %{collection_dest_path}/ansible_collections/%{collection_namespace}/%{collection_name}
%global collection_build_path %{github_name}-%{sourceid}/%{collection_namespace}-%{leapp}-%{version}.tar.gz

Source1001: ansible-packaging.inc
%include %{SOURCE1001}

BuildRequires: ansible-core
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

BuildArch: noarch
Requires: ansible-core
Requires: darkcube-system-roles

%description
%{summary}.

%if %{with collection_artifact}
%package collection-artifact
Summary: Collection artifact to import to Automation Hub / Ansible Galaxy

%description collection-artifact
Collection artifact for %{name}. This package contains %{collection_namespace}-%{collection_name}-%{version}.tar.gz
%endif

%prep
%autosetup -n %{source_path} -p1

rm -f meta/collection-requirements.yml

find -type f ! -executable -name '*.py' -exec \
  sed -i -e '1{\@^#!.*@d}' '{}' +
find . -type f ! -name galaxy.yml -exec \
  sed -e "s/infra\.leapp/redhat.leapp/g" \
  -e "s/leapp_system_roles_collection: fedora.linux_system_roles/leapp_system_roles_collection: redhat.rhel_system_roles/g" \
  -e "s/default('fedora.linux_system_roles')/default('redhat.rhel_system_roles')/g" \
  -e "s/| fedora.linux_system_roles |/| redhat.rhel_system_roles |/g" \
  -i {} \;

sed -i -e 's/namespace\: infra/namespace: redhat/g' \
    -e 's/version: .*/version: %{version}/g' \
    -e 's|^homepage: .*|homepage: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/upgrading_from_rhel_8_to_rhel_9/upgrading-large-deployments-by-using-ansible-roles_upgrading-from-rhel-8-to-rhel-9|g' \
    -e 's/"fedora\.linux_system_roles": "\*"/"redhat.rhel_system_roles": "*"/g' \
    galaxy.yml

%build
%ansible_collection_build

%install
%ansible_collection_install

%if %{with collection_artifact}
mv %{collection_namespace}-%{collection_name}-%{version}.tar.gz \
   %{buildroot}%{_datadir}/ansible/collections/
%endif

format_item_for_files() {
    local item
    local files_item
    item="$1" # full path including buildroot
    files_item=${item##"%{buildroot}"} # path with cut buildroot to be added to %%files
    if [ -L "$item" ]; then
        echo "$files_item"
    elif [ -d "$item" ]; then
        if [[ "$item" == */doc* ]]; then
            echo "%doc $files_item"
        elif [ "${2:-false}" = true ]; then
            echo "%dir $files_item"
        else
            echo "$files_item"
        fi
    elif [[ "$item" == */README.md ]] || [[ "$item" == */README.html ]] || [[ "$item" == */CHANGELOG.md ]]; then
        if [[ "$item" == */private_* ]]; then
            echo "$files_item"
        else
            echo "%doc $files_item"
        fi
    elif [[ "$item" == */COPYING* ]] || [[ "$item" == */LICENSE* ]]; then
        echo "%""%""license" "$files_item"
    else
        echo "$files_item"
    fi
}

files_section=files_section.txt
rm -f $files_section
touch $files_section
find %{buildroot}%{ansible_collection_files}%{collection_name} -mindepth 1 -maxdepth 1 | \
    while read item; do
        if [[ "$item" == */roles ]]; then
            format_item_for_files "$item" true >> $files_section
            find "$item" -mindepth 1 -maxdepth 1 | while read roles_dir; do
                format_item_for_files "$roles_dir" true >> $files_section
                find "$roles_dir" -mindepth 1 -maxdepth 1 | while read roles_item; do
                    format_item_for_files "$roles_item" >> $files_section
                done
            done
        else
            format_item_for_files "$item" >> $files_section
        fi
    done

%files -f files_section.txt

%license LICENSE
%doc README.md CHANGELOG.rst

%if %{with collection_artifact}
%files collection-artifact
%{_datadir}/ansible/collections/%{collection_namespace}-%{collection_name}-%{version}.tar.gz
%endif
