Name:             powertop
Version:          2.15
Release:          8%{?dist}
Summary:          Power consumption monitor

License:          gpl-2.0-only AND lgpl-2.1-only AND isc
URL:              http://01.org/powertop/
Source0:          http://github.com/fenrus75/%{name}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:          powertop.service

Patch0:           powertop-2.7-always-create-params.patch
BuildRequires:    make
BuildRequires:    gettext-devel
BuildRequires:    ncurses-devel
BuildRequires:    pciutils-devel
BuildRequires:    zlib-devel
BuildRequires:    libnl3-devel
BuildRequires:    automake
BuildRequires:    libtool
BuildRequires:    systemd
BuildRequires:    autoconf-archive
BuildRequires:    gcc
BuildRequires:    gcc-c++
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires(post):   systemd, coreutils
Requires(preun):  systemd
Requires(postun): systemd
Provides:         bundled(kernel-event-lib)

%description
PowerTOP is a tool that finds the software component(s) that make your
computer use more power than necessary while it is idle.

%prep
%autosetup -p1

echo "v%{version}" > version-long
echo '"v%{version}"' > version-short

%build
autoreconf -fi || autoreconf -fi
%configure
make %{?_smp_mflags} CFLAGS="%{optflags}" V=1

%install
rm -rf %{buildroot}
make install DESTDIR=%{buildroot}
install -Dd %{buildroot}%{_localstatedir}/cache/powertop
touch %{buildroot}%{_localstatedir}/cache/powertop/{saved_parameters.powertop,saved_results.powertop}
%find_lang %{name}

install -Dpm 644 %{SOURCE1} %{buildroot}%{_unitdir}/powertop.service

%preun
%systemd_preun powertop.service

%postun
%systemd_postun_with_restart powertop.service

%post
%systemd_post powertop.service
touch %{_localstatedir}/cache/powertop/{saved_parameters.powertop,saved_results.powertop} &> /dev/null || :

%files -f %{name}.lang
%doc COPYING README.md README.traceevent CONTRIBUTE.md TODO
%dir %{_localstatedir}/cache/powertop
%ghost %{_localstatedir}/cache/powertop/saved_parameters.powertop
%ghost %{_localstatedir}/cache/powertop/saved_results.powertop
%{_sbindir}/powertop
%{_mandir}/man8/powertop.8*
%{_unitdir}/powertop.service
%{_datadir}/bash-completion/completions/powertop
