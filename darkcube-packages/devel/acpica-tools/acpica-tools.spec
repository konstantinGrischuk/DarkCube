Name:           acpica-tools
Version:        20220331
Release:        10%{?dist}
Summary:        ACPICA tools for the development and debug of ACPI tables

License:        GPLv2
URL:            https://www.acpica.org/

ExcludeArch:	i686 armv7hl

Source0:        https://acpica.org/sites/acpica/files/acpica-unix2-%{version}.tar.gz
Source1:        https://acpica.org/sites/acpica/files/acpitests-unix-%{version}.tar.gz
Source2:        README.darkcube
Source3:        iasl.1
Source4:        acpibin.1
Source5:        acpidump.1
Source6:        acpiexec.1
Source7:        acpihelp.1
Source9:        acpisrc.1
Source10:       acpixtract.1
Source11:       acpiexamples.1
Source12:       badcode.asl.result
Source13:       grammar.asl.result
Source14:       converterSample.asl.result
Source15:       run-misc-tests.sh
Source16:       COPYING

Patch0:		0001-Add-in-basic-infrastructure-for-big-endian-support.patch
Patch1:		0002-Modify-utility-functions-to-be-endian-agnostic.patch
Patch2:		0003-Always-display-table-header-content-in-human-readabl.patch
Patch3:		0004-Re-enable-support-for-big-endian-machines.patch
Patch4:		0005-Correct-an-endian-ness-problem-when-converting-ASL-t.patch
Patch5:		0006-Use-more-reliable-ACPI_COPY_NAMSEG-in-GPE-name-check.patch
Patch6:		0007-Handle-dumping-Unicode-properly-when-big-endian.patch
Patch7:		0008-Support-MADT-aka-APIC-in-a-big-endian-world.patch
Patch8:		0009-Support-ASF-tables-in-a-big-endian-world.patch
Patch9:		0010-Support-CPEP-tables-in-a-big-endian-world.patch
Patch10:	0011-Support-DBG2-table-in-a-big-endian-world.patch
Patch11:	0012-Support-DMAR-in-a-big-endian-world.patch
Patch12:	0013-Support-DRTM-in-a-big-endian-world.patch
Patch13:	0014-Support-EINJ-in-a-big-endian-world.patch
Patch14:	0015-Support-ERST-in-a-big-endian-world.patch
Patch15:	0016-Support-FADT-aka-FACP-in-a-big-endian-world.patch
Patch16:	0017-Support-most-FPDTs-in-a-big-endian-world.patch
Patch17:	0018-Support-GTDT-in-a-big-endian-world.patch
Patch18:	0019-Support-HEST-in-a-big-endian-world.patch
Patch19:	0020-Support-RSDT-RSD-PTR-in-a-big-endian-world.patch
Patch20:	0021-Support-XSDT-in-a-big-endian-world.patch
Patch21:	0022-Support-SRAT-in-a-big-endian-world.patch
Patch22:	0023-Support-SLIT-in-a-big-endian-world.patch
Patch23:	0024-Support-MSCT-in-a-big-endian-world.patch
Patch24:	0025-Support-MPST-in-a-big-endian-world.patch
Patch25:	0026-Support-NFIT-in-a-big-endian-world.patch
Patch26:	0027-Support-SDEV-in-a-big-endian-world.patch
Patch27:	0028-Support-HMAT-in-a-big-endian-world.patch
Patch28:	0029-Support-PDTT-in-a-big-endian-world.patch
Patch29:	0030-Support-PPTT-in-a-big-endian-world.patch
Patch30:	0031-Support-PCCT-in-a-big-endian-world.patch
Patch31:	0032-Support-WDAT-in-a-big-endian-world.patch
Patch32:	0033-Support-TCPA-in-a-big-endian-world.patch
Patch33:	0034-Support-STAO-in-a-big-endian-world.patch
Patch34:	0035-Support-SLIC-and-MSDM-in-a-big-endian-world.patch
Patch35:	0036-Support-MCFG-in-a-big-endian-world.patch
Patch36:	0037-Support-LPIT-in-a-big-endian-world.patch
Patch37:	0038-Support-PMTT-in-a-big-endian-world.patch
Patch38:	0039-Support-TPM2-in-a-big-endian-world.patch
Patch39:	0040-Support-S3PT-in-a-big-endian-world.patch
Patch40:	0041-Support-IORT-in-a-big-endian-world.patch
Patch41:	0042-Support-IVRS-in-a-big-endian-world.patch
Patch42:	0043-Support-DSDT-SSDT-in-a-big-endian-world.patch
Patch43:	0045-CSRT-fixed-use-of-optional-ResourceInfo.patch
Patch44:	0046-Support-PHAT-in-a-big-endian-world.patch
Patch45:	0047-Support-PRMT-in-a-big-endian-world.patch
Patch46:	0048-Support-RGRT-in-a-big-endian-world.patch
Patch47:	0049-Support-SVKL-in-a-big-endian-world.patch

Patch100:	unaligned.patch
Patch101:	OPT_LDFLAGS.patch
Patch102:	int-format.patch
Patch103:	f23-harden.patch
Patch104:	template.patch
Patch105:       arm7hl.patch
Patch106:       simple-64bit.patch
Patch107:       mips-be-fix.patch
Patch108:       cve-2017-13693.patch
Patch109:       cve-2017-13694.patch
Patch110:       cve-2017-13695.patch
Patch111:       str-trunc-warn.patch
Patch112:	ptr-cast.patch
Patch113:	armv7-str-fixes.patch
Patch114:	dbtest.patch
Patch115:	ull-32bit.patch
Patch116:	dangling-ptr.patch
Patch117:	uuid-len.patch

BuildRequires:	make
BuildRequires:  bison patchutils flex gcc
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Provides:       acpixtract >= 20120913-7
Provides:       iasl = %{version}-%{release}
Obsoletes:      iasl < 20120913-8

Provides:       acpidump >= 20100513-5
Provides:       pmtools = %{version}-%{release}
Obsoletes:      pmtools < 20100513-6

%description
The ACPI Component Architecture (ACPICA) project provides an OS-independent
reference implementation of the Advanced Configuration and Power Interface
Specification (ACPI).  ACPICA code contains those portions of ACPI meant to
be directly integrated into the host OS as a kernel-resident subsystem, and
a small set of tools to assist in developing and debugging ACPI tables.

This package contains only the user-space tools needed for ACPI table
development, not the kernel implementation of ACPI.  The following commands
are installed:
   -- iasl: compiles ASL (ACPI Source Language) into AML (ACPI Machine
      Language), suitable for inclusion as a DSDT in system firmware.
      It also can disassemble AML, for debugging purposes.
   -- acpibin: performs basic operations on binary AML files (e.g.,
      comparison, data extraction)
   -- acpidump: write out the current contents of ACPI tables
   -- acpiexec: simulate AML execution in order to debug method definitions
   -- acpihelp: display help messages describing ASL keywords and op-codes
   -- acpisrc: manipulate the ACPICA source tree and format source files
      for specific environments
   -- acpixtract: extract binary ACPI tables from acpidump output (see
      also the pmtools package)

This version of the tools is being released under GPLv2 license.

%prep
%setup -q -n acpica-unix2-%{version}
gzip -dc %{SOURCE1} | tar -x --strip-components=1 -f -

%autopatch -p1

cp -p %{SOURCE2} README.Fedora
cp -p %{SOURCE3} iasl.1
cp -p %{SOURCE4} acpibin.1
cp -p %{SOURCE5} acpidump.1
cp -p %{SOURCE6} acpiexec.1
cp -p %{SOURCE7} acpihelp.1
cp -p %{SOURCE9} acpisrc.1
cp -p %{SOURCE10} acpixtract.1
cp -p %{SOURCE11} acpiexamples.1
cp -p %{SOURCE12} badcode.asl.result
cp -p %{SOURCE13} grammar.asl.result
cp -p %{SOURCE14} converterSample.asl.result
cp -p %{SOURCE15} tests/run-misc-tests.sh
chmod a+x tests/run-misc-tests.sh
cp -p %{SOURCE16} COPYING

chmod a-x changes.txt
chmod a-x source/compiler/new_table.txt

%build
CWARNINGFLAGS="\
    -std=c99\
    -Wall\
    -Wbad-function-cast\
    -Wdeclaration-after-statement\
    -Werror\
    -Wformat=2\
    -Wmissing-declarations\
    -Wmissing-prototypes\
    -Wstrict-aliasing=0\
    -Wstrict-prototypes\
    -Wswitch-default\
    -Wpointer-arith\
    -Wundef\
    -Waddress\
    -Waggregate-return\
    -Winit-self\
    -Winline\
    -Wmissing-declarations\
    -Wmissing-field-initializers\
    -Wnested-externs\
    -Wold-style-definition\
    -Wno-format-nonliteral\
    -Wredundant-decls\
    -Wempty-body\
    -Woverride-init\
    -Wlogical-op\
    -Wmissing-parameter-type\
    -Wold-style-declaration\
    -Wtype-limits"

OPT_CFLAGS="%{optflags} $CWARNINGFLAGS"
OPT_LDFLAGS="%{__global_ldflags}"
export OPT_CFLAGS
export OPT_LDFLAGS

make

%install
mkdir -p %{buildroot}%{_bindir}
install -pD generate/unix/bin*/* %{buildroot}%{_bindir}/

mkdir -p %{buildroot}%{_mandir}/man1
install -pDm 0644 *.1 %{buildroot}%{_mandir}/man1/

mkdir -p %{buildroot}%{_docdir}/acpica-tools/examples
install -pDm 0644 source/tools/examples/* %{buildroot}%{_docdir}/acpica-tools/examples/

%check
cd tests

./aslts.sh                         # relies on non-zero exit
[ $? -eq 0 ] || exit 1

./run-misc-tests.sh %{buildroot}%{_bindir} %{version}

%pre
if [ -e %{_bindir}/acpixtract-acpica ]
then
    alternatives --remove acpixtract %{_bindir}/acpixtract-acpica
fi
if [ -e %{_bindir}/acpidump-acpica ]
then
    alternatives --remove acpidump %{_bindir}/acpidump-acpica
fi

%postun
if [ -e %{_bindir}/acpixtract-acpica ]
then
    alternatives --remove acpixtract %{_bindir}/acpixtract-acpica
fi
if [ -e %{_bindir}/acpidump-acpica ]
then
    alternatives --remove acpidump %{_bindir}/acpidump-acpica
fi

%files
%doc changes.txt source/compiler/new_table.txt
%doc README.Fedora COPYING
%{_bindir}/*
%{_mandir}/*/*
%{_docdir}/*/*
