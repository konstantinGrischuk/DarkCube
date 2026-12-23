
Summary: Linux kernel and C library user-space interface documentation
Name: man-pages
Version: 6.06
Release:        13%{?dist}
License: BSD-2-Clause AND BSD-3-Clause AND BSD-4.3TAHOE AND BSD-4-Clause-UC AND GPL-1.0-or-later AND GPL-2.0-only AND GPL-2.0-or-later AND Public-Domain AND Public-Domain AND Linux-man-pages-1-para AND Linux-man-pages-copyleft AND Linux-man-pages-copyleft-2-para AND Linux-man-pages-copyleft-var AND MIT AND Spencer-94
URL: http://www.kernel.org/doc/man-pages/
Source: http://www.kernel.org/pub/linux/docs/man-pages/man-pages-%{version}.tar.xz

BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Requires(post): %{_sbindir}/update-alternatives
Requires(postun): %{_sbindir}/update-alternatives
Requires(preun): %{_sbindir}/update-alternatives

Conflicts: attr < 2.4.47-11

Conflicts: keyutils-libs < 1.5.10

Autoreq: false
BuildArch: noarch

Patch21: man-pages-3.42-close.patch

Patch22: 0001-dlinfo.3-Document-the-RTLD_DI_PHDR-request.patch

Patch23: 0000-ctime.3-Document-how-to-check-errors-from-mktime.patch
Patch24: 0001-ctime.3-Move-NOTES-to-a-subsection-within-CAVEATS.patch
Patch25: 0002-ctime.3-CAVEATS-Add-note-about-tm_isdst-handling-in-.patch
Patch26: 0003-ctime.3-EXAMPLES-Document-how-to-detect-invalid-or-ambiguous-times.patch
Patch27: 0000-sched.7-Clarifications-corrections.patch

Patch28: additional-man-pages.patch

Patch29: darkcube-87647-1.patch
Patch30: darkcube-87647-3.patch
Patch31: darkcube-87647-2.patch
Patch32: darkcube-87647-4.patch

Patch33: darkcube-115501.patch

Patch34: darkcube-86830.patch

Patch35: darkcube-174912-1.patch
Patch36: darkcube-174912-2.patch

%description
A large collection of manual pages from the Linux Documentation Project (LDP).

%prep
%setup -q

%patch -p1 -P 21
%patch -p1 -P 22
%patch -p1 -P 23
%patch -p1 -P 24
%patch -p1 -P 25
%patch -p1 -P 26
%patch -p1 -P 27
%patch -p1 -P 28
%patch -p1 -P 29
%patch -p1 -P 30
%patch -p1 -P 31
%patch -p1 -P 32
%patch -p1 -P 33
%patch -p1 -P 34
%patch -p1 -P 35
%patch -p1 -P 36

rm man2/pciconfig_{write,read,iobase}.2

rm man3/{db,btree,dbopen,hash,mpool,recno}.3

rm man7/boot.7

rm man3/crypt{,_r}.3

%build

%install
make install prefix=/usr DESTDIR=$RPM_BUILD_ROOT

mv %{buildroot}%{_mandir}/man7/man.7 %{buildroot}%{_mandir}/man7/man.%{name}.7
touch %{buildroot}%{_mandir}/man7/man.7

%pre
[ -L %{_mandir}/man7/man.7.gz ] || rm -f %{_mandir}/man7/man.7.gz >/dev/null 2>&1 || :

%post
%{_sbindir}/update-alternatives --install %{_mandir}/man7/man.7.gz man.7.gz %{_mandir}/man7/man.%{name}.7.gz 300 \
    >/dev/null 2>&1 || :

%preun
if [ $1 -eq 0 ]; then
    %{_sbindir}/update-alternatives --remove man.7.gz %{_mandir}/man7/man.%{name}.7.gz >/dev/null 2>&1 || :
fi

%postun
if [ $1 -ge 1 ]; then
    if [ "$(readlink %{_sysconfdir}/alternatives/man.7.gz)" == "%{_mandir}/man7/man.%{name}.7.gz" ]; then
        %{_sbindir}/update-alternatives --set man.7.gz %{_mandir}/man7/man.%{name}.7.gz >/dev/null 2>&1 || :
    fi
fi

%files
%doc README Changes
%ghost %{_mandir}/man7/man.7*
%{_mandir}/man*/*
