Summary:    A GNU utility for monitoring a program's use of system resources
Name:       time
Version:    1.9
Release:    25%{?dist}
License:    GPL-3.0-or-later AND GFDL-1.3-no-invariants-or-later
SourceLicense: %{license} AND GPL-3.0-or-later WITH Autoconf-exception-generic AND GPL-3.0-or-later WITH Texinfo-exception AND GPL-2.0-or-later WITH Autoconf-exception-generic AND GPL-1.0-or-later AND X11 AND FSFAP AND FSFUL AND FSFULLR AND Public-Domain
Url:        https://www.gnu.org/software/%{name}/
Source0:    https://ftp.gnu.org/gnu/%{name}/%{name}-%{version}.tar.gz
Source1:    https://ftp.gnu.org/gnu/%{name}/%{name}-%{version}.tar.gz.sig
Source2:    gpgkey-F576AAAC1B0FF849792D8CB129A794FD2272BC86.gpg
Patch0:     time-1.8-Prefer-clock_gettime-CLOCK_MONOTONIC.patch
Patch1:     time-1.9-Improve-info-directory-index-entry-description.patch
Patch2:     time-1.9-Use-kibibytes-instead-of-kilobytes-in-a-documentatio.patch
Patch3:     time-1.9-Close-outfp-before-exec.patch
Patch4:     time-1.9-drop-flawed-rss-test.patch
Patch5:     time-1.9-Fix-formatting-a-trailing-backslash-and-a-percent-si.patch
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  bash
BuildRequires:  coreutils
BuildRequires:  gcc
BuildRequires:  gnupg2
BuildRequires:  make
BuildRequires:  sed
BuildRequires:  texinfo
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
The GNU time utility runs another program, collects information about
the resources used by that program while it is running, and displays
the results.

%prep
%{gpgverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%setup -q
%patch -P0 -p1
%patch -P1 -p1
%patch -P2 -p1
touch -d "$(sed -n -e '/^Date: /{s/^[^:]*: //;p}' %{PATCH2})" doc/time.texi
%patch -P3 -p1
%patch -P4 -p1
%patch -P5 -p1
printf '%{version}\n' > .tarball-version
autoreconf -fi

%build
%configure
%{make_build}

%install
%{make_install}
rm -f $RPM_BUILD_ROOT%{_infodir}/dir

%check
%{make_build} check

%files
%license COPYING
%doc AUTHORS ChangeLog NEWS README
%{_bindir}/time
%{_infodir}/time.info*
