
Summary: A GNU collection of binary utilities
Name: binutils%{?_with_debug:-debug}
Version: 2.41
Release: 66%{?dist}
License: GPL-3.0-or-later AND (GPL-3.0-or-later WITH Bison-exception-2.2) AND (LGPL-2.0-or-later WITH GCC-exception-2.0) AND BSD-3-Clause AND GFDL-1.3-or-later AND GPL-2.0-or-later AND LGPL-2.1-or-later AND LGPL-2.0-or-later
URL: https://sourceware.org/binutils

%define enable_shared 1

%define enable_deterministic_archives 0

%define warn_for_executable_stacks 1

%define warn_for_rwx_segments 1

%define error_for_executable_stacks 0
%define error_for_rwx_segments 0

%define enable_lto 1

%if 0%{?fedora} != 0
%define enable_new_dtags 1
%else
%define enable_new_dtags 0
%endif

%define default_compress_debug 0

%define default_relro 1

%define default_generate_notes 0

%define enable_threading 1

%define enable_separate_code 0

%ifnarch riscv64
%bcond_without gold
%else
%bcond_with gold
%endif

%bcond_with bootstrap
%bcond_with debug
%bcond_without docs
%bcond_without testsuite
%ifarch riscv64
%bcond_with testsuite
%endif
%bcond_without debuginfod
%bcond_without gprofng
%bcond_without systemzlib

%if "%toolchain" == "clang"
%bcond_without clang
%else
%bcond_with clang
%endif

%if %{with clang}
%global toolchain clang
%else
%global toolchain gcc
%endif

%ifarch x86_64
%bcond_without crossbuilds
%else
%bcond_with crossbuilds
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

Source: https://ftp.gnu.org/gnu/binutils/binutils-%{version}.tar.xz
Source2: binutils-2.19.50.0.1-output-format.sed

Patch01: binutils-libtool-lib64.patch

Patch02: binutils-version.patch

Patch03: binutils-export-demangle.h.patch

Patch04: binutils-no-config-h-check.patch

Patch05: binutils-revert-PLT-elision.patch

Patch06: binutils-2.27-aarch64-ifunc.patch

Patch07: binutils-do-not-link-with-static-libstdc++.patch

Patch08: binutils-special-sections-in-groups.patch

Patch09: binutils-gold-mismatched-section-flags.patch

Patch10: binutils-gold-warn-unsupported.patch

Patch11: binutils-gold-i386-gnu-property-notes.patch

Patch12: binutils-autoconf-version.patch

Patch13: binutils-libtool-no-rpath.patch

%if %{enable_new_dtags}
Patch14: binutils-update-linker-manual.patch
%endif

Patch15: binutils-gold-empty-dwp.patch

Patch16: binutils-testsuite-fixes.patch

Patch17: binutils-riscv-testsuite-fixes.patch

Patch18: binutils-gold-powerpc.patch

Patch19: binutils-handle-corrupt-version-info.patch

Patch20: binutils-execstack-error.patch

Patch21: binutils-BPF-reloc-4.patch

Patch22: binutils-x86-64-v3.patch

Patch23: binutils-big-merge.patch

Patch24: binutils-aarch64-big-bti-programs.patch

Patch25: binutils-gold-pack-relative-relocs.patch

Patch26: i686-AVX10.1-part-1.patch
Patch27: i686-AVX10.1-part-2.patch
Patch28: i686-AVX10.1-part-3.patch
Patch29: i686-AVX10.1-part-4.patch
Patch30: i686-AVX10.1-part-5.patch
Patch31: i686-AVX10.1-part-6.patch

Patch32: binutils-riscv-SUB_ULEB128.patch

Patch33: binutils-gold-ignore-execstack-error.patch

Patch34: binutils-ppc-dt_relr-relocs.patch

Patch35: binutils-demangler-updates.patch

Patch36: binutils-Intel-APX-part-1.patch

Patch37: binutils-power-11.patch

Patch38: binutils-Intel-APX-part-1-fixes.patch

Patch39: binutils-multilib.am.patch

Patch40: binutils-section-ordering.patch

Patch41: binutils-aarch64-RELR.patch

Patch42: binutils-Intel-APX-part-1-supplimental.patch

Patch43: binutils-s390-arch15-part-01.patch
Patch44: binutils-s390-arch15-part-02.patch
Patch45: binutils-s390-arch15-part-03.patch
Patch46: binutils-s390-arch15-part-04.patch
Patch47: binutils-s390-arch15-part-05.patch
Patch48: binutils-s390-arch15-part-06.patch
Patch49: binutils-s390-arch15-part-07.patch
Patch50: binutils-s390-arch15-part-08.patch
Patch51: binutils-s390-arch15-part-09.patch
Patch52: binutils-s390-arch15-part-10.patch
Patch53: binutils-s390-arch15-part-11.patch
Patch54: binutils-s390-arch15-part-12.patch
Patch55: binutils-s390-arch15-part-13.patch
Patch56: binutils-s390-arch15-part-14.patch
Patch57: binutils-s390-arch15-part-15.patch

Patch58: binutils-Intel-APX-part-1-extra-relocs.patch

Patch59: binutils-aarch64-small-plt0.patch

Patch60: binutils-s390-z17-cpu-name.patch

Patch61: binutils-riscv-efi.patch

Patch62: binutils-CVE-2025-5244.patch

Patch63: binutils-CVE-2025-11082.patch

Patch64: binutils-CVE-2025-11083.patch

Patch65: binutils-error-on-corrupted-group.patch

Patch66: binutils-ld-remote-testing.patch

Patch67: binutils-gprofng-gcc15-fixes.patch

Patch68: binutils-AArch64-missing-assembler-tests-1.patch
Patch69: binutils-AArch64-missing-assembler-tests-2.patch
Patch70: binutils-AArch64-missing-assembler-tests-3.patch
Patch71: binutils-AArch64-missing-assembler-tests-4.patch
Patch72: binutils-AArch64-missing-assembler-tests-5.patch
Patch73: binutils-AArch64-missing-assembler-tests-6.patch
Patch74: binutils-AArch64-missing-assembler-tests-7.patch
Patch75: binutils-AArch64-missing-assembler-tests-8.patch
Patch76: binutils-AArch64-missing-assembler-tests-9.patch
Patch77: binutils-AArch64-missing-assembler-tests-10.patch
Patch78: binutils-AArch64-missing-assembler-tests-11.patch
Patch79: binutils-AArch64-missing-assembler-tests-12.patch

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

%if %{with clang}
BuildRequires: clang compiler-rt
%else
BuildRequires: gcc
%endif

%if %{with gold}
BuildRequires: libstdc++-static

%if ! %{with clang}
BuildRequires: gcc-c++
Conflicts: gcc-c++ < 4.0.0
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

%ifarch riscv64
BuildRequires: bison
%endif

Requires(post): %{_sbindir}/alternatives
Requires(preun): %{_sbindir}/alternatives
Requires(post): coreutils

%if %{with gold}
Requires: binutils-gold >= %{version}
%endif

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
Provides: binutils-static = %{version}-%{release}
%if %{with systemzlib}
Requires: zlib-devel
%endif
Requires: binutils = %{version}-%{release}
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
Provides: gold = %{version}-%{release}
Requires: binutils >= %{version}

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
Provides: gprofng = %{version}-%{release}
Requires: binutils = %{version}-%{release}

%description gprofng
GprofNG is the GNU Next Generation Profiler for analyzing the performance 
of Linux applications.

%endif

%if %{with crossbuilds}

%global system         redhat-linux

%global cross_targets     aarch64-%{system} ppc64le-%{system} s390x-%{system}

%define build_cross_aarch64 1
%define build_cross_ppc64le 1
%define build_cross_s390x   1
%define build_cross_x86_64  0

%if %{build_cross_aarch64}

%package -n cross-binutils-aarch64
Summary: Cross targeted AArch64 binutils for developer use.  Not intended for production.
Provides: cross-binutils-aarch64 = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif
BuildRequires: autoconf automake perl sed coreutils make gcc findutils gcc-c++
ExcludeArch: aarch64-linux-gnu aarch64-redhat-linux

%if 0%{?fedora} != 0
BuildRequires: gcc-aarch64-linux-gnu
%endif

%description -n cross-binutils-aarch64
This package contains an AArch64 cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%endif
 

%if %{build_cross_ppc64le}

%package -n cross-binutils-ppc64le
Summary: Cross targeted PPC64LE binutils for developer use.  Not intended for production.
Provides: cross-binutils-ppc64le = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif
BuildRequires: autoconf automake perl sed coreutils make gcc findutils gcc-c++
ExcludeArch: ppc64le-linux-gnu ppc64le-redhat-linux

%if 0%{?fedora} != 0
BuildRequires: gcc-ppc64le-linux-gnu
%endif

%description -n cross-binutils-ppc64le
This package contains a PPC64LE cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%endif

%if %{build_cross_s390x}

%package -n cross-binutils-s390x
Summary: Cross targeted S390X binutils for developer use.  Not intended for production.
Provides: cross-binutils-s390x = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif
BuildRequires: autoconf automake perl sed coreutils make gcc findutils gcc-c++
ExcludeArch: s390x-linux-gnu s390x-redhat-linux

%if 0%{?fedora} != 0
BuildRequires: gcc-s390x-linux-gnu
%endif

%description -n cross-binutils-s390x
This package contains a S390X cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%endif

%if %{build_cross_x86_64}

%package -n cross-binutils-x86_64
Summary: Cross targeted X86_64 binutils for developer use.  Not intended for production.
Provides: cross-binutils-x86_64 = %{version}-%{release}
Requires: coreutils
%if %{with systemzlib}
Requires: zlib-devel
%endif
BuildRequires: autoconf automake perl sed coreutils make gcc findutils gcc-c++
ExcludeArch: x86_64-linux-gnu x86_64-redhat-linux i686-linux-gnu i686-redhat-linux

%if 0%{?fedora} != 0
BuildRequires: gcc-x86_64-linux-gnu
%endif

%description -n cross-binutils-x86_64
This package contains a X86_64 cross targeted version of the binutils for
use by developers.  It is NOT INTENDED FOR PRODUCTION use.

%endif

%endif

%prep
%autosetup -p1 -n binutils-%{version}

sed -i -e '/#define.*ELF_COMMONPAGESIZE/s/0x1000$/0x10000/' bfd/elf*ppc.c
sed -i -e '/#define.*ELF_COMMONPAGESIZE/s/0x1000$/0x10000/' bfd/elf*aarch64.c
sed -i -e '/common_pagesize/s/4 /64 /' gold/powerpc.cc
sed -i -e '/pagesize/s/0x1000,/0x10000,/' gold/aarch64.cc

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
    CARGS="$CARGS --with-system-zlib"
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
%endif

%if %{enable_threading}
    CARGS="$CARGS --enable-threads=yes"
%else
    CARGS="$CARGS --enable-threads=no"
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

%ifarch %{power64}
    export CFLAGS="$RPM_OPT_FLAGS -Wno-error"
%else
    export CFLAGS="$RPM_OPT_FLAGS"
%endif

%if %{with debug}
    %undefine _fortify_level
    export CFLAGS="$CFLAGS -O0 -ggdb2 -Wno-error"
%endif

    export CXXFLAGS="$CXXFLAGS $CFLAGS"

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
	       --enable-gprofng=no \
	       --disable-gold"
    fi

    if test x$shared == x1 ; then
	RARGS="--enable-shared"
    else
	RARGS="--disable-shared"
    fi
    
    ../configure --target=$target $CARGS $SARGS $RARGS $TARGS  || cat config.log

    popd
}

build_target()
{
    local target="$1"
    local builddir=build-$target

    pushd $builddir

%if %{with docs}
    %make_build %{_smp_mflags} tooldir=%{_prefix} all 
    %make_build %{_smp_mflags} tooldir=%{_prefix} info
%else
    %make_build %{_smp_mflags} tooldir=%{_prefix} MAKEINFO=true all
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
	make -k check-gas check-binutils check-ld < /dev/null || :
%if %{with gold}
	make -k check-gold < /dev/null || :
%endif
    else
	make -k check-gas check-binutils check-ld CC=$target-gcc CCX=$target-gcc < /dev/null || :
    fi
    
    echo ================ $target == ARCHIVE THE RESULTS OF TEST RUN 1 ======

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

    tar cjf binutils-$target.tar.xz  binutils-$target-*.{sum,log}
    uuencode binutils-$target.tar.xz binutils-$target.tar.xz

%if %{with gold}
    if [ -f gold/testsuite/test-suite.log ]; then
	tar cjf  binutils-$target-gold.log.tar.xz gold/testsuite/*.log
	uuencode binutils-$target-gold.log.tar.xz binutils-$target-gold.log.tar.xz
	rm -f    binutils-$target-gold.log.tar.xz
    fi
%endif

%if %{with crossbuilds}

    if test x$native != x1 && test x$target = xaarch64-%{system}; then

	local intro="RHIVOS: native vs cross comparison test"

	echo "$intro: looking for tests that PASS in one build and FAIL in the other"

        for cross_file in {gas/testsuite/gas,ld/ld,binutils/binutils}.sum
        do
	    local native_file=%{_builddir}/binutils-%{version}/build-%{_target_platform}/$cross_file

	    if [ -f $cross_file ] && [ -f $native_file ]; then
	        echo "$intro: comparing build-$target/$cross_file and build-%{_target_platform}/$cross_file"

	        if diff --report-identical-files $cross_file $native_file > /dev/null ; then
		    echo "$intro: ERROR: $cross_file: results files are the same" ;
		    continue ;
		fi

		echo "PASS: command sequence test" > cross.out
		cat $cross_file >> cross.out
		echo "FAIL: command sequence test" > native.out
		cat $native_file >> native.out

		diff --side-by-side cross.out native.out > diff.out || :
		grep -e '|'     diff.out > changed-lines.out || :
		grep -e "FAIL:" changed-lines.out > fails.out || :
		grep -e "PASS:" fails.out > passes.out || :
		grep -v -e "XFAIL:" passes.out > discrepancies.out || :		
		grep -e "XFAIL:" changed-lines.out > xfails.out || :
		grep -v -e "PASS:" -e "UNTESTED:" xfails.out > x-discrepancies.out || :

		if grep -s -e "command sequence test" discrepancies.out > /dev/null ; then
		   if grep -v -s -e "command sequence test" discrepancies.out ; then
	               echo "$intro: $cross_file: FAILED - PASS/FAIL discrepancies exist" ;
		       cat discrepancies.out ;
		       exit 1 ;
		   else
		       if grep -e XFAIL x-discrepancies.out ; then
			   echo "$intro: $cross_file: FAILED - XFAIL discrepancies exist" ;
			   cat x-discrepancies.out ;
			   exit 1 ;
		       else
			   echo "$intro: $cross_file: PASS - no discrepancies found" ;
			   fi
		   fi
		else
	            echo "$intro: $cross_file: ERROR: known-bad result string not found in output file" ;
		    cat discrepancies.out ;
		    cat diff.out ;
		    exit 1 ;
		fi

	    else
		echo "$intro: ERROR: Missing test results file $cross_file and/or $native_file"
	    fi
	done
    fi
%endif

    rm -f binutils-$target.tar.xz binutils-$target-*.{sum,log} binutils-$target-gold.log.tar.xz

    echo ================ $target == TEST RUN 2 =============================

    if test x$native == x1 ; then
	make -k check-gas check-binutils check-ld < /dev/null
    else
	make -k check-gas check-binutils check-ld CC=$target-gcc CCX=$target-gcc < /dev/null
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
%ifarch riscv64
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
	%make_install DESTDIR=%{buildroot} 
	make prefix=%{buildroot}%{_prefix} infodir=$local_infodir install-info
%else
	%make_install DESTDIR=%{buildroot} MAKEINFO=true
%endif

	%make_build -s -C libiberty clean
	%set_build_flags
	%make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C libiberty

	%make_build -s -C bfd clean
	%set_build_flags
	%make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS -fvisibility=hidden" -C bfd

	%make_build -s -C opcodes clean
	%set_build_flags
	%make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C opcodes

	%make_build -s -C libsframe clean
	%set_build_flags
	%make_build -s CFLAGS="-g -fPIC $RPM_OPT_FLAGS" -C libsframe

	install -m 644 bfd/.libs/libbfd.a           $local_libdir
	install -m 644 libiberty/libiberty.a        $local_libdir
	install -m 644 ../include/libiberty.h       $local_incdir
	install -m 644 opcodes/.libs/libopcodes.a   $local_libdir
	install -m 644 libsframe/.libs/libsframe.a  $local_libdir

	rm -f $local_mandir/{dlltool,nlmconv,windres,windmc}*
%if %{without docs}
	rm -f $local_mandir/{addr2line,ar,as,c++filt,elfedit,gp,ld,nm,objcopy,objdump,ranlib,readelf,size,strings,strip}*
	rm -f $local_infodir/{as,bfd,binutils,ctf,gprof,ld,sframe}*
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
$(gcc $CFLAGS $LDFLAGS -shared -x c /dev/null -o /dev/null -Wl,--verbose -v 2>&1 | sed -n -f "%{SOURCE2}")"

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
	
	%make_install DESTDIR=%{buildroot} MAKEINFO=true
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

%if %{with gold}
%post gold

%{_sbindir}/alternatives --install %{_bindir}/ld ld \
  %{_bindir}/ld.gold %{ld_gold_priority}
exit 0
%endif

%post

%__rm -f %{_bindir}/ld

%{_sbindir}/alternatives --install %{_bindir}/ld ld \
  %{_bindir}/ld.bfd %{ld_bfd_priority}

%ldconfig_post

exit 0

%if %{with gold}
%preun gold

if [ $1 = 0 ]; then
  %{_sbindir}/alternatives --remove ld %{_bindir}/ld.gold
fi
exit 0
%endif

%preun
if [ $1 = 0 ]; then
  %{_sbindir}/alternatives --remove ld %{_bindir}/ld.bfd
fi

touch %{_bindir}/ld

exit 0

%postun
%ldconfig_postun

%files -f build-%{_target_platform}/binutils.lang

%if %{with crossbuilds}

%if %{build_cross_aarch64}
%if "%{_target_platform}" != "aarch64-%{system}"
%exclude /usr/aarch64-%{system}/*
%exclude /usr/bin/aarch64-%{system}-*
%endif
%endif

%if %{build_cross_ppc64le}
%if "%{_target_platform}" != "ppc64le-%{system}"
%exclude /usr/ppc64le-%{system}/*
%exclude /usr/bin/ppc64le-%{system}-*
%endif
%endif

%if %{build_cross_s390x}
%if "%{_target_platform}" != "s390x-%{system}"
%exclude /usr/s390x-%{system}/*
%exclude /usr/bin/s390x-%{system}-*
%endif
%endif

%if %{build_cross_x86_64}
%if "%{_target_platform}" != "x86_64-%{system}"
%exclude /usr/x86_64-%{system}/*
%exclude /usr/bin/x86_64-%{system}-*
%endif
%endif

%endif

%license COPYING COPYING3 COPYING3.LIB COPYING.LIB
%doc README
%{_bindir}/[!l]*
%verify(owner) %{_bindir}/ld
%verify(not mtime) %{_bindir}/ld.bfd

%if %{with gprofng}
%exclude %{_bindir}/gp-*
%exclude %{_bindir}/gprofng
%endif

%exclude %dir %{_exec_prefix}/lib/debug

%if %{with docs}
%{_mandir}/man1/
%{_infodir}/as.info.*
%{_infodir}/binutils.info.*
%{_infodir}/ld.info.*
%{_infodir}/ldint.info.*
%{_infodir}/bfd.info.*
%{_infodir}/ctf-spec.info.*
%{_infodir}/gprof.info.*
%{_infodir}/sframe-spec.info.*
%if %{with gprofng}
%{_mandir}/man1/gp-*
%{_mandir}/man1/gprofng*
%{_infodir}/gprofng*
%endif
%endif

%if %{enable_shared}
%{_libdir}/lib*.so
%{_libdir}/lib*.so.*
%exclude %{_libdir}/libbfd.so
%exclude %{_libdir}/libopcodes.so
%exclude %{_libdir}/libctf.a
%exclude %{_libdir}/libctf-nobfd.a

%dir %{_libdir}/bfd-plugins
%{_libdir}/bfd-plugins/libdep.so
%exclude %{_libdir}/bfd-plugins/libdep.a
%endif

%files devel
%{_prefix}/include/*
%{_libdir}/lib*.a
%{_libdir}/libbfd.so
%{_libdir}/libopcodes.so
%if %{enable_shared}
%exclude %{_libdir}/lib*.la
%endif

%if %{with gold}
%files gold
%{_bindir}/%{?cross}ld.gold
%endif

%if %{with gprofng}
%files gprofng
%{_bindir}/gp-*
%{_bindir}/gprofng
%dir %{_libdir}/gprofng
%{_libdir}/gprofng/*
%{_sysconfdir}/gprofng.rc
%endif

%if %{with crossbuilds}

%if "%{_arch}" != "aarch64"
%files -n cross-binutils-aarch64 
/usr/aarch64-%{system}/
/usr/bin/aarch64-%{system}-*
%endif

%if "%{_arch}" != "ppc64le"
%files -n cross-binutils-ppc64le
/usr/ppc64le-%{system}/
/usr/bin/ppc64le-%{system}-*
%endif

%if "%{_arch}" != "s390x"
%files -n cross-binutils-s390x
/usr/s390x-%{system}/
/usr/bin/s390x-%{system}-*
%endif

%if "%{_arch}" != "x86_64"
%files -n cross-binutils-x86_64
/usr/x86_64-%{system}/
/usr/bin/x86_64-%{system}-*
%endif

%endif
