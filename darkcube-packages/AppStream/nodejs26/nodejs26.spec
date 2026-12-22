
Name:           nodejs26
Epoch:          1
Version:        26.12.1
Release:        3%{?dist}

Summary:        JavaScript runtime
License:        Apache-2.0 AND Artistic-2.0 AND BSD-2-Clause AND BSD-3-Clause AND BlueOak-1.0.0 AND CC-BY-3.0 AND CC0-1.0 AND ISC AND MIT
URL:            https://nodejs.org

%{load:%{_sourcedir}/nodejs.srpm.macros}

%nodejs_define_version node %{epoch}:%{version}-%{release} -p

%global nodejs_subpackage_release %{node_epoch}.%{node_version}.%{node_release}

%global node_soversion 147

%nodejs_define_version ada 4.0.0
%nodejs_define_version brotli 1.2.0
%nodejs_define_version c_ares 1.34.9
%nodejs_define_version histogram 0.12.0
%nodejs_define_version icu 78.3 -p
%nodejs_define_version libuv 1.52.1
%nodejs_define_version llhttp 9.4.3
%nodejs_define_version merve 1.2.2
%nodejs_define_version nghttp2 1.70.0
%nodejs_define_version nghttp3 1.18.0
%nodejs_define_version ngtcp2 1.25.0
%nodejs_define_version nodejs-punycode 2.1.0
%nodejs_define_version nodejs-undici 8.12.2
%nodejs_define_version npm 1:11.20.0-%{nodejs_subpackage_release}
%nodejs_define_version sqlite 3.54.0
%nodejs_define_version uvwasi 0.0.23
%nodejs_define_version v8 3:14.6.202.34-%{nodejs_subpackage_release} -p
%nodejs_define_version zlib 1.3.2.1-motley

%bcond all_deps_bundled %{with bootstrap}

%global _lto_cflags %{nil}

%if 0%{?__isa_bits} == 64
%global _so_arch_suffix ()(64bit)
%endif
%global nodejs_datadir  %{_datarootdir}/node-%{node_version_major}
%global nodejs_common_sitelib %{_prefix}/lib/node_modules
%global nodejs_private_sitelib %{_prefix}/lib/node_modules_%{node_version_major}

ExclusiveArch:  %{nodejs_arches}
ExcludeArch:    %{ix86}

BuildRequires:  rust-toolset

BuildRequires:  chrpath
BuildRequires:  git-core
BuildRequires:  jq
BuildRequires:  nodejs-packaging
BuildRequires:  clang >= 10.0, llvm, pkgconf, ninja-build
BuildRequires:  libatomic

BuildRequires:  python%{python3_pkgversion}-devel
BuildRequires:  %{py3_dist setuptools jinja2}
BuildRequires:  pkgconfig(openssl) >= 3.0.2
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%nodejs_declare_bundled -a  ada
%nodejs_declare_bundled -a  brotli      -plibbrotlidec,libbrotlienc
%nodejs_declare_bundled -a  c-ares	-sc-ares-devel
%nodejs_declare_bundled -a  histogram
%nodejs_declare_bundled -a  icu
%nodejs_declare_bundled -a  libuv
%nodejs_declare_bundled -a  llhttp
%nodejs_declare_bundled -a  merve
%nodejs_declare_bundled -a  nghttp2
%nodejs_declare_bundled -a  nghttp3
%nodejs_declare_bundled -a  ngtcp2
%nodejs_declare_bundled -a  nodejs-punycode -npunycode
%nodejs_declare_bundled -a  nodejs-undici
%nodejs_declare_bundled -a  sqlite      -psqlite3
%nodejs_declare_bundled -a  uvwasi
%nodejs_declare_bundled -a  v8
%nodejs_declare_bundled -a  zlib        -p
Requires:   ca-certificates
Requires:   %{name}-libs%{?_isa}      = %{node_evr}
Recommends: %{name}-docs              = %{node_evr}
Recommends: %{name}-full-i18n%{?_isa} = %{node_evr}
Recommends: %{name}-npm              >= %{npm_evr}
Provides:   nodejs(abi) = %{node_soversion}, nodejs(abi%{node_version_major}) = %{node_soversion}
Provides:   nodejs(engine) = %{node_version}

Source:         node-v%{node_version}-stripped.tar.gz
Source001:      https://github.com/unicode-org/icu/releases/download/release-%{icu_version_major}.%{icu_version_minor}/icu4c-%{icu_version_major}.%{icu_version_minor}-data-bin-b.zip
Source002:      https://github.com/unicode-org/icu/releases/download/release-%{icu_version_major}.%{icu_version_minor}/icu4c-%{icu_version_major}.%{icu_version_minor}-data-bin-l.zip
Source003:      nodejs.pc.in
Source004:      v8.pc.in
Source005:      npmrc.in
Source010:      test-runner.sh
Source011:      test-should-pass.txt
Source020:      i18n-btest402.js
Source100:      packaging-scripts.tar.gz
Source101:      nodejs.srpm.macros

%patchlist
0001-Remove-unused-OpenSSL-config.patch
0001-fips-disable-options.patch
0001-fix-build-with-shared-brotli.patch

0001-Update-brace-expansion-to-5.0.12.patch
0001-npm-update-undici-to-6.29.1.patch

%description
Node.js is a platform built on Chrome's JavaScript runtime
for easily building fast, scalable network applications.
Node.js uses an event-driven, non-blocking I/O model that
makes it lightweight and efficient, perfect for data-intensive
real-time applications that run across distributed devices.

%package        devel
Summary:        JavaScript runtime – development headers
Requires:       nodejs%{node_version_major}%{?_isa} = %{node_evr}
Requires:       nodejs%{node_version_major}-libs%{?_isa} = %{node_evr}
Requires:       nodejs-packaging
Requires:       openssl-devel%{?_isa}
%{!?with_bundled_brotli:Requires: brotli-devel%{?_isa}}
%{!?with_bundled_libuv:Requires: libuv-devel%{?_isa}}
%{!?with_bundled_zlib:Requires: zlib-devel%{?_isa}}
Provides:       nodejs-devel = %{node_evr}

Provides: alternative-for(nodejs-devel) = %{node_evr}
Conflicts: alternative-for(nodejs-devel)
Conflicts: nodejs-devel-pkg

%description    devel
Development headers for the Node.js JavaScript runtime.

%package -n     v8-%{v8_version_major}.%{v8_version_minor}-devel
Summary:        v8 – development headers
Epoch:          %{v8_epoch}
Version:        %{v8_version}
Release:        %{v8_release}

Requires:       nodejs%{node_version_major}-devel%{?_isa} = %{node_evr}
Requires:       nodejs%{node_version_major}-libs%{?_isa}  = %{node_evr}
Provides:       v8-devel = %{v8_evr}
Obsoletes:      v8-devel <= 2:10.2.154, v8-314-devel <= 2:3.14

%description -n v8-%{v8_version_major}.%{v8_version_minor}-devel
Development headers for the v8 runtime.

%package        libs
Summary:        Node.js and v8 libraries
Provides:       v8 = %{v8_evr}
Provides:       v8%{?_isa} = %{v8_evr}
Obsoletes:      v8 < 1:6.7.17-10
Provides:       libv8.so.%{v8_version_major}%{?_so_arch_suffix} = %{v8_epoch}:%{v8_version}
Provides:       libv8_libbase.so.%{v8_version_major}%{?_so_arch_suffix} = %{v8_epoch}:%{v8_version}
Provides:       libv8_libplatform.so.%{v8_version_major}%{?_so_arch_suffix} = %{v8_epoch}:%{v8_version}

%description    libs
Libraries to support Node.js and provide stable v8 interfaces.

%package        full-i18n
Summary:        Non-English locale data for Node.js
Requires:       nodejs%{node_version_major}%{?_isa} = %{node_evr}

%description    full-i18n
Optional data files to provide full ICU support for Node.js.
Remove this package to save space if non-English locales are not needed.

%package        docs
Summary:        Node.js API documentation
BuildArch:      noarch
Requires(meta): nodejs%{node_version_major} = %{node_evr}

%description    docs
The API documentation for the Node.js JavaScript runtime.

%package        npm
Summary:        Node.js Package Manager
Epoch:          %{npm_epoch}
Version:        %{npm_version}
Release:        %{npm_release}

BuildArch:      noarch
Requires:       nodejs%{node_version_major}         = %{node_evr}
Recommends:     nodejs%{node_version_major}-docs    = %{node_evr}
Provides:       npm(npm) = %{npm_version}

%description    npm
npm is a package manager for node.js. You can use it to install and publish
your node programs. It manages dependencies and does other cool stuff.

%prep
%autosetup -n node-v%{node_version} -S git_am
readonly -a devendored_paths=(
    deps/v8/third_party/jinja2 tools/inspector_protocol/jinja2
    %{?!with_bundled_brotli:deps/brotli}
    %{?!with_bundled_c_ares:deps/cares}
    %{?!with_bundled_libuv:deps/uv}
    %{?!with_bundled_merve:deps/merve}
    %{?!with_bundled_nodejs_undici:deps/undici}
    %{?!with_bundled_sqlite:deps/sqlite}
    %{?!with_bundled_zlib:deps/zlib}
)
rm -rf "${devendored_paths[@]}"

readonly -a potential_python_scripts=(
    $(grep --recursive --files-with-matches --max-count=1 python)
)
%py3_shebang_fix "${potential_python_scripts[@]}"

%build

pushd deps/crates
%cargo_vendor_manifest
popd
mv deps/crates/cargo-vendor.txt .

mkdir -p %{_builddir}/.libatomic
ln -sf %{_libdir}/libatomic.so.1 %{_builddir}/.libatomic/libatomic.so

readonly -a extra_cflags=(
    -g1
    -D_LARGEFILE_SOURCE -D_FILE_OFFSET_BITS=64
    -DOPENSSL_NO_ENGINE
    -O3
    -fno-optimize-sibling-calls
)
readonly -a configure_flags=(
    --verbose --ninja
    --prefix=%{_prefix} --shared --libdir=%{_lib}
    --shared-openssl
    --openssl-is-fips
    --openssl-conf-name=openssl_conf
    --openssl-use-def-ca-store
    %{?!with_bundled_brotli:--shared-brotli}
    %{?!with_bundled_c_ares:--shared-cares}
    %{?!with_bundled_libuv:--shared-libuv}
    %{?!with_bundled_sqlite:--shared-sqlite}
    %{?!with_bundled_zlib:--shared-zlib}
%if %{without bundled_merve}
    --shared-builtin-merve/lexer-path=%{nodejs_common_sitelib}/merve/lexer.js
    --shared-builtin-merve/dist/lexer-path=%{nodejs_common_sitelib}/merve/dist/lexer.js
%endif
%if %{without bundled_nodejs_undici}
    --shared-builtin-undici/undici-path=%{nodejs_common_sitelib}/undici/loader.js
%endif
    --with-intl=small-icu --with-icu-default-data-dir=%{nodejs_datadir}/icudata
    --use-prefix-to-find-headers
)
export CC=clang CXX=clang++ AR=llvm-ar RANLIB=llvm-ranlib
export CFLAGS="${CFLAGS} ${extra_cflags[*]}" CXXFLAGS="${CXXFLAGS} ${extra_cflags[*]}"
export LDFLAGS="${LDFLAGS} -L%{_builddir}/.libatomic"
%python3 configure.py "${configure_flags[@]}"
%ninja_build -C out/Release

%install
mkconfig() {
    local -ra replace_opts=(
        -e 's;@INCLUDEDIR@;%{_includedir};g'
        -e 's;@LIBDIR@;%{_libdir};g'
        -e 's;@NODEJS_VERSION@;%{node_version};g'
        -e 's;@PREFIX@;%{_prefix};g'
        -e 's;@PYTHON3@;%{python3};g'
        -e 's;@SYSCONFDIR@;%{_sysconfdir};g'
        -e 's;@V8_VERSION@;%{v8_version};g'
    )

    sed --regexp-extended "${replace_opts[@]}" "$@"
}

%{python3} tools/install.py install --dest-dir="${RPM_BUILD_ROOT}" --prefix="%{_prefix}"

chmod 0755       "${RPM_BUILD_ROOT}%{_bindir}/node"
chrpath --delete "${RPM_BUILD_ROOT}%{_bindir}/node"

pushd "${RPM_BUILD_ROOT}%{_libdir}"
ln -srf libnode.so.%{node_soversion} libnode.so
for soname in libv8{,_libbase,_libplatform}; do
    ln -srf libnode.so.%{node_soversion} "${soname}.so.%{v8_version_major}.%{v8_version_minor}"
    ln -srf libnode.so.%{node_soversion} "${soname}.so"
done
popd  # from ${RPM_BUILD_ROOT}%%{_libdir}

pushd "${RPM_BUILD_ROOT}%{_includedir}"
for header in node/libplatform node/v8*.h node/cppgc; do
    ln -srf "${header}" "$(basename "${header}")"
done
mv node/config.gypi node/config-%{_arch}.gypi
popd  # ${RPM_BUILD_ROOT}%%{_includedir}

install -p -Dt "${RPM_BUILD_ROOT}%{nodejs_datadir}" common.gypi

readonly PKGCONFDIR="${RPM_BUILD_ROOT}%{_libdir}/pkgconfig"
mkdir -p "${PKGCONFDIR}"
mkconfig -e 's;@PKGCONFNAME@;nodejs-%{node_version_major};g' \
    <%{SOURCE3} >"${PKGCONFDIR}/nodejs-%{node_version_major}.pc"
mkconfig -e 's;@PKGCONFNAME@;v8-%{v8_version_major}.%{v8_version_minor};g' \
    <%{SOURCE4} >"${PKGCONFDIR}/v8-%{v8_version_major}.%{v8_version_minor}.pc"

mkdir -p "${RPM_BUILD_ROOT}%{_pkgdocdir}/html"
cp -pr doc/* "${RPM_BUILD_ROOT}%{_pkgdocdir}/html"
rm -f "${RPM_BUILD_ROOT}%{_pkgdocdir}/html/node.1"

pushd "${RPM_BUILD_ROOT}%{_defaultdocdir}"
mv -t "${RPM_BUILD_ROOT}%{_pkgdocdir}" node/gdbinit node/lldb_commands.py
popd  # from ${RPM_BUILD_ROOT}%%{_defaultdocdir}

if test "$(%{python3} -Ic 'import sys; print(sys.byteorder)')" = "little"; then
readonly icu_source='%{SOURCE2}' icu_data_file='icudt%{icu_version_major}l.dat'
else
readonly icu_source='%{SOURCE1}' icu_data_file='icudt%{icu_version_major}b.dat'
fi
readonly icu_data_dir="${RPM_BUILD_ROOT}%{nodejs_datadir}/icudata"
readonly icu_doc_dir="full-icu"

unzip -od "${icu_data_dir}" "${icu_source}" "${icu_data_file}"
unzip -od "${icu_doc_dir}"  "${icu_source}" -x "${icu_data_file}"

declare NPM_DIR="${RPM_BUILD_ROOT}%{nodejs_common_sitelib}/npm"
find "${NPM_DIR}" \
    -not -path "${NPM_DIR}/bin/*" \
    -not -path "${NPM_DIR}/node_modules/node-gyp/bin/node-gyp.js" \
    -not -path "${NPM_DIR}/node_modules/@npmcli/run-script/lib/node-gyp-bin/node-gyp" \
    -type f -executable \
    -execdir chmod -x '{}' +

rm -f "${NPM_DIR}/.npmrc"
mkconfig <%{SOURCE5} >"${NPM_DIR}/npmrc"

mkdir -p "${RPM_BUILD_ROOT}%{_pkgdocdir}/npm/"
cp -prt  "${RPM_BUILD_ROOT}%{_pkgdocdir}/npm/" deps/npm/docs
rm -rf  "${NPM_DIR}/docs"
ln -srf "${RPM_BUILD_ROOT}%{_pkgdocdir}/npm/docs" "${NPM_DIR}/docs"
mkdir -p "${RPM_BUILD_ROOT}%{_mandir}"
cp -prt  "${RPM_BUILD_ROOT}%{_mandir}" deps/npm/man/*
rm -rf  "${NPM_DIR}/man"
ln -srf "${RPM_BUILD_ROOT}%{_mandir}" "${NPM_DIR}/man"

readonly NODE_BIN='%{_bindir}/node-%{node_version_major}'
mv "${RPM_BUILD_ROOT}%{_bindir}/node" "${RPM_BUILD_ROOT}%{_bindir}/node-%{node_version_major}"

mv "${RPM_BUILD_ROOT}%{nodejs_common_sitelib}" "${RPM_BUILD_ROOT}%{nodejs_private_sitelib}"
declare NPM_DIR="${RPM_BUILD_ROOT}%{nodejs_private_sitelib}/npm"

readonly SHEBANG_ERE='^#!/usr/bin/(env\s+)?node\b'
readonly SHEBANG_FIX='#!%{_bindir}/node-%{node_version_major}'
readonly -a npm_bin_dirs=("${NPM_DIR}/bin" "${NPM_DIR}/node_modules")

find "${npm_bin_dirs[@]}" -type f \
| xargs grep --extended-regexp --files-with-matches "${SHEBANG_ERE}" \
| xargs sed --regexp-extended --in-place "s;${SHEBANG_ERE};${SHEBANG_FIX};"

readonly -a known_shell_scripts=(
    "${NPM_DIR}/bin/node-gyp-bin/node-gyp"
    "${NPM_DIR}/node_modules/@npmcli/run-script/lib/node-gyp-bin/node-gyp"
)
sed --regexp-extended --in-place 's;\bnode(\s);%{_bindir}/node-%{node_version_major}\1;' "${known_shell_scripts[@]}"

relink_bin() {
    local -r basename="${1?No link basename provided!}"
    local -r source="${2?No link source provided!}"

    ln -srf "${source}" "${RPM_BUILD_ROOT}%{_bindir}/${basename}-%{node_version_major}"
    rm -f   "${RPM_BUILD_ROOT}%{_bindir}/${basename}"
}
relink_bin npm "${NPM_DIR}/bin/npm-cli.js"
relink_bin npx "${NPM_DIR}/bin/npx-cli.js"

readonly VERSIONED_MANDIR="${RPM_BUILD_ROOT}%{nodejs_datadir}/man"
mkdir -p "${VERSIONED_MANDIR}"
mv    -t "${VERSIONED_MANDIR}" "${RPM_BUILD_ROOT}%{_mandir}"/man?
readonly COMPRESS=${COMPRESS:-gzip -9 -n}
find "${VERSIONED_MANDIR}" -type f -name '*.[123456789]' -execdir ${COMPRESS} '{}' +
ln -srfn "${VERSIONED_MANDIR}" "${NPM_DIR}/man"
mkdir -p "${RPM_BUILD_ROOT}%{_mandir}/man1"
ln -srf  "${VERSIONED_MANDIR}/man1/node.1.gz" "${RPM_BUILD_ROOT}%{_mandir}/man1/node-%{node_version_major}.1.gz"
ln -srf  "${VERSIONED_MANDIR}/man1/npm.1.gz" "${RPM_BUILD_ROOT}%{_mandir}/man1/npm-%{node_version_major}.1.gz"
ln -srf  "${VERSIONED_MANDIR}/man1/npx.1.gz" "${RPM_BUILD_ROOT}%{_mandir}/man1/npx-%{node_version_major}.1.gz"

%check
export LD_LIBRARY_PATH="${RPM_BUILD_ROOT}%{_libdir}:${LD_LIBRARY_PATH}"

node() {
    "${RPM_BUILD_ROOT}%{_bindir}/node-%{node_version_major}" \
        --icu-data-dir="${RPM_BUILD_ROOT}%{nodejs_datadir}/icudata" \
    "$@"
}
npm() {
    node "${RPM_BUILD_ROOT}%{_bindir}/npm-%{node_version_major}" "$@"
}

node -e 'require("assert").equal(process.versions.node, "%{node_version}")'
node -e 'require("assert").equal(process.versions.v8.replace(/-node\.\d+$/, ""), "%{v8_version}")'
%if %{with bundled_c_ares}
node -e 'require("assert").equal(process.versions.ares.replace(/-DEV$/, ""), "%{c_ares_version}")'
%endif
%if %{with bundled_punycode}
node --no-deprecation -e 'require("assert").equal(require("punycode").version, "%{nodejs_punycode_version}")'
%endif

npm version --json | jq --exit-status '.npm == "%{npm_version}"'

node '%{SOURCE20}'
npm config list --json | jq --exit-status '.["update-notifier"] == false'

%files
%doc        README.md CHANGELOG.md GOVERNANCE.md onboarding.md
%license    LICENSE
%license    cargo-vendor.txt
%dir        %{nodejs_datadir}/
%dir        %{nodejs_datadir}/man/
%dir        %{nodejs_datadir}/man/man1/
%dir        %{nodejs_private_sitelib}/
%{_bindir}/node-%{node_version_major}
%{nodejs_datadir}/man/man1/node.1*
%{_mandir}/man1/node-%{node_version_major}.1*

%files      libs
%license    LICENSE
%{_libdir}/libnode.so.%{node_soversion}
%{_libdir}/libv8.so.%{v8_version_major}.%{v8_version_minor}
%{_libdir}/libv8_libbase.so.%{v8_version_major}.%{v8_version_minor}
%{_libdir}/libv8_libplatform.so.%{v8_version_major}.%{v8_version_minor}

%files      devel
%license    LICENSE
%dir        %{nodejs_datadir}/
%{_includedir}/node/
%{_libdir}/libnode.so
%{_libdir}/pkgconfig/nodejs-%{node_version_major}.pc
%{_pkgdocdir}/gdbinit
%{_pkgdocdir}/lldb_commands.py
%{nodejs_datadir}/common.gypi

%files -n   v8-%{v8_version_major}.%{v8_version_minor}-devel
%license    LICENSE
%{_includedir}/cppgc
%{_includedir}/libplatform
%{_includedir}/v8*.h
%{_libdir}/libv8.so
%{_libdir}/libv8_libbase.so
%{_libdir}/libv8_libplatform.so
%{_libdir}/pkgconfig/v8-%{v8_version_major}.%{v8_version_minor}.pc

%files      full-i18n
%doc        full-icu/icu4c-%{icu_version_major}.%{icu_version_minor}-data-bin-?-README.md
%license    full-icu/LICENSE
%dir        %{nodejs_datadir}/
%{nodejs_datadir}/icudata/

%files      npm
%doc        deps/npm/README.md
%license    deps/npm/LICENSE
%dir        %{nodejs_datadir}/
%dir        %{nodejs_private_sitelib}/
%{_bindir}/npm-%{node_version_major}
%{_bindir}/npx-%{node_version_major}
%{_mandir}/man1/npm-%{node_version_major}.1*
%{_mandir}/man1/npx-%{node_version_major}.1*
%{nodejs_datadir}/man
%{nodejs_private_sitelib}/npm/
%exclude    %{nodejs_datadir}/man/man1/node*.1*

%files      docs
%doc        doc/README.md
%license    LICENSE
%dir        %{_pkgdocdir}
%{_pkgdocdir}/html/
%{_pkgdocdir}/npm/
