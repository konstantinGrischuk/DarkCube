%global disable_toolsets  0

%global debug_build       0

%if 0%{?rhel} > 9
%global dictionarydir hunspell
%else
%global dictionarydir myspell
%endif

%{lua:
function dist_to_rhel_minor(str, start)
  match = string.match(str, ".module%+el8.%d+")
  if match then
     return string.sub(match, 13)
  end
  match = string.match(str, ".el8_%d+")
  if match then
     return string.sub(match, 6)
  end
  match = string.match(str, ".el8")
  if match then
     return 10
  end
  match = string.match(str, ".module%+el9.%d+")
  if match then
     return string.sub(match, 13)
  end
  match = string.match(str, ".el9_%d+")
  if match then
     return string.sub(match, 6)
  end
  match = string.match(str, ".el9")
  if match then
     return 9
  end
  match = string.match(str, ".el10_%d+")
  if match then
     return string.sub(match, 7)
  end
  match = string.match(str, ".el10")
  if match then
     return 3
  end
  return -1
end}

%global rhel_minor_version %{lua:print(dist_to_rhel_minor(rpm.expand("%dist")))}

%global system_nss        1
%global bundle_nss        0

%if 0%{?rhel} == 8
  %if %{rhel_minor_version} <= 8
    %global bundle_nss        1
    %global system_nss        1
  %endif
%endif

%if 0%{?rhel} == 9
  %if %{rhel_minor_version} < 6
    %global bundle_nss        1
    %global system_nss        1
  %endif
%endif

%global dts_version       11
%global llvm_version      7.0
%global nspr_version      4.39
%global nspr_version_max  4.40
%global nss_version       3.124
%global nss_version_max   3.125
%global rust_version      1.84
%global system_libjpeg    0
%global system_libvpx     0
%if 0%{?rhel} >= 9
%global system_libjpeg    1
%endif

%global use_dts           0
%global use_gcc_ts        0
%global use_nodejs_scl    0
%global use_python3_scl   0

%global nodejs_build_req  nodejs

%if 0%{?rhel} > 7 && 0%{?rhel} < 10
  %global use_gcc_ts       1
  %global gts_version      14
%endif

%if 0%{?rhel} == 7
  %global use_dts          1
  %global use_nodejs_scl   1
  %global nodejs_build_req rh-nodejs10-nodejs
  %global llvm_version     11.0
  %global use_python3_scl  1
%endif

%if 0%{?disable_toolsets}
%global use_dts           0
%global use_nodejs_scl    0
%global use_python3_scl   0
%endif

%global use_openssl_for_librnp 1
%if (0%{?rhel} == 8 && %{rhel_minor_version} < 4)
  %global use_openssl_for_librnp 0
%endif

%define thunderbird_app_id \{3550f703-e582-4d05-9a08-453d09bdfdc6\}
%global mozappdir            %{_libdir}/thunderbird
%global langpackdir          %{mozappdir}/extensions
%define bundled_install_path %{mozappdir}/bundled
%global pre_version          esr

%bcond_without langpacks

%global __provides_exclude_from ^%{mozappdir}
%global __requires_exclude ^(%%(find %{buildroot}%{mozappdir} -name '*.so' | xargs -n1 basename | sort -u | paste -s -d '|' -))

Summary:        Mozilla Thunderbird mail/newsgroup client
Name:           thunderbird
Version:        153.6.0
Release:        1%{?dist}
URL:            http://www.mozilla.org/projects/thunderbird/
License:        MPLv1.1 or GPLv2+ or LGPLv2+

%if 0%{?rhel} >= 9
ExcludeArch:    %{ix86}
%endif
%if 0%{?rhel} == 8
  %if %{rhel_minor_version} == 1
ExcludeArch:    %{ix86} s390x aarch64
  %else
    %if %{rhel_minor_version} == 2
ExcludeArch:    %{ix86} s390x
    %else
ExcludeArch:    %{ix86}
    %endif
  %endif
%endif

Source0:        thunderbird-%{version}%{?pre_version}%{?buildnum}.processed-source.tar.xz
%if %{with langpacks}
Source1:        thunderbird-langpacks-%{version}%{?pre_version}-20261029.tar.xz
%endif
Source2:        cbindgen-vendor.tar.xz
Source3:        process-official-tarball
Source10:       thunderbird-mozconfig
Source12:       thunderbird-darkcube-default-prefs.js
Source20:       thunderbird.desktop
Source21:       thunderbird.sh.in
Source24:       mozilla-api-key
Source25:       thunderbird-symbolic.svg
Source27:       google-api-key
Source32:       node-stdout-nonblocking-wrapper
Source33:       thunderbird.appdata.xml.in
Source35:       google-loc-api-key
Source401:      nss-setup-flags-env.inc
Source402:      nspr-4.36.0-2.el8_2.src.rpm
Source403:      nss-3.112.0-4.el8_2.src.rpm
Source404:      nss-3.112.0-1.el9_4.src.rpm

Patch01:        build-disable-elfhack.patch
Patch03:        build-big-endian-errors.patch
Patch14:        build-nss-version.patch
Patch18:        gb18030-detect.patch

Patch21:        disable-openpgp-in-thunderbird.patch
Patch22:        rust-file-removal.patch
Patch23:        build-cargo-lock-version.patch
Patch24:        build-annobin-fix.patch

Patch51:        mozilla-bmo1170092.patch

Patch103:       mozilla-bmo1504834-part1.patch
Patch104:       mozilla-bmo1504834-part3.patch
Patch105:       mozilla-bmo849632.patch
Patch106:       mozilla-bmo998749.patch
Patch107:       mozilla-bmo1716707-swizzle.patch
Patch108:       mozilla-bmo1716707-svg.patch
Patch109:       mozilla-bmo1789216-disable-av1.patch
Patch110:       build-libaom.patch
Patch111:       av1-else-condition-add.patch
Patch112:       mozilla-bmo2085342-icu-big-endian.patch
Patch113:       expat-285.patch

Patch120:       thunderbird-integrate-ml-dsa-signature-verification-for-pkix-certificate-chain-validation.patch
Patch121:       thunderbird-add-ml-dsa-certificate-support-to-certviewer.patch
Patch122:       thunderbird-enable-ml-dsa-signature-verification-for-certificate-chain-validation.patch
Patch123:       thunderbird-enable-ml-dsa-in-manager-ssl.patch
Patch124:       thunderbird-add-mlkem768-secp256r1-support.patch
Patch125:       thunderbird-fix-ml-dsa-certificate-signature-algorithm-validation.patch

Patch130:       rnp-update-pqc-draft-to-version-12.patch
Patch131:       rnp-add-openssl-pqc-backend.patch
Patch132:       rnp-export-both-tradional-and-pqc-subkeys.patch
Patch133:       thunderbird-build-rnp-with-pqc-backend.patch
Patch134:       thunderbird-add-pqc-support-to-openpgp.patch

Patch151:       firefox-enable-addons.patch
Patch152:       rhbz-1173156.patch
Patch153:       firefox-nss-addon-hack.patch

Patch154:       rhbz-1354671.patch

%if %{?system_nss} && !0%{?bundle_nss}
BuildRequires:  pkgconfig(nspr) >= %{nspr_version}
BuildRequires:  pkgconfig(nspr) < %{nspr_version_max}
BuildRequires:  pkgconfig(nss) >= %{nss_version}
BuildRequires:  pkgconfig(nss) < %{nss_version_max}
BuildRequires:  nss-static >= %{nss_version}
BuildRequires:  nss-static < %{nss_version_max}
%endif

%if %{?system_libvpx}
BuildRequires:  libvpx-devel >= 1.8.2
%endif

BuildRequires:  bzip2-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
%if %{?system_libjpeg}
BuildRequires:  libjpeg-devel
%endif
BuildRequires:  libstdc++-devel
BuildRequires:  libstdc++-static
BuildRequires:  m4
BuildRequires:  make
BuildRequires:  nasm >= 1.13
BuildRequires:  %{nodejs_build_req} >= 10.21
BuildRequires:  pciutils-libs
BuildRequires:  perl-interpreter
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(dri)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(krb5)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libffi)
BuildRequires:  pkgconfig(libnotify)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(libstartup-notification-1.0)
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(xt)
BuildRequires:  pkgconfig(xtst)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  zip
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if 0%{?rhel} == 7
%if 0%{?use_python3_scl}
BuildRequires:  rh-python38-python-devel
BuildRequires:  rh-python38-python-setuptools
BuildRequires:  scl-utils
%endif
BuildRequires:  findutils
%else
BuildRequires:  pipewire-devel
%endif

%if 0%{?rhel} == 8
BuildRequires:  cargo
BuildRequires:  clang-libs >= %{llvm_version}
BuildRequires:  clang-devel >= %{llvm_version}
BuildRequires:  clang >= %{llvm_version}
BuildRequires:  llvm-devel >= %{llvm_version}
BuildRequires:  llvm >= %{llvm_version}
  %if 0%{?disable_toolsets} == 0
BuildRequires:  python38-devel
BuildRequires:  python38-setuptools
  %endif
BuildRequires:  rustfmt >= %{rust_version}
BuildRequires:  rust >= %{rust_version}
%endif

%if 0%{?rhel} >= 9
BuildRequires:  cargo
BuildRequires:  clang clang-libs llvm llvm-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  rust
%endif

%if 0%{?use_dts}
BuildRequires:  devtoolset-%{dts_version}-gcc
BuildRequires:  devtoolset-%{dts_version}-gcc-c++
BuildRequires:  devtoolset-%{dts_version}-libatomic-devel
%endif

%if 0%{?bundle_nss}
BuildRequires:    gawk
BuildRequires:    gcc-c++
BuildRequires:    nss-softokn
BuildRequires:    perl-interpreter
BuildRequires:    pkgconfig
BuildRequires:    psmisc
BuildRequires:    sqlite-devel
BuildRequires:    xmlto
BuildRequires:    zlib-devel
%endif

%if 0%{?use_gcc_ts}
BuildRequires: gcc-toolset-%{gts_version}-runtime
BuildRequires: gcc-toolset-%{gts_version}-binutils
BuildRequires: gcc-toolset-%{gts_version}-gcc
BuildRequires: gcc-toolset-%{gts_version}-gcc-plugin-annobin
BuildRequires: gcc-toolset-%{gts_version}-gcc-c++
%endif

%if %{?use_openssl_for_librnp}
BuildRequires:  pkgconfig(openssl)
%endif

Requires:       p11-kit-trust
Requires:       pciutils-libs

%if %{?system_nss} && !0%{?bundle_nss}
Requires:       nspr >= %{nspr_version}
Requires:       nss >= %{nss_version}
%endif

Obsoletes:      mozilla <= 37:1.7.13
Provides:       webclient

Provides: bundled(angle)
Provides: bundled(aom)
Provides: bundled(asn1js)
Provides: bundled(bergamot-translator)
Provides: bundled(brotli)
Provides: bundled(cairo)
Provides: bundled(cfworker)
Provides: bundled(cld2)
Provides: bundled(content_analysis_sdk)
Provides: bundled(d3)
Provides: bundled(double-conversion)
Provides: bundled(expat)
Provides: bundled(fathom)
Provides: bundled(fdlibm)
Provides: bundled(fluent.migratetb)
Provides: bundled(fmt)
Provides: bundled(function2)
Provides: bundled(graphite2)
Provides: bundled(harfbuzz)
Provides: bundled(hunspell)
Provides: bundled(icaljs)
Provides: bundled(irregexp)
Provides: bundled(json-c)
Provides: bundled(jsoncpp)
Provides: bundled(libaom)
Provides: bundled(libcubeb)
Provides: bundled(libdav1d)
Provides: bundled(libmkv)
Provides: bundled(libnestegg)
Provides: bundled(libogg)
Provides: bundled(libopus)
Provides: bundled(libpng)
Provides: bundled(libsoundtouch)
Provides: bundled(libspeex_resampler)
Provides: bundled(libvorbis)
Provides: bundled(libvpx)
Provides: bundled(libwebp)
Provides: bundled(libyuv)
Provides: bundled(lit)
Provides: bundled(msgpack)
Provides: bundled(openvr)
Provides: bundled(ots)
Provides: bundled(pdfjs)
Provides: bundled(perfetto)
Provides: bundled(picosha2)
Provides: bundled(PKI.js)
Provides: bundled(qrcode)
Provides: bundled(reader)
Provides: bundled(rlbox)
Provides: bundled(rnp)
Provides: bundled(sax-js)
Provides: bundled(schemas)
Provides: bundled(simde)
Provides: bundled(source-map)
Provides: bundled(sqlite-vec)
Provides: bundled(sqlite3)
Provides: bundled(transformers)
Provides: bundled(wasm2c_sandbox_compiler)
Provides: bundled(wgpu_bindings)
Provides: bundled(widevine-adapter)
Provides: bundled(wllama)
Provides: bundled(woff2)
Provides: bundled(xsimd)
Provides: bundled(zstd)
Provides: bundled(chromium)
Provides: bundled(gemmology)
Provides: bundled(glibc_hack)
Provides: bundled(libepoxy)
Provides: bundled(libsrtp)
Provides: bundled(nICEr)
Provides: bundled(src)

%if 0%{?bundle_nss}
Provides: bundled(nss) = %{nss_version}
Provides: bundled(nspr) = %{nspr_version}
%endif

Provides: bundled(crate(aa-stroke)) = 0.1.0
Provides: bundled(crate(adblock)) = 0.12.1
Provides: bundled(crate(adler2)) = 2.0.1
Provides: bundled(crate(aho-corasick)) = 1.1.0
Provides: bundled(crate(allocator-api2)) = 0.2.21
Provides: bundled(crate(alsa)) = 0.9.1
Provides: bundled(crate(alsa-sys)) = 0.3.1
Provides: bundled(crate(ansi_term)) = 0.12.1
Provides: bundled(crate(anyhow)) = 1.0.103
Provides: bundled(crate(app_units)) = 0.7.8
Provides: bundled(crate(array-init)) = 2.1.0
Provides: bundled(crate(arrayref)) = 0.3.6
Provides: bundled(crate(arraystring)) = 0.3.0
Provides: bundled(crate(arrayvec)) = 0.7.6
Provides: bundled(crate(ash)) = 0.38.0+1.3.281
Provides: bundled(crate(askama)) = 0.14.0
Provides: bundled(crate(askama_derive)) = 0.14.0
Provides: bundled(crate(askama_parser)) = 0.14.0
Provides: bundled(crate(async-channel)) = 2.5.0
Provides: bundled(crate(async-lock)) = 3.4.2
Provides: bundled(crate(async-task)) = 4.3.0
Provides: bundled(crate(async-trait)) = 0.1.89
Provides: bundled(crate(atomic_refcell)) = 0.1.9
Provides: bundled(crate(atty)) = 0.2.14
Provides: bundled(crate(audio_thread_priority)) = 0.35.1
Provides: bundled(crate(autocfg)) = 1.1.0
Provides: bundled(crate(base64)) = 0.22.1
Provides: bundled(crate(basic-toml)) = 0.1.2
Provides: bundled(crate(bhttp)) = 0.7.2
Provides: bundled(crate(bincode)) = 1.3.3
Provides: bundled(crate(bindgen)) = 0.72.0
Provides: bundled(crate(bitflags)) = 2.10.0
Provides: bundled(crate(bitreader)) = 0.3.6
Provides: bundled(crate(bit-set)) = 0.10.0
Provides: bundled(crate(bit-vec)) = 0.9.1
Provides: bundled(crate(block-buffer)) = 0.10.3
Provides: bundled(crate(build-parallel)) = 0.1.2
Provides: bundled(crate(bumpalo)) = 3.15.4
Provides: bundled(crate(bytemuck)) = 1.22.0
Provides: bundled(crate(bytemuck_derive)) = 1.9.3
Provides: bundled(crate(byteorder)) = 1.5.0
Provides: bundled(crate(bytes)) = 1.11.1
Provides: bundled(crate(cache-padded)) = 1.2.0
Provides: bundled(crate(calendrical_calculations)) = 0.2.3
Provides: bundled(crate(camino)) = 1.1.2
Provides: bundled(crate(cargo_metadata)) = 0.19.2
Provides: bundled(crate(cargo-platform)) = 0.1.2
Provides: bundled(crate(cc)) = 1.2.30
Provides: bundled(crate(cexpr)) = 0.6.0
Provides: bundled(crate(cfg_aliases)) = 0.2.1
Provides: bundled(crate(cfg-if)) = 1.0.0
Provides: bundled(crate(chardetng)) = 1.0.0
Provides: bundled(crate(chardetng_c)) = 1.0.0
Provides: bundled(crate(chrono)) = 0.4.42
Provides: bundled(crate(chunky-vec)) = 0.1.0
Provides: bundled(crate(clang-sys)) = 1.7.0
Provides: bundled(crate(clap)) = 2.34.0
Provides: bundled(crate(clubcard)) = 0.3.3
Provides: bundled(crate(clubcard-crlite)) = 0.4.0
Provides: bundled(crate(codespan-reporting)) = 0.13.1
Provides: bundled(crate(concurrent-queue)) = 2.5.0
Provides: bundled(crate(core_maths)) = 0.1.0
Provides: bundled(crate(cose)) = 0.1.4
Provides: bundled(crate(cose-c)) = 0.1.5
Provides: bundled(crate(cpufeatures)) = 0.2.8
Provides: bundled(crate(crc32fast)) = 1.4.2
Provides: bundled(crate(crossbeam-channel)) = 0.5.15
Provides: bundled(crate(crossbeam-deque)) = 0.8.2
Provides: bundled(crate(crossbeam-epoch)) = 0.9.20
Provides: bundled(crate(crossbeam-queue)) = 0.3.8
Provides: bundled(crate(crossbeam-utils)) = 0.8.21
Provides: bundled(crate(crypto-common)) = 0.1.6
Provides: bundled(crate(cssparser)) = 0.37.0
Provides: bundled(crate(cssparser-macros)) = 0.7.0
Provides: bundled(crate(cstr)) = 0.2.11
Provides: bundled(crate(cubeb)) = 0.32.0
Provides: bundled(crate(cubeb-backend)) = 0.32.0
Provides: bundled(crate(cubeb-core)) = 0.32.0
Provides: bundled(crate(cubeb-sys)) = 0.32.0
Provides: bundled(crate(darling)) = 0.20.10
Provides: bundled(crate(darling_core)) = 0.20.10
Provides: bundled(crate(darling_macro)) = 0.20.10
Provides: bundled(crate(data-encoding)) = 2.3.3
Provides: bundled(crate(dbus)) = 0.6.5
Provides: bundled(crate(dbus)) = 0.9.6
Provides: bundled(crate(dbus-codegen)) = 0.9.1
Provides: bundled(crate(dbus-tree)) = 0.9.2
Provides: bundled(crate(debug_tree)) = 0.4.0
Provides: bundled(crate(deranged)) = 0.5.8
Provides: bundled(crate(derive_more)) = 2.0.1
Provides: bundled(crate(derive_more-impl)) = 2.0.1
Provides: bundled(crate(digest)) = 0.10.7
Provides: bundled(crate(diplomat)) = 0.14.0
Provides: bundled(crate(diplomat_core)) = 0.14.0
Provides: bundled(crate(diplomat-runtime)) = 0.14.0
Provides: bundled(crate(dirs)) = 4.0.0
Provides: bundled(crate(dirs-sys)) = 0.3.7
Provides: bundled(crate(displaydoc)) = 0.2.4
Provides: bundled(crate(dns-parser)) = 0.8.0
Provides: bundled(crate(document-features)) = 0.2.11
Provides: bundled(crate(dogear)) = 0.5.0
Provides: bundled(crate(dtoa)) = 0.4.8
Provides: bundled(crate(dtoa-short)) = 0.3.3
Provides: bundled(crate(either)) = 1.8.1
Provides: bundled(crate(encoding_c)) = 0.9.8
Provides: bundled(crate(encoding_c_mem)) = 0.2.6
Provides: bundled(crate(encoding_rs)) = 0.8.35
Provides: bundled(crate(enum-map)) = 2.7.3
Provides: bundled(crate(enum-map-derive)) = 0.17.0
Provides: bundled(crate(enumset)) = 1.1.2
Provides: bundled(crate(enumset_derive)) = 0.8.1
Provides: bundled(crate(env_logger)) = 0.10.0
Provides: bundled(crate(equivalent)) = 1.0.1
Provides: bundled(crate(errno)) = 0.3.14
Provides: bundled(crate(etagere)) = 0.2.13
Provides: bundled(crate(euclid)) = 0.22.13
Provides: bundled(crate(event-listener)) = 5.4.2
Provides: bundled(crate(event-listener-strategy)) = 0.5.4
Provides: bundled(crate(ews)) = 0.1.1
Provides: bundled(crate(ews_proc_macros)) = 0.1.0
Provides: bundled(crate(extend)) = 1.2.0
Provides: bundled(crate(fallible_collections)) = 0.5.1
Provides: bundled(crate(fallible-iterator)) = 0.3.0
Provides: bundled(crate(fallible-streaming-iterator)) = 0.1.9
Provides: bundled(crate(fastrand)) = 2.1.1
Provides: bundled(crate(ffi-support)) = 0.4.4
Provides: bundled(crate(flatbuffers)) = 25.12.19
Provides: bundled(crate(flate2)) = 1.1.4
Provides: bundled(crate(fluent)) = 0.16.1
Provides: bundled(crate(fluent)) = 0.17.0
Provides: bundled(crate(fluent-bundle)) = 0.15.3
Provides: bundled(crate(fluent-bundle)) = 0.16.0
Provides: bundled(crate(fluent-fallback)) = 0.7.2
Provides: bundled(crate(fluent-langneg)) = 0.13.0
Provides: bundled(crate(fluent-pseudo)) = 0.3.3
Provides: bundled(crate(fluent-syntax)) = 0.11.1
Provides: bundled(crate(fluent-syntax)) = 0.12.0
Provides: bundled(crate(fnv)) = 1.0.7
Provides: bundled(crate(foldhash)) = 0.2.0
Provides: bundled(crate(form_urlencoded)) = 1.2.2
Provides: bundled(crate(freetype)) = 0.7.0
Provides: bundled(crate(fs-err)) = 2.9.0
Provides: bundled(crate(futures)) = 0.3.28
Provides: bundled(crate(futures-channel)) = 0.3.31
Provides: bundled(crate(futures-core)) = 0.3.31
Provides: bundled(crate(futures-executor)) = 0.3.28
Provides: bundled(crate(futures-io)) = 0.3.31
Provides: bundled(crate(futures-macro)) = 0.3.31
Provides: bundled(crate(futures-sink)) = 0.3.31
Provides: bundled(crate(futures-task)) = 0.3.31
Provides: bundled(crate(futures-util)) = 0.3.31
Provides: bundled(crate(fxhash)) = 0.2.1
Provides: bundled(crate(generic-array)) = 0.14.6
Provides: bundled(crate(getrandom)) = 0.3.3
Provides: bundled(crate(gleam)) = 0.15.1
Provides: bundled(crate(glean)) = 67.3.2
Provides: bundled(crate(glean-core)) = 67.3.2
Provides: bundled(crate(gl_generator)) = 0.14.0
Provides: bundled(crate(glob)) = 0.3.1
Provides: bundled(crate(glsl)) = 6.0.2
Provides: bundled(crate(glslopt)) = 0.1.14
Provides: bundled(crate(goblin)) = 0.9.2
Provides: bundled(crate(gpu-allocator)) = 0.28.0
Provides: bundled(crate(half)) = 2.5.0
Provides: bundled(crate(harfbuzz)) = 0.6.0
Provides: bundled(crate(harfbuzz-sys)) = 0.6.1
Provides: bundled(crate(harfbuzz-traits)) = 0.6.0
Provides: bundled(crate(hashbrown)) = 0.17.1
Provides: bundled(crate(hashlink)) = 0.11.0
Provides: bundled(crate(heck)) = 0.5.0
Provides: bundled(crate(hex)) = 0.4.3
Provides: bundled(crate(http)) = 0.2.12
Provides: bundled(crate(http)) = 1.4.0
Provides: bundled(crate(iana-time-zone)) = 0.1.64
Provides: bundled(crate(icu_calendar)) = 2.1.1
Provides: bundled(crate(icu_calendar_data)) = 2.1.1
Provides: bundled(crate(icu_capi)) = 2.1.1
Provides: bundled(crate(icu_casemap)) = 2.1.1
Provides: bundled(crate(icu_casemap_data)) = 2.1.1
Provides: bundled(crate(icu_collator)) = 2.1.1
Provides: bundled(crate(icu_collator_data)) = 2.1.1
Provides: bundled(crate(icu_collections)) = 2.1.1
Provides: bundled(crate(icu_locale)) = 2.1.1
Provides: bundled(crate(icu_locale_core)) = 2.1.1
Provides: bundled(crate(icu_locale_data)) = 2.1.1
Provides: bundled(crate(icu_normalizer)) = 2.1.1
Provides: bundled(crate(icu_normalizer_data)) = 2.1.1
Provides: bundled(crate(icu_properties)) = 2.1.2
Provides: bundled(crate(icu_properties_data)) = 2.1.2
Provides: bundled(crate(icu_provider)) = 2.1.1
Provides: bundled(crate(icu_provider_adapters)) = 2.1.1
Provides: bundled(crate(icu_segmenter)) = 2.1.2
Provides: bundled(crate(icu_segmenter_data)) = 2.1.1
Provides: bundled(crate(icu_time)) = 2.1.1
Provides: bundled(crate(id-arena)) = 2.2.1
Provides: bundled(crate(ident_case)) = 1.0.1
Provides: bundled(crate(idna)) = 1.1.0
Provides: bundled(crate(idna_adapter)) = 1.2.1
Provides: bundled(crate(indexmap)) = 2.11.4
Provides: bundled(crate(inherent)) = 1.0.7
Provides: bundled(crate(intl-memoizer)) = 0.5.3
Provides: bundled(crate(intl_pluralrules)) = 7.0.2
Provides: bundled(crate(iovec)) = 0.1.4
Provides: bundled(crate(itertools)) = 0.14.0
Provides: bundled(crate(itoa)) = 1.0.15
Provides: bundled(crate(ixdtf)) = 0.6.4
Provides: bundled(crate(jexl-eval)) = 0.4.0
Provides: bundled(crate(jexl-parser)) = 0.4.0
Provides: bundled(crate(jobserver)) = 0.1.33
Provides: bundled(crate(jxl)) = 0.4.3
Provides: bundled(crate(jxl_macros)) = 0.4.3
Provides: bundled(crate(jxl_simd)) = 0.4.3
Provides: bundled(crate(jxl_transforms)) = 0.4.3
Provides: bundled(crate(keccak)) = 0.1.6
Provides: bundled(crate(khronos_api)) = 3.1.0
Provides: bundled(crate(ksni)) = 0.2.2
Provides: bundled(crate(lalrpop-util)) = 0.19.12
Provides: bundled(crate(lazy_static)) = 1.4.0
Provides: bundled(crate(leb128fmt)) = 0.1.0
Provides: bundled(crate(libc)) = 0.2.183
Provides: bundled(crate(libdbus-sys)) = 0.2.2
Provides: bundled(crate(libloading)) = 0.8.6
Provides: bundled(crate(libm)) = 0.2.6
Provides: bundled(crate(libsqlite3-sys)) = 0.35.0
Provides: bundled(crate(libudev)) = 0.2.0
Provides: bundled(crate(linux-raw-sys)) = 0.12.1
Provides: bundled(crate(litemap)) = 0.8.0
Provides: bundled(crate(litrs)) = 0.4.1
Provides: bundled(crate(lock_api)) = 0.4.9
Provides: bundled(crate(log)) = 0.4.29
Provides: bundled(crate(macro_rules_attribute)) = 0.2.2
Provides: bundled(crate(macro_rules_attribute-proc_macro)) = 0.2.2
Provides: bundled(crate(mail-builder)) = 0.3.2
Provides: bundled(crate(mail-parser)) = 0.9.4
Provides: bundled(crate(mapped_hyph)) = 0.4.3
Provides: bundled(crate(maybe-async)) = 0.2.10
Provides: bundled(crate(md-5)) = 0.10.5
Provides: bundled(crate(memchr)) = 2.7.4
Provides: bundled(crate(memmap2)) = 0.9.11
Provides: bundled(crate(mime)) = 0.3.16
Provides: bundled(crate(mime_guess)) = 2.0.4
Provides: bundled(crate(minimal-lexical)) = 0.2.1
Provides: bundled(crate(miniz_oxide)) = 0.8.9
Provides: bundled(crate(mio)) = 1.2.0
Provides: bundled(crate(mls-rs)) = 0.54.0
Provides: bundled(crate(mls-rs-codec)) = 0.7.0
Provides: bundled(crate(mls-rs-codec-derive)) = 0.2.0
Provides: bundled(crate(mls-rs-core)) = 0.26.0
Provides: bundled(crate(mls-rs-crypto-hpke)) = 0.20.0
Provides: bundled(crate(mls-rs-crypto-traits)) = 0.21.0
Provides: bundled(crate(mls-rs-identity-x509)) = 0.20.0
Provides: bundled(crate(moz_cbor)) = 0.1.2
Provides: bundled(crate(murmurhash3)) = 0.0.5
Provides: bundled(crate(naga)) = 29.0.0
Provides: bundled(crate(new_debug_unreachable)) = 1.0.4
Provides: bundled(crate(nom)) = 7.1.3
Provides: bundled(crate(num-conv)) = 0.2.0
Provides: bundled(crate(num_cpus)) = 1.16.0
Provides: bundled(crate(num-derive)) = 0.4.2
Provides: bundled(crate(num-integer)) = 0.1.46
Provides: bundled(crate(num-traits)) = 0.2.19
Provides: bundled(crate(object)) = 0.36.4
Provides: bundled(crate(ohttp)) = 0.7.2
Provides: bundled(crate(once_cell)) = 1.21.3
Provides: bundled(crate(oneshot)) = 0.1.13
Provides: bundled(crate(operation-queue)) = 1.2.0
Provides: bundled(crate(ordered-float)) = 3.4.0
Provides: bundled(crate(origin-trial-token)) = 0.1.1
Provides: bundled(crate(oxilangtag)) = 0.1.3
Provides: bundled(crate(parking)) = 2.2.1
Provides: bundled(crate(parking_lot)) = 0.12.3
Provides: bundled(crate(parking_lot_core)) = 0.9.10
Provides: bundled(crate(paste)) = 1.0.11
Provides: bundled(crate(percent-encoding)) = 2.3.2
Provides: bundled(crate(phf)) = 0.13.1
Provides: bundled(crate(phf_codegen)) = 0.13.1
Provides: bundled(crate(phf_generator)) = 0.13.1
Provides: bundled(crate(phf_macros)) = 0.13.1
Provides: bundled(crate(phf_shared)) = 0.13.1
Provides: bundled(crate(pin-cell)) = 0.2.0
Provides: bundled(crate(pin-project-lite)) = 0.2.14
Provides: bundled(crate(pin-utils)) = 0.1.0
Provides: bundled(crate(pkcs11-bindings)) = 0.1.7
Provides: bundled(crate(pkg-config)) = 0.3.26
Provides: bundled(crate(plain)) = 0.2.3
Provides: bundled(crate(plane-split)) = 0.18.0
Provides: bundled(crate(pollster)) = 0.3.0
Provides: bundled(crate(potential_utf)) = 0.1.4
Provides: bundled(crate(powerfmt)) = 0.2.0
Provides: bundled(crate(ppv-lite86)) = 0.2.17
Provides: bundled(crate(precomputed-hash)) = 0.1.1
Provides: bundled(crate(presser)) = 0.3.1
Provides: bundled(crate(prio)) = 0.16.2
Provides: bundled(crate(proc-macro2)) = 1.0.101
Provides: bundled(crate(proc-macro-error2)) = 2.0.1
Provides: bundled(crate(proc-macro-error-attr2)) = 2.0.0
Provides: bundled(crate(profiling)) = 1.0.7
Provides: bundled(crate(prost)) = 0.13.5
Provides: bundled(crate(prost-derive)) = 0.13.5
Provides: bundled(crate(qlog)) = 0.16.0
Provides: bundled(crate(quick-error)) = 1.2.3
Provides: bundled(crate(quick-xml)) = 0.31.0
Provides: bundled(crate(quinn-udp)) = 0.6.0
Provides: bundled(crate(quote)) = 1.0.40
Provides: bundled(crate(rand)) = 0.8.6
Provides: bundled(crate(rand_chacha)) = 0.3.1
Provides: bundled(crate(rand_core)) = 0.6.4
Provides: bundled(crate(rand_distr)) = 0.4.3
Provides: bundled(crate(raw-window-handle)) = 0.6.2
Provides: bundled(crate(rayon)) = 1.10.0
Provides: bundled(crate(rayon-core)) = 1.12.1
Provides: bundled(crate(ref-cast)) = 1.0.24
Provides: bundled(crate(ref-cast-impl)) = 1.0.24
Provides: bundled(crate(regex)) = 1.12.3
Provides: bundled(crate(regex-automata)) = 0.4.14
Provides: bundled(crate(regex-syntax)) = 0.8.5
Provides: bundled(crate(remove_dir_all)) = 0.5.3
Provides: bundled(crate(replace_with)) = 0.1.8
Provides: bundled(crate(ringbuf)) = 0.2.8
Provides: bundled(crate(rkv)) = 0.20.0
Provides: bundled(crate(ron)) = 0.12.0
Provides: bundled(crate(runloop)) = 0.1.0
Provides: bundled(crate(rure)) = 0.2.2
Provides: bundled(crate(rusqlite)) = 0.37.0
Provides: bundled(crate(rust_cascade)) = 1.5.0
Provides: bundled(crate(rustc-demangle)) = 0.1.21
Provides: bundled(crate(rustc-hash)) = 2.1.1
Provides: bundled(crate(rustc_version)) = 0.4.0
Provides: bundled(crate(rustix)) = 1.1.4
Provides: bundled(crate(rustversion)) = 1.0.19
Provides: bundled(crate(same-file)) = 1.0.6
Provides: bundled(crate(scopeguard)) = 1.1.0
Provides: bundled(crate(scroll)) = 0.12.0
Provides: bundled(crate(scroll_derive)) = 0.12.0
Provides: bundled(crate(seahash)) = 4.1.0
Provides: bundled(crate(self_cell)) = 0.10.3
Provides: bundled(crate(self_cell)) = 1.2.0
Provides: bundled(crate(semver)) = 1.0.16
Provides: bundled(crate(serde)) = 1.0.228
Provides: bundled(crate(serde_bytes)) = 0.11.9
Provides: bundled(crate(serde_cbor_2)) = 0.13.0
Provides: bundled(crate(serde_core)) = 1.0.228
Provides: bundled(crate(serde_derive)) = 1.0.228
Provides: bundled(crate(serde_json)) = 1.0.149
Provides: bundled(crate(serde_path_to_error)) = 0.1.11
Provides: bundled(crate(serde_spanned)) = 1.0.3
Provides: bundled(crate(serde_with)) = 3.12.0
Provides: bundled(crate(serde_with_macros)) = 3.12.0
Provides: bundled(crate(sfv)) = 0.14.0
Provides: bundled(crate(sha1)) = 0.10.5
Provides: bundled(crate(sha2)) = 0.10.8
Provides: bundled(crate(sha3)) = 0.10.8
Provides: bundled(crate(sharded-slab)) = 0.1.7
Provides: bundled(crate(shlex)) = 1.3.0
Provides: bundled(crate(simd-adler32)) = 0.3.7
Provides: bundled(crate(siphasher)) = 1.0.1
Provides: bundled(crate(slab)) = 0.4.8
Provides: bundled(crate(smallbitvec)) = 2.5.1
Provides: bundled(crate(smallvec)) = 1.15.2
Provides: bundled(crate(smawk)) = 0.3.2
Provides: bundled(crate(socket2)) = 0.6.3
Provides: bundled(crate(spirv)) = 0.4.0+sdk-1.4.341.0
Provides: bundled(crate(stable_deref_trait)) = 1.2.0
Provides: bundled(crate(static_assertions)) = 1.1.0
Provides: bundled(crate(strck)) = 1.0.0
Provides: bundled(crate(strsim)) = 0.11.1
Provides: bundled(crate(strsim)) = 0.8.0
Provides: bundled(crate(strum)) = 0.27.1
Provides: bundled(crate(strum_macros)) = 0.27.1
Provides: bundled(crate(subtle)) = 2.6.1
Provides: bundled(crate(svg_fmt)) = 0.4.1
Provides: bundled(crate(syn)) = 2.0.106
Provides: bundled(crate(synstructure)) = 0.13.1
Provides: bundled(crate(tempfile)) = 3.27.0
Provides: bundled(crate(termcolor)) = 1.4.1
Provides: bundled(crate(textwrap)) = 0.11.0
Provides: bundled(crate(textwrap)) = 0.16.1
Provides: bundled(crate(thin-vec)) = 0.2.16
Provides: bundled(crate(thiserror)) = 2.0.12
Provides: bundled(crate(thiserror-impl)) = 2.0.12
Provides: bundled(crate(threadbound)) = 0.1.5
Provides: bundled(crate(thread_local)) = 1.1.8
Provides: bundled(crate(time)) = 0.3.47
Provides: bundled(crate(time-core)) = 0.1.8
Provides: bundled(crate(tinystr)) = 0.8.1
Provides: bundled(crate(toml)) = 0.9.8
Provides: bundled(crate(toml_datetime)) = 0.7.3
Provides: bundled(crate(toml_parser)) = 1.0.4
Provides: bundled(crate(toml_writer)) = 1.0.4
Provides: bundled(crate(topological-sort)) = 0.1.0
Provides: bundled(crate(tracing)) = 0.1.41
Provides: bundled(crate(tracing-attributes)) = 0.1.28
Provides: bundled(crate(tracing-core)) = 0.1.33
Provides: bundled(crate(tracing-subscriber)) = 0.3.20
Provides: bundled(crate(tracy-rs)) = 0.1.2
Provides: bundled(crate(typed-arena-nomut)) = 0.1.0
Provides: bundled(crate(typeid)) = 1.0.3
Provides: bundled(crate(type-map)) = 0.5.1
Provides: bundled(crate(typenum)) = 1.16.0
Provides: bundled(crate(uluru)) = 3.0.0
Provides: bundled(crate(unicase)) = 2.6.0
Provides: bundled(crate(unic-langid)) = 0.9.6
Provides: bundled(crate(unic-langid-impl)) = 0.9.6
Provides: bundled(crate(unicode-bidi)) = 0.3.15
Provides: bundled(crate(unicode-ident)) = 1.0.6
Provides: bundled(crate(unicode-width)) = 0.1.14
Provides: bundled(crate(unicode-width)) = 0.2.0
Provides: bundled(crate(uniffi)) = 0.31.0
Provides: bundled(crate(uniffi_bindgen)) = 0.31.0
Provides: bundled(crate(uniffi_build)) = 0.31.0
Provides: bundled(crate(uniffi_core)) = 0.31.0
Provides: bundled(crate(uniffi_internal_macros)) = 0.31.0
Provides: bundled(crate(uniffi_macros)) = 0.31.0
Provides: bundled(crate(uniffi_meta)) = 0.31.0
Provides: bundled(crate(uniffi_pipeline)) = 0.31.0
Provides: bundled(crate(uniffi_udl)) = 0.31.0
Provides: bundled(crate(uritemplate-next)) = 0.2.0
Provides: bundled(crate(url)) = 2.5.7
Provides: bundled(crate(urlpattern)) = 0.6.0
Provides: bundled(crate(utf16_iter)) = 1.0.5
Provides: bundled(crate(utf8_iter)) = 1.0.4
Provides: bundled(crate(uuid)) = 1.3.0
Provides: bundled(crate(vec_map)) = 0.8.2
Provides: bundled(crate(version_check)) = 0.9.4
Provides: bundled(crate(void)) = 1.0.2
Provides: bundled(crate(walkdir)) = 2.3.2
Provides: bundled(crate(wasm-encoder)) = 0.244.0
Provides: bundled(crate(wast)) = 244.0.0
Provides: bundled(crate(webrtc-sdp)) = 0.3.13
Provides: bundled(crate(weedle2)) = 5.0.0
Provides: bundled(crate(wgpu-core)) = 29.0.0
Provides: bundled(crate(wgpu-core-deps-windows-linux-android)) = 29.0.0
Provides: bundled(crate(wgpu-hal)) = 29.0.0
Provides: bundled(crate(wgpu-naga-bridge)) = 29.0.0
Provides: bundled(crate(wgpu-types)) = 29.0.0
Provides: bundled(crate(whatsys)) = 0.3.2
Provides: bundled(crate(winnow)) = 0.7.13
Provides: bundled(crate(wpf-gpu-raster)) = 0.1.0
Provides: bundled(crate(write16)) = 1.0.0
Provides: bundled(crate(writeable)) = 0.6.2
Provides: bundled(crate(xmldecl)) = 0.2.0
Provides: bundled(crate(xml-rs)) = 0.8.4
Provides: bundled(crate(xml_struct)) = 1.0.0
Provides: bundled(crate(xml_struct_derive)) = 1.0.0
Provides: bundled(crate(yoke)) = 0.8.0
Provides: bundled(crate(yoke-derive)) = 0.8.0
Provides: bundled(crate(zeitstempel)) = 0.2.1
Provides: bundled(crate(zerocopy)) = 0.8.27
Provides: bundled(crate(zerofrom)) = 0.1.4
Provides: bundled(crate(zerofrom-derive)) = 0.1.3
Provides: bundled(crate(zeroize)) = 1.8.1
Provides: bundled(crate(zeroize_derive)) = 1.4.2
Provides: bundled(crate(zerotrie)) = 0.2.2
Provides: bundled(crate(zerovec)) = 0.11.4
Provides: bundled(crate(zerovec-derive)) = 0.11.1
Provides: bundled(crate(zlib-rs)) = 0.6.3
Provides: bundled(crate(zmij)) = 1.0.20

%description
Mozilla Thunderbird is a standalone mail and newsgroup client.

%prep
echo "Build environment"
echo "--------------------------------------------"
echo "dist                %{?dist}"
echo "RHEL minor version: %{?rhel_minor_version}"
echo "bundle_nss          %{?bundle_nss}"
echo "system_nss          %{?system_nss}"
echo "use_dts             %{?use_dts}"
echo "use_nodejs_scl      %{?use_nodejs_scl}"
echo "use_python3_scl     %{?use_python3_scl}"
echo "use_gcc_ts          %{?use_gcc_ts}"
echo "--------------------------------------------"

%setup -q

%patch -P1 -p1 -b .disable-elfhack
%patch -P3 -p1 -b .build-big-endian-errors
%if %{?system_nss}
%patch -P14 -p1 -b .nss-version
%endif
%patch -P18 -p1 -b .gb18030-detect

%if !%{?use_openssl_for_librnp}
%patch -P21 -p1 -b .disable-openpgp-in-thunderbird
%endif
%patch -P22 -p1 -b .rust-file-removal
%patch -P23 -p1 -b .cargo-lock-version
%patch -P24 -p1 -b .annobin-fix

%patch -P51 -p1 -b .mozilla-bmo1170092

%ifarch s390x ppc64
%patch -P103 -p1 -b .mozilla-bmo1504834-part1
%patch -P104 -p1 -b .mozilla-bmo1504834-part3
%patch -P105 -p1 -b .mozilla-bmo849632
%patch -P106 -p1 -b .mozilla-bmo998749
%patch -P107 -p1 -b .mozilla-bmo1716707-swizzle
%patch -P108 -p1 -b .mozilla-bmo1716707-svg
%endif

%if 0%{?rhel} == 7 || (0%{?rhel} == 8 && %{rhel_minor_version} < 4)
%patch -P109 -p1 -b .mozilla-bmo1789216-disable-av1
%endif
%patch -P110 -p1 -b .libaom
%patch -P111 -p1 -b .av1-else-condition-add
%patch -P112 -p1 -b .bmo2085342-icu-big-endian

%if 0%{?rhel} >= 10 && %{rhel_minor_version} >= 1
%patch -P120 -p1 -b .integrate-ml-dsa-signature-verification-for-pkix-certificate-chain-validation
%patch -P121 -p1 -b .add-ml-dsa-certificate-support-to-certviewer
%patch -P122 -p1 -b .enable-ml-dsa-signature-verification-for-certificate-chain-validation
%patch -P123 -p1 -b .enable-ml-dsa-in-manager-ssl
%patch -P124 -p1 -b .add-mlkem768-secp256r1-support
%patch -P125 -p1 -b .fix-ml-dsa-certificate-signature-algorithm-validation
%patch -P130 -p1 -b .rnp-update-pqc-draft-to-version-12.patch
%patch -P131 -p1 -b .rnp-add-openssl-pqc-backend.patch
%patch -P132 -p1 -b .rnp-export-both-tradional-and-pqc-subkeys.patch
%patch -P133 -p1 -b .build-rnp-with-pqc-backend.patch
%patch -P134 -p1 -b .add-pqc-support-to-openpgp
%endif

%patch -P151 -p1 -b .addons
%patch -P152 -p1 -b .rhbz-1173156
%patch -P153 -p1 -b .addons-nss-hack
%ifarch aarch64
%patch -P154 -p1 -b .rhbz-1354671
%endif

%patch -P113 -p1 -b .expat-285

%{__rm} -f .mozconfig
%{__cp} %{SOURCE10} .mozconfig
%{__cp} %{SOURCE24} mozilla-api-key
%{__cp} %{SOURCE27} google-api-key
%{__cp} %{SOURCE35} google-loc-api-key

echo "ac_add_options --prefix=\"%{_prefix}\"" >> .mozconfig
echo "ac_add_options --libdir=\"%{_libdir}\"" >> .mozconfig

%if %{?system_nss}
echo "ac_add_options --with-system-nspr" >> .mozconfig
echo "ac_add_options --with-system-nss" >> .mozconfig
%else
echo "ac_add_options --without-system-nspr" >> .mozconfig
echo "ac_add_options --without-system-nss" >> .mozconfig
%endif

%if %{?system_libjpeg}
echo "ac_add_options --with-system-jpeg" >> .mozconfig
%else
echo "ac_add_options --without-system-jpeg" >> .mozconfig
%endif

%if %{?debug_build}
echo "ac_add_options --enable-debug" >> .mozconfig
echo "ac_add_options --disable-optimize" >> .mozconfig
%else
%global optimize_flags "none"

%if 0%{?rhel} < 10
  %ifarch s390x
   %global optimize_flags "-g -O1"
  %endif
%endif

%ifarch ppc64le aarch64
%global optimize_flags "-g -O2"
%endif
%if %{optimize_flags} != "none"
echo 'ac_add_options --enable-optimize=%{?optimize_flags}' >> .mozconfig
%else
echo 'ac_add_options --enable-optimize' >> .mozconfig
%endif
echo "ac_add_options --disable-debug" >> .mozconfig
%endif

%ifnarch %{ix86} x86_64
echo "ac_add_options --disable-jemalloc" >> .mozconfig
%endif
%if %{?system_libvpx}
echo "ac_add_options --with-system-libvpx" >> .mozconfig
%else
echo "ac_add_options --without-system-libvpx" >> .mozconfig
%endif

%ifarch s390x
echo "ac_add_options --disable-jit" >> .mozconfig
%endif

%if %{?use_openssl_for_librnp}
echo "ac_add_options --with-librnp-backend=openssl" >> .mozconfig
%endif

%ifarch ppc64 ppc64le
echo "ac_add_options --disable-webrtc" >> .mozconfig
%endif
%if 0%{?rhel} < 10
echo "ac_add_options --disable-lto" >> .mozconfig
%endif

%if 0%{?rhel} == 7 || (0%{?rhel} == 8 && %{rhel_minor_version} < 4)
echo "ac_add_options --disable-av1" >> .mozconfig
%endif

echo "ac_add_options --with-mozilla-api-keyfile=`pwd`/mozilla-api-key" >> .mozconfig
echo "ac_add_options --with-google-location-service-api-keyfile=`pwd`/google-loc-api-key" >> .mozconfig
echo "ac_add_options --with-google-safebrowsing-api-keyfile=`pwd`/google-api-key" >> .mozconfig

echo "ac_add_options --with-libclang-path=`llvm-config --libdir`" >> .mozconfig

echo 'export NODEJS="%{_buildrootdir}/bin/node-stdout-nonblocking-wrapper"' >> .mozconfig

find third_party -type f  -iname "*.rs"|xargs chmod a-x

%build
%define _lto_cflags %{nil}

export PATH="%{_buildrootdir}/bin:$PATH"
rm -rf %{_buildrootdir}/*

function install_rpms_to_current_dir() {
    PACKAGE_RPM=$(eval echo $1)
    PACKAGE_DIR=%{_rpmdir}

    if [ ! -f $PACKAGE_DIR/$PACKAGE_RPM ]; then
        ARCH_STR=%{_arch}
        %ifarch %{ix86}
            ARCH_STR="i?86"
        %endif
        PACKAGE_DIR="$PACKAGE_DIR/$ARCH_STR"
     fi

     for package in $(ls $PACKAGE_DIR/$PACKAGE_RPM)
     do
         echo "$package"
         rpm2cpio "$package" | cpio -ivdu
     done
}

%if 0%{?bundle_nss}
%if 0%{?rhel} == 8
  rpm -ivh %{SOURCE402}
  rpmbuild --nodeps --define '_prefix %{bundled_install_path}' --without=tests -ba %{_specdir}/nspr.spec
  pushd %{_buildrootdir}
  install_rpms_to_current_dir nspr-4*.rpm
  install_rpms_to_current_dir nspr-devel*.rpm
  popd
  echo "Setting nspr flags"
  sed -i 's@%{bundled_install_path}@%{_buildrootdir}%{bundled_install_path}@g' %{_buildrootdir}%{bundled_install_path}/%{_lib}/pkgconfig/nspr*.pc

  export LDFLAGS="-L%{_buildrootdir}%{bundled_install_path}/%{_lib} $LDFLAGS"
  export LDFLAGS="-Wl,-rpath,%{bundled_install_path}/%{_lib} $LDFLAGS"
  export LDFLAGS="-Wl,-rpath-link,%{_buildrootdir}%{bundled_install_path}/%{_lib} $LDFLAGS"
  export PKG_CONFIG_PATH=%{_buildrootdir}%{bundled_install_path}/%{_lib}/pkgconfig
  export PATH="%{_buildrootdir}%{bundled_install_path}/bin:$PATH"

  export PATH=%{_buildrootdir}/%{bundled_install_path}/bin:$PATH
  rpm -ivh %{SOURCE403}

%else
  rpm -ivh %{SOURCE404}
%endif
  rpmbuild --nodeps --define '_prefix %{bundled_install_path}' --without=tests -ba %{_specdir}/nss.spec
  pushd %{_buildrootdir}
  install_rpms_to_current_dir nss-3*.rpm
  install_rpms_to_current_dir nss-devel*.rpm
  install_rpms_to_current_dir nss-pkcs11-devel*.rpm
  install_rpms_to_current_dir nss-softokn-3*.rpm
  install_rpms_to_current_dir nss-softokn-devel*.rpm
  install_rpms_to_current_dir nss-softokn-freebl-3*.rpm
  install_rpms_to_current_dir nss-softokn-freebl-devel*.rpm
  install_rpms_to_current_dir nss-util-3*.rpm
  install_rpms_to_current_dir nss-util-devel*.rpm
%if 0%{?rhel} > 8

  install_rpms_to_current_dir nspr-4*.rpm
  install_rpms_to_current_dir nspr-devel*.rpm
  sed -i 's@%{bundled_install_path}@%{_buildrootdir}%{bundled_install_path}@g' %{_buildrootdir}%{bundled_install_path}/%{_lib}/pkgconfig/nspr*.pc
%endif
  popd
  %filter_provides_in %{bundled_install_path}/%{_lib}
  %filter_requires_in %{bundled_install_path}/%{_lib}
  %filter_from_requires /libnss3.so.*/d
  %filter_from_requires /libsmime3.so.*/d
  %filter_from_requires /libssl3.so.*/d
  %filter_from_requires /libnssutil3.so.*/d
  %filter_from_requires /libnspr4.so.*/d

  export LDFLAGS="-L%{_buildrootdir}%{bundled_install_path}/%{_lib} $LDFLAGS"
  export LDFLAGS="-Wl,-rpath,%{bundled_install_path}/%{_lib} $LDFLAGS"
  export LDFLAGS="-Wl,-rpath-link,%{_buildrootdir}%{bundled_install_path}/%{_lib} $LDFLAGS"
  export PKG_CONFIG_PATH=%{_buildrootdir}%{bundled_install_path}/%{_lib}/pkgconfig
  export PATH="%{_buildrootdir}%{bundled_install_path}/bin:$PATH"
%endif

set +e
%if 0%{?use_gcc_ts}
source scl_source enable gcc-toolset-%{gts_version}
%endif
%if 0%{?use_dts}
source scl_source enable devtoolset-%{dts_version}
%endif
%if 0%{?use_nodejs_scl}
source scl_source enable rh-nodejs10
%endif
%if 0%{?use_python3_scl}
source scl_source enable rh-python38
%endif

set -e
env
which gcc
which c++
which g++
which ld
which nasm
which node
which python3
which rustc
which cargo
mkdir my_rust_vendor
cd my_rust_vendor
%{__tar} xf %{SOURCE2}
mkdir .cargo
cat > .cargo/config <<EOL
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "`pwd`"
EOL

%ifarch aarch64
%endif

env CARGO_HOME=.cargo cargo install cbindgen
export PATH=`pwd`/.cargo/bin:$PATH
cd -

mkdir %{_buildrootdir}/bin || :
cp %{SOURCE32} %{_buildrootdir}/bin || :

find ./ -path ./third_party/rust -prune -o -name config.guess -exec cp /usr/lib/rpm/config.guess {} ';'

MOZ_OPT_FLAGS=$(echo "%{optflags}" | %{__sed} -e 's/-Wall//' | %{__sed} -e 's/-fexceptions//' )
MOZ_OPT_FLAGS=$(echo "$MOZ_OPT_FLAGS" | %{__sed} -e 's/-Werror=format-security//')

MOZ_OPT_FLAGS="$MOZ_OPT_FLAGS -fPIC -Wl,-z,relro -Wl,-z,now"
%if %{?debug_build}
MOZ_OPT_FLAGS=$(echo "$MOZ_OPT_FLAGS" | %{__sed} -e 's/-O2//')
%endif

%ifarch %{ix86}
MOZ_OPT_FLAGS=$(echo "$MOZ_OPT_FLAGS" | %{__sed} -e 's/-g/-g0/')
export MOZ_DEBUG_FLAGS=" "
%endif

%ifarch s390x aarch64 %{ix86}
MOZ_LINK_FLAGS="-Wl,--no-keep-memory -Wl,--reduce-memory-overheads"
%endif

%if 0%{?flatpak}
MOZ_LINK_FLAGS="$MOZ_LINK_FLAGS -L%{_libdir}"
%endif

%ifarch %{ix86} s390x
export RUSTFLAGS="-Cdebuginfo=0"
echo 'export RUSTFLAGS="-Cdebuginfo=0"' >> .mozconfig
%endif

%if 0%{?bundle_nss}
  mkdir -p %{_buildrootdir}%{bundled_install_path}/%{_lib}
  MOZ_LINK_FLAGS="-L%{_buildrootdir}%{bundled_install_path}/%{_lib} $MOZ_LINK_FLAGS"
  MOZ_LINK_FLAGS="-Wl,-rpath,%{bundled_install_path}/%{_lib} $MOZ_LINK_FLAGS"
  MOZ_LINK_FLAGS="-Wl,-rpath-link,%{_buildrootdir}%{bundled_install_path}/%{_lib} $MOZ_LINK_FLAGS"
%endif

MOZ_OPT_FLAGS="$MOZ_OPT_FLAGS -DNSS_PKCS11_3_0_STRICT"

echo "export CFLAGS=\"$MOZ_OPT_FLAGS\"" >> .mozconfig
echo "export CXXFLAGS=\"$MOZ_OPT_FLAGS\"" >> .mozconfig
%ifarch aarch64
echo "export ASFLAGS=\"-mbranch-protection=standard\"" >> .mozconfig
%endif
%ifarch x86_64
echo "export ASFLAGS=\"-fcf-protection=full\"" >> .mozconfig
%endif

echo "export LDFLAGS=\"$MOZ_LINK_FLAGS\"" >> .mozconfig
echo "export CC=gcc" >> .mozconfig
echo "export CXX=g++" >> .mozconfig
echo "export AR=\"gcc-ar\"" >> .mozconfig
echo "export NM=\"gcc-nm\"" >> .mozconfig
echo "export RANLIB=\"gcc-ranlib\"" >> .mozconfig
echo "export MALLOC_MMAP_MAX_=0" >> .mozconfig

MOZ_SMP_FLAGS=-j4
[ -z "$RPM_BUILD_NCPUS" ] && \
       RPM_BUILD_NCPUS="`/usr/bin/getconf _NPROCESSORS_ONLN`"
[ "$RPM_BUILD_NCPUS" -ge 2 ] && MOZ_SMP_FLAGS=-j2
[ "$RPM_BUILD_NCPUS" -ge 4 ] && MOZ_SMP_FLAGS=-j4
[ "$RPM_BUILD_NCPUS" -ge 8 ] && MOZ_SMP_FLAGS=-j8
[ "$RPM_BUILD_NCPUS" -ge 16 ] && MOZ_SMP_FLAGS=-j12

%ifarch aarch64
%if 0%{?rhel} == 8
MOZ_SMP_FLAGS=-j8
%endif
%endif

echo "mk_add_options MOZ_MAKE_FLAGS=\"$MOZ_SMP_FLAGS\"" >> .mozconfig
echo "mk_add_options MOZ_SERVICES_SYNC=1" >> .mozconfig
echo "export STRIP=/bin/true" >> .mozconfig

%define include_file() %{expand:%(cat '%1')}

%if 0%{?bundle_nss}
  echo "Setting nss flags"
  %include_file %{SOURCE401}
  export PATH=%{_buildrootdir}/%{bundled_install_path}/bin:$PATH
  echo $PKG_CONFIG_PATH
%endif
%ifarch s390x
  MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE="none" setarch s390x -R ./mach build -v 2>&1 || exit 1
%else
  MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE="system" ./mach build -v 2>&1 || exit 1
%endif

%install
export MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=system
function install_rpms_to_current_dir() {
    PACKAGE_RPM=$(eval echo $1)
    PACKAGE_DIR=%{_rpmdir}

    if [ ! -f $PACKAGE_DIR/$PACKAGE_RPM ]; then
        ARCH_STR=%{_arch}
        %ifarch %{ix86}
            ARCH_STR="i?86"
        %endif
        PACKAGE_DIR="$PACKAGE_DIR/$ARCH_STR"
     fi

     for package in $(ls $PACKAGE_DIR/$PACKAGE_RPM)
     do
         echo "$package"
         rpm2cpio "$package" | cpio -ivdu
     done
}

%if 0%{?bundle_nss}
  pushd %{buildroot}
  install_rpms_to_current_dir nspr-4*.rpm
  install_rpms_to_current_dir nss-3*.rpm
  install_rpms_to_current_dir nss-softokn-3*.rpm
  install_rpms_to_current_dir nss-softokn-freebl-3*.rpm
  install_rpms_to_current_dir nss-util-3*.rpm

  rm -rf %{buildroot}/%{bundled_install_path}/lib/dracut
  rm -rf %{buildroot}/%{bundled_install_path}/%{_lib}/nss
  rm -rf %{buildroot}/%{bundled_install_path}/%{_lib}/share
  rm -rf %{buildroot}/%{bundled_install_path}/share
  rm -rf %{buildroot}/etc/pki
  rm -rf %{buildroot}/usr/lib/.build-id
  rm -rf %{buildroot}/etc/crypto-policies
  popd
%endif

DESTDIR=%{buildroot} make -C objdir install

%{__mkdir_p} %{buildroot}{%{_libdir},%{_bindir},%{_datadir}/applications}

desktop-file-install --dir %{buildroot}%{_datadir}/applications %{SOURCE20}

%{__rm} -rf %{buildroot}%{_bindir}/thunderbird
%{__sed} -e 's,__PREFIX__,%{_prefix},g' %{SOURCE21} > %{buildroot}%{_bindir}/thunderbird
%{__chmod} 755 %{buildroot}%{_bindir}/thunderbird

%if 0%{?flatpak}
sed -i -e 's|%FLATPAK_ENV_VARS%|export TMPDIR="$XDG_CACHE_HOME/tmp"|' %{buildroot}%{_bindir}/thunderbird
%else
sed -i -e 's|%FLATPAK_ENV_VARS%||' %{buildroot}%{_bindir}/thunderbird
%endif

%if 0%{?rhel} < 9
sed -i -e 's|%DISABLE_WAYLAND_PLACEHOLDER%|export MOZ_DISABLE_WAYLAND=1|' %{buildroot}%{_bindir}/thunderbird
%else
sed -i -e 's|%DISABLE_WAYLAND_PLACEHOLDER%||' %{buildroot}%{_bindir}/thunderbird
%endif

%{__cat} %{SOURCE12} | %{__sed} -e 's,THUNDERBIRD_RPM_VR,%{version}-%{release},g' \
        -e 's,myspell,%{dictionarydir},g' \
        > $RPM_BUILD_ROOT/rh-default-prefs
%{__install} -D $RPM_BUILD_ROOT/rh-default-prefs $RPM_BUILD_ROOT/%{mozappdir}/greprefs/all-redhat.js
%{__install} -D $RPM_BUILD_ROOT/rh-default-prefs $RPM_BUILD_ROOT/%{mozappdir}/defaults/pref/all-redhat.js
%{__rm} $RPM_BUILD_ROOT/rh-default-prefs

%{__rm} -f $RPM_BUILD_ROOT%{_bindir}/thunderbird-config
%{__rm} -f %{buildroot}/%{mozappdir}/update-settings.ini

for s in 16 22 24 32 48 64 128 256; do
    %{__mkdir_p} $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/${s}x${s}/apps
    %{__cp} -p comm/mail/branding/%{name}/default${s}.png \
               %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/thunderbird.png
done

%{__mkdir_p} %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps
%{__cp} -p %{SOURCE25} \
           %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps

%{__mkdir_p} $RPM_BUILD_ROOT%{_libdir}/mozilla/plugins

%{__mkdir_p} $RPM_BUILD_ROOT%{_datadir}/mozilla/extensions/%{thunderbird_app_id}
%{__mkdir_p} $RPM_BUILD_ROOT%{_libdir}/mozilla/extensions/%{thunderbird_app_id}

%{__mkdir_p} %{buildroot}%{_sysconfdir}/%{name}/pref

echo > %{name}.lang
%if %{with langpacks}
%{__mkdir_p} %{buildroot}%{langpackdir}
%{__tar} xf %{SOURCE1}
for langpack in `ls thunderbird-langpacks/*.xpi`; do
  language=`basename $langpack .xpi`
  extensionID=langpack-$language@thunderbird.mozilla.org
  %{__mkdir_p} $extensionID
  unzip -qq $langpack -d $extensionID
  find $extensionID -type f | xargs chmod 644

  cd $extensionID
  zip -qq -r9mX ../${extensionID}.xpi *
  cd -

  %{__install} -m 644 ${extensionID}.xpi %{buildroot}%{langpackdir}
  language=`echo $language | sed -e 's/-/_/g'`
  echo "%%lang($language) %{langpackdir}/${extensionID}.xpi" >> %{name}.lang
done
%{__rm} -rf thunderbird-langpacks
%endif

%{__rm} -rf $RPM_BUILD_ROOT%{_libdir}/%{name}-devel-%{version}

install -c -m 644 LICENSE $RPM_BUILD_ROOT%{mozappdir}

%{__rm} -rf $RPM_BUILD_ROOT/%{mozappdir}/dictionaries
ln -s $(pkg-config --variable prefix hunspell)/share/%{dictionarydir} $RPM_BUILD_ROOT%{mozappdir}/dictionaries

%{__mkdir_p} $RPM_BUILD_ROOT%{mozappdir}/components
touch $RPM_BUILD_ROOT%{mozappdir}/components/compreg.dat
touch $RPM_BUILD_ROOT%{mozappdir}/components/xpti.dat

%if !%{?use_openssl_for_librnp}
%{__rm} -rf %{buildroot}%{mozappdir}/librnp.so %{buildroot}%{mozappdir}/rnp-cli %{buildroot}%{mozappdir}/rnpkeys
%endif

mkdir -p %{buildroot}%{_datadir}/metainfo
%{__sed} -e "s/__VERSION__/%{version}/" \
         -e "s/__DATE__/$(date '+%Y-%m-%d')/" \
         %{SOURCE33} > %{buildroot}%{_datadir}/metainfo/thunderbird.appdata.xml

rm -rf %{_srcrpmdir}/libffi*.src.rpm
find %{_rpmdir} -name "libffi*.rpm" -delete
rm -rf %{_srcrpmdir}/openssl*.src.rpm
find %{_rpmdir} -name "openssl*.rpm" -delete
rm -rf %{_srcrpmdir}/nss*.src.rpm
find %{_rpmdir} -name "nss*.rpm" -delete
rm -rf %{_srcrpmdir}/nspr*.src.rpm
find %{_rpmdir} -name "nspr*.rpm" -delete

%check
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/*.appdata.xml

%post
update-desktop-database &> /dev/null || :
touch --no-create %{_datadir}/icons/hicolor &>/dev/null || :

%postun
update-desktop-database &> /dev/null || :
if [ $1 -eq 0 ] ; then
    touch --no-create %{_datadir}/icons/hicolor &>/dev/null
    gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :
    %{__rm} -rf %{langpackdir}
fi

%posttrans
gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :

%files -f %{name}.lang
%defattr(-,root,root,-)
%attr(755,root,root) %{_bindir}/thunderbird
%{_datadir}/metainfo/*.appdata.xml
%attr(644,root,root) %{_datadir}/applications/thunderbird.desktop
%dir %{_sysconfdir}/%{name}
%dir %{_sysconfdir}/%{name}/*
%dir %{_datadir}/mozilla/extensions/%{thunderbird_app_id}
%dir %{_libdir}/mozilla/extensions/%{thunderbird_app_id}
%dir %{mozappdir}
%doc %{mozappdir}/LICENSE
%{mozappdir}/chrome
%dir %{mozappdir}/components
%ghost %{mozappdir}/components/compreg.dat
%ghost %{mozappdir}/components/xpti.dat
%{mozappdir}/omni.ja
%{mozappdir}/defaults
%{mozappdir}/dictionaries
%if %{with langpacks}
%dir %{langpackdir}
%endif
%{mozappdir}/greprefs
%{mozappdir}/isp
%{mozappdir}/thunderbird-bin
%{mozappdir}/thunderbird
%{mozappdir}/*.so
%{mozappdir}/platform.ini
%{mozappdir}/application.ini
%exclude %{mozappdir}/removed-files
%{_datadir}/icons/hicolor/16x16/apps/thunderbird.png
%{_datadir}/icons/hicolor/22x22/apps/thunderbird.png
%{_datadir}/icons/hicolor/24x24/apps/thunderbird.png
%{_datadir}/icons/hicolor/256x256/apps/thunderbird.png
%{_datadir}/icons/hicolor/32x32/apps/thunderbird.png
%{_datadir}/icons/hicolor/48x48/apps/thunderbird.png
%{_datadir}/icons/hicolor/64x64/apps/thunderbird.png
%{_datadir}/icons/hicolor/128x128/apps/thunderbird.png
%{_datadir}/icons/hicolor/symbolic/apps/thunderbird-symbolic.svg
%{mozappdir}/dependentlibs.list
%{mozappdir}/fonts
%{mozappdir}/pingsender
%if %{?use_openssl_for_librnp}
%{mozappdir}/librnp.so
%endif
%{mozappdir}/glxtest
%{mozappdir}/vaapitest
%{mozappdir}/interesting_serverknobs.json

%if !%{?system_nss}
%exclude %{mozappdir}/libnssckbi.so
%endif

%if 0%{?bundle_nss}
%{mozappdir}/bundled/%{_lib}/libfreebl*
%{mozappdir}/bundled/%{_lib}/libnss*
%{mozappdir}/bundled/%{_lib}/libsmime3*
%{mozappdir}/bundled/%{_lib}/libsoftokn*
%{mozappdir}/bundled/%{_lib}/libssl3*
%{mozappdir}/bundled/%{_lib}/libnspr4.so
%{mozappdir}/bundled/%{_lib}/libplc4.so
%{mozappdir}/bundled/%{_lib}/libplds4.so
%endif
