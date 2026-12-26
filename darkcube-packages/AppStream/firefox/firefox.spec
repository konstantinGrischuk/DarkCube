%define homepage %(grep '^HOME_URL\s*=' /etc/os-release | sed 's/^HOME_URL\s*=//;s/^\s*"//;s/"\s*$//')
%global disable_toolsets  0

%global debug_build       0
%global run_firefox_tests 0

%ifarch x86_64 %{ix86}
%global run_firefox_tests 0
%endif

%ifarch x86_64
%if 0%{?rhel} == 7
%define _binary_payload w19T16.xzdio
%global debug_package %{nil}
%define _enable_debug_packages 0
%define __spec_install_post \
    %{__arch_install_post} \
    %{__os_install_post} \
    find %{buildroot}%{mozappdir} -type f -name "*.so" -exec eu-strip --strip-debug {} \\; 2>/dev/null || find %{buildroot}%{mozappdir} -type f -name "*.so" -exec strip --strip-debug {} \\; \
    eu-strip --strip-all %{buildroot}%{mozappdir}/firefox-bin 2>/dev/null || strip --strip-all %{buildroot}%{mozappdir}/firefox-bin || : \
    eu-strip --strip-all %{buildroot}%{mozappdir}/firefox 2>/dev/null || strip --strip-all %{buildroot}%{mozappdir}/firefox || : \
    eu-strip --strip-all %{buildroot}%{mozappdir}/plugin-container 2>/dev/null || strip --strip-all %{buildroot}%{mozappdir}/plugin-container || :
%endif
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

%if 0%{?rhel} == 10
%global use_pipewire_camera 1
%else
%global use_pipewire_camera 0
%endif

%global system_nss        1
%global bundle_nss        0
%global with_wasi_sdk     0

%if 0%{?rhel} == 7
  %global bundle_nss               0
  %global system_nss               0
%endif

%if 0%{?rhel} == 8
  %if %{rhel_minor_version} <= 8
    %global bundle_nss        1
    %global system_nss        1
  %endif
  %if %{rhel_minor_version} >= 10
    %ifnarch s390x
      %global with_wasi_sdk 1
    %endif
  %endif
%endif

%if 0%{?rhel} == 9
  %if %{rhel_minor_version} < 6
    %global bundle_nss        1
    %global system_nss        1
  %endif
  %if %{rhel_minor_version} > 5
    %ifnarch s390x
      %global with_wasi_sdk 1
    %endif
  %endif
%endif
%if 0%{?rhel} == 10
  %ifnarch s390x
    %global with_wasi_sdk 1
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
%if 0%{?rhel} >= 9 && %{rhel_minor_version} > 5
%global system_drm        1
%global system_gbm        1
%else
%global system_drm        0
%global system_gbm        0
%endif
%if 0%{?rhel} >= 10 && %{rhel_minor_version} >= 4
%global system_pipewire   1
%else
%global system_pipewire   0
%endif
%if 0%{?rhel} >= 9
%global system_libjpeg    1
%endif

%if 0%{?rhel} == 7
%global ___build_pre %{___build_pre}; source scl_source enable httpd24 || :
%endif

%global use_dts           0
%global use_gcc_ts        0
%global use_nodejs_scl    0
%global use_python3_scl   0

%global nodejs_build_req  nodejs

%if 0%{?rhel} > 7 && 0%{?rhel} < 10
  %global use_gcc_ts       1
  %global gts_version      16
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

%global launch_wayland_compositor 0
%if 0%{?run_firefox_tests}
  %global test_on_wayland           1
  %global launch_wayland_compositor 1
  %global build_tests               1
%endif

%global mozappdir            %{_libdir}/firefox
%global langpackdir          %{mozappdir}/browser/extensions
%define bundled_install_path %{mozappdir}/bundled
%global pre_version          esr

%bcond_without langpacks

%global __provides_exclude_from ^%{mozappdir}
%global __requires_exclude ^(%%(find %{buildroot}%{mozappdir} -name '*.so' | xargs -n1 basename | sort -u | paste -s -d '|' -))

Summary:        Mozilla Firefox Web browser
Name:           firefox
Version:        153.8.0
Release:        1%{?dist}
URL:            https://www.mozilla.org/firefox/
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
%if 0%{?rhel} == 7
ExcludeArch:    aarch64 s390 ppc
%endif

Source0:        firefox-%{version}%{?pre_version}%{?buildnum}.processed-source.tar.xz
%if %{with langpacks}
Source1:        firefox-langpacks-%{version}%{?pre_version}-20261026.tar.xz
%endif
Source2:        cbindgen-vendor.tar.xz
Source3:        process-official-tarball
Source4:        wasm-component-ld-vendor.tar.xz
Source5:        wasm-tools-vendor.tar.xz
Source10:       firefox-mozconfig
Source12:       firefox-darkcube-default-prefs.js
Source20:       firefox.desktop
Source21:       firefox.sh.in
Source23:       firefox.1
Source24:       mozilla-api-key
Source25:       firefox-symbolic.svg
Source26:       distribution.ini.in
Source27:       google-api-key
Source30:       firefox-x11.sh.in
Source31:       firefox-x11.desktop
Source32:       node-stdout-nonblocking-wrapper
Source33:       firefox.appdata.xml.in
Source34:       firefox-search-provider.ini
Source35:       google-loc-api-key
Source36:       testing.sh
Source37:       mochitest-python.tar.gz
Source38:       wasi.patch.template
Source50:       wasi-sdk-30.tar.gz

Source401:      nss-setup-flags-env.inc
Source402:      nspr-4.39.0-3.el8_10.src.rpm
Source403:      nss-3.124.0-5.el8_10.src.rpm
Source404:      nss-3.124.0-5.el9_6.src.rpm

Patch01:        build-disable-elfhack.patch
Patch03:        build-big-endian-errors.patch
Patch04:        build-darkcube7-lower-node-min-version.patch
Patch05:        build-ppc64-abiv2.patch
Patch06:        build-darkcube7-nasm-dwarf.patch
Patch08:        rhbz-2131158-webrtc-nss-fix.patch
Patch09:        build-ffvpx.patch
Patch10:        build-disable-gamepad.patch
Patch11:        rhbz-71999-fips-youtube.patch
Patch13:        firefox-fix-build-with-system-pipewire.patch
Patch14:        build-nss-version.patch
Patch18:        gb18030-detect.patch

Patch51:        mozilla-bmo1170092.patch
Patch55:        D266159.1760530435.diff
Patch56:        D242322-messaging-proxy-dbus.diff
Patch57:        D242328-messaging-proxy.diff

Patch101:       mozilla-bmo1636168-fscreen.patch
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

Patch120:       firefox-integrate-ml-dsa-signature-verification-for-pkix-certificate-chain-validation.patch
Patch121:       firefox-add-ml-dsa-certificate-support-to-certviewer.patch
Patch122:       firefox-enable-ml-dsa-signature-verification-for-certificate-chain-validation.patch
Patch123:       firefox-enable-ml-dsa-in-manager-ssl.patch
Patch124:       firefox-add-mlkem768-secp256r1-support.patch

Patch151:       firefox-enable-addons.patch
Patch152:       rhbz-1173156.patch
Patch153:       firefox-nss-addon-hack.patch

Patch154:       rhbz-1354671.patch

Patch200:       webrtc-128.0.patch
Patch201:       D224587.1728128070.diff
Patch202:       D224588.1728128098.diff
Patch203:       wasi.patch
Patch204:       build-wasm32-wasip1.patch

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

%if 0%{?rhel} == 7
BuildRequires:	devtoolset-11-elfutils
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

%if 0%{?rhel} == 7
BuildRequires:  cargo
BuildRequires:  clang clang-libs llvm llvm-devel
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  rust
%ifnarch ppc64
BuildRequires:  httpd24-curl
%endif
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

%if %{with_wasi_sdk}
BuildRequires:  lld
BuildRequires:  clang cmake ninja-build
%endif

%if %{?system_drm}
BuildRequires:  libdrm-devel
%endif

%if %{?system_gbm}
BuildRequires:  mesa-libgbm-devel
%endif

%if %{?system_pipewire}
BuildRequires:  pipewire-devel
%endif

%if !0%{?flatpak}
BuildRequires:  system-bookmarks
%endif

%if 0%{?test_on_wayland}
BuildRequires:  dbus-x11
BuildRequires:  gnome-keyring
BuildRequires:  gnome-settings-daemon
BuildRequires:  gsettings-desktop-schemas
BuildRequires:  mesa-dri-drivers
BuildRequires:  mutter
BuildRequires:  xorg-x11-server-Xwayland
%endif

%if 0%{?run_firefox_tests}
BuildRequires:  abattis-cantarell-fonts
BuildRequires:  dbus-x11
BuildRequires:  dejavu-sans-fonts
BuildRequires:  dejavu-sans-mono-fonts
BuildRequires:  dejavu-serif-fonts
BuildRequires:  gnome-keyring
BuildRequires:  google-carlito-fonts
BuildRequires:  google-droid-sans-fonts
BuildRequires:  google-noto-cjk-fonts-common
BuildRequires:  google-noto-emoji-color-fonts
BuildRequires:  google-noto-fonts-common
BuildRequires:  google-noto-sans-cjk-ttc-fonts
BuildRequires:  google-noto-sans-fonts
BuildRequires:  google-noto-sans-gurmukhi-fonts
BuildRequires:  google-noto-sans-sinhala-vf-fonts
BuildRequires:  jomolhari-fonts
BuildRequires:  khmeros-base-fonts
BuildRequires:  liberation-fonts-common
BuildRequires:  liberation-mono-fonts
BuildRequires:  liberation-sans-fonts
BuildRequires:  liberation-serif-fonts
BuildRequires:  lohit-tamil-fonts
BuildRequires:  lohit-telugu-fonts
BuildRequires:  mesa-dri-drivers
BuildRequires:  nss-tools
BuildRequires:  paktype-naskh-basic-fonts
BuildRequires:  procps-ng
BuildRequires:  pt-sans-fonts
BuildRequires:  stix-fonts
BuildRequires:  thai-scalable-fonts-common
BuildRequires:  thai-scalable-waree-fonts
BuildRequires:  xorg-x11-fonts-ISO8859-1-100dpi
BuildRequires:  xorg-x11-fonts-misc
BuildRequires:  xorg-x11-server-Xvfb
%endif

%if 0%{?use_gcc_ts}
BuildRequires: gcc-toolset-%{gts_version}-runtime
BuildRequires: gcc-toolset-%{gts_version}-binutils
BuildRequires: gcc-toolset-%{gts_version}-gcc
BuildRequires: gcc-toolset-%{gts_version}-gcc-plugin-annobin
BuildRequires: gcc-toolset-%{gts_version}-gcc-c++
%endif

Requires:       mozilla-filesystem
Requires:       p11-kit-trust
Requires:       pciutils-libs
Requires:       darkcube-indexhtml

%if %{?system_nss} && !0%{?bundle_nss}
Requires:       nspr >= %{nspr_version}
Requires:       nss >= %{nss_version}
%endif

Obsoletes:      mozilla <= 37:1.7.13
Provides:       webclient

Provides: bundled(abseil-cpp)
Provides: bundled(angle)
Provides: bundled(brotli)
Provides: bundled(bsdiff)
Provides: bundled(bspatch)
Provides: bundled(cairo)
Provides: bundled(cfworker)
Provides: bundled(chromium-sandbox)
Provides: bundled(chromium-sandbox-glibc-hack)
Provides: bundled(cld2)
Provides: bundled(content_analysis_sdk)
Provides: bundled(d3)
Provides: bundled(double-conversion)
Provides: bundled(expat)
Provides: bundled(fdlibm)
Provides: bundled(ffvpx)
Provides: bundled(fmt)
Provides: bundled(function2)
Provides: bundled(gbm)
Provides: bundled(gl-matrix)
Provides: bundled(graphite2)
Provides: bundled(harfbuzz)
Provides: bundled(hunspell)
Provides: bundled(intgemm)
Provides: bundled(irregexp)
Provides: bundled(jsoncpp)
Provides: bundled(libaom)
Provides: bundled(libdav1d)
Provides: bundled(libepoxy)
Provides: bundled(libffi)
%if !%{?system_libjpeg}
Provides: bundled(libjpeg)
%endif
Provides: bundled(libmkv)
Provides: bundled(libogg)
Provides: bundled(libopus)
Provides: bundled(libpng)
Provides: bundled(libsoundtouch)
Provides: bundled(libspeex_resampler)
Provides: bundled(libsrtp)
Provides: bundled(libvorbis)
Provides: bundled(libvpx)
Provides: bundled(libwebp)
Provides: bundled(libwebrtc)
Provides: bundled(libyuv)
Provides: bundled(lit)
Provides: bundled(llama.cpp)
Provides: bundled(msgpack)
Provides: bundled(nICEr)
Provides: bundled(openai-node)
Provides: bundled(opentelemetry-cpp)
Provides: bundled(opentelemetry-proto)
Provides: bundled(openvr)
Provides: bundled(ots)
Provides: bundled(perfetto)
Provides: bundled(picosha2)
Provides: bundled(PKI.js)
Provides: bundled(prosemirror)
Provides: bundled(prosemirror-commands)
Provides: bundled(prosemirror-history)
Provides: bundled(prosemirror-keymap)
Provides: bundled(prosemirror-markdown)
Provides: bundled(prosemirror-model)
Provides: bundled(prosemirror-schema-basic)
Provides: bundled(prosemirror-state)
Provides: bundled(prosemirror-suggestions)
Provides: bundled(prosemirror-transform)
Provides: bundled(prosemirror-view)
Provides: bundled(protobuf)
Provides: bundled(qcms)
Provides: bundled(qrcode)
Provides: bundled(rlbox)
Provides: bundled(rlbox_wasm2c_sandbox)
Provides: bundled(sctp)
Provides: bundled(simde)
Provides: bundled(sipcc)
Provides: bundled(skia)
Provides: bundled(sqlite3)
Provides: bundled(sqlite-vec)
Provides: bundled(transformers)
Provides: bundled(wasm2c)
Provides: bundled(wasm2c_sandbox_compiler)
Provides: bundled(wgpu_bindings)
Provides: bundled(widevine-adapter)
Provides: bundled(wllama)
Provides: bundled(woff2)
Provides: bundled(xsimd)
Provides: bundled(xz-embedded)
Provides: bundled(ycbcr)
Provides: bundled(zstd)
Provides: bundled(Zycore)
Provides: bundled(Zydis)

%if 0%{?bundle_nss}
Provides: bundled(nss) = %{nss_version}
Provides: bundled(nspr) = %{nspr_version}
%endif

Provides: bundled(crate(aa-stroke)) = 0.1.0
Provides: bundled(crate(adblock)) = 0.12.1
Provides: bundled(crate(addr2line)) = 0.24.2
Provides: bundled(crate(adler2)) = 2.0.1
Provides: bundled(crate(aho-corasick)) = 1.1.0
Provides: bundled(crate(aho-corasick)) = 1.1.4
Provides: bundled(crate(allocator-api2)) = 0.2.21
Provides: bundled(crate(alsa)) = 0.9.1
Provides: bundled(crate(alsa-sys)) = 0.3.1
Provides: bundled(crate(anstream)) = 0.6.18
Provides: bundled(crate(anstream)) = 0.6.19
Provides: bundled(crate(anstyle)) = 1.0.10
Provides: bundled(crate(anstyle)) = 1.0.11
Provides: bundled(crate(anstyle-parse)) = 0.2.6
Provides: bundled(crate(anstyle-parse)) = 0.2.7
Provides: bundled(crate(anstyle-query)) = 1.1.2
Provides: bundled(crate(anstyle-query)) = 1.1.3
Provides: bundled(crate(anyhow)) = 1.0.102
Provides: bundled(crate(anyhow)) = 1.0.103
Provides: bundled(crate(app_units)) = 0.7.8
Provides: bundled(crate(arbitrary)) = 1.4.2
Provides: bundled(crate(array-init)) = 2.1.0
Provides: bundled(crate(arrayref)) = 0.3.6
Provides: bundled(crate(arrayref)) = 0.3.9
Provides: bundled(crate(arraystring)) = 0.3.0
Provides: bundled(crate(arrayvec)) = 0.7.6
Provides: bundled(crate(ash)) = 0.38.0+1.3.281
Provides: bundled(crate(askama)) = 0.14.0
Provides: bundled(crate(askama_derive)) = 0.14.0
Provides: bundled(crate(askama_parser)) = 0.14.0
Provides: bundled(crate(async-task)) = 4.3.0
Provides: bundled(crate(async-trait)) = 0.1.89
Provides: bundled(crate(atomic_refcell)) = 0.1.9
Provides: bundled(crate(audio_thread_priority)) = 0.35.1
Provides: bundled(crate(auditable-serde)) = 0.8.0
Provides: bundled(crate(autocfg)) = 1.1.0
Provides: bundled(crate(autocfg)) = 1.5.0
Provides: bundled(crate(base64)) = 0.22.1
Provides: bundled(crate(basic-toml)) = 0.1.2
Provides: bundled(crate(bhttp)) = 0.7.2
Provides: bundled(crate(bincode)) = 1.3.3
Provides: bundled(crate(bindgen)) = 0.72.0
Provides: bundled(crate(bitflags)) = 1.3.2
Provides: bundled(crate(bitflags)) = 2.10.0
Provides: bundled(crate(bitflags)) = 2.8.0
Provides: bundled(crate(bitmaps)) = 2.1.0
Provides: bundled(crate(bitreader)) = 0.3.6
Provides: bundled(crate(bit-set)) = 0.10.0
Provides: bundled(crate(bit-vec)) = 0.9.1
Provides: bundled(crate(blake3)) = 1.8.3
Provides: bundled(crate(block-buffer)) = 0.10.3
Provides: bundled(crate(build-parallel)) = 0.1.2
Provides: bundled(crate(bumpalo)) = 3.15.4
Provides: bundled(crate(bumpalo)) = 3.20.2
Provides: bundled(crate(bytemuck)) = 1.22.0
Provides: bundled(crate(bytemuck_derive)) = 1.9.3
Provides: bundled(crate(byteorder)) = 1.5.0
Provides: bundled(crate(bytes)) = 1.11.1
Provides: bundled(crate(bytesize)) = 2.3.1
Provides: bundled(crate(cache-padded)) = 1.2.0
Provides: bundled(crate(calendrical_calculations)) = 0.2.3
Provides: bundled(crate(camino)) = 1.1.2
Provides: bundled(crate(cargo_metadata)) = 0.19.2
Provides: bundled(crate(cargo-platform)) = 0.1.2
Provides: bundled(crate(cbindgen)) = 0.29.4
Provides: bundled(crate(cc)) = 1.2.30
Provides: bundled(crate(cc)) = 1.2.56
Provides: bundled(crate(cexpr)) = 0.6.0
Provides: bundled(crate(cfg_aliases)) = 0.2.2
Provides: bundled(crate(cfg-if)) = 1.0.0
Provides: bundled(crate(chardetng)) = 1.0.0
Provides: bundled(crate(chardetng_c)) = 1.0.0
Provides: bundled(crate(chrono)) = 0.4.42
Provides: bundled(crate(chunky-vec)) = 0.1.0
Provides: bundled(crate(clang-sys)) = 1.7.0
Provides: bundled(crate(clap)) = 4.5.26
Provides: bundled(crate(clap)) = 4.5.39
Provides: bundled(crate(clap_builder)) = 4.5.26
Provides: bundled(crate(clap_builder)) = 4.5.39
Provides: bundled(crate(clap_complete)) = 4.6.0
Provides: bundled(crate(clap_derive)) = 4.5.24
Provides: bundled(crate(clap_lex)) = 0.7.4
Provides: bundled(crate(clap_lex)) = 0.7.7
Provides: bundled(crate(clubcard)) = 0.3.3
Provides: bundled(crate(clubcard-crlite)) = 0.4.0
Provides: bundled(crate(codespan-reporting)) = 0.13.1
Provides: bundled(crate(colorchoice)) = 1.0.3
Provides: bundled(crate(colorchoice)) = 1.0.4
Provides: bundled(crate(comfy-table)) = 7.2.2
Provides: bundled(crate(constant_time_eq)) = 0.4.2
Provides: bundled(crate(core_detect)) = 1.0.0
Provides: bundled(crate(core_maths)) = 0.1.0
Provides: bundled(crate(cose)) = 0.1.4
Provides: bundled(crate(cose-c)) = 0.1.5
Provides: bundled(crate(cpp_demangle)) = 0.4.5
Provides: bundled(crate(cpufeatures)) = 0.2.17
Provides: bundled(crate(cpufeatures)) = 0.2.8
Provides: bundled(crate(crc32fast)) = 1.4.2
Provides: bundled(crate(crc32fast)) = 1.5.0
Provides: bundled(crate(crossbeam-channel)) = 0.5.15
Provides: bundled(crate(crossbeam-deque)) = 0.8.2
Provides: bundled(crate(crossbeam-deque)) = 0.8.6
Provides: bundled(crate(crossbeam-epoch)) = 0.9.18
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
Provides: bundled(crate(debug_tree)) = 0.4.0
Provides: bundled(crate(deranged)) = 0.5.8
Provides: bundled(crate(derive_arbitrary)) = 1.4.2
Provides: bundled(crate(derive_more)) = 2.0.1
Provides: bundled(crate(derive_more-impl)) = 2.0.1
Provides: bundled(crate(diff)) = 0.1.13
Provides: bundled(crate(digest)) = 0.10.7
Provides: bundled(crate(diplomat)) = 0.14.0
Provides: bundled(crate(diplomat_core)) = 0.14.0
Provides: bundled(crate(diplomat-runtime)) = 0.14.0
Provides: bundled(crate(dirs)) = 4.0.0
Provides: bundled(crate(dirs-sys)) = 0.3.7
Provides: bundled(crate(displaydoc)) = 0.2.4
Provides: bundled(crate(displaydoc)) = 0.2.5
Provides: bundled(crate(dns-parser)) = 0.8.0
Provides: bundled(crate(document-features)) = 0.2.11
Provides: bundled(crate(dogear)) = 0.5.0
Provides: bundled(crate(dtoa)) = 0.4.8
Provides: bundled(crate(dtoa-short)) = 0.3.3
Provides: bundled(crate(egg)) = 0.6.0
Provides: bundled(crate(either)) = 1.15.0
Provides: bundled(crate(either)) = 1.8.1
Provides: bundled(crate(encoding_c)) = 0.9.8
Provides: bundled(crate(encoding_c_mem)) = 0.2.6
Provides: bundled(crate(encoding_rs)) = 0.8.35
Provides: bundled(crate(enum-map)) = 2.7.3
Provides: bundled(crate(enum-map-derive)) = 0.17.0
Provides: bundled(crate(enumset)) = 1.1.2
Provides: bundled(crate(enumset_derive)) = 0.8.1
Provides: bundled(crate(env_filter)) = 1.0.0
Provides: bundled(crate(env_logger)) = 0.10.0
Provides: bundled(crate(env_logger)) = 0.11.9
Provides: bundled(crate(equivalent)) = 1.0.1
Provides: bundled(crate(equivalent)) = 1.0.2
Provides: bundled(crate(errno)) = 0.3.1
Provides: bundled(crate(errno)) = 0.3.10
Provides: bundled(crate(errno)) = 0.3.14
Provides: bundled(crate(etagere)) = 0.2.13
Provides: bundled(crate(euclid)) = 0.22.13
Provides: bundled(crate(extend)) = 1.2.0
Provides: bundled(crate(fallible_collections)) = 0.5.1
Provides: bundled(crate(fallible-iterator)) = 0.3.0
Provides: bundled(crate(fallible-streaming-iterator)) = 0.1.9
Provides: bundled(crate(fastrand)) = 1.9.0
Provides: bundled(crate(fastrand)) = 2.1.1
Provides: bundled(crate(fastrand)) = 2.3.0
Provides: bundled(crate(ffi-support)) = 0.4.4
Provides: bundled(crate(find-msvc-tools)) = 0.1.9
Provides: bundled(crate(fixedbitset)) = 0.4.2
Provides: bundled(crate(flagset)) = 0.4.7
Provides: bundled(crate(flatbuffers)) = 25.12.19
Provides: bundled(crate(flate2)) = 1.1.4
Provides: bundled(crate(flate2)) = 1.1.9
Provides: bundled(crate(fluent)) = 0.17.0
Provides: bundled(crate(fluent-bundle)) = 0.16.0
Provides: bundled(crate(fluent-fallback)) = 0.7.2
Provides: bundled(crate(fluent-langneg)) = 0.13.0
Provides: bundled(crate(fluent-pseudo)) = 0.3.3
Provides: bundled(crate(fluent-syntax)) = 0.12.0
Provides: bundled(crate(fnv)) = 1.0.7
Provides: bundled(crate(foldhash)) = 0.1.5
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
Provides: bundled(crate(generic-array)) = 0.14.6
Provides: bundled(crate(getrandom)) = 0.2.15
Provides: bundled(crate(getrandom)) = 0.3.3
Provides: bundled(crate(getrandom)) = 0.3.4
Provides: bundled(crate(gimli)) = 0.31.1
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
Provides: bundled(crate(hashbrown)) = 0.12.3
Provides: bundled(crate(hashbrown)) = 0.15.5
Provides: bundled(crate(hashbrown)) = 0.16.1
Provides: bundled(crate(hashbrown)) = 0.17.1
Provides: bundled(crate(hashlink)) = 0.11.0
Provides: bundled(crate(heck)) = 0.5.0
Provides: bundled(crate(hex)) = 0.4.3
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
Provides: bundled(crate(id-arena)) = 2.3.0
Provides: bundled(crate(ident_case)) = 1.0.1
Provides: bundled(crate(idna)) = 1.1.0
Provides: bundled(crate(idna_adapter)) = 1.2.1
Provides: bundled(crate(im-rc)) = 15.1.0
Provides: bundled(crate(indexmap)) = 1.9.3
Provides: bundled(crate(indexmap)) = 2.11.4
Provides: bundled(crate(indexmap)) = 2.13.0
Provides: bundled(crate(indexmap)) = 2.14.0
Provides: bundled(crate(inherent)) = 1.0.7
Provides: bundled(crate(instant)) = 0.1.13
Provides: bundled(crate(intl-memoizer)) = 0.5.3
Provides: bundled(crate(intl_pluralrules)) = 7.0.2
Provides: bundled(crate(io-lifetimes)) = 1.0.10
Provides: bundled(crate(iovec)) = 0.1.4
Provides: bundled(crate(is_executable)) = 1.0.5
Provides: bundled(crate(is_terminal_polyfill)) = 1.70.1
Provides: bundled(crate(itertools)) = 0.14.0
Provides: bundled(crate(itoa)) = 1.0.14
Provides: bundled(crate(itoa)) = 1.0.15
Provides: bundled(crate(itoa)) = 1.0.6
Provides: bundled(crate(ixdtf)) = 0.6.4
Provides: bundled(crate(jexl-eval)) = 0.4.0
Provides: bundled(crate(jexl-parser)) = 0.4.0
Provides: bundled(crate(jiff)) = 0.2.23
Provides: bundled(crate(jobserver)) = 0.1.33
Provides: bundled(crate(json-from-wast)) = 0.245.1
Provides: bundled(crate(jxl)) = 0.4.3
Provides: bundled(crate(jxl_macros)) = 0.4.3
Provides: bundled(crate(jxl_simd)) = 0.4.3
Provides: bundled(crate(jxl_transforms)) = 0.4.3
Provides: bundled(crate(keccak)) = 0.1.6
Provides: bundled(crate(khronos_api)) = 3.1.0
Provides: bundled(crate(lalrpop-util)) = 0.19.12
Provides: bundled(crate(lazy_static)) = 1.4.0
Provides: bundled(crate(leb128fmt)) = 0.1.0
Provides: bundled(crate(lexopt)) = 0.3.2
Provides: bundled(crate(libc)) = 0.2.144
Provides: bundled(crate(libc)) = 0.2.169
Provides: bundled(crate(libc)) = 0.2.183
Provides: bundled(crate(libdbus-sys)) = 0.2.2
Provides: bundled(crate(libloading)) = 0.8.6
Provides: bundled(crate(libm)) = 0.2.6
Provides: bundled(crate(libsqlite3-sys)) = 0.35.0
Provides: bundled(crate(libudev)) = 0.2.0
Provides: bundled(crate(linux-raw-sys)) = 0.12.1
Provides: bundled(crate(linux-raw-sys)) = 0.3.7
Provides: bundled(crate(linux-raw-sys)) = 0.4.15
Provides: bundled(crate(linux-raw-sys)) = 0.9.4
Provides: bundled(crate(litemap)) = 0.8.0
Provides: bundled(crate(litemap)) = 0.8.1
Provides: bundled(crate(litrs)) = 0.4.1
Provides: bundled(crate(lock_api)) = 0.4.9
Provides: bundled(crate(log)) = 0.4.17
Provides: bundled(crate(log)) = 0.4.25
Provides: bundled(crate(log)) = 0.4.29
Provides: bundled(crate(macro_rules_attribute)) = 0.2.2
Provides: bundled(crate(macro_rules_attribute-proc_macro)) = 0.2.2
Provides: bundled(crate(malloc_size_of_derive)) = 0.1.3
Provides: bundled(crate(mapped_hyph)) = 0.4.3
Provides: bundled(crate(maybe-async)) = 0.2.10
Provides: bundled(crate(md-5)) = 0.10.5
Provides: bundled(crate(memchr)) = 2.7.4
Provides: bundled(crate(memmap2)) = 0.9.10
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
Provides: bundled(crate(multiversion_no_op)) = 1.0.0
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
Provides: bundled(crate(object)) = 0.36.7
Provides: bundled(crate(ohttp)) = 0.7.2
Provides: bundled(crate(once_cell)) = 1.20.2
Provides: bundled(crate(once_cell)) = 1.21.3
Provides: bundled(crate(ordered-float)) = 3.4.0
Provides: bundled(crate(origin-trial-token)) = 0.1.1
Provides: bundled(crate(oxilangtag)) = 0.1.3
Provides: bundled(crate(parking_lot)) = 0.12.3
Provides: bundled(crate(parking_lot_core)) = 0.9.10
Provides: bundled(crate(paste)) = 1.0.11
Provides: bundled(crate(percent-encoding)) = 2.3.2
Provides: bundled(crate(petgraph)) = 0.6.5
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
Provides: bundled(crate(ppv-lite86)) = 0.2.21
Provides: bundled(crate(precomputed-hash)) = 0.1.1
Provides: bundled(crate(presser)) = 0.3.1
Provides: bundled(crate(pretty_assertions)) = 1.4.1
Provides: bundled(crate(prio)) = 0.16.2
Provides: bundled(crate(proc-macro2)) = 1.0.101
Provides: bundled(crate(proc-macro2)) = 1.0.85
Provides: bundled(crate(proc-macro2)) = 1.0.93
Provides: bundled(crate(proc-macro-error2)) = 2.0.1
Provides: bundled(crate(proc-macro-error-attr2)) = 2.0.0
Provides: bundled(crate(profiling)) = 1.0.7
Provides: bundled(crate(prost)) = 0.13.5
Provides: bundled(crate(prost-derive)) = 0.13.5
Provides: bundled(crate(qlog)) = 0.16.0
Provides: bundled(crate(quick-error)) = 1.2.3
Provides: bundled(crate(quinn-udp)) = 0.6.0
Provides: bundled(crate(quote)) = 1.0.38
Provides: bundled(crate(quote)) = 1.0.40
Provides: bundled(crate(rand)) = 0.8.6
Provides: bundled(crate(rand)) = 0.9.2
Provides: bundled(crate(rand_chacha)) = 0.3.1
Provides: bundled(crate(rand_chacha)) = 0.9.0
Provides: bundled(crate(rand_core)) = 0.6.4
Provides: bundled(crate(rand_core)) = 0.9.5
Provides: bundled(crate(rand_distr)) = 0.4.3
Provides: bundled(crate(rand_xoshiro)) = 0.6.0
Provides: bundled(crate(raw-window-handle)) = 0.6.2
Provides: bundled(crate(rayon)) = 1.10.0
Provides: bundled(crate(rayon)) = 1.11.0
Provides: bundled(crate(rayon-core)) = 1.12.1
Provides: bundled(crate(rayon-core)) = 1.13.0
Provides: bundled(crate(ref-cast)) = 1.0.24
Provides: bundled(crate(ref-cast-impl)) = 1.0.24
Provides: bundled(crate(regex)) = 1.12.3
Provides: bundled(crate(regex-automata)) = 0.4.14
Provides: bundled(crate(regex-syntax)) = 0.8.10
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
Provides: bundled(crate(rustc-demangle)) = 0.1.27
Provides: bundled(crate(rustc-hash)) = 2.1.1
Provides: bundled(crate(rustc_version)) = 0.4.0
Provides: bundled(crate(rustix)) = 0.37.19
Provides: bundled(crate(rustix)) = 0.38.43
Provides: bundled(crate(rustix)) = 1.0.8
Provides: bundled(crate(rustix)) = 1.1.4
Provides: bundled(crate(rustversion)) = 1.0.19
Provides: bundled(crate(ruzstd)) = 0.7.3
Provides: bundled(crate(ryu)) = 1.0.13
Provides: bundled(crate(ryu)) = 1.0.18
Provides: bundled(crate(same-file)) = 1.0.6
Provides: bundled(crate(scopeguard)) = 1.1.0
Provides: bundled(crate(scroll)) = 0.12.0
Provides: bundled(crate(scroll_derive)) = 0.12.0
Provides: bundled(crate(seahash)) = 4.1.0
Provides: bundled(crate(self_cell)) = 1.2.0
Provides: bundled(crate(semver)) = 1.0.16
Provides: bundled(crate(semver)) = 1.0.27
Provides: bundled(crate(serde)) = 1.0.228
Provides: bundled(crate(serde_bytes)) = 0.11.9
Provides: bundled(crate(serde_cbor_2)) = 0.13.0
Provides: bundled(crate(serde_core)) = 1.0.228
Provides: bundled(crate(serde_derive)) = 1.0.228
Provides: bundled(crate(serde_json)) = 1.0.135
Provides: bundled(crate(serde_json)) = 1.0.149
Provides: bundled(crate(serde_json)) = 1.0.96
Provides: bundled(crate(serde_path_to_error)) = 0.1.11
Provides: bundled(crate(serde_spanned)) = 1.0.3
Provides: bundled(crate(serde_spanned)) = 1.1.1
Provides: bundled(crate(serde_with)) = 3.12.0
Provides: bundled(crate(serde_with_macros)) = 3.12.0
Provides: bundled(crate(serde_yaml)) = 0.9.34+deprecated
Provides: bundled(crate(sfv)) = 0.14.0
Provides: bundled(crate(sha1)) = 0.10.5
Provides: bundled(crate(sha2)) = 0.10.8
Provides: bundled(crate(sha3)) = 0.10.8
Provides: bundled(crate(sharded-slab)) = 0.1.7
Provides: bundled(crate(shlex)) = 1.3.0
Provides: bundled(crate(simd-adler32)) = 0.3.7
Provides: bundled(crate(simd-adler32)) = 0.3.8
Provides: bundled(crate(simdutf8)) = 0.1.5
Provides: bundled(crate(siphasher)) = 1.0.1
Provides: bundled(crate(sized-chunks)) = 0.6.5
Provides: bundled(crate(slab)) = 0.4.8
Provides: bundled(crate(smallbitvec)) = 2.5.1
Provides: bundled(crate(smallvec)) = 1.15.1
Provides: bundled(crate(smallvec)) = 1.15.2
Provides: bundled(crate(smawk)) = 0.3.2
Provides: bundled(crate(socket2)) = 0.6.3
Provides: bundled(crate(spdx)) = 0.10.9
Provides: bundled(crate(spirv)) = 0.4.0+sdk-1.4.341.0
Provides: bundled(crate(stable_deref_trait)) = 1.2.0
Provides: bundled(crate(stable_deref_trait)) = 1.2.1
Provides: bundled(crate(static_assertions)) = 1.1.0
Provides: bundled(crate(strck)) = 1.0.0
Provides: bundled(crate(strsim)) = 0.11.1
Provides: bundled(crate(strum)) = 0.27.1
Provides: bundled(crate(strum_macros)) = 0.27.1
Provides: bundled(crate(subtle)) = 2.6.1
Provides: bundled(crate(svg_fmt)) = 0.4.1
Provides: bundled(crate(symbolic_expressions)) = 5.0.3
Provides: bundled(crate(syn)) = 2.0.106
Provides: bundled(crate(syn)) = 2.0.117
Provides: bundled(crate(syn)) = 2.0.87
Provides: bundled(crate(syn)) = 2.0.96
Provides: bundled(crate(synstructure)) = 0.13.1
Provides: bundled(crate(synstructure)) = 0.13.2
Provides: bundled(crate(tempfile)) = 3.15.0
Provides: bundled(crate(tempfile)) = 3.27.0
Provides: bundled(crate(tempfile)) = 3.5.0
Provides: bundled(crate(termcolor)) = 1.4.1
Provides: bundled(crate(terminal_size)) = 0.4.3
Provides: bundled(crate(textwrap)) = 0.16.1
Provides: bundled(crate(thin-vec)) = 0.2.16
Provides: bundled(crate(thiserror)) = 2.0.12
Provides: bundled(crate(thiserror)) = 2.0.18
Provides: bundled(crate(thiserror-impl)) = 2.0.12
Provides: bundled(crate(thiserror-impl)) = 2.0.18
Provides: bundled(crate(threadbound)) = 0.1.5
Provides: bundled(crate(thread_local)) = 1.1.8
Provides: bundled(crate(time)) = 0.3.47
Provides: bundled(crate(time-core)) = 0.1.8
Provides: bundled(crate(time-macros)) = 0.2.27
Provides: bundled(crate(tinystr)) = 0.8.1
Provides: bundled(crate(tinystr)) = 0.8.2
Provides: bundled(crate(toml)) = 0.9.12+spec-1.1.0
Provides: bundled(crate(toml)) = 0.9.8
Provides: bundled(crate(toml_datetime)) = 0.7.3
Provides: bundled(crate(toml_datetime)) = 0.7.5+spec-1.1.0
Provides: bundled(crate(toml_parser)) = 1.0.4
Provides: bundled(crate(toml_parser)) = 1.1.2+spec-1.1.0
Provides: bundled(crate(toml_writer)) = 1.0.4
Provides: bundled(crate(topological-sort)) = 0.1.0
Provides: bundled(crate(topological-sort)) = 0.2.2
Provides: bundled(crate(tracing)) = 0.1.41
Provides: bundled(crate(tracing-attributes)) = 0.1.28
Provides: bundled(crate(tracing-core)) = 0.1.33
Provides: bundled(crate(tracing-subscriber)) = 0.3.20
Provides: bundled(crate(tracy-rs)) = 0.1.2
Provides: bundled(crate(twox-hash)) = 1.6.3
Provides: bundled(crate(typed-arena)) = 2.0.2
Provides: bundled(crate(typed-arena-nomut)) = 0.1.0
Provides: bundled(crate(typeid)) = 1.0.3
Provides: bundled(crate(type-map)) = 0.5.1
Provides: bundled(crate(typenum)) = 1.16.0
Provides: bundled(crate(typenum)) = 1.19.0
Provides: bundled(crate(uluru)) = 3.0.0
Provides: bundled(crate(unicase)) = 2.6.0
Provides: bundled(crate(unic-langid)) = 0.9.6
Provides: bundled(crate(unic-langid-impl)) = 0.9.6
Provides: bundled(crate(unicode-bidi)) = 0.3.15
Provides: bundled(crate(unicode-ident)) = 1.0.14
Provides: bundled(crate(unicode-ident)) = 1.0.6
Provides: bundled(crate(unicode-ident)) = 1.0.8
Provides: bundled(crate(unicode-segmentation)) = 1.12.0
Provides: bundled(crate(unicode-width)) = 0.2.0
Provides: bundled(crate(unicode-width)) = 0.2.2
Provides: bundled(crate(unicode-xid)) = 0.2.6
Provides: bundled(crate(uniffi)) = 0.31.0
Provides: bundled(crate(uniffi_bindgen)) = 0.31.0
Provides: bundled(crate(uniffi_build)) = 0.31.0
Provides: bundled(crate(uniffi_core)) = 0.31.0
Provides: bundled(crate(uniffi_internal_macros)) = 0.31.0
Provides: bundled(crate(uniffi_macros)) = 0.31.0
Provides: bundled(crate(uniffi_meta)) = 0.31.0
Provides: bundled(crate(uniffi_pipeline)) = 0.31.0
Provides: bundled(crate(uniffi_udl)) = 0.31.0
Provides: bundled(crate(unsafe-libyaml)) = 0.2.11
Provides: bundled(crate(uritemplate-next)) = 0.2.0
Provides: bundled(crate(url)) = 2.5.7
Provides: bundled(crate(url)) = 2.5.8
Provides: bundled(crate(urlpattern)) = 0.6.0
Provides: bundled(crate(utf16_iter)) = 1.0.5
Provides: bundled(crate(utf8_iter)) = 1.0.4
Provides: bundled(crate(utf8parse)) = 0.2.2
Provides: bundled(crate(uuid)) = 1.3.0
Provides: bundled(crate(version_check)) = 0.9.4
Provides: bundled(crate(version_check)) = 0.9.5
Provides: bundled(crate(void)) = 1.0.2
Provides: bundled(crate(walkdir)) = 2.3.2
Provides: bundled(crate(wasi-preview1-component-adapter-provider)) = 40.0.4
Provides: bundled(crate(wasm-component-ld)) = 0.5.20
Provides: bundled(crate(wasm-compose)) = 0.245.1
Provides: bundled(crate(wasm-encoder)) = 0.243.0
Provides: bundled(crate(wasm-encoder)) = 0.244.0
Provides: bundled(crate(wasm-encoder)) = 0.245.1
Provides: bundled(crate(wasm-metadata)) = 0.243.0
Provides: bundled(crate(wasm-metadata)) = 0.245.1
Provides: bundled(crate(wasm-mutate)) = 0.245.1
Provides: bundled(crate(wasmparser)) = 0.243.0
Provides: bundled(crate(wasmparser)) = 0.245.1
Provides: bundled(crate(wasmprinter)) = 0.245.1
Provides: bundled(crate(wasm-shrink)) = 0.245.1
Provides: bundled(crate(wasm-smith)) = 0.245.1
Provides: bundled(crate(wasm-tools)) = 1.245.1
Provides: bundled(crate(wast)) = 244.0.0
Provides: bundled(crate(wast)) = 245.0.1
Provides: bundled(crate(wat)) = 1.245.1
Provides: bundled(crate(webrtc-sdp)) = 0.3.13
Provides: bundled(crate(weedle2)) = 5.0.0
Provides: bundled(crate(wgpu-core)) = 29.0.0
Provides: bundled(crate(wgpu-core-deps-windows-linux-android)) = 29.0.0
Provides: bundled(crate(wgpu-hal)) = 29.0.0
Provides: bundled(crate(wgpu-naga-bridge)) = 29.0.0
Provides: bundled(crate(wgpu-types)) = 29.0.0
Provides: bundled(crate(whatsys)) = 0.3.2
Provides: bundled(crate(winnow)) = 0.7.13
Provides: bundled(crate(winnow)) = 0.7.15
Provides: bundled(crate(winnow)) = 1.0.3
Provides: bundled(crate(wit-component)) = 0.243.0
Provides: bundled(crate(wit-component)) = 0.245.1
Provides: bundled(crate(wit-dylib)) = 0.245.1
Provides: bundled(crate(wit-encoder)) = 0.245.1
Provides: bundled(crate(wit-parser)) = 0.243.0
Provides: bundled(crate(wit-parser)) = 0.245.1
Provides: bundled(crate(wit-smith)) = 0.245.1
Provides: bundled(crate(wpf-gpu-raster)) = 0.1.0
Provides: bundled(crate(write16)) = 1.0.0
Provides: bundled(crate(writeable)) = 0.6.2
Provides: bundled(crate(wr_malloc_size_of)) = 0.2.2
Provides: bundled(crate(xmldecl)) = 0.2.0
Provides: bundled(crate(xml-rs)) = 0.8.4
Provides: bundled(crate(yansi)) = 1.0.1
Provides: bundled(crate(yoke)) = 0.8.0
Provides: bundled(crate(yoke)) = 0.8.1
Provides: bundled(crate(yoke-derive)) = 0.8.0
Provides: bundled(crate(yoke-derive)) = 0.8.1
Provides: bundled(crate(zeitstempel)) = 0.2.1
Provides: bundled(crate(zerocopy)) = 0.8.27
Provides: bundled(crate(zerofrom)) = 0.1.4
Provides: bundled(crate(zerofrom)) = 0.1.6
Provides: bundled(crate(zerofrom-derive)) = 0.1.3
Provides: bundled(crate(zerofrom-derive)) = 0.1.6
Provides: bundled(crate(zeroize)) = 1.8.1
Provides: bundled(crate(zeroize_derive)) = 1.4.2
Provides: bundled(crate(zerotrie)) = 0.2.2
Provides: bundled(crate(zerotrie)) = 0.2.3
Provides: bundled(crate(zerovec)) = 0.11.4
Provides: bundled(crate(zerovec)) = 0.11.5
Provides: bundled(crate(zerovec-derive)) = 0.11.1
Provides: bundled(crate(zerovec-derive)) = 0.11.2
Provides: bundled(crate(zlib-rs)) = 0.6.3
Provides: bundled(crate(zmij)) = 1.0.20

%description
Mozilla Firefox is an open-source web browser, designed for standards
compliance, performance and portability.

%if 0%{?run_firefox_tests}
%global testsuite_pkg_name %{name}-testresults
%package -n %{testsuite_pkg_name}
Summary: Results of testsuite
%description -n %{testsuite_pkg_name}
This package contains results of tests executed during build.
%files -n %{testsuite_pkg_name}
/%{version}-%{release}/test_results
/%{version}-%{release}/test_summary.txt
/%{version}-%{release}/failures-*
%endif

%if 0%{?rhel} >= 9
%package x11
Summary: Firefox X11 launcher.
Requires: %{name} = %{version}-%{release}
%description x11
The firefox-x11 package contains launcher and desktop file
to run Firefox explicitly on X11.
%files x11
%{_bindir}/firefox-x11
%{_datadir}/applications/firefox-x11.desktop
%endif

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
echo "with_wasi_sdk       %{?with_wasi_sdk}"
echo "use_gcc_ts          %{?use_gcc_ts}"
echo "--------------------------------------------"
%setup -q -n %{name}-%{version}
%if %{with_wasi_sdk}
%setup -q -T -D -a 50
%endif

%patch -P1 -p1 -b .disable-elfhack
%patch -P3 -p1 -b .build-big-endian-errors

%if 0%{?rhel} == 7
%patch -P4 -p1 -b .build-rhel7-lower-node-min-version
%patch -P10 -p1 -b .gamepad
  %ifarch ppc64
%patch -P5 -p1 -b .ppc64-abiv2
  %endif
  %ifarch %{ix86}
%patch -P6 -p1 -b .build-rhel7-nasm-dwarf
  %endif
%endif
%patch -P8 -p1 -b .rhbz-2131158-webrtc-nss-fix
%patch -P9 -p1 -b .build-ffvpx
%patch -P11 -p1 -b .rhbz-71999-fips-youtube

%if %{?system_pipewire}
%patch -P13 -p1 -b .fix-build-with-system-pipewire
%endif

%if %{?system_nss}
%patch -P14 -p1 -b .nss-version
%endif

%patch -P18 -p1 -b .gb18030-detect
%if %{with_wasi_sdk}
cat %{SOURCE38} | sed -e "s|LIBCLANG_RT_PLACEHOLDER|`pwd`/wasi-sdk-30/build/sysroot/install/wasi-resource-dir/lib/wasm32-unknown-wasip1/libclang_rt.builtins.a|" > %{_sourcedir}/wasi.patch
%patch -P203 -p1 -b .wasi
%endif

%patch -P51 -p1 -b .mozilla-bmo1170092
%patch -P55 -p1 -b .D266159.1760530435
%patch -P56 -p1 -b .D242322-messaging-proxy-dbus
%patch -P57 -p1 -b .D242328-messaging-proxy

%patch -P101 -p1 -b .mozilla-bmo1636168-fscreen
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
%endif

%patch -P151 -p1 -b .addons
%patch -P152 -p1 -b .rhbz-1173156
%patch -P153 -p1 -b .addons-nss-hack
%ifarch aarch64
%patch -P154 -p1 -b .rhbz-1354671
%endif

%ifnarch ppc64 ppc64le s390x
%patch -P200 -p1 -b .D225034.1750779491
%patch -P201 -p1 -b .D224587
%patch -P202 -p1 -b .D224588
%endif
%patch -P204 -p1 -b .wasm32-wasip1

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

%if %{?system_drm}
echo "ac_add_options --with-system-libdrm" >> .mozconfig
%else
echo "ac_add_options --without-system-libdrm" >> .mozconfig
%endif

%if %{?system_gbm}
echo "ac_add_options --with-system-gbm" >> .mozconfig
%else
echo "ac_add_options --without-system-gbm" >> .mozconfig
%endif

%if %{?system_pipewire}
echo "ac_add_options --with-system-pipewire" >> .mozconfig
%else
echo "ac_add_options --without-system-pipewire" >> .mozconfig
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

%if 0%{?build_tests}
echo "ac_add_options --enable-tests" >> .mozconfig
%else
echo "ac_add_options --disable-tests" >> .mozconfig
%endif

%if %{?system_libvpx}
echo "ac_add_options --with-system-libvpx" >> .mozconfig
%else
echo "ac_add_options --without-system-libvpx" >> .mozconfig
%endif

%ifarch s390x
echo "ac_add_options --disable-jit" >> .mozconfig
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

%if %{with_wasi_sdk}
echo 'ac_add_options --with-wasi-sysroot=`pwd`/wasi-sdk-30/build/sysroot/install/share/wasi-sysroot' >> .mozconfig
%else
echo "ac_add_options --without-sysroot" >> .mozconfig
echo "ac_add_options --without-wasm-sandboxed-libraries" >> .mozconfig
%endif

echo "ac_add_options --disable-bootstrap" >> .mozconfig

echo 'export NODEJS="%{_buildrootdir}/bin/node-stdout-nonblocking-wrapper"' >> .mozconfig
echo 'export RUST_BACKTRACE="1"' >> .mozconfig

chmod -x third_party/rust/itertools/src/lib.rs
chmod a-x third_party/rust/ash/src/extensions/ext/*.rs
chmod a-x third_party/rust/ash/src/extensions/khr/*.rs
chmod a-x third_party/rust/ash/src/extensions/nv/*.rs

mkdir %{_buildrootdir}/bin || :
cp %{SOURCE32} %{_buildrootdir}/bin || :

%build
%define _lto_cflags %{nil}

%if %{with_wasi_sdk}
pushd wasi-sdk-30

mkdir my_rust_vendor_wasm_tools
cd my_rust_vendor_wasm_tools
tar xf %{SOURCE5}
mkdir .cargo
cat > .cargo/config <<EOL
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "`pwd`"
EOL
env CARGO_HOME=.cargo cargo install wasm-tools
export PATH=`pwd`/.cargo/bin:$PATH
cd -

mkdir my_rust_vendor
cd my_rust_vendor
tar xf %{SOURCE4}
mkdir .cargo
cat > .cargo/config <<EOL
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "`pwd`"
EOL
cd -

CARGO_HOME=`pwd`/my_rust_vendor/.cargo NINJA_FLAGS=-v CC=clang CXX=clang++ env -u CFLAGS -u CXXFLAGS -u FFLAGS -u VALFLAGS -u RUSTFLAGS -u LDFLAGS -u LT_SYS_LIBRARY_PATH cmake -G Ninja -B build/toolchain -S . -DWASI_SDK_BUILD_TOOLCHAIN=ON -DCMAKE_INSTALL_PREFIX=build/install
CARGO_HOME=`pwd`/my_rust_vendor/.cargo NINJA_FLAGS=-v CC=clang CXX=clang++ env -u CFLAGS -u CXXFLAGS -u FFLAGS -u VALFLAGS -u RUSTFLAGS -u LDFLAGS -u LT_SYS_LIBRARY_PATH cmake --build build/toolchain --target install

CARGO_HOME=`pwd`/my_rust_vendor/.cargo NINJA_FLAGS=-v CC=clang CXX=clang++ env -u CFLAGS -u CXXFLAGS -u FFLAGS -u VALFLAGS -u RUSTFLAGS -u LDFLAGS -u LT_SYS_LIBRARY_PATH cmake -G Ninja -B build/sysroot -S . \
    -DCMAKE_INSTALL_PREFIX=build/install \
    -DCMAKE_TOOLCHAIN_FILE=build/install/share/cmake/wasi-sdk.cmake \
    -DCMAKE_C_COMPILER_WORKS=ON \
    -DCMAKE_CXX_COMPILER_WORKS=ON
CARGO_HOME=`pwd`/my_rust_vendor/.cargo NINJA_FLAGS=-v CC=clang CXX=clang++ env -u CFLAGS -u CXXFLAGS -u FFLAGS -u VALFLAGS -u RUSTFLAGS -u LDFLAGS -u LT_SYS_LIBRARY_PATH cmake --build build/sysroot --target install

popd
%endif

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
MOZ_SMP_FLAGS=-j2
[ "$RPM_BUILD_NCPUS" -ge 2 ] && MOZ_SMP_FLAGS=-j2
[ "$RPM_BUILD_NCPUS" -ge 4 ] && MOZ_SMP_FLAGS=-j2
[ "$RPM_BUILD_NCPUS" -ge 8 ] && MOZ_SMP_FLAGS=-j2
[ "$RPM_BUILD_NCPUS" -ge 16 ] && MOZ_SMP_FLAGS=-j2

echo "mk_add_options MOZ_MAKE_FLAGS=\"$MOZ_SMP_FLAGS\"" >> .mozconfig
echo "mk_add_options MOZ_SERVICES_SYNC=1" >> .mozconfig
echo "export STRIP=/bin/true" >> .mozconfig

%if %{launch_wayland_compositor}
cp %{SOURCE36} .
. ./testing.sh run_wayland_compositor
%endif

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
%if 0%{?rhel} == 7
source scl_source enable devtoolset-11 || :
%endif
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

%if %{launch_wayland_compositor}
cp %{SOURCE36} .
. ./testing.sh run_wayland_compositor
%endif

%if 0%{?run_firefox_tests}
  mkdir -p objdir/_virtualenvs/init_py3
  %{__cat} > objdir/_virtualenvs/init_py3/pip.conf << EOF
[global]
find-links=`pwd`/mochitest-python
no-index=true
EOF
  tar xf %{SOURCE37}
  cp %{SOURCE36} .
  mkdir -p test_results
  %if %{?test_on_wayland}
    ./testing.sh run_tests_wayland || true
  %else
    ./testing.sh run_tests_x11 || true
  %endif
  ./testing.sh print_results > test_summary.txt 2>&1 || true
  ./testing.sh print_failures || true
%endif

%if !0%{?flatpak}
  %global default_bookmarks_file  /usr/share/bookmarks/default-bookmarks.html
  %{__cp} -p %{default_bookmarks_file} objdir/dist/bin/browser/chrome/browser/content/browser/default-bookmarks.html
%endif

%{__cat} > objdir/dist/bin/browser/defaults/preferences/firefox-l10n.js << EOF
pref("general.useragent.locale", "chrome://global/locale/intl.properties");
EOF

DESTDIR=%{buildroot} make -C objdir install

%{__mkdir_p} %{buildroot}{%{_libdir},%{_bindir},%{_datadir}/applications}

desktop-file-install --dir %{buildroot}%{_datadir}/applications %{SOURCE20}
%if 0%{?rhel} >= 9
desktop-file-install --dir %{buildroot}%{_datadir}/applications %{SOURCE31}
%endif

%{__rm} -rf %{buildroot}%{_bindir}/firefox
%{__sed} -e 's,/__PREFIX__,%{_prefix},g' %{SOURCE21} > %{buildroot}%{_bindir}/firefox
%{__chmod} 755 %{buildroot}%{_bindir}/firefox

%if 0%{?flatpak}
sed -i -e 's|%FLATPAK_ENV_VARS%|export TMPDIR="$XDG_CACHE_HOME/tmp"|' %{buildroot}%{_bindir}/firefox
%else
sed -i -e 's|%FLATPAK_ENV_VARS%||' %{buildroot}%{_bindir}/firefox
%endif

%if 0%{?rhel} < 9
sed -i -e 's|%DISABLE_WAYLAND_PLACEHOLDER%|export MOZ_DISABLE_WAYLAND=1|' %{buildroot}%{_bindir}/firefox
%else
sed -i -e 's|%DISABLE_WAYLAND_PLACEHOLDER%||' %{buildroot}%{_bindir}/firefox
%{__sed} -e 's,/__PREFIX__,%{_prefix},g' %{SOURCE30} > %{buildroot}%{_bindir}/firefox-x11
%{__chmod} 755 %{buildroot}%{_bindir}/firefox-x11
%endif

%{__install} -p -D -m 644 %{SOURCE23} %{buildroot}%{_mandir}/man1/firefox.1

%{__rm} -f %{buildroot}/%{mozappdir}/firefox-config
%{__rm} -f %{buildroot}/%{mozappdir}/update-settings.ini

for s in 16 22 24 32 48 256; do
    %{__mkdir_p} %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps
    %{__cp} -p browser/branding/official/default${s}.png \
               %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/firefox.png
done

%{__mkdir_p} %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps
%{__cp} -p %{SOURCE25} \
           %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps

echo > %{name}.lang
%if %{with langpacks}
%{__mkdir_p} %{buildroot}%{langpackdir}
%{__tar} xf %{SOURCE1}
for langpack in `ls firefox-langpacks/*.xpi`; do
  language=`basename $langpack .xpi`
  extensionID=langpack-$language@firefox.mozilla.org
  %{__mkdir_p} $extensionID
  unzip -qq $langpack -d $extensionID
  find $extensionID -type f | xargs chmod 644

  cd $extensionID
  zip -qq -r9mX ../${extensionID}.xpi *
  cd -

  %{__install} -m 644 ${extensionID}.xpi %{buildroot}%{langpackdir}
  language=`echo $language | sed -e 's/-/_/g'`
%if 0%{?flatpak}
  echo "%{langpackdir}/${extensionID}.xpi" >> %{name}.lang
%else
  echo "%%lang($language) %{langpackdir}/${extensionID}.xpi" >> %{name}.lang
%endif
done
%{__rm} -rf firefox-langpacks

function create_default_langpack() {
language_long=$1
language_short=$2
cd %{buildroot}%{langpackdir}
ln -s langpack-$language_long@firefox.mozilla.org.xpi langpack-$language_short@firefox.mozilla.org.xpi
cd -
echo "%%lang($language_short) %{langpackdir}/langpack-$language_short@firefox.mozilla.org.xpi" >> %{name}.lang
}

create_default_langpack "es-AR" "es"
create_default_langpack "fy-NL" "fy"
create_default_langpack "ga-IE" "ga"
create_default_langpack "gu-IN" "gu"
create_default_langpack "hi-IN" "hi"
create_default_langpack "hy-AM" "hy"
create_default_langpack "nb-NO" "nb"
create_default_langpack "nn-NO" "nn"
create_default_langpack "pa-IN" "pa"
create_default_langpack "pt-PT" "pt"
create_default_langpack "sv-SE" "sv"
create_default_langpack "zh-TW" "zh"
%endif

%{__mkdir_p} %{buildroot}%{mozappdir}/defaults/preferences
%{__mkdir_p} %{buildroot}%{mozappdir}/browser/defaults
ln -s %{mozappdir}/defaults/preferences $RPM_BUILD_ROOT/%{mozappdir}/browser/defaults/preferences
%{__cp} %{SOURCE12} %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
sed -i -e 's|%PREFIX%|%{_prefix}|' %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
sed -i -e 's|%HOMEPAGE%|%{homepage}|' %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
%if 0%{?rhel} >= 9
  echo 'pref("security.pki.use_modern_crypto_with_pkcs12", true);' >> %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
%endif

%ifarch s390x ppc64
  echo 'pref("gfx.webrender.force-disabled", true);' >> %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
%endif

%{__mkdir_p} %{buildroot}/%{_sysconfdir}/%{name}/pref

%global firefox_app_id  \{ec8030f7-c20a-464f-9b0e-13a3a9e97384\}
%{__mkdir_p} %{buildroot}%{_datadir}/mozilla/extensions/%{firefox_app_id}
%{__mkdir_p} %{buildroot}%{_libdir}/mozilla/extensions/%{firefox_app_id}

%{__install} -p -c -m 644 LICENSE %{buildroot}/%{mozappdir}

%{__rm} -rf %{buildroot}%{mozappdir}/dictionaries
ln -s %{_datadir}/myspell %{buildroot}%{mozappdir}/dictionaries

%if 0%{?run_firefox_tests}
%{__mkdir_p} %{buildroot}/%{version}-%{release}/test_results
%{__cp} test_results/* %{buildroot}/%{version}-%{release}/test_results
%{__cp} test_summary.txt %{buildroot}/%{version}-%{release}/
%{__cp} failures-* %{buildroot}/%{version}-%{release}/ || true
%endif

%if %{?use_pipewire_camera}
echo 'pref("media.webrtc.camera.allow-pipewire", true);' >> %{buildroot}%{mozappdir}/defaults/preferences/all-redhat.js
%endif

%{__mkdir_p} %{buildroot}%{mozappdir}/distribution
%{__sed} -e "s/__NAME__/%(source /etc/os-release; echo ${NAME})/g" \
         -e "s/__ID__/%(source /etc/os-release; echo ${ID})/g" \
         -e "s/rhel/redhat/g" \
         -e "s/Fedora.*/Fedora/g" \
         %{SOURCE26} > %{buildroot}%{mozappdir}/distribution/distribution.ini

mkdir -p %{buildroot}%{_datadir}/metainfo
%{__sed} -e "s/__VERSION__/%{version}/" \
         -e "s/__DATE__/$(date '+%Y-%m-%d')/" \
         %{SOURCE33} > %{buildroot}%{_datadir}/metainfo/firefox.appdata.xml

mkdir -p %{buildroot}%{_datadir}/gnome-shell/search-providers
%{__cp} %{SOURCE34} %{buildroot}%{_datadir}/gnome-shell/search-providers

rm -rf %{buildroot}%{mozappdir}/gtk2/

%if 0%{?flatpak}
ln -sf /usr/lib64/libnss3.so %{buildroot}%{_libdir}/libnss3.so
ln -sf /usr/lib64/pkcs11/p11-kit-client.so %{buildroot}%{_libdir}/libnssckbi.so
%endif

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

%preun
if [ $1 -eq 0 ]; then
  %{__rm} -rf %{mozappdir}/components
  %{__rm} -rf %{mozappdir}/extensions
  %{__rm} -rf %{mozappdir}/plugins
fi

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
%{_bindir}/firefox
%{mozappdir}/firefox
%{mozappdir}/firefox-bin
%doc %{_mandir}/man1/*
%dir %{_sysconfdir}/%{name}
%dir %{_sysconfdir}/%{name}/*
%dir %{_datadir}/mozilla/extensions/*
%dir %{_libdir}/mozilla/extensions/*
%{_datadir}/applications/%{name}.desktop
%{_datadir}/metainfo/*.appdata.xml
%{_datadir}/gnome-shell/search-providers/*.ini
%dir %{mozappdir}
%license %{mozappdir}/LICENSE
%{mozappdir}/browser/chrome
%{mozappdir}/defaults/preferences/*
%{mozappdir}/browser/defaults/preferences
%{mozappdir}/distribution/distribution.ini
%ghost %{mozappdir}/browser/features/aushelper@mozilla.org.xpi
%if %{with langpacks}
%dir %{langpackdir}
%endif
%{mozappdir}/browser/omni.ja
%{mozappdir}/application.ini
%{mozappdir}/pingsender
%exclude %{mozappdir}/removed-files
%if 0%{?flatpak}
%{_libdir}/libnss3.so
%{_libdir}/libnssckbi.so
%endif
%{_datadir}/icons/hicolor/16x16/apps/firefox.png
%{_datadir}/icons/hicolor/22x22/apps/firefox.png
%{_datadir}/icons/hicolor/24x24/apps/firefox.png
%{_datadir}/icons/hicolor/256x256/apps/firefox.png
%{_datadir}/icons/hicolor/32x32/apps/firefox.png
%{_datadir}/icons/hicolor/48x48/apps/firefox.png
%{_datadir}/icons/hicolor/symbolic/apps/firefox-symbolic.svg
%{mozappdir}/*.so
%{mozappdir}/defaults/pref/channel-prefs.js
%{mozappdir}/dependentlibs.list
%{mozappdir}/dictionaries
%{mozappdir}/omni.ja
%{mozappdir}/platform.ini
%{mozappdir}/gmp-clearkey
%{mozappdir}/fonts/TwemojiMozilla.ttf
%{mozappdir}/glxtest
%{mozappdir}/vaapitest
%{mozappdir}/vulkantest
%ifarch aarch64 riscv64
%{mozappdir}/v4l2test
%endif

%if !%{?system_nss}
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
