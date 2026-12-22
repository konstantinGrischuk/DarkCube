Name:		rteval
Version:	3.10
Release:	2%{?dist}
Summary:	Utility to evaluate system suitability for RT Linux

License:	GPL-2.0-only AND GPL-2.0-or-later
URL:		https://git.kernel.org/pub/scm/utils/rteval/rteval.git
Source0:	https://www.kernel.org/pub/linux/utils/%{name}/%{name}-%{version}.tar.xz
BuildRoot:	%{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

BuildRequires:	python3-devel
BuildRequires:	pyproject-rpm-macros
BuildRequires:	python3-pip
BuildRequires:	python3-setuptools
BuildRequires:	python3-wheel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires:	python3-lxml
Requires:	python3-libxml2
Requires:	realtime-tests
Requires:	rteval-loads >= 6.17.7-1
Requires:	sysstat
Requires:	xz bzip2 tar gzip m4 gawk
Requires:	kernel-headers
Requires:	sos
Requires:	numactl
Requires:	gcc binutils gcc-c++ flex bison bc make
Requires:	elfutils elfutils-libelf-devel
Requires:	openssl
Requires:	openssl-devel
Requires:	stress-ng
Requires:	perl-interpreter, perl-devel, perl-generators
Requires:	libmpc, libmpc-devel
Requires:	dwarves
Requires:	dmidecode
Requires:	procps-ng
Requires:	rtla
BuildArch:	noarch

%description
The rteval script is a utility for measuring various aspects of
realtime behavior on a system under load. The script unpacks the
kernel source, and then goes into a loop, running hackbench and
compiling a kernel tree. During that loop the cyclictest program
is run to measure event response time. After the run time completes,
a statistical analysis of the event response times is done and printed
to the screen.

%prep
%autosetup -v -p1
rm -f setup.py
cp -p rteval-cmd %{_builddir}/rteval-script
gzip -c doc/rteval.8 > %{_builddir}/rteval.8.gz

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files rteval
install -D -m 0755 %{_builddir}/rteval-script %{buildroot}%{_bindir}/rteval
install -D -m 0644 %{_builddir}/rteval.8.gz %{buildroot}%{_mandir}/man8/rteval.8.gz

mkdir -p %{buildroot}%{_datadir}/%{name}
install -m 0644 rteval/rteval_*.xsl %{buildroot}%{_datadir}/%{name}/

mkdir -p %{buildroot}%{_sysconfdir}
install -m 0644 rteval.conf %{buildroot}%{_sysconfdir}/rteval.conf

%files -f %{pyproject_files}
%doc README doc/rteval.txt
%license COPYING
%dir %{_datadir}/%{name}
%{_mandir}/man8/rteval.8.gz
%{_sysconfdir}/rteval.conf
%{_datadir}/%{name}/rteval_*.xsl
%{_bindir}/rteval
