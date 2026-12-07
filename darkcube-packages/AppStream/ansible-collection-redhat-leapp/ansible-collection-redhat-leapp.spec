%bcond_with collection_artifact

Name: ansible-collection-redhat-leapp
Version: 1.7.6
Release: 1%{?dist}
Summary: redhat.leapp Ansible collection that handles RHEL upgrades
License: MIT
URL: https://github.com/redhat-cop/infra.leapp

%global github_name infra.leapp

# Use either hash or tag for sourceid
%global sourceid %%{version}
# %%global sourceid 7e8e6170e458b875dc569b418b9982b8f11c8119
%global source_path %{github_name}-%{sourceid}
Source: %{url}/archive/%{sourceid}/%{source_path}.tar.gz

%global collection_namespace redhat
%global collection_name leapp
%global collection_version %{version}
%global collection_dest_path .collections
%global collection_build_path %{collection_dest_path}/ansible_collections/%{collection_namespace}/%{collection_name}
%global collection_build_path %{github_name}-%{sourceid}/%{collection_namespace}-%{leapp}-%{version}.tar.gz

# Helper macros because ansible-packaging is not available in RHEL buildroot
Source1001: ansible-packaging.inc
%include %{SOURCE1001}

BuildRequires: ansible-core
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

BuildArch: noarch
Requires: ansible-core
Requires: rhel-system-roles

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

# The collection-requirements.yml file is only used upstream. Ansible does not know about or use it - it might be
# confusing for downstream users, so it should be removed.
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
# Copy collection artifact to /usr/share/ansible/collections/
mv %{collection_namespace}-%{collection_name}-%{version}.tar.gz \
   %{buildroot}%{_datadir}/ansible/collections/
%endif

# Generate the %%files section in files_section.txt
# Bulk files inclusion is not possible because roles store doc and licence
# files together with other files
format_item_for_files() {
    # $1 is directory or file name in buildroot
    # $2 - if true, and item is a directory, use %%dir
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
            # mark as regular file, not %%doc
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
# Dynamically generate files section entries for %%{ansible_collection_files}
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

%changelog
* Tue Aug 04 2026 Peter Mocary <pmocary@redhat.com> - 1.7.6-1
- Resolves: RHEL-192801 - Rebase ansible-collection-redhat-leapp to v1.7.6
- Resolves: RHEL-224329 - Prevent shell injection and suppress credential logging
- Resolves: RHEL-170973 - Do not report SUCCESS when Leapp exited unexpectedly with an error
- Resolves: RHEL-224319 - Introduce leapp_secure_logging variable
- Resolves: RHEL-222636 - CVE-2026-68563 ansible-collection-redhat-leapp: Information disclosure of PostgreSQL data via insecure backup permissions
- Resolves: RHEL-222632 - CVE-2026-68562 ansible-collection-redhat-leapp: Information disclosure via Leapp report tampering

* Fri Jul 10 2026 Sergei Petrosian <spetrosi@redhat.com> - 1.7.5-1
- Resolves: RHEL-192801 - Rebase ansible-collection-redhat-leapp to 1.7.5
- Resolves: RHEL-194092 - Reflect changes in leapp report keys in the infra.leapp mappings for remediations

* Mon Mar 09 2026 Sergei Petrosian <spetrosi@redhat.com> - 1.7.4-1
- Update to latest upstream version 1.7.4
- Resolves: RHEL-153382 : Fix the role failing on steps that copy logs to the controller EL10

* Tue Feb 24 2026 Sergei Petrosian <spetrosi@redhat.com> - 1.7.1-2
- Fix spec file to require rhel-system-roles package
- Resolves: RHEL-141757 : [RFE] Add ansible-collection-redhat-leapp to RHEL10

* Mon Feb 23 2026 Sergei Petrosian <spetrosi@redhat.com> - 1.7.1-1
- Update to latest upstream version via commit hash
- Resolves: RHEL-141757 : [RFE] Add ansible-collection-redhat-leapp to RHEL10

* Fri Feb 13 2026 Sergei Petrosian <spetrosi@redhat.com> - 1.7.0-1
- Replace upstream value of leapp_system_roles_collection with downstream redhat.rhel_system_roles.
- Resolves: RHEL-141757 : [RFE] Add ansible-collection-redhat-leapp to RHEL10

* Fri Dec 5 2025 Sergei Petrosian <spetrosi@redhat.com> - 0.0.1-2
- Bump version to get automation to do builds and create an erratum
- Resolves: RHEL-141757 : [RFE] Add ansible-collection-redhat-leapp to RHEL10

* Fri Dec 5 2025 Sergei Petrosian <spetrosi@redhat.com> - 0.0.1-1
- Initialize the package
- Resolves: RHEL-141757 : [RFE] Add ansible-collection-redhat-leapp to RHEL10
