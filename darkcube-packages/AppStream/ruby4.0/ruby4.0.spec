%global major_version 4
%global minor_version 0
%global teeny_version 10
%global major_minor_version %{major_version}.%{minor_version}

%global ruby_version %{major_minor_version}.%{teeny_version}
%global ruby_release %{ruby_version}

%global pkgname ruby
%global name_version %{pkgname}%{major_minor_version}

%dnl %global milestone preview2

%dnl %global revision d428d086c2

%global ruby_archive %{pkgname}-%{ruby_version}

%if 0%{?milestone:1} != 0
%global ruby_archive %{ruby_archive}-%{?milestone}
%endif

%if 0%{?revision:1} != 0
%global ruby_archive %{ruby_archive}-%{?revision}
%define ruby_archive_timestamp %(stat --printf='@%Y' %{_sourcedir}/%{ruby_archive}.tar.xz | date -f - +"%Y%m%d")
%endif

%if 0%{?milestone:1}%{?revision:1} != 0
%define development_release ~%{?ruby_archive_timestamp}%{?milestone}%{?!milestone:%{?revision:git%{revision}}}
%endif

%global rubygems_dir %{_datadir}/%{name_version}/rubygems

%global rubygems_version 4.0.20
%global rubygems_molinillo_version 0.8.0
%global rubygems_net_http_version 0.7.0
%global rubygems_net_protocol_version 0.2.2
%global rubygems_optparse_version 0.8.0
%global rubygems_resolv_version 0.7.0
%global rubygems_securerandom_version 0.4.1
%global rubygems_timeout_version 0.4.4
%global rubygems_tsort_version 0.2.0
%global rubygems_uri_version 1.1.1

%global bundler_version 4.0.20
%global bundler_connection_pool_version 2.5.4
%global bundler_fileutils_version 1.8.0
%global bundler_net_http_persistent_version 4.0.6
%global bundler_pub_grub_version 0.5.0
%global bundler_securerandom_version 0.4.1
%global bundler_thor_version 1.4.0
%global bundler_uri_version 1.1.1

%global date_version 3.5.1
%global delegate_version 0.6.1
%global did_you_mean_version 2.0.0
%global digest_version 3.2.1
%global english_version 0.8.1
%global erb_version 6.0.7
%global error_highlight_version 0.7.2
%global etc_version 1.4.6
%global fcntl_version 1.3.0
%global fileutils_version 1.8.0
%global find_version 0.2.0
%global forwardable_version 1.4.0
%global io_console_version 0.8.2
%global io_nonblock_version 0.3.2
%global io_wait_version 0.4.0
%global ipaddr_version 1.2.8
%global json_version 2.18.3
%global net_http_version 0.9.1
%global net_protocol_version 0.2.2
%global open_uri_version 0.5.0
%global open3_version 0.2.1
%global openssl_version 4.0.2
%global optparse_version 0.8.1
%global pp_version 0.6.3
%global prettyprint_version 0.2.0
%global prism_version 1.8.2
%global psych_version 5.3.1
%global resolv_version 0.7.2
%global ruby2_keywords_version 0.0.5
%global securerandom_version 0.4.1
%global shellwords_version 0.2.2
%global singleton_version 0.3.0
%global stringio_version 3.2.0
%global strscan_version 3.1.6
%global syntax_suggest_version 2.0.3
%global tempfile_version 0.3.1
%global time_version 0.4.2
%global timeout_version 0.6.0
%global tmpdir_version 0.3.1
%global tsort_version 0.2.0
%global un_version 0.3.0
%global uri_version 1.1.1
%global weakref_version 0.1.4
%global win32_registry_version 0.1.2
%global yaml_version 0.4.0
%global zlib_version 3.2.3

%global abbrev_version 0.1.2
%global base64_version 0.3.0
%global benchmark_version 0.5.0
%global bigdecimal_version 4.0.1
%global csv_version 3.3.5
%global debug_version 1.11.1
%global drb_version 2.2.3
%global fiddle_version 1.1.8
%global getoptlong_version 0.2.1
%global irb_version 1.16.0
%global logger_version 1.7.0
%global matrix_version 0.4.3
%global minitest_version 6.0.0
%global mutex_m_version 0.3.0
%global net_ftp_version 0.3.9
%global net_imap_version 0.6.4.1
%global net_pop_version 0.1.2
%global net_smtp_version 0.5.1
%global nkf_version 0.2.0
%global observer_version 0.1.2
%global ostruct_version 0.6.3
%global power_assert_version 3.0.1
%global prime_version 0.1.4
%global pstore_version 0.2.1
%global racc_version 1.8.1
%global rake_version 13.3.1
%global rbs_version 3.10.0
%global rdoc_version 7.0.4
%global readline_version 0.0.4
%global reline_version 0.6.3
%global repl_type_completor_version 0.1.12
%global resolv_replace_version 0.1.1
%global rexml_version 3.4.4
%global rinda_version 0.2.0
%global rss_version 0.3.2
%global syslog_version 0.3.0
%global test_unit_version 3.7.5
%global typeprof_version 0.31.1
%global win32ole_version 1.9.2

%global mysql2_version 0.5.7
%global pg_version 1.6.3

%global bundled_nkf_version 2.1.5

%global tapset_libdir %(echo %{_libdir} | sed 's/64//')*

%if 0%{?fedora} >= 19
%bcond_with rubypick
%endif

%bcond_without cmake
%bcond_without git
%bcond_without gmp
%bcond_without hostname
%bcond_without systemtap
%bcond_without rust

%if 0%{?with_rust}
%ifarch x86_64 aarch64
%bcond_without yjit
%bcond_without zjit
%endif
%endif

%bcond_with bundler_tests
%bcond_without parallel_tests

%if 0%{?fedora}
%bcond_without hardening_test
%endif

%undefine _package_note_flags

%global __requires_exclude ^/usr/bin/ruby$

Summary: An interpreter of object-oriented scripting language
Name: ruby4.0
Version: %{ruby_version}%{?development_release}
Release: 39%{?dist}
License: (Ruby OR BSD-2-Clause) AND (Ruby OR BSD-2-Clause OR GPL-1.0-or-later) AND BSD-3-Clause AND (GPL-3.0-or-later WITH Bison-exception-2.2) AND ISC AND Public-Domain AND MIT AND CC0-1.0 AND zlib AND Unicode-DFS-2015 AND HPND-Markus-Kuhn AND Ruby-pty AND (Ruby OR BSD-2-Clause OR Python-2.0.1) AND BSD-2-Clause AND (Apache-2.0 OR BSL-1.0) AND GPL-2.0-only AND CC-BY-2.5 AND OFL-1.1-RFN AND BSL-1.0
URL: https://www.ruby-lang.org/
Source0: https://cache.ruby-lang.org/pub/%{pkgname}/%{major_minor_version}/%{ruby_archive}.tar.xz
Source1: operating_system.rb
Source2: libruby.stp
Source3: ruby-exercise.stp
Source4: macros.ruby
Source5: macros.rubygems
Source6: rubygems.prov
Source11: test_systemtap.rb
Source12: test_openssl_fips.rb
Source13: rpm_test_helper.rb
Source14: test_rubygems_prov.rb
Source17: https://rubygems.org/gems/mysql2-%{mysql2_version}.gem
Source18: https://rubygems.org/gems/pg-%{pg_version}.gem

%{load:%{SOURCE4}}
%{load:%{SOURCE5}}

%define __local_generator_provides make -C %{_builddir}/%{buildsubdir}/%{_vpath_builddir} -s runruby TESTRUN_SCRIPT="--enable-gems %{SOURCE6}"
%define __local_generator_path ^%{gem_dir}/specifications/.*\.gemspec$

Patch0: ruby-2.3.0-ruby_version.patch
Patch1: ruby-2.3.0-ruby_version-Add-ruby_version_dir_name-support-for-RDoc.patch
Patch2: ruby-2.1.0-Prevent-duplicated-paths-when-empty-version-string-i.patch
Patch3: ruby-2.1.0-Enable-configuration-of-archlibdir.patch
Patch4: ruby-2.1.0-always-use-i386.patch
Patch5: ruby-2.1.0-custom-rubygems-location.patch
Patch6: rubygem-pg-1.3.0-remove-rpath.patch
Patch7: ruby-3.3.0-Disable-syntax-suggest-test-case.patch
Patch8: ruby-4.0.1-Support-customizable-rustc_flags-for-rustc-builds.patch
Patch9: rdoc-pr1531-fix-mutilple-document-installation.patch
Patch10: ruby-4.0.1-test_box-avoid-failure-with-program-suffix.patch
Patch11: rubygem-mysql2-0.5.7-Disable-RPATH-completely-in-extconf.rb.patch
Patch12: rubygems-resolv-0.7.2-Do-Not-Register-Unknown-DNS-Types-CVE-2026-80212.patch

%{?with_rubypick:Suggests: rubypick}

BuildRequires: rpm-local-generator-support
BuildRequires: autoconf
BuildRequires: gcc
BuildRequires: make
BuildRequires: libffi-devel
BuildRequires: libxcrypt-devel
BuildRequires: libyaml-devel
BuildRequires: openssl-devel
BuildRequires: zlib-devel
%{?with_gmp:BuildRequires: gmp-devel}
%{?with_systemtap:BuildRequires: %{_bindir}/dtrace}
%{?with_systemtap:BuildRequires: systemtap-sdt-devel}
%if 0%{?with_rust}
BuildRequires: %{_bindir}/rustc

%if 0%{?fedora}
BuildRequires: rust-srpm-macros
%else
Buildrequires: rust-toolset
%endif

%endif

%{?with_hardening_test:BuildRequires: %{_bindir}/checksec}

BuildRequires: procps
%{?with_hostname:BuildRequires: %{_bindir}/hostname}

%{?with_git:BuildRequires: git}
%{?with_cmake:BuildRequires: %{_bindir}/cmake}

%{?with_bundler_tests:BuildRequires: %{_bindir}/man}

Provides: ruby(runtime_executable) = %{ruby_release}

Provides: ruby(release) = %{ruby_release}

Provides: bundled(ccan-build_assert)
Provides: bundled(ccan-check_type)
Provides: bundled(ccan-container_of)
Provides: bundled(ccan-list)

Provides: bundled(ryu)
Provides: bundled(itoa)
Provides: bundled(fpconv)

Provides:   bundled(rubygems) = %{rubygems_version}
Provides:   bundled(rubygem-molinillo) = %{rubygems_molinillo_version}
Provides:   bundled(rubygem-net-http) = %{rubygems_net_http_version}
Provides:   bundled(rubygem-net-protocol) = %{rubygems_net_protocol_version}
Provides:   bundled(rubygem-optparse) = %{rubygems_optparse_version}
Provides:   bundled(rubygem-resolv) = %{rubygems_resolv_version}
Provides:   bundled(rubygem-securerandom) = %{rubygems_securerandom_version}
Provides:   bundled(rubygem-timeout) = %{rubygems_timeout_version}
Provides:   bundled(rubygem-tsort) = %{rubygems_tsort_version}
Provides:   bundled(rubygem-uri) = %{rubygems_uri_version}

Provides:   bundled(rubygem-connection_pool) = %{bundler_connection_pool_version}
Provides:   bundled(rubygem-fileutils) = %{bundler_fileutils_version}
Provides:   bundled(rubygem-net-http-persistent) = %{bundler_net_http_persistent_version}
Provides:   bundled(rubygem-pub_grub) = %{bundler_pub_grub_version}
Provides:   bundled(rubygem-securerandom) = %{bundler_securerandom_version}
Provides:   bundled(rubygem-thor) = %{bundler_thor_version}
Provides:   bundled(rubygem-uri) = %{bundler_uri_version}

%description
Ruby is the interpreted scripting language for quick and easy
object-oriented programming.  It has many features to process text
files and to do system management tasks (as in Perl).  It is simple,
straight-forward, and extensible.

%package devel
Summary:    A Ruby development environment
Requires:   %{name}%{?_isa} = %{version}-%{release}
Recommends: darkcube-rpm-config

%description devel
Header files and libraries for building an extension library for the
Ruby or an application embedding Ruby.

%package doc
Summary:    Documentation for %{name}
Requires:   %{_bindir}/ri%{major_minor_version}
BuildArch:  noarch

%description doc
This package contains documentation for %{name}.

%package rubygem-mysql2
Summary:  A simple, fast Mysql library for Ruby, binding to libmysql
Version: %{mysql2_version}
License: MIT
URL: https://github.com/brianmario/mysql2

BuildRequires: mariadb-connector-c-devel

%description rubygem-mysql2
The Mysql2 gem is meant to serve the extremely common use-case of
connecting, querying and iterating on results. Some database libraries
out there serve as direct 1:1 mappings of the already complex C API\'s
available. This one is not.

%package rubygem-pg
Summary: Pg is the Ruby interface to the PostgreSQL RDBMS
Version: %{pg_version}
License: (BSD-2-Clause OR Ruby) AND PostgreSQL
URL: https://github.com/ged/ruby-pg

BuildRequires: libpq-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description rubygem-pg
Pg is the Ruby interface to the PostgreSQL RDBMS. It works with PostgreSQL 10
and later.

%prep
%setup -q -n %{ruby_archive}

%patch 0 -p1

pushd .bundle/gems/rdoc-%{rdoc_version}
%patch 1 -p1
%patch 9 -p1
popd

%patch 2 -p1
%patch 3 -p1
%patch 4 -p1
%patch 5 -p1
%patch 7 -p1
%patch 8 -p1
%patch 10 -p1
%patch 12 -p1

cp -a %{SOURCE3} .

%build
autoconf

%global _configure %{_builddir}/%{buildsubdir}/configure

mkdir -p %{_vpath_builddir}
pushd %{_vpath_builddir}

%configure \
        --with-rubylibprefix='%{ruby_root}' \
        --with-archlibdir='%{_libdir}' \
        --with-rubyarchprefix='%{_libdir}' \
        --with-rubyhdrdir='%{_includedir}/%{name_version}' \
        --with-rubyarchhdrdir='$(rubyhdrdir)/$(arch)' \
        --with-sitedir='%{ruby_sitelibdir}' \
        --with-sitearchdir='%{ruby_sitearchdir}' \
        --with-sitearchhdrdir='$(sitehdrdir)/$(arch)' \
        --with-vendordir=no \
        --with-compress-debug-sections=no \
        --disable-rpath \
        --enable-mkmf-verbose \
        --enable-shared \
        --with-ruby-version='%{name_version}' \
        --enable-multiarch \
        --with-soname='%{name_version}' \
        --program-suffix='%{major_minor_version}' \
        --with-rubygemsdir='%{rubygems_dir}' \
        %{?with_yjit: --enable-yjit} \
        %{?with_zjit: --enable-zjit} \
        %{?with_rust: rustc_flags='%{build_rustflags}'} \

popd

%make_build COPY="cp -p" -C %{_vpath_builddir}

cp -p %{SOURCE17} gems/
cp -p %{SOURCE18} gems/

make -C %{_vpath_builddir} runruby TESTRUN_SCRIPT=" \
  -I%{_builddir}/%{buildsubdir}/tool/lib \
  -rfileutils -rbundled_gem -e \" \
    BundledGem.unpack( \
      '%{_builddir}/%{buildsubdir}/gems/mysql2-%{mysql2_version}.gem', \
      '%{_builddir}/%{buildsubdir}/.bundle') \
\""
make -C %{_vpath_builddir} runruby TESTRUN_SCRIPT=" \
  -I%{_builddir}/%{buildsubdir}/tool/lib \
  -rfileutils -rbundled_gem -e \" \
    BundledGem.unpack( \
      '%{_builddir}/%{buildsubdir}/gems/pg-%{pg_version}.gem', \
      '%{_builddir}/%{buildsubdir}/.bundle') \
\""

pushd .bundle/gems/pg-%{pg_version}
cat %{PATCH6} | patch -p1
popd

pushd .bundle/gems/mysql2-%{mysql2_version}
cat %{PATCH11} | patch -p1
popd

echo 'mysql2 %{mysql2_version} https://github.com/brianmario/mysql2' >> gems/bundled_gems
echo 'pg %{pg_version} https://github.com/ged/ruby-pg' >> gems/bundled_gems

%make_build COPY="cp -p" -C %{_vpath_builddir}

%install
rm -rf %{buildroot}

%make_install -C %{_vpath_builddir}

rm -rf %{buildroot}%{ruby_libdir}/pg

CONFIG_TARGET_DIR=%{buildroot}%{_exec_prefix}/$( \
  %{_vpath_builddir}/miniruby -I%{_vpath_builddir} -rrbconfig -e 'puts RbConfig::CONFIG["config_target"]'
)
mv ${CONFIG_TARGET_DIR}/bin/ruby%{major_minor_version} %{buildroot}%{_bindir}
rm -rd ${CONFIG_TARGET_DIR}

%{?with_rubypick:mv %{buildroot}%{_bindir}/%{name_version}{,-mri}}

for cert in \
  rubygems.org/GlobalSign.pem
do
  rm %{buildroot}%{rubygems_dir}/rubygems/ssl_certs/$cert
  rm -d $(dirname %{buildroot}%{rubygems_dir}/rubygems/ssl_certs/$cert) || :
done
test ! "$(ls -A %{buildroot}%{rubygems_dir}/rubygems/ssl_certs/ 2>/dev/null)"

mkdir -p %{buildroot}%{rubygems_dir}/rubygems/defaults
cp %{SOURCE1} %{buildroot}%{rubygems_dir}/rubygems/defaults

mkdir -p %{buildroot}%{_exec_prefix}/lib{,64}/gems/%{name_version}

find %{buildroot}%{gem_dir}/extensions/*-%{_target_os}/%{major_minor_version}.*/* -maxdepth 0 \
 -exec mv '{}' %{buildroot}%{_libdir}/gems/%{name_version}/ \; \
 || echo "No gem binary extensions to move."

find %{buildroot}%{gem_dir}/gems/*/ext -maxdepth 0 -exec rm -rf '{}' +
find %{buildroot}%{gem_dir}/gems/*/lib -name \*.so -delete

mkdir -p %{buildroot}%{_mandir}/man{1,5}
mv %{buildroot}%{gem_instdir irb}/man/irb.1 %{buildroot}%{_mandir}/man1/irb%{major_minor_version}.1
mv %{buildroot}%{gem_instdir rake}/doc/rake.1 %{buildroot}%{_mandir}/man1/rake%{major_minor_version}.1
mv %{buildroot}%{gem_instdir rdoc}/man/ri.1 %{buildroot}%{_mandir}/man1/ri%{major_minor_version}.1
find %{buildroot}%{ruby_libdir}/bundler/man -name '*.1' -exec basename '{}' .1 \; \
  | xargs -I{} cp -a %{buildroot}%{ruby_libdir}/bundler/man/{}.1 %{buildroot}%{_mandir}/man1/{}%{major_minor_version}.1
find %{buildroot}%{ruby_libdir}/bundler/man -name '*.5' -exec basename '{}' .5 \; \
  | xargs -I{} cp -a %{buildroot}%{ruby_libdir}/bundler/man/{}.5 %{buildroot}%{_mandir}/man5/{}%{major_minor_version}.5

%if %{with systemtap}
mkdir -p %{buildroot}%{_systemtap_tapsetdir}
sed -e "s|@LIBRARY_PATH@|%{tapset_libdir}/lib%{name_version}.so.%{major_minor_version}|" \
  %{SOURCE2} > %{buildroot}%{_systemtap_tapsetdir}/lib%{name_version}.so.%{major_minor_version}.stp
sed -i -r "s|( \*.*\*)\/(.*)|\1\\\/\2|" %{buildroot}%{_systemtap_tapsetdir}/lib%{name_version}.so.%{major_minor_version}.stp
%endif

find doc -maxdepth 1 -type f ! -name '.*' ! -name '*.ja*' > .ruby-doc.en
echo 'doc/images' >> .ruby-doc.en
echo 'doc/syntax' >> .ruby-doc.en

find doc -maxdepth 1 -type f -name '*.ja*' > .ruby-doc.ja
echo 'doc/pty' >> .ruby-doc.ja

sed -i 's/^/%doc /' .ruby-doc.*
sed -i 's/^/%lang(ja) /' .ruby-doc.ja

%check
%if 0%{?with_hardening_test}
%define fortification_x86_64  fortified="10" fortify-able="26"
%define fortification_i686    fortified="10" fortify-able="26"
%define fortification_aarch64 fortified="11" fortify-able="28"
%define fortification_ppc64le fortified="7" fortify-able="24"
%define fortification_s390x   fortified="10" fortify-able="24"
%define fortification_riscv64 fortified="10" fortify-able="26"
checksec --format=xml --file=%{_vpath_builddir}/lib%{name_version}.so.%{ruby_version} | \
  sed -r "s/<file (.*)\/>/\1/" | \
  sed -nr $'/relro="full" canary="yes" nx="yes" pie="dso" rpath="no" runpath="no" symbols="yes" fortify_source="partial" %{expand:%{fortification_%{_target_cpu}}} filename='\''redhat-linux-build\/lib%{name_version}.so.%{ruby_version}'\''/h; ${p;x;/./Q0;Q1}'
%endif

[ "`make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT='%{_builddir}/%{buildsubdir}/bin/gem -v' | tail -1`" == '%{rubygems_version}' ]

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; module Resolver; end; end; \
  require 'rubygems/vendor/molinillo/lib/molinillo/gem_metadata'; \
  puts '%%{rubygems_molinillo_version}: %{rubygems_molinillo_version}'; \
  puts %Q[Gem::Molinillo::VERSION: #{Gem::Molinillo::VERSION}]; \
  exit 1 if Gem::Molinillo::VERSION != '%{rubygems_molinillo_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; module Net; end; end; \
  require 'rbconfig'; \
  require 'rubygems/vendor/net-http/lib/net/http'; \
  puts '%%{rubygems_net_http_version}: %{rubygems_net_http_version}'; \
  puts %Q[Gem::Net::HTTP::VERSION: #{Gem::Net::HTTP::VERSION}]; \
  exit 1 if Gem::Net::HTTP::VERSION != '%{rubygems_net_http_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; module Net; end; end; \
  require 'rubygems/vendor/net-protocol/lib/net/protocol'; \
  puts '%%{rubygems_net_protocol_version}: %{rubygems_net_protocol_version}'; \
  puts %Q[Gem::Net::Protocol::VERSION: #{Gem::Net::Protocol::VERSION}]; \
  exit 1 if Gem::Net::Protocol::VERSION != '%{rubygems_net_protocol_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  require 'rubygems/vendor/optparse/lib/optparse'; \
  puts '%%{rubygems_optparse_version}: %{rubygems_optparse_version}'; \
  puts %Q[Gem::OptionParser::Version: #{Gem::OptionParser::Version}]; \
  exit 1 if Gem::OptionParser::Version != '%{rubygems_optparse_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  require 'rbconfig'; \
  require 'rubygems/vendor/resolv/lib/resolv'; \
  puts '%%{rubygems_resolv_version}: %{rubygems_resolv_version}'; \
  puts %Q[Gem::Resolv::VERSION: #{Gem::Resolv::VERSION}]; \
  exit 1 if Gem::Resolv::VERSION != '%{rubygems_resolv_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; module Random; end; end; \
  require 'rubygems/vendor/securerandom/lib/securerandom'; \
  puts '%%{rubygems_securerandom_version}: %{rubygems_securerandom_version}'; \
  puts %Q[Gem::SecureRandom::VERSION: #{Gem::SecureRandom::VERSION}]; \
  exit 1 if Gem::SecureRandom::VERSION != '%{rubygems_securerandom_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  require 'rubygems/vendor/timeout/lib/timeout'; \
  puts '%%{rubygems_timeout_version}: %{rubygems_timeout_version}'; \
  puts %Q[Gem::Timeout::VERSION: #{Gem::Timeout::VERSION}]; \
  exit 1 if Gem::Timeout::VERSION != '%{rubygems_timeout_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  require 'rubygems/vendor/tsort/lib/tsort'; \
  puts '%%{rubygems_tsort_version}: %{rubygems_tsort_version}'; \
  puts %Q[Gem::TSort::VERSION: #{Gem::TSort::VERSION}]; \
  exit 1 if Gem::TSort::VERSION != '%{rubygems_tsort_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  require 'rubygems/vendor/uri/lib/uri/version'; \
  puts '%%{rubygems_uri_version}: %{rubygems_uri_version}'; \
  puts %Q[Gem::URI::VERSION: #{Gem::URI::VERSION}]; \
  exit 1 if Gem::URI::VERSION != '%{rubygems_uri_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; end; \
  require 'bundler/vendor/connection_pool/lib/connection_pool/version'; \
  puts '%%{bundler_connection_pool_version}; %{bundler_connection_pool_version}'; \
  puts %Q[Bundler::ConnectionPool::VERSION: #{Bundler::ConnectionPool::VERSION}]; \
  exit 1 if Bundler::ConnectionPool::VERSION != '%{bundler_connection_pool_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; end; \
  require 'bundler/vendor/fileutils/lib/fileutils'; \
  puts '%%{bundler_fileutils_version}: %{bundler_fileutils_version}'; \
  puts %Q[Bundler::FileUtils::VERSION: #{Bundler::FileUtils::VERSION}]; \
  exit 1 if Bundler::FileUtils::VERSION != '%{bundler_fileutils_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; end; \
  require 'bundler/vendor/pub_grub/lib/pub_grub/version'; \
  puts '%%{bundler_pub_grub_version}: %{bundler_pub_grub_version}'; \
  puts %Q[Bundler::PubGrub::VERSION: #{Bundler::PubGrub::VERSION}]; \
  exit 1 if Bundler::PubGrub::VERSION != '%{bundler_pub_grub_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Gem; end; \
  module Bundler; end; \
  require 'rbconfig'; \
  require 'bundler/vendor/net-http-persistent/lib/net/http/persistent'; \
  puts '%%{bundler_net_http_persistent_version}: %{bundler_net_http_persistent_version}'; \
  puts %Q[Gem::Net::HTTP::Persistent::VERSION: #{Gem::Net::HTTP::Persistent::VERSION}]; \
  exit 1 if Gem::Net::HTTP::Persistent::VERSION != '%{bundler_net_http_persistent_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; module Random; end; end; \
  require 'bundler/vendor/securerandom/lib/securerandom'; \
  puts '%%{bundler_securerandom_version}: %{bundler_securerandom_version}'; \
  puts %Q[Bundler::SecureRandom::VERSION: #{Bundler::SecureRandom::VERSION}]; \
  exit 1 if Bundler::SecureRandom::VERSION != '%{bundler_securerandom_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; end; \
  require 'bundler/vendor/thor/lib/thor/version'; \
  puts '%%{bundler_thor_version}: %{bundler_thor_version}'; \
  puts %Q[Bundler::Thor::VERSION: #{Bundler::Thor::VERSION}]; \
  exit 1 if Bundler::Thor::VERSION != '%{bundler_thor_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  module Bundler; end; \
  require 'bundler/vendor/uri/lib/uri/version'; \
  puts '%%{bundler_uri_version}: %{bundler_uri_version}'; \
  puts %Q[Bundler::URI::VERSION: #{Bundler::URI::VERSION}]; \
  exit 1 if Bundler::URI::VERSION != '%{bundler_uri_version}'; \
\""

make -C %{_vpath_builddir} -s runruby TESTRUN_SCRIPT="-e \" \
  require 'rubygems'; \
  require 'nkf'; \
  puts '%%{bundled_nkf_version}: %{bundled_nkf_version}'; \
  puts %Q[NKF::NKF_VERSION: #{NKF::NKF_VERSION}]; \
  exit 1 if NKF::NKF_VERSION != '%{bundled_nkf_version}'; \
\""

%if %{with systemtap}
ln -sfr probes.d %{_vpath_builddir}/
LIBRUBY_SO=lib%{name_version}.so make -C %{_vpath_builddir} runruby TESTRUN_SCRIPT=%{SOURCE11}
%endif

GENERATOR_SCRIPT="%{SOURCE6}" \
make -C %{_vpath_builddir} runruby TESTRUN_SCRIPT=" \
  -I%{_builddir}/%{buildsubdir}/tool/lib -I%{_sourcedir} --enable-gems \
  %{SOURCE14} --verbose"

DISABLE_TESTS=""
MSPECOPTS=""

%{!?with_hostname:MSPECOPTS="-P 'Socket.gethostname returns the host name'"}

DISABLE_TESTS="$DISABLE_TESTS -n !/TestGemBundledCA/"

mv test/rubygems/test_gem_commands_setup_command.rb{,.disabled}
DISABLE_TESTS="$DISABLE_TESTS -n !/TestGemInstallUpdateOptions#test_add_install_update_options/"

%{?test_timeout_scale:RUBY_TEST_TIMEOUT_SCALE="%{test_timeout_scale}"} \
  make -C %{_vpath_builddir} %{?with_parallel_tests:%{?_smp_mflags}} check TESTS="-v --show-skip $DISABLE_TESTS" MSPECOPT="-fs $MSPECOPTS"

make -C %{_vpath_builddir} runruby TESTRUN_SCRIPT=" \
  -I%{_builddir}/%{buildsubdir}/tool/lib --enable-gems \
  %{SOURCE12} %{_builddir}/%{buildsubdir} --verbose"

%{?with_bundler_tests:make -C %{_vpath_builddir} test-bundler-parallel}

%files
%license BSDL
%license COPYING
%lang(ja) %license COPYING.ja
%license GPL
%license LEGAL
%{_bindir}/%{name_version}%{?with_rubypick:-mri}
%{_mandir}/man1/ruby%{major_minor_version}*

%doc README.md
%doc NEWS.md

%dir %{ruby_root}
%dir %{ruby_libdir}
%dnl %exclude %{ruby_libdir}/irb*
%dnl %exclude %{ruby_libdir}/json*
%dnl %exclude %{ruby_libdir}/psych*
%{ruby_libdir}/bundled_gems.rb
%{ruby_libdir}/cgi*
%{ruby_libdir}/coverage.rb
%{ruby_libdir}/date.rb
%{ruby_libdir}/delegate*
%{ruby_libdir}/digest*
%{ruby_libdir}/English.rb
%{ruby_libdir}/erb*
%{ruby_libdir}/error_highlight*
%{ruby_libdir}/expect.rb
%{ruby_libdir}/fileutils.rb
%{ruby_libdir}/find.rb
%{ruby_libdir}/forwardable*
%{ruby_libdir}/ipaddr.rb
%{ruby_libdir}/mkmf.rb
%{ruby_libdir}/monitor.rb
%{ruby_libdir}/net
%{ruby_libdir}/objspace*
%{ruby_libdir}/open-uri.rb
%{ruby_libdir}/open3*
%{ruby_libdir}/optionparser.rb
%{ruby_libdir}/optparse*
%{ruby_libdir}/pathname.rb
%{ruby_libdir}/pp.rb
%{ruby_libdir}/prettyprint.rb
%{ruby_libdir}/random
%{ruby_libdir}/resolv.rb
%{ruby_libdir}/ripper*
%{ruby_libdir}/securerandom.rb
%{ruby_libdir}/set/subclass_compatible.rb
%{ruby_libdir}/shellwords.rb
%{ruby_libdir}/singleton*
%{ruby_libdir}/socket.rb
%{ruby_libdir}/strscan
%{ruby_libdir}/syntax_suggest*
%{ruby_libdir}/tempfile.rb
%{ruby_libdir}/timeout*
%{ruby_libdir}/time.rb
%{ruby_libdir}/tmpdir.rb
%{ruby_libdir}/tsort.rb
%{ruby_libdir}/unicode_normalize
%{ruby_libdir}/un.rb
%{ruby_libdir}/uri*
%{ruby_libdir}/weakref*
%{ruby_libdir}/yaml*
%{ruby_libdir}/prism*

%{_libdir}/lib%{name_version}.so.{%{major_minor_version},%{ruby_version}}
%dir %{ruby_libarchdir}

%dir %{ruby_libarchdir}/cgi
%{ruby_libarchdir}/cgi/escape.so
%{ruby_libarchdir}/continuation.so
%{ruby_libarchdir}/coverage.so
%{ruby_libarchdir}/date_core.so
%dir %{ruby_libarchdir}/digest
%{ruby_libarchdir}/digest.so
%{ruby_libarchdir}/digest/bubblebabble.so
%{ruby_libarchdir}/digest/md5.so
%{ruby_libarchdir}/digest/rmd160.so
%{ruby_libarchdir}/digest/sha1.so
%{ruby_libarchdir}/digest/sha2.so
%dir %{ruby_libarchdir}/enc
%{ruby_libarchdir}/enc/big5.so
%{ruby_libarchdir}/enc/cesu_8.so
%{ruby_libarchdir}/enc/cp949.so
%{ruby_libarchdir}/enc/emacs_mule.so
%{ruby_libarchdir}/enc/encdb.so
%{ruby_libarchdir}/enc/euc_jp.so
%{ruby_libarchdir}/enc/euc_kr.so
%{ruby_libarchdir}/enc/euc_tw.so
%{ruby_libarchdir}/enc/gb18030.so
%{ruby_libarchdir}/enc/gb2312.so
%{ruby_libarchdir}/enc/gbk.so
%{ruby_libarchdir}/enc/iso_8859_1.so
%{ruby_libarchdir}/enc/iso_8859_10.so
%{ruby_libarchdir}/enc/iso_8859_11.so
%{ruby_libarchdir}/enc/iso_8859_13.so
%{ruby_libarchdir}/enc/iso_8859_14.so
%{ruby_libarchdir}/enc/iso_8859_15.so
%{ruby_libarchdir}/enc/iso_8859_16.so
%{ruby_libarchdir}/enc/iso_8859_2.so
%{ruby_libarchdir}/enc/iso_8859_3.so
%{ruby_libarchdir}/enc/iso_8859_4.so
%{ruby_libarchdir}/enc/iso_8859_5.so
%{ruby_libarchdir}/enc/iso_8859_6.so
%{ruby_libarchdir}/enc/iso_8859_7.so
%{ruby_libarchdir}/enc/iso_8859_8.so
%{ruby_libarchdir}/enc/iso_8859_9.so
%{ruby_libarchdir}/enc/koi8_r.so
%{ruby_libarchdir}/enc/koi8_u.so
%{ruby_libarchdir}/enc/shift_jis.so
%dir %{ruby_libarchdir}/enc/trans
%{ruby_libarchdir}/enc/trans/big5.so
%{ruby_libarchdir}/enc/trans/cesu_8.so
%{ruby_libarchdir}/enc/trans/chinese.so
%{ruby_libarchdir}/enc/trans/ebcdic.so
%{ruby_libarchdir}/enc/trans/emoji.so
%{ruby_libarchdir}/enc/trans/emoji_iso2022_kddi.so
%{ruby_libarchdir}/enc/trans/emoji_sjis_docomo.so
%{ruby_libarchdir}/enc/trans/emoji_sjis_kddi.so
%{ruby_libarchdir}/enc/trans/emoji_sjis_softbank.so
%{ruby_libarchdir}/enc/trans/escape.so
%{ruby_libarchdir}/enc/trans/gb18030.so
%{ruby_libarchdir}/enc/trans/gbk.so
%{ruby_libarchdir}/enc/trans/iso2022.so
%{ruby_libarchdir}/enc/trans/japanese.so
%{ruby_libarchdir}/enc/trans/japanese_euc.so
%{ruby_libarchdir}/enc/trans/japanese_sjis.so
%{ruby_libarchdir}/enc/trans/korean.so
%{ruby_libarchdir}/enc/trans/single_byte.so
%{ruby_libarchdir}/enc/trans/transdb.so
%{ruby_libarchdir}/enc/trans/utf8_mac.so
%{ruby_libarchdir}/enc/trans/utf_16_32.so
%{ruby_libarchdir}/enc/utf_16be.so
%{ruby_libarchdir}/enc/utf_16le.so
%{ruby_libarchdir}/enc/utf_32be.so
%{ruby_libarchdir}/enc/utf_32le.so
%{ruby_libarchdir}/enc/windows_1250.so
%{ruby_libarchdir}/enc/windows_1251.so
%{ruby_libarchdir}/enc/windows_1252.so
%{ruby_libarchdir}/enc/windows_1253.so
%{ruby_libarchdir}/enc/windows_1254.so
%{ruby_libarchdir}/enc/windows_1257.so
%{ruby_libarchdir}/enc/windows_31j.so
%{ruby_libarchdir}/erb/escape.so
%{ruby_libarchdir}/etc.so
%{ruby_libarchdir}/fcntl.so
%dir %{ruby_libarchdir}/io
%{ruby_libarchdir}/io/nonblock.so
%{ruby_libarchdir}/io/wait.so
%{ruby_libarchdir}/monitor.so
%{ruby_libarchdir}/objspace.so
%{ruby_libarchdir}/pty.so
%dir %{ruby_libarchdir}/rbconfig
%{ruby_libarchdir}/rbconfig.rb
%{ruby_libarchdir}/rbconfig/sizeof.so
%{ruby_libarchdir}/ripper.so
%{ruby_libarchdir}/socket.so
%{ruby_libarchdir}/stringio.so
%{ruby_libarchdir}/strscan.so
%{ruby_libarchdir}/zlib.so

%{ruby_libdir}/did_you_mean*
%{ruby_libdir}/openssl*
%{ruby_libarchdir}/openssl.so

%{?with_systemtap:%{_systemtap_datadir}}

%{_bindir}/gem%{major_minor_version}
%dir %{rubygems_dir}
%{rubygems_dir}/rubygems
%{rubygems_dir}/rubygems.rb

%dir %{gem_dir}
%dir %{gem_archdir}
%dir %{gem_dir}/build_info
%dir %{gem_dir}/cache
%dir %{gem_dir}/doc
%dir %{gem_dir}/extensions
%dir %{gem_dir}/gems
%dir %{gem_dir}/plugins
%dir %{gem_dir}/specifications
%dir %{gem_dir}/specifications/default

%exclude %{gem_dir}/cache/*

%gem_spec -d date
%gem_spec -d delegate
%gem_spec -d did_you_mean
%gem_spec -d digest
%gem_spec -d english
%gem_spec -d erb
%gem_instdir erb
%{_bindir}/erb%{major_minor_version}
%{_mandir}/man1/erb%{major_minor_version}*
%gem_spec -d error_highlight
%gem_spec -d etc
%gem_spec -d fcntl
%gem_spec -d fileutils
%gem_spec -d find
%gem_spec -d forwardable
%gem_spec -d io-nonblock
%gem_spec -d io-wait
%gem_spec -d ipaddr
%gem_spec -d net-http
%gem_spec -d net-protocol
%gem_spec -d open3
%gem_spec -d open-uri
%gem_spec -d optparse
%gem_spec -d openssl
%gem_spec -d pp
%gem_spec -d prettyprint
%gem_spec -d resolv
%gem_spec -d ruby2_keywords
%gem_spec -d securerandom
%gem_spec -d shellwords
%gem_spec -d singleton
%gem_spec -d stringio
%gem_spec -d strscan
%gem_spec -d syntax_suggest
%{_bindir}/syntax_suggest%{major_minor_version}
%gem_instdir syntax_suggest
%gem_spec -d tempfile
%gem_spec -d time
%gem_spec -d timeout
%gem_spec -d tmpdir
%gem_spec -d tsort
%gem_spec -d un
%gem_spec -d uri
%gem_spec -d weakref
%gem_spec -d yaml
%gem_spec -d prism
%gem_spec -d zlib

%{_bindir}/irb%{major_minor_version}
%dir %{gem_instdir irb}
%{gem_libdir irb}
%{gem_spec irb}
%{gem_instdir irb}/exe
%{_mandir}/man1/irb%{major_minor_version}.1*
%{gem_instdir irb}/Gemfile
%license %{gem_instdir irb}/LICENSE.txt
%doc %{gem_instdir irb}/doc
%doc %{gem_instdir irb}/README.md
%doc %{gem_instdir irb}/CONTRIBUTING.md
%doc %{gem_instdir irb}/EXTEND_IRB.md

%{_bindir}/rdoc%{major_minor_version}
%{_bindir}/ri%{major_minor_version}
%{gem_instdir rdoc}
%{gem_spec rdoc}
%{gem_plugin rdoc}
%{_mandir}/man1/ri%{major_minor_version}*

%dir %{gem_extdir_mri bigdecimal}
%{gem_extdir_mri bigdecimal}/bigdecimal.so
%{gem_extdir_mri bigdecimal}/gem.build_complete

%{gem_instdir bigdecimal}
%{gem_spec bigdecimal}

%{ruby_libdir}/io
%{ruby_libarchdir}/io/console.so
%{gem_instdir io-console}
%{gem_spec -d io-console}

%{ruby_libdir}/json*
%{ruby_libarchdir}/json
%{gem_instdir json}
%{gem_spec -d json}

%{ruby_libdir}/psych
%{ruby_libdir}/psych.rb
%{ruby_libarchdir}/psych.so
%{gem_spec -d psych}

%{_bindir}/bundle%{major_minor_version}
%{_bindir}/bundler%{major_minor_version}
%{ruby_libdir}/bundler.rb
%{ruby_libdir}/bundler
%{gem_instdir bundler}
%{gem_spec -d bundler}
%{_mandir}/man1/bundle*%{major_minor_version}.1*
%{_mandir}/man5/gemfile%{major_minor_version}.5*

%dir %{gem_instdir abbrev}
%license %{gem_instdir abbrev}/LICENSE.txt
%{gem_instdir abbrev}/bin
%{gem_libdir abbrev}
%{gem_spec abbrev}
%{gem_instdir abbrev}/Gemfile
%doc %{gem_instdir abbrev}/README.md
%{gem_instdir abbrev}/Rakefile

%dir %{gem_instdir base64}
%license %{gem_instdir base64}/BSDL
%license %{gem_instdir base64}/COPYING
%license %{gem_instdir base64}/LEGAL
%{gem_instdir base64}/sig
%{gem_libdir base64}
%{gem_spec base64}
%doc %{gem_instdir base64}/README.md

%dir %{gem_instdir benchmark}
%license %{gem_instdir benchmark}/BSDL
%license %{gem_instdir benchmark}/COPYING
%doc %{gem_instdir benchmark}/README.md
%{gem_instdir benchmark}/Gemfile
%{gem_instdir benchmark}/Rakefile
%{gem_instdir benchmark}/bin
%{gem_libdir benchmark}
%{gem_spec benchmark}

%dir %{gem_instdir csv}
%license %{gem_instdir csv}/LICENSE.txt
%doc %{gem_instdir csv}/NEWS.md
%{gem_libdir csv}
%{gem_spec csv}
%doc %{gem_instdir csv}/README.md
%doc %{gem_instdir csv}/doc

%dir %{gem_instdir drb}
%license %{gem_instdir drb}/LICENSE.txt
%{gem_libdir drb}
%{gem_instdir drb}/drb.gemspec
%{gem_spec drb}

%dir %{gem_instdir getoptlong}
%license %{gem_instdir getoptlong}/LICENSE.txt
%{gem_instdir getoptlong}/bin
%{gem_libdir getoptlong}
%{gem_instdir getoptlong}/sample
%{gem_spec getoptlong}
%{gem_instdir getoptlong}/Gemfile
%doc %{gem_instdir getoptlong}/README.md
%{gem_instdir getoptlong}/Rakefile

%dir %{gem_instdir fiddle}
%license %{gem_instdir fiddle}/LICENSE.txt
%doc %{gem_instdir fiddle}/README.md
%{gem_instdir fiddle}/Rakefile
%{gem_libdir fiddle}
%dir %{gem_extdir_mri fiddle}
%{gem_extdir_mri fiddle}/fiddle.so
%{gem_extdir_mri fiddle}/gem.build_complete
%{gem_instdir fiddle}/fiddle.gemspec
%{gem_spec fiddle}

%dir %{gem_instdir logger}
%license %{gem_instdir logger}/BSDL
%license %{gem_instdir logger}/COPYING
%doc %{gem_instdir logger}/README.md
%{gem_libdir logger}
%{gem_spec logger}

%dir %{gem_instdir matrix}
%license %{gem_instdir matrix}/BSDL
%license %{gem_instdir matrix}/COPYING
%{gem_libdir matrix}
%{gem_instdir matrix}/matrix.gemspec
%{gem_spec matrix}

%dir %{gem_instdir mutex_m}
%license %{gem_instdir mutex_m}/BSDL
%license %{gem_instdir mutex_m}/COPYING
%{gem_libdir mutex_m}
%{gem_instdir mutex_m}/sig
%{gem_spec mutex_m}
%doc %{gem_instdir mutex_m}/README.md

%dir %{gem_instdir net-ftp}
%license %{gem_instdir net-ftp}/BSDL
%license %{gem_instdir net-ftp}/COPYING
%{gem_instdir net-ftp}/Gemfile
%license %{gem_instdir net-ftp}/LICENSE.txt
%doc %{gem_instdir net-ftp}/README.md
%{gem_instdir net-ftp}/Rakefile
%{gem_libdir net-ftp}
%{gem_spec net-ftp}

%dir %{gem_instdir net-imap}
%license %{gem_instdir net-imap}/BSDL
%license %{gem_instdir net-imap}/COPYING
%{gem_instdir net-imap}/Gemfile
%license %{gem_instdir net-imap}/LICENSE.txt
%doc %{gem_instdir net-imap}/README.md
%{gem_instdir net-imap}/Rakefile
%{gem_instdir net-imap}/docs
%{gem_libdir net-imap}
%{gem_instdir net-imap}/rakelib
%{gem_instdir net-imap}/sample
%{gem_spec net-imap}

%dir %{gem_instdir net-pop}
%{gem_instdir net-pop}/Gemfile
%license %{gem_instdir net-pop}/LICENSE.txt
%doc %{gem_instdir net-pop}/README.md
%{gem_instdir net-pop}/Rakefile
%{gem_libdir net-pop}
%{gem_spec net-pop}

%dir %{gem_instdir net-smtp}
%doc %{gem_instdir net-smtp}/NEWS.md
%doc %{gem_instdir net-smtp}/README.md
%license %{gem_instdir net-smtp}/LICENSE.txt
%{gem_libdir net-smtp}
%{gem_spec net-smtp}

%dir %{gem_instdir nkf}
%{gem_extdir_mri nkf}
%license %{gem_instdir nkf}/LICENSE.txt
%{gem_instdir nkf}/bin
%{gem_libdir nkf}
%{gem_spec nkf}
%{gem_instdir nkf}/Gemfile
%doc %{gem_instdir nkf}/README.md
%{gem_instdir nkf}/Rakefile

%dir %{gem_instdir observer}
%license %{gem_instdir observer}/LICENSE.txt
%{gem_instdir observer}/bin
%{gem_libdir observer}
%exclude %{gem_cache observer}
%{gem_spec observer}
%{gem_instdir observer}/Gemfile
%doc %{gem_instdir observer}/README.md
%{gem_instdir observer}/Rakefile

%dir %{gem_instdir ostruct}
%license %{gem_instdir ostruct}/BSDL
%license %{gem_instdir ostruct}/COPYING
%doc %{gem_instdir ostruct}/README.md
%{gem_instdir ostruct}/Gemfile
%{gem_instdir ostruct}/Rakefile
%{gem_instdir ostruct}/bin
%{gem_libdir ostruct}
%{gem_instdir ostruct}/ostruct.gemspec
%{gem_spec ostruct}

%dir %{gem_instdir prime}
%license %{gem_instdir prime}/BSDL
%license %{gem_instdir prime}/COPYING
%doc %{gem_instdir prime}/README.md
%{gem_instdir prime}/Rakefile
%{gem_libdir prime}
%{gem_instdir prime}/sig
%{gem_instdir prime}/prime.gemspec
%{gem_spec prime}

%dir %{gem_instdir pstore}
%license %{gem_instdir pstore}/BSDL
%license %{gem_instdir pstore}/COPYING
%doc %{gem_instdir pstore}/README.md
%{gem_instdir pstore}/Gemfile
%{gem_instdir pstore}/Rakefile
%{gem_instdir pstore}/bin
%{gem_libdir pstore}
%{gem_spec pstore}

%{_bindir}/rdbg%{major_minor_version}
%dir %{gem_extdir_mri debug}
%{gem_extdir_mri debug}/gem.build_complete
%dir %{gem_extdir_mri debug}/debug
%{gem_extdir_mri debug}/debug/debug.so
%dir %{gem_instdir debug}
%exclude %{gem_instdir debug}/.*
%doc %{gem_instdir debug}/CONTRIBUTING.md
%{gem_instdir debug}/Gemfile
%license %{gem_instdir debug}/LICENSE.txt
%doc %{gem_instdir debug}/README.md
%{gem_instdir debug}/Rakefile
%doc %{gem_instdir debug}/TODO.md
%{gem_instdir debug}/exe
%{gem_libdir debug}
%{gem_instdir debug}/misc
%{gem_spec debug}

%dir %{gem_instdir readline}
%license %{gem_instdir readline}/BSDL
%license %{gem_instdir readline}/COPYING
%doc %{gem_instdir readline}/README.md
%{gem_libdir readline}
%{gem_spec readline}

%dir %{gem_instdir reline}
%license %{gem_instdir reline}/BSDL
%license %{gem_instdir reline}/COPYING
%license %{gem_instdir reline}/license_of_rb-readline
%doc %{gem_instdir reline}/README.md
%{gem_libdir reline}
%{gem_spec reline}

%dir %{gem_instdir repl_type_completor}
%license %{gem_instdir repl_type_completor}/LICENSE.txt
%{gem_libdir repl_type_completor}
%{gem_instdir repl_type_completor}/sig
%exclude %{gem_cache repl_type_completor}
%{gem_spec repl_type_completor}
%{gem_instdir repl_type_completor}/Gemfile
%doc %{gem_instdir repl_type_completor}/README.md
%{gem_instdir repl_type_completor}/Rakefile

%dir %{gem_instdir rinda}
%license %{gem_instdir rinda}/LICENSE.txt
%{gem_instdir rinda}/bin
%{gem_libdir rinda}
%{gem_spec rinda}
%{gem_instdir rinda}/Gemfile
%doc %{gem_instdir rinda}/README.md
%{gem_instdir rinda}/Rakefile

%dir %{gem_instdir resolv-replace}
%license %{gem_instdir resolv-replace}/LICENSE.txt
%{gem_instdir resolv-replace}/bin
%{gem_libdir resolv-replace}
%{gem_spec resolv-replace}
%{gem_instdir resolv-replace}/Gemfile
%doc %{gem_instdir resolv-replace}/README.md
%{gem_instdir resolv-replace}/Rakefile

%dir %{gem_instdir syslog}
%{gem_extdir_mri syslog}
%license %{gem_instdir syslog}/BSDL
%license %{gem_instdir syslog}/COPYING
%{gem_instdir syslog}/bin
%{gem_libdir syslog}
%exclude %{gem_cache syslog}
%{gem_spec syslog}
%{gem_instdir syslog}/Gemfile
%doc %{gem_instdir syslog}/README.md
%{gem_instdir syslog}/Rakefile

%{_bindir}/minitest%{major_minor_version}
%dir %{gem_instdir minitest}
%exclude %{gem_instdir minitest}/.*
%{gem_instdir minitest}/Manifest.txt
%{gem_instdir minitest}/design_rationale.rb
%{gem_instdir minitest}/bin
%{gem_libdir minitest}
%{gem_spec minitest}
%doc %{gem_instdir minitest}/History.rdoc
%doc %{gem_instdir minitest}/README.rdoc
%{gem_instdir minitest}/Rakefile
%{gem_instdir minitest}/test

%dir %{gem_instdir power_assert}
%exclude %{gem_instdir power_assert}/.*
%license %{gem_instdir power_assert}/BSDL
%license %{gem_instdir power_assert}/COPYING
%license %{gem_instdir power_assert}/LEGAL
%{gem_libdir power_assert}
%{gem_spec power_assert}
%{gem_instdir power_assert}/Gemfile
%doc %{gem_instdir power_assert}/README.md
%{gem_instdir power_assert}/Rakefile

%{_bindir}/rake%{major_minor_version}
%{gem_instdir rake}
%{gem_spec rake}
%{_mandir}/man1/rake%{major_minor_version}.1*

%{_bindir}/rbs%{major_minor_version}
%dir %{gem_extdir_mri rbs}
%{gem_extdir_mri rbs}/gem.build_complete
%{gem_extdir_mri rbs}/rbs_extension.so
%dir %{gem_instdir rbs}
%license %{gem_instdir rbs}/BSDL
%doc %{gem_instdir rbs}/CHANGELOG.md
%license %{gem_instdir rbs}/COPYING
%doc %{gem_instdir rbs}/README.md
%{gem_instdir rbs}/Rakefile
%{gem_instdir rbs}/Steepfile
%{gem_instdir rbs}/config.yml
%{gem_instdir rbs}/core
%doc %{gem_instdir rbs}/docs
%{gem_instdir rbs}/exe
%{gem_instdir rbs}/goodcheck.yml
%{gem_instdir rbs}/include
%{gem_libdir rbs}
%{gem_instdir rbs}/schema
%{gem_instdir rbs}/sig
%{gem_instdir rbs}/src
%{gem_instdir rbs}/stdlib
%{gem_spec rbs}

%{_bindir}/test-unit%{major_minor_version}
%dir %{gem_instdir test-unit}
%license %{gem_instdir test-unit}/BSDL
%license %{gem_instdir test-unit}/COPYING
%license %{gem_instdir test-unit}/PSFL
%{gem_libdir test-unit}
%{gem_instdir test-unit}/sample
%{gem_instdir test-unit}/bin
%{gem_spec test-unit}
%doc %{gem_instdir test-unit}/README.md
%{gem_instdir test-unit}/Rakefile
%doc %{gem_instdir test-unit}/doc

%dir %{gem_instdir racc}
%{_bindir}/racc%{major_minor_version}
%{gem_extdir_mri racc}
%license %{gem_instdir racc}/BSDL
%license %{gem_instdir racc}/COPYING
%doc %{gem_instdir racc}/ChangeLog
%lang(ja) %doc %{gem_instdir racc}/README.ja.rdoc
%doc %{gem_instdir racc}/README.rdoc
%doc %{gem_instdir racc}/TODO
%{gem_instdir racc}/bin
%doc %{gem_instdir racc}/doc
%{gem_libdir racc}
%{gem_spec racc}

%dir %{gem_instdir rexml}
%license %{gem_instdir rexml}/LICENSE.txt
%doc %{gem_instdir rexml}/NEWS.md
%doc %{gem_instdir rexml}/doc
%{gem_libdir rexml}
%{gem_spec rexml}
%doc %{gem_instdir rexml}/README.md

%dir %{gem_instdir rss}
%exclude %{gem_instdir rss}/.*
%license %{gem_instdir rss}/LICENSE.txt
%doc %{gem_instdir rss}/NEWS.md
%{gem_libdir rss}
%{gem_spec rss}
%doc %{gem_instdir rss}/README.md

%dir %{gem_instdir typeprof}
%{_bindir}/typeprof%{major_minor_version}
%exclude %{gem_instdir typeprof}/.*
%license %{gem_instdir typeprof}/LICENSE
%{gem_instdir typeprof}/bin
%{gem_instdir typeprof}/typeprof.conf.jsonc
%doc %{gem_instdir typeprof}/doc
%{gem_libdir typeprof}
%{gem_spec typeprof}
%doc %{gem_instdir typeprof}/README.md

%files rubygem-mysql2
%dir %{gem_instdir mysql2}
%{gem_extdir_mri mysql2}
%license %{gem_instdir mysql2}/LICENSE
%doc %{gem_instdir mysql2}/README.md
%doc %{gem_instdir mysql2}/CHANGELOG.md
%{gem_libdir mysql2}
%{gem_spec mysql2}
%exclude %{gem_instdir mysql2}/support

%files rubygem-pg
%dir %{gem_instdir pg}
%{gem_extdir_mri pg}
%{gem_libdir pg}
%{gem_spec pg}
%exclude %{gem_instdir pg}/ports
%license %{gem_instdir pg}/LICENSE
%license %{gem_instdir pg}/BSDL
%license %{gem_instdir pg}/POSTGRES

%doc %{gem_instdir pg}/CHANGELOG.md
%doc %{gem_instdir pg}/README.md
%lang(ja) %doc %{gem_instdir pg}/README.ja.md
%doc %{gem_instdir pg}/README-OS_X.rdoc
%doc %{gem_instdir pg}/README-Windows.rdoc
%doc %{gem_instdir pg}/Contributors.rdoc
%{gem_instdir pg}/Gemfile
%{gem_instdir pg}/Rakefile
%{gem_instdir pg}/certs
%{gem_instdir pg}/misc
%{gem_instdir pg}/rakelib
%{gem_instdir pg}/sample

%files doc -f .ruby-doc.en -f .ruby-doc.ja
%doc README.md
%{?with_systemtap:%doc ruby-exercise.stp}
%{_datadir}/ri

%files devel
%license BSDL
%license COPYING
%lang(ja) %license COPYING.ja
%license GPL
%license LEGAL

%{_includedir}/*
%{_libdir}/lib%{name_version}.so
%{_libdir}/pkgconfig/%{pkgname}-%{major_minor_version}.pc
