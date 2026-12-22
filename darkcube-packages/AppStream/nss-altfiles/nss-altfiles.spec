Summary: NSS module to look up from files in /usr/lib as well
Name: nss-altfiles
Version: 2.23.0
Release: 6%{?dist}
Source0: https://github.com/flatcar/nss-altfiles/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1: macros.altfiles
Patch1: 0001-build-sys-Inherit-LDFLAGS.patch
Patch2: 0003-deprecate-RES_USE_INET6.patch
License: LGPL-2.1-or-later and MIT
URL: https://github.com/flatcar/nss-altfiles

BuildRequires: make
BuildRequires: glibc-devel
BuildRequires: gcc
BuildRequires: git
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
When installed, this package allows looking up users
in %{prefix}/lib/passwd, and from respective files for all other NSS maps.

%prep
%autosetup -Sgit

%build
./configure --with-types=all --prefix=%{_prefix} --libdir=%{_libdir} CFLAGS="%{optflags}" LDFLAGS="%{build_ldflags}"
make %{?_smp_mflags}

%install
%make_install
mkdir -p %{buildroot}%{_rpmmacrodir}
install -p -m 644 %{SOURCE1} %{buildroot}%{_rpmmacrodir}/macros.altfiles

%files
%doc README.md
%{_libdir}/*.so.*
%{_rpmmacrodir}/macros.altfiles

%ldconfig_scriptlets
