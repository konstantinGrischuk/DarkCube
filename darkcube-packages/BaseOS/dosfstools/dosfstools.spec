Name: dosfstools
Summary: Utilities for making and checking MS-DOS FAT filesystems on Linux
Version: 4.2
Release: 12%{?dist}
License: GPL-3.0-or-later
Source0: https://github.com/%{name}/%{name}/releases/download/v%{version}/%{name}-%{version}.tar.gz
URL: https://github.com/dosfstools/dosfstools

BuildRequires: gcc
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Recommends: glibc-gconv-extra

%description
The dosfstools package includes the mkdosfs and dosfsck utilities,
which respectively make and check MS-DOS FAT filesystems on hard
drives or on floppies.

%prep
%setup -q

%build
%configure --enable-compat-symlinks
%make_build CFLAGS="%{optflags} -D_LARGEFILE_SOURCE -D_FILE_OFFSET_BITS=64 -fno-strict-aliasing"

%install
%make_install PREFIX=%{_prefix}

rm -f %{buildroot}%{_docdir}/%{name}/COPYING

%files
%license COPYING
%doc NEWS README ChangeLog doc/*
%{_sbindir}/*
%{_mandir}/man8/*
