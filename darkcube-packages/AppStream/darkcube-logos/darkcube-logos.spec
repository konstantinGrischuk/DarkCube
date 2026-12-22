%global codename brainhertz
%global debug_package %{nil}

Name:       darkcube-logos
Version:    100.4
Release:    1%{?dist}
Summary:    DarkCube-related icons and pictures

URL:        https://www.darkcube.org
Source0:    %{url}/archive/%{version}/%{name}-%{version}.tar.xz
Source1:    darkcube-logo.ico
Source2:    gbp2kwp.py
License:    Licensed only for approved usage, see COPYING for details.

Obsoletes:  darkcube-logos < 90.4-1
Provides:   system-logos = %{version}-%{release}
Provides:   darkcube-logos-core = %{version}-%{release}

Conflicts:  anaconda-images <= 10
Conflicts:  darkcube-artwork <= 5.0.5

Requires(post): coreutils
BuildRequires: hardlink
BuildRequires: make
BuildRequires: python3

%description
Licensed only for approved usage, see COPYING for details.

%package httpd
Summary: DarkCube-related icons and pictures used by httpd
Provides: system-logos-httpd = %{version}-%{release}
Provides: darkcube-logos-httpd = %{version}-%{release}
Provides: system-logos(httpd-logo-ng)
BuildArch: noarch

%description httpd
Licensed only for approved usage, see COPYING for details.

%package ipa
Summary: DarkCube-related icons and pictures used by ipa
Provides: system-logos-ipa = %{version}-%{release}
Provides: darkcube-logos-ipa = %{version}-%{release}
BuildArch: noarch

%description ipa
Licensed only for approved usage, see COPYING for details.

%package -n darkcube-backgrounds
Summary: DarkCube-related desktop backgrounds
BuildArch: noarch

Obsoletes: darkcube-logos < 80.1-2
Obsoletes: darkcube-backgrounds-extras < %{version}-%{release}
Obsoletes: desktop-backgrounds-compat < %{version}-%{release}
Obsoletes: desktop-backgrounds-gnome < %{version}-%{release}
Obsoletes: desktop-backgrounds-kde < %{version}-%{release}
Provides:  darkcube-backgrounds-extras = %{version}-%{release}
Provides:  desktop-backgrounds-compat = %{version}-%{release}
Provides:  desktop-backgrounds-gnome = %{version}-%{release}
Provides:  desktop-backgrounds-kde = %{version}-%{release}
Provides:  system-backgrounds = %{version}-%{release}
Provides:  system-backgrounds-compat = %{version}-%{release}
Provides:  system-backgrounds-gnome = %{version}-%{release}
Provides:  system-backgrounds-kde = %{version}-%{release}
Requires:  darkcube-logos = %{version}-%{release}

%description -n darkcube-backgrounds
Licensed only for approved usage, see COPYING for details.

%prep
%setup -q

%build

%install
mkdir -p $RPM_BUILD_ROOT%{_datadir}/backgrounds/
for i in backgrounds/*.jpg backgrounds/*.xml; do
  install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/backgrounds/
done

mkdir -p $RPM_BUILD_ROOT%{_datadir}/glib-2.0/schemas
install -p -m 644 backgrounds/10_org.gnome.desktop.background.default.gschema.override $RPM_BUILD_ROOT%{_datadir}/glib-2.0/schemas
install -p -m 644 backgrounds/10_org.gnome.desktop.screensaver.default.gschema.override $RPM_BUILD_ROOT%{_datadir}/glib-2.0/schemas

mkdir -p $RPM_BUILD_ROOT%{_datadir}/gnome-background-properties/
install -p -m 644 backgrounds/desktop-backgrounds-default.xml $RPM_BUILD_ROOT%{_datadir}/gnome-background-properties/

mkdir -p $RPM_BUILD_ROOT%{_datadir}/firstboot/themes/darkcube-%{codename}/
for i in firstboot/* ; do
  install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/firstboot/themes/darkcube-%{codename}/
done

mkdir -p $RPM_BUILD_ROOT%{_datadir}/pixmaps
for i in pixmaps/* ; do
  install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/pixmaps
done
install -p -m 644 %{SOURCE1} $RPM_BUILD_ROOT%{_datadir}/pixmaps

mkdir -p $RPM_BUILD_ROOT%{_datadir}/pixmaps/bootloader
for i in bootloader/*; do
  install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/pixmaps/bootloader
done

ln $RPM_BUILD_ROOT%{_datadir}/pixmaps/darkcube-gdm-logo.png $RPM_BUILD_ROOT%{_datadir}/pixmaps/system-noindex-logo.png

mkdir -p $RPM_BUILD_ROOT%{_datadir}/plymouth/themes/charge
for i in plymouth/charge/* ; do
  install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/plymouth/themes/charge
done

for size in 16x16 22x22 24x24 32x32 36x36 48x48 96x96 256x256 ; do
  mkdir -p $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/$size/apps
  for i in icons/hicolor/$size/apps/* ; do
    install -p -m 644 $i $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/$size/apps
  done
done

mkdir -p $RPM_BUILD_ROOT%{_sysconfdir}
pushd $RPM_BUILD_ROOT%{_sysconfdir}
ln -s %{_datadir}/icons/hicolor/16x16/apps/darkcube-logo-icon.png favicon.png
popd

mkdir -p $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/apps
install -p -m 644 icons/hicolor/scalable/apps/xfce4_xicon1.svg $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/apps
install -p -m 644 icons/hicolor/scalable/apps/darkcube-logo-icon.svg $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/apps/start-here.svg
install -p -m 644 icons/hicolor/scalable/apps/org.darkcube.AnacondaInstaller.svg $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/apps/org.darkcube.AnacondaInstaller.svg

mkdir -p $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/places/
pushd $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/scalable/places/
ln -s ../apps/start-here.svg .
popd

(cd anaconda; make DESTDIR=$RPM_BUILD_ROOT install)

mkdir -p $RPM_BUILD_ROOT%{_datadir}/%{name}
cp -a darkcube/*.svg $RPM_BUILD_ROOT%{_datadir}/%{name}

mkdir -p $RPM_BUILD_ROOT%{_datadir}/ipa/ui/images
cp -a ipa/*.png $RPM_BUILD_ROOT%{_datadir}/ipa/ui/images
cp -a ipa/*.jpg $RPM_BUILD_ROOT%{_datadir}/ipa/ui/images

mkdir -p $RPM_BUILD_ROOT%{_datadir}/ipa/modern-ui/assets/images
cp -a ipa/modern-ui/*.png $RPM_BUILD_ROOT%{_datadir}/ipa/modern-ui/assets/images
cp -a ipa/modern-ui/*.jpg $RPM_BUILD_ROOT%{_datadir}/ipa/modern-ui/assets/images

mkdir -p $RPM_BUILD_ROOT%{_datadir}/testpage
install -p -m 644 testpage/index.html $RPM_BUILD_ROOT%{_datadir}/testpage

ln -s darkcube-day.jpg %{buildroot}%{_datadir}/backgrounds/default.jpg
ln -s darkcube-night.jpg %{buildroot}%{_datadir}/backgrounds/default-dark.jpg
ln -s darkcube.xml %{buildroot}%{_datadir}/backgrounds/default.xml

python3 %{SOURCE2} -d %{buildroot} -a "DarkCube OS Foundation" backgrounds/desktop-backgrounds-default.xml
ln -s DarkCube_Default %{buildroot}%{_datadir}/wallpapers/Default

hardlink -v %{buildroot}/usr

%ifnarch x86_64 i686
rm -f $RPM_BUILD_ROOT%{_datadir}/anaconda/boot/splash.lss
%endif

%post
touch --no-create %{_datadir}/icons/hicolor || :

%postun
if [ $1 -eq 0 ] ; then
  touch --no-create %{_datadir}/icons/hicolor || :
  gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :
fi

%posttrans
gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :

%files
%license COPYING
%config(noreplace) %{_sysconfdir}/favicon.png
%{_datadir}/glib-2.0/schemas/*.override
%{_datadir}/firstboot/themes/darkcube-%{codename}/
%{_datadir}/plymouth/themes/charge/

%{_datadir}/pixmaps/*
%exclude %{_datadir}/pixmaps/poweredby.png
%exclude %{_datadir}/pixmaps/system-noindex-logo.png
%{_datadir}/anaconda/pixmaps/*
%ifarch x86_64 i686
%{_datadir}/anaconda/boot/splash.lss
%endif
%{_datadir}/anaconda/boot/syslinux-splash.png
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/icons/hicolor/*/places/*
%{_datadir}/%{name}/

%dir %{_datadir}/backgrounds
%dir %{_datadir}/icons/hicolor/
%dir %{_datadir}/icons/hicolor/16x16/
%dir %{_datadir}/icons/hicolor/16x16/apps/
%dir %{_datadir}/icons/hicolor/22x22/
%dir %{_datadir}/icons/hicolor/22x22/apps/
%dir %{_datadir}/icons/hicolor/24x24/
%dir %{_datadir}/icons/hicolor/24x24/apps/
%dir %{_datadir}/icons/hicolor/32x32/
%dir %{_datadir}/icons/hicolor/32x32/apps/
%dir %{_datadir}/icons/hicolor/36x36/
%dir %{_datadir}/icons/hicolor/36x36/apps/
%dir %{_datadir}/icons/hicolor/48x48/
%dir %{_datadir}/icons/hicolor/48x48/apps/
%dir %{_datadir}/icons/hicolor/96x96/
%dir %{_datadir}/icons/hicolor/96x96/apps/
%dir %{_datadir}/icons/hicolor/256x256/
%dir %{_datadir}/icons/hicolor/256x256/apps/
%dir %{_datadir}/icons/hicolor/scalable/
%dir %{_datadir}/icons/hicolor/scalable/apps/
%dir %{_datadir}/icons/hicolor/scalable/places/
%dir %{_datadir}/anaconda
%dir %{_datadir}/anaconda/boot/
%dir %{_datadir}/anaconda/pixmaps
%dir %{_datadir}/firstboot/
%dir %{_datadir}/firstboot/themes/
%dir %{_datadir}/plymouth/
%dir %{_datadir}/plymouth/themes/
%dir %{_datadir}/wallpapers/

%files httpd
%license COPYING
%{_datadir}/pixmaps/poweredby.png
%{_datadir}/testpage
%{_datadir}/testpage/index.html
%{_datadir}/pixmaps/system-noindex-logo.png

%files ipa
%license COPYING
%{_datadir}/ipa/ui/images/*
%dir %{_datadir}/ipa
%dir %{_datadir}/ipa/ui
%dir %{_datadir}/ipa/ui/images

%{_datadir}/ipa/modern-ui/assets/images/*
%dir %{_datadir}/ipa/modern-ui
%dir %{_datadir}/ipa/modern-ui/assets
%dir %{_datadir}/ipa/modern-ui/assets/images

%files -n darkcube-backgrounds
%license COPYING
%{_datadir}/backgrounds/*
%{_datadir}/gnome-background-properties/*
%{_datadir}/wallpapers/*
