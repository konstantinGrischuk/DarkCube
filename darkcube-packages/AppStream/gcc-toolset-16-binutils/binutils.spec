%if 0%{?rhel} < 10
%global have_scl_utils 1
%else
%global have_scl_utils 0
%endif

%global gts_ver 16
%global gts_next  %(v="%{gts_ver}"; echo $((++v)))

%{?scl_package:%global scl gcc-toolset-%{gts_ver}}
%global scl_prefix gcc-toolset-%{gts_ver}-

%global __python /usr/bin/python3
%{?scl:%scl_package binutils}

Summary: A GNU collection of binary utilities
Name: %{?scl_prefix}binutils
Version: 2.46
Release: 3%{?dist}
License: GPL-3.0-or-later AND (GPL-3.0-or-later WITH Bison-exception-2.2) AND (LGPL-2.0-or-later WITH GCC-exception-2.0) AND BSD-3-Clause AND GFDL-1.3-or-later AND GPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-2.0-or-later
URL: https://sourceware.org/binutils

%define enable_shared 1

%define enable_deterministic_archives 0

%define warn_for_executable_stacks 1

%define warn_for_rwx_segments 1

%define error_for_executable_stacks 0
%define error_for_rwx_segments 0

%define enable_lto 1

%define enable_new_dtags 1

%define default_compress_debug 0

%define default_relro 1

%define default_generate_notes 0

%define enable_threading 1

%ifarch %{ix86} x86_64 riscv64
%define enable_separate_code 1
%else
%define enable_separate_code 0
%endif

%define enable_textrel 0

%bcond_with bootstrap
%bcond_with debug
%bcond_without debuginfod
%bcond_without docs
%bcond_without gprofng
%bcond_without systemzlib
%bcond_without testsuite
%ifarch riscv64
%undefine with_testsuite
%endif
%bcond_without xxhash
%bcond_without zstd
%bcond_with crossbuilds

%ifnarch riscv64
%bcond_without gold
%else
%bcond_with gold
%endif

%if "%toolchain" == "clang"
%bcond_without clang
%else
%bcond_with clang
%endif

%define bootstrapping 0

%if %{with clang}
%global toolchain clang
%else
%global toolchain gcc
%endif

%if %{with clang}
%global toolchain clang
%else
%global toolchain gcc
%endif

%if %{with bootstrap}
%undefine with_docs
%undefine with_testsuite
%undefine with_gprofng
%endif

%if %{with debug}
%undefine with_testsuite
%define enable_shared 0
%endif

%ifnarch x86_64 aarch64
%undefine with_gprofng
%endif

%undefine _strict_symbol_defs_build

%undefine __brp_strip_static_archive

%define source official-release

%if "%{source}" == "official-release"
Source0: https://ftp.gnu.org/gnu/binutils/binutils-with-gold-%{version}.tar.xz
%elif "%{source}" == "even-pre-release"
Source0: binutils-with-gold-%{version}.tar.xz
%elif "%{source}" == "odd-pre-release"
Source0: binutils-%%{version}.tar.xz
%elif "%{source}" == "snapshot"
Source0: binutils-with-gold-%{version}-%{commit_id}.tar.gz
%elif "%{source}" == "tarball"
Source0: binutils-%{version}-%{commit_id}.tar.xz
%endif

Source1: binutils-2.19.50.0.1-output-format.sed

Patch01: binutils-libtool-lib64.patch

Patch02: binutils-version.patch

Patch03: binutils-export-demangle.h.patch

Patch04: binutils-no-config-h-check.patch

Patch05: binutils-revert-PLT-elision.patch

Patch06: binutils-2.27-aarch64-ifunc.patch

Patch07: binutils-do-not-link-with-static-libstdc++.patch

Patch08: binutils-autoconf-version.patch

Patch09: binutils-libtool-no-rpath.patch

Patch10: binutils-testsuite-fixes.patch

Patch11: binutils-riscv-testsuite-fixes.patch

Patch12: binutils-fix-ar-test.patch

Patch13: binutils-aarch64-small-plt0.patch

%if %{with gold}

Patch14: binutils-gold-pack-relative-relocs.patch

Patch15: binutils-gold-ignore-execstack-error.patch

Patch16: binutils-gold-mismatched-section-flags.patch

Patch17: binutils-gold-warn-unsupported.patch

Patch18: binutils-gold-i386-gnu-property-notes.patch

Patch19: binutils-gold-empty-dwp.patch
%endif

Patch20: binutils-ld-default-z-text.patch

Patch98: binutils-remove-ld-protected-func-2-test.patch

Patch99: binutils-suppress-ld-align-tests.patch

Provides: bundled(libiberty)

%if %{with debug}
%define __debug_install_post : > %{_builddir}/%{?buildsubdir}/debugfiles.list
%define debug_package %{nil}
%endif

BuildRequires: autoconf, automake, perl, sed, coreutils, make

BuildRequires: bison
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if ! %{bootstrapping}
BuildRequires: %{?scl_prefix}libatomic-devel
%endif

%if %have_scl_utils
BuildRequires: scl-utils-build
%else
%if ! %{bootstrapping}
BuildRequires: gcc-toolset-%{gts_ver}-devel
%endif
%endif

%if %{with clang}

BuildRequires: clang compiler-rt

%else
%if %{bootstrapping}

%undefine _annotated_build

%define gcc_package gcc
%define gxx_package gcc-c++

%define gcc_for_binutils /usr/bin/gcc
%define gxx_for_binutils /usr/bin/g++

%else

%define gcc_package %{?scl_prefix}gcc
%define gxx_package %{?scl_prefix}gcc-c++

%define gcc_for_binutils %{_scl_root}/usr/bin/gcc
%define gxx_for_binutils %{_scl_root}/usr/bin/g++

%if 0%{rhel} < 9
BuildRequires: %{?scl_prefix}annobin-plugin-gcc
%else
BuildRequires: %{?scl_prefix}gcc-plugin-annobin
%endif

%endif

BuildRequires: %{gcc_package}
BuildRequires: %{gxx_package}

%endif

%if %{with gold}
BuildRequires: m4, libstdc++-static

%if ! %{with clang}

%if %{bootstrapping}
BuildRequires: gcc-c++
%else
BuildRequires: %{?scl_prefix}gcc-c++
%endif

%endif
%endif

%if %{without bootstrap}

BuildRequires: gettext, flex, jansson-devel

%if %{with systemzlib}
BuildRequires: zlib-devel
%endif

%endif

%if %{with docs}

BuildRequires: texinfo >= 4.0
BuildRequires: /usr/bin/pod2man

%else

BuildRequires: findutils

%endif

%if %{with testsuite}

BuildRequires: dejagnu, glibc-static, sharutils, bc, libstdc++

%if %{with systemzlib}
BuildRequires: zlib-devel
%endif

%endif

%if %{with debuginfod}
BuildRequires: elfutils-debuginfod-client-devel
%endif

%if %{with xxhash}
BuildRequires: xxhash-devel
%endif

%if %{with zstd}
BuildRequires: libzstd-devel
%endif

%if %have_scl_utils
%{?scl:Requires:%scl_runtime}
%else
Requires:  (%{?scl_prefix}runtime >= %{gts_ver} with %{?scl_prefix}runtime < %{gts_next})
%endif

%if %{bootstrapping}
%define alternatives_cmd     /usr/sbin/alternatives
%define alternatives_cmdline %{alternatives_cmd}
%else
%define alternatives_cmd     %{!?scl:%{_sbindir}}%{?scl:%{_root_sbindir}}/alternatives
%define alternatives_cmdline %{alternatives_cmd}%{?scl: --altdir %{_sysconfdir}/alternatives --admindir %{_scl_root}/var/lib/alternatives}
%endif

Requires(post):  %{alternatives_cmd}
Requires(preun): %{alternatives_cmd}

Requires(post): coreutils

%ifnarch %{arm}
%define _gnu %{nil}
%endif

%description
Binutils is a collection of binary utilities, including ar (for
creating, modifying and extracting from archives), as (a family of GNU
assemblers), gprof (for displaying call graph profile data), ld (the
GNU linker), nm (for listing symbols from object files), objcopy (for
copying and translating object files), objdump (for displaying
information from object files), ranlib (for generating an index for
the contents of an archive), readelf (for displaying detailed
information about binary files), size (for listing the section sizes
of an object or archive file), strings (for listing printable strings
from files), strip (for discarding symbols), and addr2line (for
converting addresses to file and line).

%package devel
Summary: BFD and opcodes static and dynamic libraries and header files
Provides: %{?scl_prefix}binutils-static = %{version}-%{release}
%if %{with systemzlib}
Requires: zlib-devel
%endif
Requires: %{?scl_prefix}binutils = %{version}-%{release}
Requires: coreutils

%description devel
This package contains BFD and opcodes static and dynamic libraries.

The dynamic libraries are in this package, rather than a separate
base package because they are actually linker scripts that force
the use of the static libraries.  This is because the API of the
BFD library is too unstable to be used dynamically.

The static libraries are here because they are now needed by the
dynamic libraries.

Developers starting new projects are strongly encouraged to consider
using libelf instead of BFD.

%undefine __brp_strip_static_archive

%if %{with gold}

%package gold
Summary: The GOLD linker, a faster alternative to the BFD linker
Provides: deprecated()
Requires: %{?scl_prefix}binutils >= %{version}

%description gold
This package provides the GOLD linker, which can be used as an alternative to
the default binutils linker (ld.bfd).  The GOLD is generally faster than the
BFD linker, and it supports features such as Identical Code Folding and
Incremental linking.  Unfortunately it is not as well maintained as the BFD
linker, and it may become deprecated in the future.

%{!?ld_gold_priority:%global ld_gold_priority   30}

%endif

%{!?ld_bfd_priority: %global ld_bfd_priority    50}

%if %{with gprofng}

%package gprofng
Summary: Next Generating code profiling tool
Provides: %{?scl_prefix}binutils-gprofng = %{version}-%{release}
Requires: %{?scl_prefix}binutils = %{version}-%{release}

%description gprofng
GprofNG is the GNU Next Generation Profiler for analyzing the performance 
of Linux applications.

%endif

%if %{with crossbuilds}

%global system         redhat-linux
%global cross_targets  aarch64-%{system} ppc64le-%{system} s390x-%{system} x86_64-%{system}

%package -n cross-binutils-aarch64
Summary: Cross targeted AArch64 binutils for developer use.  Not intended for production.
Provides: cross-binutils-aarch64 = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif

BuildRequires: autoconf automake perl sed coreutils make findutils
BuildRequires: %{gcc_package}
BuildRequires: %{gxx_package}

ExcludeArch: aarch64-linux-gnu aarch64-redhat-linux

%description -n cross-binutils-aarch64
This package contains an AArch64 cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%package -n cross-binutils-ppc64le
Summary: Cross targeted PPC64LE binutils for developer use.  Not intended for production.
Provides: cross-binutils-ppc64le = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif

BuildRequires: autoconf automake perl sed coreutils make findutils
BuildRequires: %{gcc_package}
BuildRequires: %{gxx_package}

ExcludeArch: ppc64le-linux-gnu ppc64le-redhat-linux

%description -n cross-binutils-ppc64le
This package contains a PPC64LE cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%package -n cross-binutils-s390x
Summary: Cross targeted S390X binutils for developer use.  Not intended for production.
Provides: cross-binutils-s390x = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif

BuildRequires: autoconf automake perl sed coreutils make findutils
BuildRequires: %{gcc_package}
BuildRequires: %{gxx_package}

ExcludeArch: s390x-linux-gnu s390x-redhat-linux

%description -n cross-binutils-s390x
This package contains a S390X cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%package -n cross-binutils-x86_64
Summary: Cross targeted X86_64 binutils for developer use.  Not intended for production.
Provides: cross-binutils-x86_64 = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif

BuildRequires: autoconf automake perl sed coreutils make findutils
BuildRequires: %{gcc_package}
BuildRequires: %{gxx_package}

ExcludeArch: x86_64-linux-gnu x86_64-redhat-linux i686-linux-gnu i686-redhat-linux

%description -n cross-binutils-x86_64
This package contains a X86_64 cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%endif

%prep

%if 0%{?rhel} < 9
%setup -q -n binutils-with-gold-%{version}
%autopatch -p1
%elif "%{source}" == "snapshot"
%autosetup -p1 -n binutils-%{version}-%{commit_id}
%elif "%{source}" == "official-release"
%autosetup -p1 -n binutils-with-gold-%{version}
%else
%autosetup -p1 -n binutils-%{version}
%endif

sed -i -e '/#define.*ELF_COMMONPAGESIZE/s/0x1000$/0x10000/' bfd/elf*ppc.c
sed -i -e '/#define.*ELF_COMMONPAGESIZE/s/0x1000$/0x10000/' bfd/elf*aarch64.c
%if %{with gold}
sed -i -e '/common_pagesize/s/4 /64 /' gold/powerpc.cc
sed -i -e '/pagesize/s/0x1000,/0x10000,/' gold/aarch64.cc
%endif

perl -pi -e 's/i\[3-7\]86/i[34567]86/g' */conf*
sed -i -e 's/%''{release}/%{release}/g' bfd/Makefile{.am,.in}
sed -i -e '/^libopcodes_la_\(DEPENDENCIES\|LIBADD\)/s,$, ../bfd/libbfd.la,' opcodes/Makefile.{am,in}

if gcc %{optflags} -v --help 2>&1 | grep -q -- -Bsymbolic-functions; then
sed -i -e 's/^libbfd_la_LDFLAGS = /&-Wl,-Bsymbolic-functions /' bfd/Makefile.{am,in}
sed -i -e 's/^libopcodes_la_LDFLAGS = /&-Wl,-Bsymbolic-functions /' opcodes/Makefile.{am,in}
fi

sed -i -e 's/^ PACKAGE=/ PACKAGE=%{?cross}/' */configure

for tool in binutils gas ld
do
  sed -i -e "2aDEJATOOL = $tool" $tool/Makefile.am
  sed -i -e "s/^DEJATOOL = .*/DEJATOOL = $tool/" $tool/Makefile.in
done

%if %{without docs}
  find . -name *.info -print -exec touch {} \;
%else
  find . -name *.texi -print -exec touch {} \;
%endif

%ifarch %{power64}
%define _target_platform %{_arch}-%{_vendor}-%{_host_os}
%endif

%build

compute_global_configuration()
{
    CARGS="--quiet \
 --build=%{_target_platform} \
 --host=%{_target_platform} \
 --enable-ld \
 --enable-plugins \
 --enable-64-bit-bfd \
 --enable-default-hash-style=gnu \
 --with-bugurl=%{dist_bug_report_url}"

%if %{without bootstrap}
    CARGS="$CARGS --enable-jansson=yes"
%endif

%if %{with debuginfod}
    CARGS="$CARGS --with-debuginfod"
%endif

%if %{with gprofng}
    CARGS="$CARGS --enable-gprofng=yes"
%else
    CARGS="$CARGS --enable-gprofng=no"
%endif

%if %{with systemzlib}
    CARGS="$CARGS --with-system-zlib=yes"
%endif

%if %{with xxhash}
    CARGS="$CARGS --with-xxhash=yes"
%else
    CARGS="$CARGS --with-xxhash=no"
%endif

%if %{with zstd}
    CARGS="$CARGS --with-zstd=yes"
%else
    CARGS="$CARGS --with-zstd=no"
%endif

%if %{default_compress_debug}
    CARGS="$CARGS --enable-compressed-debug-sections=all"
%else
    CARGS="$CARGS --enable-compressed-debug-sections=none"
%endif

%if %{default_generate_notes}
    CARGS="$CARGS --enable-generate-build-notes=yes"
%else
    CARGS="$CARGS --enable-generate-build-notes=no"
%endif

%if %{default_relro}
    CARGS="$CARGS --enable-relro=yes"
%else
    CARGS="$CARGS --enable-relro=no"
%endif

%if %{enable_deterministic_archives}
    CARGS="$CARGS --enable-deterministic-archives"
%else
    CARGS="$CARGS --enable-deterministic-archives=no"
%endif

%if %{warn_for_executable_stacks}
    CARGS="$CARGS --enable-warn-execstack=yes"
    CARGS="$CARGS --enable-default-execstack=no"
%if %{error_for_executable_stacks}
    CARGS="$CARGS --enable-error-execstack=yes"
%endif
%else
    CARGS="$CARGS --enable-warn-execstack=no"
%endif

%if %{warn_for_rwx_segments}
    CARGS="$CARGS --enable-warn-rwx-segments=yes"
%if %{error_for_rwx_segments}
    CARGS="$CARGS --enable-error-rwx-segments=yes"
%endif
%else
    CARGS="$CARGS --enable-warn-rwx-segments=no"
%endif

%if %{enable_lto}
    CARGS="$CARGS --enable-lto"
%endif

%if %{enable_new_dtags}
    CARGS="$CARGS --enable-new-dtags --disable-rpath"
%endif

%if %{enable_separate_code}
  CARGS="$CARGS --enable-separate-code=yes"
  CARGS="$CARGS --enable-rosegment=yes"
%else
  CARGS="$CARGS --enable-separate-code=no"
  CARGS="$CARGS --enable-rosegment=no"
%endif

%if %{enable_threading}
    CARGS="$CARGS --enable-threads=yes"
%else
    CARGS="$CARGS --enable-threads=no"
%endif

%if %{enable_textrel}
    CARGS="$CARGS --enable-textrel-check=no"
%else
    CARGS="$CARGS --enable-textrel-check=error"
%endif

%if "%{source}" != "official-release"
    CARGS="$CARGS --enable-werror=no"
%endif
}

run_target_configuration()
{
    local target="$1"
    local native="$2"
    local shared="$3"
    local builddir=build-$target

    rm -rf $builddir
    mkdir $builddir
    pushd $builddir

    echo "BUILDING the Binutils for TARGET $target (native ? $native) (shared ? $shared)"

    %set_build_flags

    export CFLAGS="$RPM_OPT_FLAGS -flto=$RPM_BUILD_NCPUS"

%ifarch %{power64}
    export CFLAGS="$CFLAGS -Wno-error"
%endif

%if %{with debug}
    %undefine _fortify_level
    export CFLAGS="$CFLAGS -O0 -ggdb2 -Wno-error"
%endif

    export CXXFLAGS="$CXXFLAGS $CFLAGS"

    export CFLAGS="$CFLAGS -std=gnu11"

    export LDFLAGS=$RPM_LD_FLAGS

%if %{enable_new_dtags}
    export LDFLAGS="$LDFLAGS -Wl,--enable-new-dtags"
%endif

    if test x$native == x1 ; then
        case $target in
        s390*)
            TARGS="--enable-targets=s390-linux,s390x-linux,x86_64-pep,bpf-unknown-none"
            ;;
        ia64*)
            TARGS="--enable-targets=ia64-linux,x86_64-pep,bpf-unknown-none"
            ;;
        ppc64-*)
            TARGS="--enable-targets=powerpc64le-linux,spu,x86_64-pep,bpf-unknown-none"
            ;;
        ppc64le*)
            TARGS="--enable-targets=powerpc-linux,spu,x86_64-pep,bpf-unknown-none"
            ;;
        *)
            TARGS="--enable-targets=x86_64-pep,bpf-unknown-none"
            ;;
        esac

        SARGS="--with-sysroot=/ \
               --prefix=%{_prefix} \
               --libdir=%{_libdir} \
               --sysconfdir=%{_sysconfdir}"
%if %{with gold}
        SARGS="$SARGS --enable-gold=default"
%else
        SARGS="$SARGS --disable-gold"
%endif

    else # Cross builds

        TARGS=""

        SARGS="--with-sysroot=yes \
               --program-prefix=$target- \
               --prefix=%{_prefix}/$target \
               --libdir=%{_libdir} \
               --exec-prefix=%{_usr} \
               --sysconfdir=%{_sysconfdir} \
               --disable-gold"
    fi

    if test x$shared == x1 ; then
        RARGS="--enable-shared"
    else
        RARGS="--disable-shared"
    fi
    
    CC=%gcc_for_binutils CXX=%gxx_for_binutils ../configure --target=$target $CARGS $SARGS $RARGS $TARGS  || cat config.log

    popd
}

build_target()
{
    local target="$1"
    local builddir=build-$target

    pushd $builddir

    mkdir -p gas/doc
    
%if %{with docs}
    %make_build -j1 tooldir=%{_prefix} CC=%gcc_for_binutils CXX=%gxx_for_binutils all 
    %make_build -j1 tooldir=%{_prefix} CC=%gcc_for_binutils CXX=%gxx_for_binutils info
%else
    %make_build %{_smp_mflags} tooldir=%{_prefix} CC=%gcc_for_binutils CXX=%gxx_for_binutils MAKEINFO=true all
%endif

    popd
}

run_tests()
{
    local target="$1"
    local native="$2"

    echo "TESTING the binutils FOR TARGET $target (native ? $native)"

%if %{without testsuite}
    echo ================ $target == TESTSUITE DISABLED ====================
    return
%endif

    pushd build-$target

    
    echo ================ $target == TEST RUN 1 =============================

    
    if test x$native == x1 ; then
        make -k CC=%gcc_for_binutils CXX=%gxx_for_binutils check-gas check-binutils check-ld < /dev/null || :
%if %{with gold}
        make -k CC=%gcc_for_binutils CXX=%gxx_for_binutils check-gold < /dev/null || :
%endif
    else
        make -k CC=%gcc_for_binutils CXX=%gxx_for_binutils check-gas check-binutils < /dev/null || :
    fi
    
    for f in {gas/testsuite/gas,ld/ld,binutils/binutils}.sum
    do
        if [ -f $f ]; then
            cat $f
        fi
    done

%if %{with gold}
    if [ -f gold/test-suite.log ]; then
        cat gold/test-suite.log
    fi
    if [ -f gold/testsuite/test-suite.log ]; then
        cat gold/testsuite/*.log
    fi
%endif

    for file in {gas/testsuite/gas,ld/ld,binutils/binutils}.{sum,log}
    do
        if [ -f $file ]; then
            ln $file binutils-$target-$(basename $file) || :
        fi
    done

    tar cjf binutils-$target.tar.xz  binutils-$target-*.log
    uuencode binutils-$target.tar.xz binutils-$target.tar.xz
    rm -f binutils-$target.tar.xz    binutils-$target-*.log

%if %{with gold}
    if [ -f gold/testsuite/test-suite.log ]; then
        tar cjf  binutils-$target-gold.log.tar.xz gold/testsuite/*.log
        uuencode binutils-$target-gold.log.tar.xz binutils-$target-gold.log.tar.xz
        rm -f    binutils-$target-gold.log.tar.xz
    fi
%endif

    echo ================ $target == TEST RUN 2 =============================

    if test x$native == x1 ; then
        make -k CC=%gcc_for_binutils CXX=%gxx_for_binutils check-gas check-binutils check-ld < /dev/null
    else
        make -k CC=%gcc_for_binutils CXX=%gxx_for_binutils check-gas check-binutils < /dev/null
    fi

    popd
}

%if %{with clang}
%define enable_lto 0
%endif

%if %{with clang}
%define _with_cc_clang 1
%endif

%ifarch %{arm}
%define enable_lto 0
%endif

%if !0%{?enable_lto}
%global _lto_cflags %{nil}
%endif

compute_global_configuration

run_target_configuration  %{_target_platform} 1 %{enable_shared}
build_target              %{_target_platform}
run_tests                 %{_target_platform} 1 

%if %{with crossbuilds}

for f in %{cross_targets}; do

    if test x$f != x%{_target_platform}; then
        run_target_configuration  $f 0 0
        build_target              $f 
        run_tests                 $f 0
    fi
done

%endif

%install

install_binutils()
{
    local target="$1"
    local native="$2"
    local shared="$3"

    local local_root=%{buildroot}/%{_prefix}
    local local_bindir=$local_root/bin
    local local_libdir=%{buildroot}%{_libdir}
    local local_mandir=$local_root/share/man/man1
    local local_incdir=$local_root/include
    local local_infodir=$local_root/share/info
    local local_libdir
    
    mkdir -p $local_libdir
    mkdir -p $local_incdir
    mkdir -p $local_mandir
    mkdir -p $local_infodir

    echo "INSTALLING the binutils FOR TARGET $target (native ? $native) (shared ? $shared)"

    pushd build-$target
    
    if test x$native == x1 ; then

%if %{with docs}
        %make_install CC=%gcc_for_binutils CXX=%gxx_for_binutils DESTDIR=%{buildroot} 
        make CC=%gcc_for_binutils CXX=%gxx_for_binutils prefix=%{buildroot}%{_prefix} infodir=$local_infodir install-info
%else
        %make_install CC=%gcc_for_binutils CXX=%gxx_for_binutils DESTDIR=%{buildroot} MAKEINFO=true
%endif

        %make_build -s -C libiberty CC=%gcc_for_binutils CXX=%gxx_for_binutils clean
        %set_build_flags
        %make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C libiberty CC=%gcc_for_binutils CXX=%gxx_for_binutils

        %make_build -s -C bfd clean
        %set_build_flags
        %make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS -fvisibility=hidden" -C bfd CC=%gcc_for_binutils CXX=%gxx_for_binutils

        %make_build -s -C opcodes clean
        %set_build_flags
        %make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C opcodes CC=%gcc_for_binutils CXX=%gxx_for_binutils

        %make_build -s -C libsframe clean
        %set_build_flags
        %make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C libsframe CC=%gcc_for_binutils CXX=%gxx_for_binutils

        install -m 644 bfd/.libs/libbfd.a           $local_libdir
        install -m 644 libiberty/libiberty.a        $local_libdir
        install -m 644 ../include/libiberty.h       $local_incdir
        install -m 644 opcodes/.libs/libopcodes.a   $local_libdir
        install -m 644 libsframe/.libs/libsframe.a  $local_libdir

        rm -f $local_mandir/{dlltool,nlmconv,windres,windmc}*
%if %{without docs}
	rm -f $local_mandir/{addr2line,ar,as,c++filt,elfedit,gp,ld,nm,objcopy,objdump,ranlib,readelf,size,strings,strip}*
	rm -f $local_infodir/{as,bfd,binutils,ctf,gprof,ld,sframe}*
%if %{with gprofng}
	rm -fr $local_infodir/../doc/gprofng
%endif
%endif

%if %{enable_shared}
        chmod +x $local_libdir/lib*.so*
%endif

        rm -f $local_libdir/lib{bfd,opcodes}.so

        rm -f %local_libdir/lib{bfd,opcodes}.la

        grep '^#define BFD_ARCH_SIZE 64$' $local_incdir/bfd.h
%ifarch %{ix86} x86_64 ppc %{power64} s390 s390x sh3 sh4 sparc sparc64 arm
        sed -i -e '/^#include "ansidecl.h"/{p;s~^.*$~#include <bits/wordsize.h>~;}' \
            -e 's/^#define BFD_DEFAULT_TARGET_SIZE \(32\|64\) *$/#define BFD_DEFAULT_TARGET_SIZE __WORDSIZE/' \
            -e 's/^#define BFD_HOST_64BIT_LONG [01] *$/#define BFD_HOST_64BIT_LONG (__WORDSIZE == 64)/' \
            -e 's/^#define BFD_HOST_64_BIT \(long \)\?long *$/#if __WORDSIZE == 32\
            -e 's/^#define BFD_HOST_U_64_BIT unsigned \(long \)\?long *$/#define BFD_HOST_U_64_BIT unsigned BFD_HOST_64_BIT/' \
            $local_incdir/bfd.h
%endif

        touch -r ../bfd/bfd-in2.h $local_incdir/bfd.h

        OUTPUT_FORMAT="\
/* Ensure this .so library will not be used by a link for a different format
   on a multi-architecture system.  */
$(gcc $CFLAGS $LDFLAGS -shared -x c /dev/null -o /dev/null -Wl,--verbose -v 2>&1 | sed -n -f "%{SOURCE1}")"

        tee $local_libdir/libbfd.so <<EOH
/* GNU ld script */

$OUTPUT_FORMAT

/* The libz & libsframe dependencies are unexpected by legacy build scripts.  */
/* The libdl dependency is for plugin support.  (BZ 889134)  */
INPUT ( %{_libdir}/libbfd.a %{_libdir}/libsframe.a -liberty -lz -ldl )
EOH

        tee $local_libdir/libopcodes.so <<EOH
/* GNU ld script */

$OUTPUT_FORMAT

INPUT ( %{_libdir}/libopcodes.a -lbfd )
EOH

        rm -fr $local_root/$target

    else # CROSS BUILDS

        local target_root=$local_root/$target
        
        %make_install DESTDIR=%{buildroot} MAKEINFO=true CC=%gcc_for_binutils CXX=%gxx_for_binutils
    fi

    rm -f $local_infodir/dir

    %find_lang binutils
    %find_lang opcodes
    %find_lang bfd
    %find_lang gas
    %find_lang gprof
    cat opcodes.lang >> binutils.lang
    cat bfd.lang     >> binutils.lang
    cat gas.lang     >> binutils.lang
    cat gprof.lang   >> binutils.lang

    if [ -x ld/ld-new ]; then
        %find_lang ld
        cat ld.lang >> binutils.lang
    fi

    if [ -x gold/ld-new ]; then
        %find_lang gold
        cat gold.lang >> binutils.lang
    fi

    popd
}

install_binutils %{_target_platform} 1 %{enable_shared}

%if %{with crossbuilds}

for f in %{cross_targets}; do
    if test x$f != x%{_target_platform}; then
        install_binutils $f 0 0
    fi
done

%endif

export QA_RPATHS=0x0003

%if %have_scl_utils == 0
%if ! %{bootstrapping}
mkdir -p %{buildroot}%{_scl_root}/etc/alternatives %{buildroot}%{_scl_root}/var/lib/alternatives
%endif
%endif

%post

%__rm -f %{_bindir}/ld

%{alternatives_cmdline} --install %{_bindir}/ld ld \
  %{_bindir}/ld.bfd %{ld_bfd_priority}

%ldconfig_post

restorecon -R %{_scl_root}/usr/share/locale

restorecon -R %{_libdir}

exit 0

%if %{with gold}
%post gold

%{alternatives_cmdline} --install %{_bindir}/ld ld \
  %{_bindir}/ld.gold %{ld_gold_priority}
exit 0
%endif

%post devel
restorecon -R %{_libdir}
exit 0

%if %{with gprofng}
%post gprofng
restorecon -R %{_libdir}
restorecon %{_scl_root}/etc/gprofng.rc
exit 0
%endif

%if %{with gold}
%preun gold

if [ $1 = 0 ]; then
  %{alternatives_cmdline} --remove ld %{_bindir}/ld.gold
fi
exit 0
%endif

%preun
if [ $1 = 0 ]; then
  %{alternatives_cmdline} --remove ld %{_bindir}/ld.bfd
fi

touch %{_bindir}/ld

exit 0

%postun
%ldconfig_postun

%files -f build-%{_target_platform}/binutils.lang

%if %{with crossbuilds}
%if "%{_target_platform}" != "aarch64-%{system}"
%exclude /usr/aarch64-%{system}/*
%exclude /usr/bin/aarch64-%{system}-*
%endif

%if "%{_target_platform}" != "ppc64le-%{system}"
%exclude /usr/ppc64le-%{system}/*
%exclude /usr/bin/ppc64le-%{system}-*
%endif

%if "%{_target_platform}" != "s390x-%{system}"
%exclude /usr/s390x-%{system}/*
%exclude /usr/bin/s390x-%{system}-*
%endif

%if "%{_target_platform}" != "x86_64-%{system}"
%exclude /usr/x86_64-%{system}/*
%exclude /usr/bin/x86_64-%{system}-*
%endif
%endif

%license COPYING COPYING3 COPYING3.LIB COPYING.LIB
%doc README
%{_bindir}/[!l]*
%verify(owner) %{_bindir}/ld
%verify(owner) %{_bindir}/ld.bfd

%if %{with gprofng}
%exclude %{_bindir}/gp-*
%exclude %{_bindir}/gprofng
%exclude %{_bindir}/gprofng-*
%endif

%exclude %dir %{_exec_prefix}/lib/debug

%if %{with docs}
%{_mandir}/man1/
%exclude %{_mandir}/man1/gprofng*
%{_infodir}/as.info.*
%{_infodir}/binutils.info.*
%{_infodir}/ld.info.*
%{_infodir}/ldint.info.*
%{_infodir}/bfd.info.*
%{_infodir}/ctf-spec.info.*
%{_infodir}/gprof.info.*
%{_infodir}/sframe-spec.info.*

%if %{with gprofng}
%exclude %{_docdir}/gprofng/examples.tar.gz
%exclude %{_infodir}/gprofng*
%exclude %{_mandir}/man1/gprofng*
%endif

%endif

%if %{enable_shared}
%{_libdir}/lib*.so
%{_libdir}/lib*.so.*
%dir %{_libdir}/bfd-plugins
%{_libdir}/bfd-plugins/libdep.so

%exclude %{_libdir}/libbfd.so
%exclude %{_libdir}/libopcodes.so
%exclude %{_libdir}/libctf.a
%exclude %{_libdir}/libctf-nobfd.a

%if %{with gprofng}
%exclude %{_libdir}/libgprofng.*
%endif

%endif

%if %have_scl_utils == 0
%if ! %{bootstrapping}
%dir %{_scl_root}/etc/alternatives
%dir %{_scl_root}/var/lib/alternatives
%endif
%endif

%files devel
%{_prefix}/include/*
%{_libdir}/lib*.a
%{_libdir}/libbfd.so
%{_libdir}/libopcodes.so

%if %{enable_shared}
%exclude %{_libdir}/lib*.la
%endif

%if %{with debug}
%dir %{_libdir}/bfd-plugins
%{_libdir}/bfd-plugins/libdep.a
%endif

%if %{with gold}
%files gold
%{_bindir}/%{?cross}ld.gold
%endif

%if %{with gprofng}
%files gprofng
%{_bindir}/gp-*
%{_bindir}/gprofng
%{_bindir}/gprofng-*
%dir %{_libdir}/gprofng
%{_libdir}/gprofng/*
%if %{bootstrapping}
/etc/gprofng.rc
%else
%{_scl_root}/etc/gprofng.rc
%endif

%if %{enable_shared}
%{_libdir}/libgprofng.*
%endif

%if %{with docs}
%dir %{_docdir}/gprofng
%{_docdir}/gprofng/examples.tar.gz
%{_infodir}/gprofng*
%{_mandir}/man1/gprofng*
%endif

%endif

%if %{with crossbuilds}

%if "%{_target_platform}" != "aarch64-%{system}"
%files -n cross-binutils-aarch64 
/usr/aarch64-%{system}/
/usr/bin/aarch64-%{system}-*
%endif

%if "%{_target_platform}" != "ppc64le-%{system}"
%files -n cross-binutils-ppc64le
/usr/ppc64le-%{system}/
/usr/bin/ppc64le-%{system}-*
%endif

%if "%{_target_platform}" != "s390x-%{system}"
%files -n cross-binutils-s390x
/usr/s390x-%{system}/
/usr/bin/s390x-%{system}-*
%endif

%if "%{_target_platform}" != "x86_64-%{system}"
%files -n cross-binutils-x86_64
/usr/x86_64-%{system}/
/usr/bin/x86_64-%{system}-*
%endif

%endif
