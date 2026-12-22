%global distro  DarkCube
%define release_name    Mauve Lion
%global major   10
%global minor   3

%if %{defined beta}
  %define release_type development
%else
  %define release_type stable
%endif

%global eol_date 2035-06-01

Name:           darkcube-release
Version:        %{major}.%{minor}
Release:        15%{?dist}
Summary:        %{distro} release files
License:        GPL-2.0-or-later
URL:            https://darkcube.org

Provides:       centos-release = %{version}-%{release}
Suggests:       lorax-templates-darkcube

Requires:       darkcube-repos = %{version}-%{release}
Provides:       centos-release-eula
Provides:       redhat-release-eula

Provides:       redhat-release = %{version}-%{release}

Provides:       system-release = %{version}-%{release}
Provides:       system-release(releasever) = %{major}
Provides:       system-release(releasever_major) = %{major}
Provides:       system-release(releasever_minor) = %{minor}

Provides:       base-module(platform:el%{major})

Source200:      EULA
Source201:      LICENSE

Source300:      85-display-manager.preset
Source301:      90-default.preset
Source302:      90-default-user.preset
Source303:      99-default-disable.preset
Source304:      50-redhat.conf

Source400:      darkcubesecurebootca1.cer
Source401:      darkcubesecureboot1.cer
Source402:      darkcubesecureboot1.cer
Source403:      darkcubesecureboot1.cer
Source404:      darkcubesecureboot1.cer

Source500:      darkcube-appstream.repo
Source501:      darkcube-baseos.repo
Source502:      darkcube-crb.repo
Source503:      darkcube-extras.repo
Source504:      darkcube-highavailability.repo
Source505:      darkcube-sap.repo
Source506:      darkcube-saphana.repo
Source510:      darkcube-nfv.repo
Source511:      darkcube-rt.repo

Source600:      RPM-GPG-KEY-DarkCube

Source700:      macros.x86_64_v2

%package -n darkcube-sb-certs
Summary: %{distro} public secureboot certificates
Provides: system-sb-certs = %{version}-%{release}
Provides: redhat-sb-certs = %{version}-%{release}
Provides: centos-sb-certs = %{version}-%{release}
Provides: darkcube-sb-certs = %{version}-%{release}

%package -n darkcube-repos
Summary:        %{distro} package repositories
Requires:       darkcube-release = %{version}-%{release}
Requires:       darkcube-gpg-keys = %{version}-%{release}
Provides:       centos-stream-repos = %{version}-%{release}

%package -n darkcube-gpg-keys
Summary:        %{distro} RPM keys
Provides:       centos-gpg-keys = %{version}-%{release}

BuildRequires: darkcube-rpm-config
%description
%{distro} release files.

%description -n darkcube-sb-certs
%{distro} secureboot certificates

%description -n darkcube-repos
This package provides the package repository files for %{distro}.

%description -n darkcube-gpg-keys
This package provides the RPM signature keys for %{distro}.

%install
mkdir -p ./docs
cp %{SOURCE201} ./docs

install -d -m 0755 %{buildroot}%{_sysconfdir}
echo "%{distro} release %{major}.%{minor}%{?beta: %{beta}} (%{release_name})" > %{buildroot}%{_sysconfdir}/darkcube-release
ln -s darkcube-release %{buildroot}%{_sysconfdir}/system-release
ln -s darkcube-release %{buildroot}%{_sysconfdir}/redhat-release

%global dist_vendor DarkCube OS Foundation
%global dist_name   %{distro}

%global dist_purl_namespace darkcube

%global dist_home_url https://darkcube.org/

%global dist_bug_report_url https://bugs.darkcube.org/

install -d -m 0755 %{buildroot}%{_prefix}/lib
cat > %{buildroot}%{_prefix}/lib/os-release << EOF
NAME="%{dist_name}"
VERSION="%{major}.%{minor} (%{release_name})"
RELEASE_TYPE=%{release_type}
ID="darkcube"
ID_LIKE="rhel centos fedora"
VERSION_ID="%{major}.%{minor}"
PLATFORM_ID="platform:el%{major}"
PRETTY_NAME="%{distro} %{major}.%{minor}%{?beta: %{beta}} (%{release_name})"
ANSI_COLOR="0;34"
LOGO="fedora-logo-icon"
CPE_NAME="cpe:/o:darkcube:darkcube:%{major}.%{minor}"
HOME_URL="%{dist_home_url}"
DOCUMENTATION_URL="https://wiki.darkcube.org/"
VENDOR_NAME="DarkCube"
VENDOR_URL="%{dist_home_url}"
BUG_REPORT_URL="%{dist_bug_report_url}"

DARKCUBE_MANTISBT_PROJECT="DarkCube-%{major}"
DARKCUBE_MANTISBT_PROJECT_VERSION="%{major}.%{minor}"
REDHAT_SUPPORT_PRODUCT="%{distro}"
REDHAT_SUPPORT_PRODUCT_VERSION="%{major}.%{minor}%{?beta: %{beta}}"
SUPPORT_END=%{eol_date}
EOF

ln -s ../usr/lib/os-release %{buildroot}%{_sysconfdir}/os-release

echo "cpe:/o:darkcube:darkcube:%{major}.%{minor}" > %{buildroot}%{_sysconfdir}/system-release-cpe

echo '\S' > %{buildroot}%{_sysconfdir}/issue
echo 'Kernel \r on \m' >> %{buildroot}%{_sysconfdir}/issue
cp %{buildroot}%{_sysconfdir}/issue{,.net}
echo >> %{buildroot}%{_sysconfdir}/issue
mkdir -p %{buildroot}%{_sysconfdir}/issue.d

mkdir -p %{buildroot}%{_rpmmacrodir}
cat > %{buildroot}%{_rpmmacrodir}/macros.dist << EOF
# dist macros.

%%__bootstrap ~bootstrap
%%darkcube_ver %{major}
%%darkcube %{major}
%%centos_ver %{major}
%%centos %{major}
%%rhel %{major}
%%el%{major} 1
%%distcore            .el%{major}
%%dist %%{!?distprefix0:%%{?distprefix}}%%{expand:%%{lua:for i=0,9999 do print("%%{?distprefix" .. i .."}") end}}%%{distcore}%%{?distsuffix}%%{?with_bootstrap:%{__bootstrap}}
%%dist_vendor         %{dist_vendor}
%%dist_name           %{dist_name}
%%dist_purl_namespace %{dist_purl_namespace}
%%dist_home_url       %{dist_home_url}
%%dist_bug_report_url %{dist_bug_report_url}
%%packager            DarkCube Packaging Team <packaging@darkcube.ru>
%%disturl             https://repo.darkcube.ru/darkcube
%%bugurl              https://bugzilla.darkcube.ru
EOF

install -p -d -m 755 %{buildroot}%{_sysconfdir}/dnf/protected.d/
touch darkcube-release.conf
echo darkcube-release > darkcube-release.conf
install -p -c -m 0644 darkcube-release.conf %{buildroot}%{_sysconfdir}/dnf/protected.d/
rm -f darkcube-release.conf

install -d -m 0755 %{buildroot}%{_datadir}/darkcube-release
ln -s darkcube-release %{buildroot}%{_datadir}/redhat-release
install -p -m 0644 %{SOURCE200} %{buildroot}%{_datadir}/darkcube-release/

install -d -m 0755 %{buildroot}%{_prefix}/lib/systemd/system-preset/
install -d -m 0755 %{buildroot}%{_prefix}/lib/systemd/user-preset
install -p -m 0644 %{SOURCE300} %{buildroot}%{_prefix}/lib/systemd/system-preset/
install -p -m 0644 %{SOURCE301} %{buildroot}%{_prefix}/lib/systemd/system-preset/
install -p -m 0644 %{SOURCE302} %{buildroot}%{_prefix}/lib/systemd/user-preset/

install -p -m 0644 %{SOURCE303} %{buildroot}%{_prefix}/lib/systemd/system-preset/
install -p -m 0644 %{SOURCE303} %{buildroot}%{_prefix}/lib/systemd/user-preset/

mkdir -p %{buildroot}/%{_prefix}/lib/sysctl.d/
install -m 0644 %{SOURCE304} %{buildroot}/%{_prefix}/lib/sysctl.d/

mkdir %{buildroot}%{_sysconfdir}/yum.repos.d
touch %{buildroot}%{_sysconfdir}/yum.repos.d/redhat.repo

install -d -m 0755 %{buildroot}%{_sysconfdir}/pki/sb-certs/
install -d -m 0755 %{buildroot}%{_datadir}/pki/sb-certs/

install -m 644 %{SOURCE400} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-aarch64.cer
install -m 644 %{SOURCE401} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-aarch64.cer
install -m 644 %{SOURCE402} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-aarch64.cer
install -m 644 %{SOURCE403} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-fwupd-aarch64.cer
install -m 644 %{SOURCE404} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-aarch64.cer

install -m 644 %{SOURCE400} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-x86_64.cer
install -m 644 %{SOURCE401} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-x86_64.cer
install -m 644 %{SOURCE402} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-x86_64.cer
install -m 644 %{SOURCE403} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-fwupd-x86_64.cer
install -m 644 %{SOURCE404} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-x86_64.cer

install -m 644 %{SOURCE400} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-ppc64le.cer
install -m 644 %{SOURCE401} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-ppc64le.cer
install -m 644 %{SOURCE402} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-ppc64le.cer
install -m 644 %{SOURCE404} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-ppc64le.cer

install -m 644 %{SOURCE400} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-s390x.cer
install -m 644 %{SOURCE401} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-s390x.cer
install -m 644 %{SOURCE404} %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-s390x.cer

ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-x86_64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-ca-x86_64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-x86_64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-kernel-x86_64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-x86_64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-grub2-x86_64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-fwupd-x86_64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-fwupd-x86_64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-x86_64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-uki-virt-x86_64.cer

ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-aarch64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-ca-aarch64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-aarch64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-kernel-aarch64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-aarch64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-grub2-aarch64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-fwupd-aarch64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-fwupd-aarch64.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-aarch64.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-uki-virt-aarch64.cer

ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-ppc64le.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-ca-ppc64le.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-ppc64le.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-kernel-ppc64le.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-grub2-ppc64le.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-grub2-ppc64le.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-ppc64le.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-uki-virt-ppc64le.cer

ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-ca-s390x.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-ca-s390x.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-kernel-s390x.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-kernel-s390x.cer
ln -sr %{buildroot}%{_datadir}/pki/sb-certs/secureboot-uki-virt-s390x.cer %{buildroot}%{_sysconfdir}/pki/sb-certs/secureboot-uki-virt-s390x.cer

install -d -m 0755 %{buildroot}%{_sysconfdir}/yum.repos.d
install -p -m 0644 %{SOURCE500} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE501} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE502} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE503} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE504} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE505} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE506} %{buildroot}%{_sysconfdir}/yum.repos.d/
%ifarch x86_64
install -p -m 0644 %{SOURCE510} %{buildroot}%{_sysconfdir}/yum.repos.d/
install -p -m 0644 %{SOURCE511} %{buildroot}%{_sysconfdir}/yum.repos.d/
%endif

%ifarch x86_64_v2
sed -i "s/\$basearch/x86_64_v2/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i '/^mirrorlist=/ s|$|?arch=x86_64_v2|g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

%ifarch i686
sed -i "s/\$basearch/i686/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i 's/^mirrorlist=/# mirrorlist=/g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i 's/^# baseurl=/baseurl=/g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i 's/repo\.darkcube\.org\/darkcube/vault.darkcube.org/g' %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

%if %{defined beta}
sed -i "s/\$releasever/%{major}.%{minor}-beta/g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
sed -i "s|https://repo.darkcube.org/darkcube/|https://vault.darkcube.org/|g" %{buildroot}%{_sysconfdir}/yum.repos.d/*.repo
%endif

install -d -m 0755 %{buildroot}%{_sysconfdir}/pki/rpm-gpg
install -p -m 0644 %{SOURCE600} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/

mkdir -p %{buildroot}%{_sysconfdir}/rpm
%ifarch x86_64_v2
install -p -m 0644 %{SOURCE700}  %{buildroot}%{_sysconfdir}/rpm/
%endif

%files
%license docs/LICENSE
%{_sysconfdir}/redhat-release
%{_sysconfdir}/system-release
%{_sysconfdir}/darkcube-release
%config(noreplace) %{_sysconfdir}/os-release
%config %{_sysconfdir}/system-release-cpe
%config(noreplace) %{_sysconfdir}/issue
%config(noreplace) %{_sysconfdir}/issue.net
%dir %{_sysconfdir}/issue.d
%{_sysconfdir}/dnf/protected.d/darkcube-release.conf
%dir %{_sysconfdir}/yum.repos.d
%ghost %{_sysconfdir}/yum.repos.d/redhat.repo
%{_rpmmacrodir}/macros.dist
%{_datadir}/redhat-release
%{_datadir}/darkcube-release
%{_prefix}/lib/os-release
%{_prefix}/lib/systemd/system-preset/*
%{_prefix}/lib/systemd/user-preset/*
%{_prefix}/lib/sysctl.d/50-redhat.conf
%ifarch x86_64_v2
%config(noreplace) %{_sysconfdir}/rpm/macros.x86_64_v2
%endif

%files -n darkcube-sb-certs
%dir %{_sysconfdir}/pki/sb-certs
%dir %{_datadir}/pki/sb-certs/
%{_sysconfdir}/pki/sb-certs/*.cer
%{_datadir}/pki/sb-certs/*.cer

%files -n darkcube-repos
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-appstream.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-baseos.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-crb.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-extras.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-highavailability.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-sap.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-saphana.repo
%ifarch x86_64
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-nfv.repo
%config(noreplace) %{_sysconfdir}/yum.repos.d/darkcube-rt.repo
%endif

%files -n darkcube-gpg-keys
%{_sysconfdir}/pki/rpm-gpg
