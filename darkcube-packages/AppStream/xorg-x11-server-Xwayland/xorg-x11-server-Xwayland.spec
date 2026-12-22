%global commit 9a55c402aa803fb10e39ab4fd18a709d0cd06fd4
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global pkgname %{?gitdate:xserver}%{!?gitdate:xwayland}

%global default_font_path "catalogue:/etc/X11/fontpath.d,built-ins"

Summary:   Xwayland
Name:      xorg-x11-server-Xwayland
Version:   24.1.9
Release:   7%{?gitdate:.%{gitdate}git%{shortcommit}}%{?dist}.1

URL:       http://www.x.org
%if 0%{?gitdate}
Source0:   https://gitlab.freedesktop.org/xorg/%{pkgname}/-/archive/%{commit}/%{pkgname}-%{shortcommit}.tar.gz
%else
Source0:   https://www.x.org/pub/individual/xserver/%{pkgname}-%{version}.tar.xz
%endif

Patch:     0001-xwayland-Handle-GetCurrentClient-returning-NULL-in-x.patch
Patch:     0001-xkb-fix-buffer-re-use-in-_XkbSetCompatMap.patch
Patch:     0002-xkb-Fix-bounds-check-in-_CheckSetGeom.patch
Patch:     0003-miext-sync-Fix-use-after-free-in-miSyncTriggerFence.patch
Patch:     0004-xkb-Fix-out-of-bounds-read-in-CheckModifierMap.patch
Patch:     0005-xkb-Add-additional-bound-checking-in-CheckKeyTypes.patch
Patch:     0006-xkb-Add-more-_XkbCheckRequestBounds.patch
Patch:     0001-sync-fix-deletion-of-counters-and-fences.patch
Patch:     0002-sync-restart-trigger-list-iteration-in-SyncChangeCou.patch
Patch:     0003-xkb-reject-key-types-with-num_levels-exceeding-XkbMa.patch
Patch:     0004-xkb-clamp-nMaps-to-mapWidths-buffer-size-in-CheckKey.patch
Patch:     0005-glx-fix-reversed-length-check-in-ChangeDrawableAttri.patch
Patch:     0006-saver-re-fetch-screen-private-after-CheckScreenPriva.patch
Patch:     0007-dix-increase-XLFDMAXFONTNAMELEN-to-match-libXfont2-s.patch
Patch:     0001-os-use-close-on-exec-for-X-server-socket-to-prevent-.patch
Patch:     0002-xf86bigfont-fix-Wimplicit-function-declaration-error.patch
Patch:     0003-dix-Fix-builds-with-meson-Dxace-false-Dwerror-true.patch
Patch:     0004-meson-don-t-build-xselinux-if-xace-is-disabled.patch
Patch:     0005-xwayland-fix-builds-with-xace-disabled.patch
Patch:     0006-panoramix-avoid-null-dereference-in-PanoramiXMaybeAd.patch
Patch:     0007-panoramix-avoid-null-dereference-in-PanoramiXConsoli.patch
Patch:     0008-glamor-handle-potential-NULL-return-from-GetPictureS.patch
Patch:     0009-glamor-handle-allocation-failure-in-glamor_create_pi.patch
Patch:     0010-glamor-silence-false-positive-in-glamor_validate_gc.patch
Patch:     0011-glamor-handle-allocation-failures-in-glamor_largepix.patch
Patch:     0012-glamor-avoid-null-dereference-in-glamor_dash_setup.patch
Patch:     0013-glamor-avoid-null-dereference-in-glamor_composite_cl.patch
Patch:     0014-glamor-avoid-double-free-in-glamor_make_pixmap_expor.patch
Patch:     0015-dix-set-errorValue-correctly-when-XID-lookup-fails-i.patch
Patch:     0016-os-avoid-closing-null-fd-at-Fopen.patch
Patch:     0017-os-make-FormatInt64-handle-LONG_MIN-correctly.patch
Patch:     0018-xwayland-wrong-expecting_event.patch
Patch:     0019-render-fix-multiple-mem-leaks-on-err-paths.patch
Patch:     0020-dix-avoid-null-ptr-deref-at-doListFontsAndAliases.patch
Patch:     0021-randr-clear-primary-screen-s-primaryOutput-when-the-.patch
Patch:     0022-os-include-assert.h-in-ospoll.c.patch
Patch:     0023-xkb-fix-incorrect-size-check-when-growing-doodads-in.patch
Patch:     0024-xkb-fix-potential-buff-overflow-in-XkbVModIndexText-.patch
Patch:     0025-Xi-add-missing-gesture-grab-type-checks-in-ProcXIPas.patch
Patch:     0026-xkb-Fix-out-of-bounds-array-access-in-_CheckSetShape.patch
Patch:     0027-xkb-Fix-off-by-one-in-color-index-validation-in-_Che.patch
Patch:     0028-xkb-Fix-off-by-one-and-NULL-dereferences-in-_CheckSe.patch
Patch:     0029-xkb-Add-bounds-check-for-action-data-in-CheckKeyActi.patch
Patch:     0030-present-actually-return-the-created-notifies.patch
Patch:     0031-glx-reject-negative-size-in-FeedbackBuffer-and-Selec.patch
Patch:     0001-dix-Silence-a-compiler-warning-in-doListFontsAndAlia.patch
Patch:     0001-glx-free-old-context-tag-before-allocating-new-one-i.patch
Patch:     0002-fb-mi-glamor-reject-glyphs-with-negative-dimensions.patch
Patch:     0003-glamor-reject-fonts-with-per-glyph-metrics-exceeding.patch
Patch:     0001-xkb-NULL-text-pointer-after-free-in-_CheckSetDoodad-.patch
Patch:     0002-xkb-allocate-names-keys-to-MAP_LENGTH-in-XkbAllocNam.patch
Patch:     0003-xkb-widen-size_syms-num_syms-size_acts-num_acts-to-u.patch
Patch:     0004-xkb-fix-CheckKeySyms-overwriting-request-range-symsP.patch
Patch:     0005-randr-fix-size-and-offset-in-RRChangeProviderPropert.patch
Patch:     0006-Xi-validate-modifier-values-in-ProcXIPassiveUngrabDe.patch
Patch:     0007-glx-validate-dataBytes-against-cmdlen-in-RenderLarge.patch
Patch:     0008-present-unlink-notifies-from-window-list-in-present_.patch
Patch:     0009-dix-remove-passive-grabs-referencing-a-device-on-rem.patch
Patch:     0010-Xi-add-bounds-check-for-barrier-events-in-input_cons.patch
Patch:     0011-Xi-clean-up-gesture-sprite-traces-in-WindowGone.patch
Patch:     0012-glamor-size-tmp_bits-buffer-for-source-coordinate-ra.patch
Patch:     0001-Xi-avoid-memory-leak-when-hitting-bounds-check-for-b.patch
Patch:     0002-Xi-fix-event_id-time-delta-in-generated-barrier-even.patch

License:   MIT

Requires: xkeyboard-config
Requires: xkbcomp
Requires: libEGL
Requires: libepoxy >= 1.5.5

BuildRequires: gcc
BuildRequires: git-core
BuildRequires: meson

BuildRequires: wayland-devel
BuildRequires: desktop-file-utils

BuildRequires: pkgconfig(wayland-client) >= 1.21.0
BuildRequires: pkgconfig(wayland-protocols) >= 1.34

BuildRequires: pkgconfig(epoxy) >= 1.5.5
BuildRequires: pkgconfig(fontenc)
BuildRequires: pkgconfig(libdrm) >= 2.4.89
BuildRequires: pkgconfig(libssl)
BuildRequires: pkgconfig(libtirpc)
BuildRequires: pkgconfig(pixman-1)
BuildRequires: pkgconfig(x11)
BuildRequires: pkgconfig(xau)
BuildRequires: pkgconfig(xdmcp)
BuildRequires: pkgconfig(xext)
BuildRequires: pkgconfig(xfixes)
BuildRequires: pkgconfig(xfont2)
BuildRequires: pkgconfig(xi)
BuildRequires: pkgconfig(xinerama)
BuildRequires: pkgconfig(xkbfile)
BuildRequires: pkgconfig(xmu)
BuildRequires: pkgconfig(xrender)
BuildRequires: pkgconfig(xres)
BuildRequires: pkgconfig(xshmfence) >= 1.1
BuildRequires: pkgconfig(xtrans) >= 1.3.2
BuildRequires: pkgconfig(xtst)
BuildRequires: pkgconfig(xv)
BuildRequires: pkgconfig(libxcvt)
BuildRequires: pkgconfig(libdecor-0) >= 0.1.1
BuildRequires: pkgconfig(liboeffis-1.0) >= 1.0.0
BuildRequires: pkgconfig(libei-1.0) >= 1.0.0
BuildRequires: xorg-x11-proto-devel >= 2024.1-1

BuildRequires: mesa-libGL-devel >= 9.2
BuildRequires: mesa-libEGL-devel
BuildRequires: mesa-libgbm-devel

BuildRequires: audit-libs-devel
BuildRequires: libselinux-devel >= 2.0.86-1

%ifarch aarch64 %{arm} hppa ia64 mips ppc ppc64 %{ix86} x86_64
%if !0%{?rhel}
BuildRequires: libunwind-devel
%endif
%endif

BuildRequires: pkgconfig(xcb-aux)
BuildRequires: pkgconfig(xcb-image)
BuildRequires: pkgconfig(xcb-icccm)
BuildRequires: pkgconfig(xcb-keysyms)
BuildRequires: pkgconfig(xcb-renderutil)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Xwayland is an X server for running X clients under Wayland.

%package devel
Summary: Development package
Requires: pkgconfig
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
The development package provides the developmental files which are
necessary for developing Wayland compositors using Xwayland.

%prep
%autosetup -S git_am -n %{pkgname}-%{?gitdate:%{commit}}%{!?gitdate:%{version}}

%build
%meson \
	%{?gitdate:-Dxwayland=true -D{xorg,xnest,xvfb,udev}=false} \
        -Ddefault_font_path=%{default_font_path} \
        -Dbuilder_string="Build ID: %{name} %{version}-%{release}" \
        -Dxkb_output_dir=%{_localstatedir}/lib/xkb \
        -Dserverconfigdir=%{_datadir}/xwayland \
        -Dxcsecurity=true \
        -Dglamor=true \
        -Ddri3=true

%meson_build

%install
%meson_install

rm $RPM_BUILD_ROOT%{_mandir}/man1/Xserver.1*
rm -Rf $RPM_BUILD_ROOT%{_includedir}/xorg
rm -Rf $RPM_BUILD_ROOT%{_datadir}/aclocal

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop

%files
%dir %{_datadir}/xwayland
%{_bindir}/Xwayland
%{_mandir}/man1/Xwayland.1*
%{_datadir}/applications/org.freedesktop.Xwayland.desktop
%{_datadir}/xwayland/protocol.txt

%files devel
%{_libdir}/pkgconfig/xwayland.pc
