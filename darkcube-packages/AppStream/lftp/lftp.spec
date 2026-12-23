Summary:	A sophisticated file transfer program
Name:		lftp
Version:	4.9.2
Release:	20%{?dist}
License:	GPL-3.0-or-later
Source0:	http://lftp.yar.ru/ftp/%{name}-%{version}.tar.xz
URL:		http://lftp.yar.ru/
BuildRequires:	ncurses-devel
BuildRequires:	gnutls-devel
BuildRequires:	perl-generators
BuildRequires:	pkgconfig
BuildRequires:	readline-devel
BuildRequires:	gettext
BuildRequires:	zlib-devel, gcc-c++
BuildRequires:	desktop-file-utils
BuildRequires:	make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Patch1:	lftp-4.0.9-date_fmt.patch
Patch2:	lftp-4.9.2-cdefs.patch
Patch3:	lftp-4.9.2-gnutls-peers2.patch
Patch4:	lftp-4.9.2-darkcube-c99.patch
Patch5:	lftp-4.9.2-tls-close.patch
Patch6:	lftp-4.9.2-tls-close-timer.patch

%description
LFTP is a sophisticated ftp/http file transfer program. Like bash, it has job
control and uses the readline library for input. It has bookmarks, built-in
mirroring, and can transfer several files in parallel. It is designed with
reliability in mind.

%prep
%setup -q

%patch 1 -p1 -b .date_fmt
%ifarch ppc64le
%patch 2 -p1 -b .cdefs
%endif
%patch 3 -p1 -b .gnutls-peers2

%patch 4 -p1 -b .fedora-c99
%patch 5 -p1 -b .tls-close
%patch 6 -p1 -b .tlc-close-timer

touch -r aclocal.m4 configure m4/needtrio.m4

sed -i.norpath -e \
	'/sys_lib_dlsearch_path_spec/s|/usr/lib |/usr/lib /usr/lib64 /lib64 |' \
	configure

%build
%configure --with-modules --disable-static --with-gnutls --without-openssl --with-debug
make %{?_smp_mflags}

%install
rm -rf $RPM_BUILD_ROOT
export tagname=CC
make DESTDIR=$RPM_BUILD_ROOT INSTALL='install -p' install
chmod 0755 $RPM_BUILD_ROOT%{_libdir}/lftp/*
chmod 0755 $RPM_BUILD_ROOT%{_libdir}/lftp/%{version}/*.so
iconv -f ISO88591 -t UTF8 NEWS -o NEWS.tmp
touch -c -r NEWS NEWS.tmp
mv NEWS.tmp NEWS
rm $RPM_BUILD_ROOT%{_libdir}/liblftp-jobs.la
rm $RPM_BUILD_ROOT%{_libdir}/liblftp-tasks.la
rm $RPM_BUILD_ROOT%{_libdir}/liblftp-jobs.so
rm $RPM_BUILD_ROOT%{_libdir}/liblftp-tasks.so
desktop-file-install	\
--dir=%{buildroot}%{_datadir}/applications	\
%{buildroot}/%{_datadir}/applications/lftp.desktop
rm -r $RPM_BUILD_ROOT%{_datadir}/lftp

%find_lang %{name}

%ldconfig_scriptlets

%files -f %{name}.lang
%doc BUGS COPYING ChangeLog FAQ FEATURES README* NEWS THANKS TODO
%config(noreplace) %{_sysconfdir}/lftp.conf
%{_bindir}/lftp
%{_bindir}/lftpget
%{_mandir}/man1/lftp*.1*
%{_mandir}/man5/lftp.conf.5*
%dir %{_libdir}/lftp
%dir %{_libdir}/lftp/%{version}
%{_libdir}/lftp/%{version}/cmd-torrent.so
%{_libdir}/lftp/%{version}/cmd-mirror.so
%{_libdir}/lftp/%{version}/cmd-sleep.so
%{_libdir}/lftp/%{version}/liblftp-network.so
%{_libdir}/lftp/%{version}/liblftp-pty.so
%{_libdir}/lftp/%{version}/proto-file.so
%{_libdir}/lftp/%{version}/proto-fish.so
%{_libdir}/lftp/%{version}/proto-ftp.so
%{_libdir}/lftp/%{version}/proto-http.so
%{_libdir}/lftp/%{version}/proto-sftp.so
%{_libdir}/liblftp-jobs.so.*
%{_libdir}/liblftp-tasks.so.*
%{_datadir}/applications/lftp.desktop
%{_datadir}/icons/hicolor/*/apps/*
