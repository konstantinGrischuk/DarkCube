

%global upstream_prefix ClusterLabs-resource-agents
%global upstream_version a6ccb93a

%global saphana_hash 919eda64

%define systemd_native (%{?_unitdir:1}%{!?_unitdir:0}%{nil \
  } || %{?__transaction_systemd_inhibit:1}%{!?__transaction_systemd_inhibit:0}%{nil \
  } || %(test -f /usr/lib/os-release; test $? -ne 0; echo $?))

%bcond_with rgmanager
%bcond_without linuxha

Name:     sap-hana-ha
Summary:  Cluster resource HA for SAP HANA in System Replication
Version:  1.2.12
Release:  1%{?rcver:%{rcver}}%{?numcomm:.%{numcomm}}%{?alphatag:.%{alphatag}}%{?dirty:.%{dirty}}%{?dist}.1
License:  GPLv2+
URL:      https://github.com/SUSE/SAPHanaSR
Source0:  %{upstream_prefix}-%{upstream_version}.tar.gz
Source1:  %{name}-%{saphana_hash}.tar.gz
Source2:  create-rename-patches.sh

Patch01:  0001-feat-simplified-fencing-and-site-lookup.patch

Patch100: patterns-srHook-files.patch
Patch101: patterns-ra-files.patch
Patch102: patterns-tools-files.patch

BuildArch:  noarch

BuildRequires: make
BuildRequires: automake autoconf pkgconfig gcc
BuildRequires: libxslt glib2-devel libqb-devel
BuildRequires: systemd
BuildRequires: which
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if 0%{?fedora} || 0%{?centos} > 7 || 0%{?rhel} > 7 || 0%{?suse_version}
BuildRequires: python3-devel
%else
BuildRequires: python-devel
%endif

%if 0%{?fedora} || 0%{?centos} || 0%{?rhel}
BuildRequires: docbook-style-xsl docbook-dtds
%if 0%{?rhel} == 0
BuildRequires: libnet-devel
%endif
%endif

%if 0%{?suse_version}
BuildRequires:  libnet-devel
%if 0%{?suse_version} > 1500
BuildRequires:  cluster-glue-devel
%else
BuildRequires:  libglue-devel
%endif
BuildRequires:  libxslt docbook_4 docbook-xsl-stylesheets
%endif

Requires: resource-agents >= 4.8.0

Requires:   resource-agents >= 4.8.0
Conflicts:  resource-agents-sap-hana
Conflicts:  resource-agents-sap-hana-scaleout

Requires: /bin/bash /usr/bin/grep /bin/sed /bin/gawk
Requires: python3

%description
The SAP HANA resource agents and hook scripts interface with Pacemaker
to allow SAP HANA scale-up and scale-out instances to be managed in a cluster
environment.

%prep
%setup -q -n %{upstream_prefix}-%{upstream_version}
%setup -q -T -D -a 1 -n %{upstream_prefix}-%{upstream_version}

mv %{name}-%{saphana_hash} %{name}
cd %{name}

%autopatch -p1

grep -r \
  -e "\"provider_company\": \"SUSE\"" \
  -e "susChkSrv" \
  -e "suschksrv" \
  -e "susTkOver" \
  -e "sustkover" \
  -e "susHanaSR" \
  -e "sushanasr" \
  -e "SAPHanaSR-angi" \
  -e "suse_SAPHanaFilesystem" \
  tools/ srHook/ ra/ && {
    echo -e "\v>>> CHECK FAILED: Patterns found after patching. Fix the patches.\v"
    exit 1
  } || echo "CHECK PASSED: No unpatched patterns found"

cd ..

cp %{name}/ra/SAP* heartbeat
cp %{name}/ra/sap* heartbeat

sed -i -e 's#/usr/lib/%{name}/#${OCF_FUNCTIONS_DIR}/#g' heartbeat/SAPHana*

sed -i -e 's/\(\t\tSAPInstance\t\t\\\)/\1\n\t\t\tSAPHanaController\t\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\tSAPInstance\t\t\\\)/\1\n\t\t\tSAPHanaFilesystem\t\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\tSAPInstance\t\t\\\)/\1\n\t\t\tSAPHanaTopology\t\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\t\t  sapdb.sh\t\t\\\)/\1\n\t\t\t  saphana-common-lib\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\t\t  sapdb.sh\t\t\\\)/\1\n\t\t\t  saphana-controller-common-lib\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\t\t  sapdb.sh\t\t\\\)/\1\n\t\t\t  saphana-controller-lib\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\t\t  sapdb.sh\t\t\\\)/\1\n\t\t\t  saphana-filesystem-lib\t\\/' heartbeat/Makefile.am
sed -i -e 's/\(\t\t\t  sapdb.sh\t\t\\\)/\1\n\t\t\t  saphana-topology-lib\t\\/' heartbeat/Makefile.am

sed -i -e 's/\( \{26\}ocf_heartbeat_SAPInstance.7 \\\)/\1\n'\
'                          ocf_heartbeat_SAPHanaController.7 \\/' doc/man/Makefile.am
sed -i -e 's/\( \{26\}ocf_heartbeat_SAPInstance.7 \\\)/\1\n'\
'                          ocf_heartbeat_SAPHanaFilesystem.7 \\/' doc/man/Makefile.am
sed -i -e 's/\( \{26\}ocf_heartbeat_SAPInstance.7 \\\)/\1\n'\
'                          ocf_heartbeat_SAPHanaTopology.7 \\/' doc/man/Makefile.am

%build
if [ ! -f configure ]; then
  ./autogen.sh
fi

%if 0%{?fedora} >= 11 || 0%{?centos} > 5 || 0%{?rhel} > 5
CFLAGS="$(echo '%{optflags}')"
%global conf_opt_fatal "--enable-fatal-warnings=no"
%else
CFLAGS="${CFLAGS} ${RPM_OPT_FLAGS}"
%global conf_opt_fatal "--enable-fatal-warnings=yes"
%endif

%if %{with rgmanager}
%global rasset rgmanager
%endif
%if %{with linuxha}
%global rasset linux-ha
%endif
%if %{with rgmanager} && %{with linuxha}
%global rasset all
%endif

export CFLAGS

%configure \
%if 0%{?fedora} || 0%{?centos} > 7 || 0%{?rhel} > 7 || 0%{?suse_version}
  PYTHON="%{__python3}" \
%endif
  %{conf_opt_fatal} \
%if %{defined _unitdir}
    --with-systemdsystemunitdir=%{_unitdir} \
%endif
%if %{defined _tmpfilesdir}
    --with-systemdtmpfilesdir=%{_tmpfilesdir} \
    --with-rsctmpdir=/run/resource-agents \
%endif
  --with-pkg-name=resource-agents \
  --with-ras-set=%{rasset}

make %{_smp_mflags}

%install
rm -rf %{buildroot}
make install DESTDIR=%{buildroot}

find %{buildroot}/usr/lib/ocf ! -type d -exec rm {} \;
find %{buildroot}%{_mandir} -type f ! -iname "*SAP*" -exec rm {} \;

mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/%{name}/samples
mkdir -p %{buildroot}%{_usr}/lib/%{name}
mkdir -p %{buildroot}%{_usr}/lib/ocf/resource.d/heartbeat

install -m 0755 %{name}/ra/SAPHana* %{buildroot}%{_usr}/lib/ocf/resource.d/heartbeat
install -m 0644 %{name}/ra/saphana-*-lib %{buildroot}%{_usr}/lib/%{name}

install -m 0644 %{name}/srHook/susHanaSR.py %{buildroot}%{_datadir}/%{name}/HanaSR.py
install -m 0644 %{name}/srHook/susChkSrv.py %{buildroot}%{_datadir}/%{name}/ChkSrv.py

install -m 0444 %{name}/srHook/global.ini_susHanaSR %{buildroot}/%{_datadir}/%{name}/samples/global.ini_HanaSR
install -m 0444 %{name}/srHook/global.ini_susChkSrv %{buildroot}/%{_datadir}/%{name}/samples/global.ini_ChkSrv

install -m 0755 %{name}/alert/SAPHanaSR-alert-fencing %{buildroot}%{_bindir}
install -m 0755 %{name}/tools/SAPHanaSR-hookHelper %{buildroot}%{_bindir}
install -m 0755 %{name}/tools/SAPHanaSR-showAttr %{buildroot}%{_bindir}
install -m 0644 %{name}/tools/saphana_sr_tools.py %{buildroot}%{_usr}/lib/%{name}

rm -rf %{buildroot}/usr/share/doc/resource-agents

%files
%defattr(-,root,root)
%license %{name}/LICENSE
%dir %{_datadir}/%{name}
%dir %{_usr}/lib/%{name}
%{_bindir}/*
%{_datadir}/%{name}/*
%{_mandir}/man7/*SAPHana*
%{_usr}/lib/ocf/resource.d/heartbeat/SAPHana*
%{_usr}/lib/%{name}/*

%exclude /etc
%exclude /usr/include
%exclude %{_usr}/lib/debug
%exclude %{_usr}/lib/tmpfiles.d
%exclude /usr/libexec/heartbeat
%exclude /usr/lib/systemd
%exclude /usr/sbin/ldirectord
%exclude /usr/sbin/ocf*
%exclude /usr/share/man/man7/*SAPDatabase*
%exclude /usr/share/man/man7/*SAPInstance*
%exclude /usr/share/resource-agents
%exclude /usr/share/pkgconfig/resource-agents.pc
%exclude /usr/src
