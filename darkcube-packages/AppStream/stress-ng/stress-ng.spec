Name:		stress-ng
Version:	0.19.03
Release:	2%{?dist}
Summary:	Stress test a computer system in various ways

License:	GPL-2.0-or-later
URL:		https://github.com/ColinIanKing/stress-ng
Source0:	https://github.com/ColinIanKing/stress-ng/archive/V%{version}/%{name}-%{version}.tar.xz

BuildRequires:	make
BuildRequires:	gcc
BuildRequires:	g++
BuildRequires:	Judy-devel
BuildRequires:	keyutils-libs-devel
BuildRequires:	kmod-devel
BuildRequires:	libaio-devel
BuildRequires:	libatomic
BuildRequires:	libattr-devel
BuildRequires:	libcap-devel
BuildRequires:	libgcrypt-devel
BuildRequires:	libjpeg-devel
%if %{undefined rhel}
BuildRequires:	libmd-devel
%endif
BuildRequires:	mpfr-devel
BuildRequires:	lksctp-tools-devel
BuildRequires:	zlib-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch1: stress-ng-Add-fPIC-to-Makefile.patch

%description
Stress test a computer system in various ways. It was designed to exercise
various physical subsystems of a computer as well as the various operating
system kernel interfaces.

%prep
%autosetup -n %{name}-%{version}

%build
%make_build

%install
install -p -m 755 -D %{name} %{buildroot}%{_bindir}/%{name}
install -p -m 644 -D %{name}.1 %{buildroot}%{_mandir}/man1/%{name}.1
mkdir -p %{buildroot}%{_datadir}/bash-completion/completions
install -pm 644 bash-completion/%{name} \
    %{buildroot}%{_datadir}/bash-completion/completions/%{name}

%files
%license COPYING
%doc README.md
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1.*
%dir %{_datadir}/bash-completion
%dir %{_datadir}/bash-completion/completions
%{_datadir}/bash-completion/completions/%{name}
