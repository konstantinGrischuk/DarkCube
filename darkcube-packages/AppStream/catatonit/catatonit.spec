Name: catatonit
Version: 0.2.1
Summary: A signal-forwarding process manager for containers
License: GPL-3.0-or-later
Release: 4%{?dist}
# Bump epoch to 5 for RHEL
# Ref: https://bugzilla.redhat.com/show_bug.cgi?id=2257446
Epoch: 5
%if %{defined golang_arches_future}
ExclusiveArch: %{golang_arches_future}
%else
ExclusiveArch: aarch64 ppc64le s390x x86_64
%endif
URL: https://github.com/openSUSE/%{name}
# Tarball fetched from upstream
Source0: %{url}/archive/v%{version}.tar.gz
BuildRequires: autoconf
BuildRequires: automake
BuildRequires: file
BuildRequires: libtool
Provides: podman-%{name} = %{version}-%{release}
BuildRequires: gcc
BuildRequires: git-core
BuildRequires: glibc-static
BuildRequires: make
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
Catatonit is a %{_sbindir}/init program for use within containers. It
forwards (almost) all signals to the spawned child, tears down
the container when the spawned child exits, and otherwise
cleans up other exited processes (zombies).

This is a reimplementation of other container init programs (such as
"tini" or "dumb-init"), but uses modern Linux facilities (such as
signalfd(2)) and has no additional features.

%prep
%autosetup -Sgit %{name}-%{version}
sed -i '/^AM_INIT_AUTOMAKE$/d' configure.ac

%build
autoreconf -fi
%configure
%ifarch x86_64 aarch64
%{__make} %{?_smp_mflags} \
  CFLAGS="%{optflags} -fPIE -D_GNU_SOURCE -D_LARGEFILE_SOURCE -D_LARGEFILE64_SOURCE" \
  LDFLAGS="%{build_ldflags} -static-pie" \
  catatonit_LDFLAGS=
%else
%{__make} %{?_smp_mflags}
%endif

# Make sure we *always* build a static binary. Otherwise we'll break containers
# that don't have the necessary shared libs.
file ./%{name} | grep -E 'statically linked|static-pie linked'
if [ $? != 0 ]; then
   echo "ERROR: %{name} binary must be statically linked!"
   exit 1
fi

%install
install -dp %{buildroot}%{_libexecdir}/%{name}
install -p %{name} %{buildroot}%{_libexecdir}/%{name}
install -dp %{buildroot}%{_libexecdir}/podman
ln -s %{_libexecdir}/%{name}/%{name} %{buildroot}%{_libexecdir}/podman/%{name}

%files
%license COPYING
%doc README.md
%dir %{_libexecdir}/%{name}
%{_libexecdir}/%{name}/%{name}
%dir %{_libexecdir}/podman
%{_libexecdir}/podman/%{name}

%changelog
* Tue Mar 03 2026 Jindrich Novy <jnovy@redhat.com> - 5:0.2.1-4
- remove conflicting -all-static when building with -static-pie
- Resolves: RHEL-152948

* Fri Feb 27 2026 Jindrich Novy <jnovy@redhat.com> - 5:0.2.1-3
- skip annocheck false positives for a static binary
- Related: RHEL-152096

* Thu Feb 26 2026 Jindrich Novy <jnovy@redhat.com> - 5:0.2.1-2
- use -static-pie on x86_64/aarch64, fall back to -static on ppc64le/s390x
  where rcrt1.o is not available
- pass CFLAGS on make command line to override autotools Makefile variables
- Resolves: RHEL-152096

* Mon Dec 16 2024 Jindrich Novy <jnovy@redhat.com> - 5:0.2.1-1
- update to https://github.com/openSUSE/catatonit/releases/tag/v0.2.1
- Related: RHEL-58990

* Fri Dec 13 2024 Jindrich Novy <jnovy@redhat.com> - 5:0.2.0-2
- Add missing symlink and rebuild
- Resolves: RHEL-71134

* Tue Dec 10 2024 Jindrich Novy <jnovy@redhat.com> - 5:0.2.0-1
- update to https://github.com/openSUSE/catatonit/releases/tag/v0.2.0
- Resolves: RHEL-70589
