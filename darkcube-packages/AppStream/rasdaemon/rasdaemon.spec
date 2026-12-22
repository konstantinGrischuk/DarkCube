Name:			rasdaemon
Version:		0.8.0
Release:		8%{?dist}
Summary:		Utility to receive RAS error tracings
License:		GPLv2
URL:			http://git.infradead.org/users/mchehab/rasdaemon.git
Source0:		http://www.infradead.org/~mchehab/rasdaemon/%{name}-%{version}.tar.bz2

Patch0: d3836aa061f677232f99c514247d3dbf80812a1b.patch

Patch1: 75c8fec559641f843345ef8fbc36d124b60b914d.patch

Patch2: a7524917befe7e67c02253cc27cb0c724e5992c0.patch

Patch3: a247baf7110ab6427259eb1421a103e2021a8735.patch

Patch4: 2ff9bc453998ddb145c7bb8ba30a57c56bd18eab.patch

Patch5: 7be2edbf863b7acf7e1cab10c2b9f9bf51b3d513.patch

Patch6: f73ed45b91244eb3986ac2574cd7d36ae1d4d22a.patch

Patch7: e0cde0edf073b939d345aeba0aed23e238dbc53b.patch

Patch8: 53c682fb45c2909c128be4ee8f51a3e42fe2f7fd.patch

Patch9: 9a2f6186db2622788f8868d8ec082684d6a06d4d.patch

Patch10: f63b4c942e19a0da1e85a88783ed6e222ad4bdba.patch

Patch11: 8f79833e3d78424f4a594985fbeb91890f4af81c.patch

Patch12: 31c7578ddb0fc15aa7247f2b8885956540031221.patch

Patch13: f8b6da812eddc063ea739970f941fdd24fb984ae.patch

Patch14: ae1647624486fca0070b297d0e2fd4e53443c10b.patch

Patch15: b22cb067755f4604770f9864a0babed8f93a1553.patch

Patch16: 93ca96b66c917af37b2ae9295dc5df46a7d64dd2.patch

Patch17: fd11670d2d35c5d939b03ba1ca80eb81c1f636b6.patch

Patch18: 572de9d57691be9e630abee9ffa56a2fb155d558.patch

Patch19: c38c14afc5d7bb6c8c52d1023271d755deb23008.patch

Patch20: aee13f74266382c64128bd7367a5eeb46277f490.patch

Patch21: bd27251e3d52f57be1e245dff1cf221e09c5686f.patch

ExcludeArch:		s390 s390x
BuildRequires:		make
BuildRequires:		gcc
BuildRequires:		autoconf automake libtool
BuildRequires:		gettext-devel
BuildRequires:		perl-generators
BuildRequires:		sqlite-devel
BuildRequires:		systemd
BuildRequires:		libtraceevent-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Provides:		bundled(kernel-event-lib)
Requires:		hwdata
Requires:		perl-DBD-SQLite
Requires:		libtraceevent
%ifarch %{ix86} x86_64
Requires:		dmidecode
%endif

Requires(post):		systemd
Requires(preun):	systemd
Requires(postun):	systemd

%description
%{name} is a RAS (Reliability, Availability and Serviceability) logging tool.
It currently records memory errors, using the EDAC tracing events.
EDAC is drivers in the Linux kernel that handle detection of ECC errors
from memory controllers for most chipsets on i386 and x86_64 architectures.
EDAC drivers for other architectures like arm also exists.
This userspace component consists of an init script which makes sure
EDAC drivers and DIMM labels are loaded at system startup, as well as
an utility for reporting current error counts from the EDAC sysfs files.

%prep
%setup -q
%patch0 -p1
%patch1 -p1
%patch2 -p1
%patch3 -p1
%patch4 -p1
%patch5 -p1
%patch6 -p1
%patch7 -p1
%patch8 -p1
%patch9 -p1
%patch10 -p1
%patch11 -p1
%patch12 -p1
%patch13 -p1
%patch14 -p1
%patch15 -p1
%patch16 -p1
%patch17 -p1
%patch18 -p1
%patch19 -p1
%patch20 -p1
%patch21 -p1
autoreconf -vfi

%build
%ifarch %{arm} aarch64
%configure --enable-sqlite3 --enable-aer --enable-non-standard --enable-arm \
	   --enable-mce --enable-extlog --enable-devlink --enable-diskerror \
	   --enable-memory-failure --enable-abrt-report --enable-hisi-ns-decode \
	   --enable-memory-ce-pfa --enable-amp-ns-decode --enable-cpu-fault-isolation \
	   --enable-cxl \
	   --with-sysconfdefdir=%{_sysconfdir}/sysconfig
%else
%configure --enable-sqlite3 --enable-aer \
	   --enable-mce --enable-extlog --enable-devlink --enable-diskerror \
	   --enable-memory-failure --enable-abrt-report --enable-cpu-fault-isolation \
	   --enable-cxl \
	   --with-sysconfdefdir=%{_sysconfdir}/sysconfig
%endif
make %{?_smp_mflags}

%install
make install DESTDIR=%{buildroot}
install -D -p -m 0644 misc/rasdaemon.service %{buildroot}%{_unitdir}/rasdaemon.service
install -D -p -m 0644 misc/ras-mc-ctl.service %{buildroot}%{_unitdir}/ras-mc-ctl.service
install -D -p -m 0655 misc/rasdaemon.env %{buildroot}%{_sysconfdir}/sysconfig/%{name}
rm INSTALL %{buildroot}/usr/include/*.h

%files
%doc AUTHORS ChangeLog COPYING README.md TODO
%{_sbindir}/rasdaemon
%{_sbindir}/ras-mc-ctl
%{_mandir}/*/*
%{_unitdir}/*.service
%{_sysconfdir}/ras/dimm_labels.d
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
