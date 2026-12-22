%global baserelease 296

Summary: DarkCube OS specific rpm configuration files
Name: darkcube-rpm-config
Version: %{baserelease}
Release: 1%{?dist}
License: GPL-1.0-or-later AND GPL-2.0-or-later AND GPL-3.0-or-later WITH Autoconf-exception-generic AND Boehm-GC
URL: https://src.fedoraproject.org/rpms/darkcube-rpm-config

Source0: macros
Source600: darkcube-toolchain-links
Source1: rpmrc

Source50: darkcube-hardened-cc1
Source51: darkcube-hardened-ld
Source52: darkcube-hardened-ld-errors
Source53: darkcube-hardened-clang.cfg
Source54: darkcube-hardened-clang-ld.cfg

Source60: darkcube-annobin-cc1
Source61: darkcube-annobin-select-gcc-built-plugin
Source62: darkcube-annobin-select-annobin-built-plugin
Source63: darkcube-annobin-plugin-select.sh

Source100: macros.darkcube-misc-srpm
Source102: macros.mono-srpm
Source103: macros.nodejs-srpm
Source104: macros.ldc-srpm
Source105: macros.valgrind-srpm
Source106: macros.java-srpm
Source107: macros.gap-srpm

Source150: macros.build-constraints
Source151: macros.dwz
Source152: macros.darkcube-misc
Source155: macros.ldconfig
Source156: macros.vpath
Source157: macros.shell-completions
Source158: macros.rpmautospec

Source201: brp-mangle-shebangs

Source300: find-provides
Source304: find-requires

Source400: dist.sh
Source404: gpgverify

Source500: https://git.savannah.gnu.org/cgit/config.git/plain/config.guess
Source501: https://git.savannah.gnu.org/cgit/config.git/plain/config.sub

Source602: libsymlink.attr

Source700: brp-ldconfig
Source701: brp-strip-lto

Source800: common.lua

Source900: buildflags.md

BuildArch: noarch
BuildRequires: perl-generators
BuildRequires: darkcube-release
Requires: coreutils

Requires: efi-srpm-macros
Requires: fonts-srpm-macros
Requires: forge-srpm-macros
Requires: go-srpm-macros
Requires: kernel-srpm-macros >= 1.0-12
Requires: lua-srpm-macros
Requires: ocaml-srpm-macros
Requires: openblas-srpm-macros
Requires: perl-srpm-macros
Requires: python-srpm-macros >= 3.11-7
Requires: qt6-srpm-macros
Requires: rust-srpm-macros
Requires: package-notes-srpm-macros
Requires: pyproject-srpm-macros

%if ! 0%{?rhel}
Requires: ansible-srpm-macros
Requires: fpc-srpm-macros
Requires: ghc-srpm-macros
Requires: gnat-srpm-macros
Requires: qt5-srpm-macros
Requires: zig-srpm-macros
%endif

Requires: rpm >= 4.11.0
Requires: dwz >= 0.4
Requires: zip
Requires: (annobin-plugin-gcc if gcc)
Requires: (gcc-plugin-annobin if gcc)

Requires: %{_bindir}/find
Requires: %{_bindir}/file
Requires: %{_bindir}/grep
Requires: %{_bindir}/sed
Requires: %{_bindir}/xargs

Conflicts: gcc < 8.0.1-0.22

Obsoletes: rpmautospec-rpm-macros < 0.6.3-2

Provides: system-rpm-config = %{version}-%{release}

%global rrcdir /usr/lib/rpm/darkcube

%description
DarkCube OS specific rpm configuration files.

%prep
%setup -c -T
cp -p %{sources} .

%install
mkdir -p %{buildroot}%{rrcdir}
install -p -m 644 -t %{buildroot}%{rrcdir} macros rpmrc
install -p -m 444 -t %{buildroot}%{rrcdir} darkcube-hardened-*
install -p -m 444 -t %{buildroot}%{rrcdir} darkcube-annobin-*
install -p -m 755 -t %{buildroot}%{rrcdir} config.*
install -p -m 755 -t %{buildroot}%{rrcdir} dist.sh
install -p -m 755 -t %{buildroot}%{rrcdir} gpgverify
install -p -m 755 -t %{buildroot}%{rrcdir} brp-*

install -p -m 755 -t %{buildroot}%{rrcdir} find-*
install -p -m 755 -t %{buildroot}%{rrcdir} brp-*

mkdir -p %{buildroot}%{_rpmconfigdir}/macros.d
install -p -m 644 -t %{buildroot}%{_rpmconfigdir}/macros.d macros.*

mkdir -p %{buildroot}%{_fileattrsdir}
install -p -m 644 -t %{buildroot}%{_fileattrsdir} *.attr

mkdir -p %{buildroot}%{_rpmluadir}/fedora/{rpm,srpm}
install -p -m 644 -t %{buildroot}%{_rpmluadir}/fedora common.lua

install -D -m 755 %{SOURCE600} %{buildroot}%{_bindir}/darkcube-toolchain-links

%triggerin -- annobin-plugin-gcc gcc-plugin-annobin gcc
%{rrcdir}/darkcube-annobin-plugin-select.sh
%end

%triggerpostun -- annobin-plugin-gcc gcc-plugin-annobin
%{rrcdir}/darkcube-annobin-plugin-select.sh
%end

%files
%{_bindir}/darkcube-toolchain-links

%dir %{rrcdir}
%{rrcdir}/macros
%{rrcdir}/rpmrc
%{rrcdir}/brp-*
%{rrcdir}/dist.sh
%{rrcdir}/gpgverify
%{rrcdir}/darkcube-hardened-*
%{rrcdir}/darkcube-annobin-*
%{rrcdir}/config.*
%{rrcdir}/find-provides
%{rrcdir}/find-requires
%{rrcdir}/brp-ldconfig
%{_fileattrsdir}/*.attr
%{_rpmconfigdir}/macros.d/macros.*-srpm
%{_rpmconfigdir}/macros.d/macros.build-constraints
%{_rpmconfigdir}/macros.d/macros.dwz
%{_rpmconfigdir}/macros.d/macros.darkcube-misc
%{_rpmconfigdir}/macros.d/macros.ldconfig
%{_rpmconfigdir}/macros.d/macros.rpmautospec
%{_rpmconfigdir}/macros.d/macros.shell-completions
%{_rpmconfigdir}/macros.d/macros.vpath
%dir %{_rpmluadir}/fedora
%dir %{_rpmluadir}/fedora/srpm
%dir %{_rpmluadir}/fedora/rpm
%{_rpmluadir}/fedora/*.lua

%attr(0755,-,-) %{rrcdir}/darkcube-annobin-plugin-select.sh
%verify(owner group mode) %{rrcdir}/darkcube-annobin-cc1
%{rrcdir}/darkcube-annobin-select-gcc-built-plugin
%{rrcdir}/darkcube-annobin-select-annobin-built-plugin

%doc buildflags.md

%post
/usr/bin/darkcube-toolchain-links || :

%posttrans
/usr/bin/darkcube-toolchain-links || :
