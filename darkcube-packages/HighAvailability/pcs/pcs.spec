Name: pcs
Version: 0.12.3
Release: 2%{?dist}
License: GPL-2.0-only AND MIT AND BSD-3-Clause AND (BSD-2-Clause OR Ruby) AND (BSD-2-Clause OR GPL-2.0-or-later) AND (curl OR LGPL-2.1-or-later)
URL: https://github.com/ClusterLabs/pcs
Summary: Pacemaker/Corosync Configuration System
ExclusiveArch: x86_64 s390x ppc64le aarch64 riscv64

%global clean_version %(echo %{version} | sed 's/~//')

%global esbuild_version 0.25.12
%global version_or_commit %{clean_version}
%if 0%{?branch_or_commit:1}
  %global version_or_commit %{branch_or_commit}
  %global tarball_version %{clean_version}+%(echo %{branch_or_commit} | head -c 8)
%endif
%global pcs_source_name %{name}-%{version_or_commit}

%global ui_version 0.1.25
%global ui_modules_version 0.1.25
%global ui_version_or_commit %{ui_version}
%if 0%{?ui_branch_or_commit:1}
  %global ui_version_or_commit %{ui_branch_or_commit}
  %global ui_tarball_version %{ui_version}-%(echo %{ui_branch_or_commit} | head -c 8)
%endif
%global ui_src_name pcs-web-ui-%{ui_version_or_commit}

%global dacite_version  1.9.2
%global pyagentx_version   0.4.pcs.2

%global pycurl_version  7.45.6
%global libcurl_sed '/^#define LIBCURL_VERSION "/!d;s/"[^"]*$//;s/.*"//;s/-.*$//;q'
%global curlver_h /usr/include/curl/curlver.h
%global libcurl_ver %(sed %{libcurl_sed} %{curlver_h} 2>/dev/null || echo 0)

%global version_rubygem_backports  3.25.3
%global version_rubygem_base64 0.2.0
%global version_rubygem_childprocess  5.1.0
%global version_rubygem_ethon  0.18.0
%global version_rubygem_ffi  1.17.2
%global version_rubygem_mustermann  3.1.1
%global version_rubygem_nio4r 2.7.5
%global version_rubygem_puma 8.0.1
%global version_rubygem_rack 3.2.6
%global version_rubygem_rack_protection 4.2.1
%global version_rubygem_rack_session 2.1.2
%global version_rubygem_rack_test  2.2.0
%global version_rubygem_rackup 2.3.1
%global version_rubygem_sinatra  4.2.1
%global version_rubygem_tilt  2.7.0

%global required_pacemaker_version 3.0.0

%global pcs_bundled_dir pcs_bundled
%global pcsd_public_dir pcsd/public

%global rubygem_bundle_dir pcsd/vendor/bundle
%global rubygem_cache_dir %{rubygem_bundle_dir}/cache

%global cockpit_dir %{_datadir}/cockpit/
%global metainfo_dir %{_datadir}/metainfo
%global ui_metainfo_name org.clusterlabs.cockpit_pcs_web_ui.metainfo.xml
%global ui_metainfo %{metainfo_dir}/%{ui_metainfo_name}

%global pkg_pcs_snmp  pcs-snmp
%global pkg_cockpit_ha_cluster cockpit-ha-cluster

%if "%{clean_version}" == "%{version_or_commit}"
  %global v_prefix v
%endif

Source0: %{url}/archive/%{?v_prefix}%{version_or_commit}/%{pcs_source_name}.tar.gz

Source21: https://github.com/konradhalas/dacite/archive/v%{dacite_version}/dacite-%{dacite_version}.tar.gz
Source22: https://github.com/ondrejmular/pyagentx/archive/v%{pyagentx_version}/pyagentx-%{pyagentx_version}.tar.gz
Source23: https://pypi.python.org/packages/source/p/pycurl/pycurl-%{pycurl_version}.tar.gz

Source61: https://rubygems.org/downloads/backports-%{version_rubygem_backports}.gem
Source62: https://rubygems.org/downloads/base64-%{version_rubygem_base64}.gem
Source63: https://rubygems.org/downloads/childprocess-%{version_rubygem_childprocess}.gem
Source64: https://rubygems.org/downloads/ethon-%{version_rubygem_ethon}.gem
Source65: https://rubygems.org/downloads/ffi-%{version_rubygem_ffi}.gem
Source66: https://rubygems.org/downloads/mustermann-%{version_rubygem_mustermann}.gem
Source67: https://rubygems.org/downloads/nio4r-%{version_rubygem_nio4r}.gem
Source68: https://rubygems.org/downloads/puma-%{version_rubygem_puma}.gem
Source69: https://rubygems.org/downloads/rack-%{version_rubygem_rack}.gem
Source70: https://rubygems.org/downloads/rack-protection-%{version_rubygem_rack_protection}.gem
Source71: https://rubygems.org/downloads/rack-session-%{version_rubygem_rack_session}.gem
Source72: https://rubygems.org/downloads/rack-test-%{version_rubygem_rack_test}.gem
Source73: https://rubygems.org/downloads/rackup-%{version_rubygem_rackup}.gem
Source75: https://rubygems.org/downloads/sinatra-%{version_rubygem_sinatra}.gem
Source76: https://rubygems.org/downloads/tilt-%{version_rubygem_tilt}.gem

Source100: https://github.com/ClusterLabs/pcs-web-ui/archive/%{ui_version_or_commit}/%{ui_src_name}.tar.gz
Source101: https://github.com/ClusterLabs/pcs-web-ui/releases/download/%{ui_version_or_commit}/pcs-web-ui-node-modules-%{ui_modules_version}.tar.xz
Source102: https://registry.npmjs.org/@esbuild/linux-riscv64/-/linux-riscv64-%{esbuild_version}.tgz

Patch1: do-not-support-cluster-setup-with-udp-u-transport.patch
Patch2: show-info-page-instead-of-webui.patch
Patch3: darkcube-214140-01-fix-pcs-stonith-update-scsi-devices-command.patch

BuildRequires: git-core
BuildRequires: autoconf
BuildRequires: automake
BuildRequires: make
BuildRequires: coreutils
BuildRequires: findutils
BuildRequires: python3 >= 3.12
BuildRequires: python3-cryptography
BuildRequires: python3-dateutil >= 2.7.0
BuildRequires: python3-devel
BuildRequires: python3-lxml
BuildRequires: python3-pip
BuildRequires: python3-pyparsing
BuildRequires: python3-setuptools
BuildRequires: python3-tornado
BuildRequires: (python3-wheel if python3-setuptools < 71)
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: libffi-devel
BuildRequires: libcurl-devel
BuildRequires: openssl-devel
BuildRequires: ruby >= 2.5.0
BuildRequires: ruby-devel
BuildRequires: rubygems
BuildRequires: rubygem(bundler)
BuildRequires: rubygem(json)
BuildRequires: rubygem(logger)
BuildRequires: rubygem(rexml)
BuildRequires: rubygem(test-unit)
BuildRequires: diffstat
BuildRequires: systemd
BuildRequires: pam
BuildRequires: nss-tools
BuildRequires: pkgconfig

BuildRequires: corosync-devel >= 3.0
BuildRequires: pacemaker-libs-devel >= %{required_pacemaker_version}
BuildRequires: corosync-qdevice-devel
BuildRequires: pkgconfig(booth)
BuildRequires: pkgconfig(sbd)

BuildRequires: libappstream-glib

Requires: python3-cryptography
Requires: python3-dateutil >= 2.7.0
Requires: python3-lxml
Requires: python3-pyparsing
Requires: python3-tornado
Requires: ruby >= 3.3.0
Requires: rubygems
Requires: rubygem(json)
Requires: rubygem(logger)
Requires: rubygem(rexml)
Requires: libcurl%{?_isa} >= %{libcurl_ver}~
Requires: psmisc
Requires: pcmk-cluster-manager >= %{required_pacemaker_version}
Suggests: pacemaker
Requires: (corosync >= 3.0 if pacemaker)
Requires: (libknet1-plugins-all if corosync)
Requires: pacemaker-cli >= %{required_pacemaker_version}
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
Requires: pam
Requires: logrotate
Requires: nss-tools

Provides: bundled(python3-dacite) = %{dacite_version}
Provides: bundled(python3-pycurl) = %{pycurl_version}

Provides: bundled(rubygem-backports) = %{version_rubygem_backports}
Provides: bundled(rubygem-base64) = %{version_rubygem_base64}
Provides: bundled(rubygem-childprocess) = %{version_rubygem_childprocess}
Provides: bundled(rubygem-ethon) = %{version_rubygem_ethon}
Provides: bundled(rubygem-ffi) = %{version_rubygem_ffi}
Provides: bundled(rubygem-mustermann) = %{version_rubygem_mustermann}
Provides: bundled(rubygem-nio4r) = %{version_rubygem_nio4r}
Provides: bundled(rubygem-puma) = %{version_rubygem_puma}
Provides: bundled(rubygem-rack) = %{version_rubygem_rack}
Provides: bundled(rubygem-rack-protection) = %{version_rubygem_rack_protection}
Provides: bundled(rubygem-rack-session) = %{version_rubygem_rack_session}
Provides: bundled(rubygem-rack-test) = %{version_rubygem_rack_test}
Provides: bundled(rubygem-rackup) = %{version_rubygem_rackup}
Provides: bundled(rubygem-sinatra) = %{version_rubygem_sinatra}
Provides: bundled(rubygem-tilt) = %{version_rubygem_tilt}

%package -n %{pkg_pcs_snmp}
Summary: Pacemaker cluster SNMP agent
License: GPL-2.0-only AND BSD-2-Clause
URL: https://github.com/ClusterLabs/pcs

BuildRequires: tar

Requires: pcs = %{version}-%{release}
Requires: pacemaker
Requires: net-snmp

Provides: bundled(python3-pyagentx) = %{pyagentx_version}

%package -n %{pkg_cockpit_ha_cluster}
Summary: Cockpit application for managing Pacemaker based clusters
License: GPL-2.0-only AND CC0-1.0
URL: https://github.com/ClusterLabs/pcs-web-ui
BuildArch: noarch

BuildRequires: make
BuildRequires: nodejs-npm
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: pcs = %{version}-%{release}
Requires: cockpit-bridge

Provides: bundled(pcs-web-ui) = %{!?ui_tarball_version:%{ui_version}}%{?ui_tarball_version}

%description
pcs is a corosync and pacemaker configuration tool.  It permits users to
easily view, modify and create pacemaker based clusters.

%description -n %{pkg_pcs_snmp}
SNMP agent that provides information about pacemaker cluster to the master agent
(snmpd).

%description -n %{pkg_cockpit_ha_cluster}
RHEL web console add-on for managing Pacemaker based clusters. Uses
Pacemaker/Corosync Configuration System (pcs) in the background.

%prep

update_times(){

  file_list=("$@")
  reference_file=${file_list[0]}
  unset file_list[0]

  for fname in ${file_list[@]}; do
    test -e $fname && touch -r $reference_file $fname
  done
}

update_times_patch(){

  patch_file_name=$1

  update_times ${patch_file_name} `diffstat -p1 -l ${patch_file_name}`
}

%autosetup -T -b 100 -a 101 -N -n %{ui_src_name}
%autopatch -p1 -m 201

%ifarch riscv64
_esbuild_dir=packages/app/node_modules/@esbuild/linux-riscv64
mkdir -p ${_esbuild_dir}
tar xzf %{SOURCE102} -C ${_esbuild_dir} --strip-components=1
%endif

%autosetup -S git -n %{pcs_source_name} -N
%autopatch -p1 -M 200
update_times_patch %{PATCH1}
update_times_patch %{PATCH2}
update_times_patch %{PATCH3}

%if 0%{?tarball_version:1}
  echo %{tarball_version} > %{_builddir}/%{pcs_source_name}/.tarball-version
%endif

%if 0%{?ui_tarball_version:1}
  echo %{ui_tarball_version} > %{_builddir}/%{ui_src_name}/.tarball-version
%endif

mkdir -p %{rubygem_cache_dir}
cp -f %SOURCE61 %{rubygem_cache_dir}
cp -f %SOURCE62 %{rubygem_cache_dir}
cp -f %SOURCE63 %{rubygem_cache_dir}
cp -f %SOURCE64 %{rubygem_cache_dir}
cp -f %SOURCE65 %{rubygem_cache_dir}
cp -f %SOURCE66 %{rubygem_cache_dir}
cp -f %SOURCE67 %{rubygem_cache_dir}
cp -f %SOURCE68 %{rubygem_cache_dir}
cp -f %SOURCE69 %{rubygem_cache_dir}
cp -f %SOURCE70 %{rubygem_cache_dir}
cp -f %SOURCE71 %{rubygem_cache_dir}
cp -f %SOURCE72 %{rubygem_cache_dir}
cp -f %SOURCE73 %{rubygem_cache_dir}
cp -f %SOURCE75 %{rubygem_cache_dir}
cp -f %SOURCE76 %{rubygem_cache_dir}

mkdir -p %{pcs_bundled_dir}/src
cp -f %SOURCE21 rpm/
cp -f %SOURCE22 rpm/
cp -f %SOURCE23 rpm/

%build
%define debug_package %{nil}

./autogen.sh
%{configure} --enable-local-build --enable-use-local-cache-only \
  --enable-individual-bundling --enable-booth-enable-authfile-unset \
  --with-pcsd-default-cipherlist='PROFILE=SYSTEM' \
  PYTHON=%{__python3} ruby_CFLAGS="%{optflags}" ruby_LIBS="%{build_ldflags}"
make all

cd ../%{ui_src_name}
./autogen.sh
%{configure} \
  --disable-standalone \
  --with-cockpit-dir=%{cockpit_dir} \
  --with-metainfo-dir=%{metainfo_dir}
make all

%install
rm -rf %{buildroot}
pwd

cd ../%{ui_src_name}
%make_install

mkdir -p %{buildroot}/%{_defaultlicensedir}/%{pkg_cockpit_ha_cluster}
mv COPYING %{buildroot}/%{_defaultlicensedir}/%{pkg_cockpit_ha_cluster}/COPYING_WUI.md

mkdir -p %{buildroot}/%{_docdir}/%{pkg_cockpit_ha_cluster}
mv CHANGELOG.md %{buildroot}/%{_docdir}/%{pkg_cockpit_ha_cluster}/CHANGELOG_WUI.md
mv README.md %{buildroot}/%{_docdir}/%{pkg_cockpit_ha_cluster}/README_WUI.md

cd ../%{pcs_source_name}
%make_install
chmod --recursive g-w,o-w %{buildroot}%{_libdir}/%{rubygem_bundle_dir}

mv %{rubygem_bundle_dir}/gems/backports-%{version_rubygem_backports}/LICENSE.txt backports_LICENSE.txt
mv %{rubygem_bundle_dir}/gems/base64-%{version_rubygem_base64}/LICENSE.txt base64_LICENSE.txt
mv %{rubygem_bundle_dir}/gems/childprocess-%{version_rubygem_childprocess}/LICENSE childprocess_LICENSE
mv %{rubygem_bundle_dir}/gems/ethon-%{version_rubygem_ethon}/LICENSE ethon_LICENSE
mv %{rubygem_bundle_dir}/gems/ffi-%{version_rubygem_ffi}/COPYING ffi_COPYING
mv %{rubygem_bundle_dir}/gems/ffi-%{version_rubygem_ffi}/LICENSE ffi_LICENSE
mv %{rubygem_bundle_dir}/gems/ffi-%{version_rubygem_ffi}/LICENSE.SPECS ffi_LICENSE.SPECS
mv %{rubygem_bundle_dir}/gems/mustermann-%{version_rubygem_mustermann}/LICENSE mustermann_LICENSE
mv %{rubygem_bundle_dir}/gems/nio4r-%{version_rubygem_nio4r}/license.md nio4r_license.md
mv %{rubygem_bundle_dir}/gems/nio4r-%{version_rubygem_nio4r}/ext/libev/LICENSE nio4r_libev_LICENSE
mv %{rubygem_bundle_dir}/gems/puma-%{version_rubygem_puma}/LICENSE puma_LICENSE
mv %{rubygem_bundle_dir}/gems/rack-%{version_rubygem_rack}/MIT-LICENSE rack_MIT-LICENSE
mv %{rubygem_bundle_dir}/gems/rack-protection-%{version_rubygem_rack_protection}/License rack-protection_License
mv %{rubygem_bundle_dir}/gems/rack-session-%{version_rubygem_rack_session}/license.md rack-session_license.md
mv %{rubygem_bundle_dir}/gems/rack-test-%{version_rubygem_rack_test}/MIT-LICENSE.txt rack-test_MIT-LICENSE.txt
mv %{rubygem_bundle_dir}/gems/rackup-%{version_rubygem_rackup}/license.md rackup_license.md
mv %{rubygem_bundle_dir}/gems/sinatra-%{version_rubygem_sinatra}/LICENSE sinatra_LICENSE
mv %{rubygem_bundle_dir}/gems/tilt-%{version_rubygem_tilt}/COPYING tilt_COPYING

cp %{pcs_bundled_dir}/src/dacite-*/LICENSE dacite_LICENSE
cp %{pcs_bundled_dir}/src/dacite-*/README.md dacite_README.md

cp %{pcs_bundled_dir}/src/pyagentx-*/LICENSE.txt pyagentx_LICENSE.txt
cp %{pcs_bundled_dir}/src/pyagentx-*/CONTRIBUTORS.txt pyagentx_CONTRIBUTORS.txt
cp %{pcs_bundled_dir}/src/pyagentx-*/README.md pyagentx_README.md

cp %{pcs_bundled_dir}/src/pycurl-*/COPYING-LGPL pycurl_COPYING-LGPL
cp %{pcs_bundled_dir}/src/pycurl-*/COPYING-MIT pycurl_COPYING-MIT
cp %{pcs_bundled_dir}/src/pycurl-*/README.rst pycurl_README.rst

find-debuginfo -j2 -m -i -S debugsourcefiles.list
rm -rf %{buildroot}%{_libdir}/debug
rm -rf %{buildroot}/usr/lib/debug
rm -rf %{buildroot}%{_prefix}/src/debug

rm -rf %{buildroot}%{_libdir}/%{rubygem_bundle_dir}/gems/ffi-%{version_rubygem_ffi}/ext
rm -rf %{buildroot}%{_libdir}/%{rubygem_bundle_dir}/gems/nio4r-%{version_rubygem_nio4r}/ext
rm -rf %{buildroot}%{_libdir}/%{rubygem_bundle_dir}/gems/puma-%{version_rubygem_puma}/ext

rm -rf %{buildroot}%{_libdir}/%{rubygem_bundle_dir}/gems/sinatra-%{version_rubygem_sinatra}/examples

rm -rf %{buildroot}%{_libdir}/%{rubygem_bundle_dir}/gems/puma-%{version_rubygem_puma}/docs/jungle/rc.d

rm -fv %{buildroot}/%{_libdir}/pcsd/vendor/bundle/gems/puma-*/bin/puma
rm -fv %{buildroot}/%{_libdir}/pcsd/vendor/bundle/gems/puma-*/bin/pumactl
rm -fv %{buildroot}/%{_libdir}/pcsd/vendor/bundle/gems/rackup-*/bin/rackup
rm -fv %{buildroot}/%{_libdir}/pcsd/vendor/bundle/gems/tilt-*/bin/tilt

%check
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/%{ui_metainfo_name}

export PYTHONCOERCECLOCALE=0

run_all_tests(){

  %{__python3} pcs_test/suite --tier0 -v --vanilla --all-but \
  pcs_test.tier0.daemon.app.test_app_remote.SyncConfigMutualExclusive.test_get_not_locked \
  pcs_test.tier0.daemon.app.test_app_remote.SyncConfigMutualExclusive.test_post_not_locked \

  test_result_python=$?

  GEM_HOME=%{buildroot}%{_libdir}/%{rubygem_bundle_dir} ruby \
    -I%{buildroot}%{_libdir}/pcsd \
    -Ipcsd/test \
    pcsd/test/test_all_suite.rb
  test_result_ruby=$?

  if [ $test_result_python -ne 0 ]; then
    return $test_result_python
  fi
  return $test_result_ruby
}

run_all_tests

%posttrans
%{_bindir}/systemctl daemon-reload
%{_bindir}/systemctl try-restart pcsd.service

%post
%systemd_post pcsd.service
%systemd_post pcsd-ruby.service

%post -n %{pkg_pcs_snmp}
%systemd_post pcs_snmp_agent.service

%preun
%systemd_preun pcsd.service
%systemd_preun pcsd-ruby.service

%preun -n %{pkg_pcs_snmp}
%systemd_preun pcs_snmp_agent.service

%postun
%systemd_postun_with_restart pcsd.service
%systemd_postun_with_restart pcsd-ruby.service

%postun -n %{pkg_pcs_snmp}
%systemd_postun_with_restart pcs_snmp_agent.service

%files
%doc CHANGELOG.md
%doc README.md
%doc dacite_README.md
%doc pycurl_README.rst
%license COPYING
%license dacite_LICENSE
%license pycurl_COPYING-LGPL
%license pycurl_COPYING-MIT
%license backports_LICENSE.txt
%license base64_LICENSE.txt
%license childprocess_LICENSE
%license ethon_LICENSE
%license ffi_COPYING
%license ffi_LICENSE
%license ffi_LICENSE.SPECS
%license mustermann_LICENSE
%license nio4r_license.md
%license nio4r_libev_LICENSE
%license puma_LICENSE
%license rack_MIT-LICENSE
%license rack-protection_License
%license rack-session_license.md
%license rack-test_MIT-LICENSE.txt
%license rackup_license.md
%license sinatra_LICENSE
%license tilt_COPYING
%{python3_sitelib}/*
%{_sbindir}/pcs
%{_sbindir}/pcsd
%{_libdir}/pcs/*
%{_libdir}/pkgconfig/pcs.pc
%{_libdir}/pcsd/*
%{_unitdir}/pcsd.service
%{_unitdir}/pcsd-ruby.service
%{_datadir}/bash-completion/completions/pcs
%ghost %attr(0700,root,root) %{_sharedstatedir}/pcsd
%ghost %attr(0700,root,root) %{_var}/log/pcsd
%config(noreplace) %{_sysconfdir}/pam.d/pcsd
%config(noreplace) %{_sysconfdir}/logrotate.d/pcsd
%config(noreplace) %{_sysconfdir}/sysconfig/pcsd
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/cfgsync_ctl
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/known-hosts
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/pcsd.cookiesecret
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/pcsd.crt
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/pcsd.key
%ghost %config(noreplace) %attr(0644,root,root) %{_sharedstatedir}/pcsd/pcs_settings.conf
%ghost %config(noreplace) %attr(0600,root,root) %{_sharedstatedir}/pcsd/pcs_users.conf
%{_mandir}/man8/pcs.*
%{_mandir}/man8/pcsd.*
%exclude %{_libdir}/pcs/pcs_snmp_agent
%exclude %{_libdir}/pcs/%{pcs_bundled_dir}/packages/pyagentx*
%exclude %{_datadir}/cockpit
%exclude %{ui_metainfo}

%files -n %{pkg_pcs_snmp}
%{_libdir}/pcs/pcs_snmp_agent
%{_libdir}/pcs/%{pcs_bundled_dir}/packages/pyagentx*
%{_unitdir}/pcs_snmp_agent.service
%{_datadir}/snmp/mibs/PCMK-PCS*-MIB.txt
%{_mandir}/man8/pcs_snmp_agent.*
%config(noreplace) %{_sysconfdir}/sysconfig/pcs_snmp_agent
%doc CHANGELOG.md
%doc pyagentx_CONTRIBUTORS.txt
%doc pyagentx_README.md
%license COPYING
%license pyagentx_LICENSE.txt

%files -n %{pkg_cockpit_ha_cluster}
%doc %{_docdir}/%{pkg_cockpit_ha_cluster}/CHANGELOG_WUI.md
%doc %{_docdir}/%{pkg_cockpit_ha_cluster}/README_WUI.md
%license %{_defaultlicensedir}/%{pkg_cockpit_ha_cluster}/COPYING_WUI.md
%{cockpit_dir}
%{ui_metainfo}
