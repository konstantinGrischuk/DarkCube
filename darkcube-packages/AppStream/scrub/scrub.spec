Name:		scrub
Version:	2.6.1
Release:	11%{?dist}
Summary:	Disk scrubbing program
License:	GPL-2.0-or-later
URL:		https://github.com/chaos/scrub/
Source0:	https://github.com/chaos/scrub/releases/download/%{version}/scrub-%{version}.tar.gz
Patch0:		scrub-2.6.1-symlinks-to-block-device.patch
Patch1:		scrub-2.6.1-use-libgcrypt.patch
Patch2:		scrub-2.6.1-extentonly.patch
Patch3:		scrub-2.5.2-test-use-power-2-filesizes.patch
Patch4:		scrub-2.6.1-analyzer-fixes.patch
Patch5:		scrub-2.6.1-openssl-instead-of-libgcrypt.patch

BuildRequires:	make
BuildRequires:	gcc
BuildRequires:	openssl-devel
BuildRequires:	libgcrypt-devel
BuildRequires:	autoconf, automake, libtool
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:	openssl-libs

%description
Scrub writes patterns on files or disk devices to make
retrieving the data more difficult.  It operates in one of three
modes: 1) the special file corresponding to an entire disk is scrubbed
and all data on it is destroyed;  2) a regular file is scrubbed and
only the data in the file (and optionally its name in the directory
entry) is destroyed; or 3) a regular file is created, expanded until
the file system is full, then scrubbed as in 2).

%prep
%autosetup -p1

autoreconf -ifv --include=config

%build
%configure --with-openssl
%{make_build}

%install
%{make_install}

%files
%license COPYING
%doc DISCLAIMER
%doc README ChangeLog
%{_bindir}/scrub
%{_mandir}/man1/scrub.1*
