Name:           nftables
Version:        1.1.5
Release:        6%{?dist}
Epoch:          1
Summary:        Netfilter Tables userspace utilities

License:        GPL-2.0-only
URL:            https://netfilter.org/projects/nftables/
Source0:        %{url}/files/%{name}-%{version}.tar.xz
Source1:        nftables.service
Source2:        nftables.conf
Source3:        main.nft
Source4:        router.nft
Source5:        nat.nft
Source6:        nft-test.stderr.expect
Source7:        run-tests.stderr.expect
Source8:        monitor_run-tests.stderr.expect

Patch1:             0001-table-Embed-creating-nft-version-into-userdata.patch
Patch2:             0002-Makefile-Fix-for-make-CFLAGS.patch
Patch3:             0003-fib-Fix-for-existence-check-on-Big-Endian.patch
Patch4:             0004-parser_bison-remove-leftover-utf-8-character-in-erro.patch
Patch5:             0005-tools-gitignore-nftables.service-file.patch
Patch6:             0006-monitor-Quote-device-names-in-chain-declarations-too.patch
Patch7:             0007-tests-monitor-Fix-regex-collecting-expected-echo-out.patch
Patch8:             0008-tests-shell-skip-two-bitwise-tests-if-multi-register.patch
Patch9:             0009-monitor-Inform-JSON-printer-when-reporting-an-object.patch
Patch10:            0010-libnftables-do-not-re-add-default-include-directory-.patch
Patch11:            0011-doc-fix-tcpdump-example.patch
Patch12:            0012-src-parser_json-fix-format-string-bugs.patch
Patch13:            0013-datatype-Fix-boolean-type-on-Big-Endian.patch
Patch14:            0014-optimize-Fix-verdict-expression-comparison.patch
Patch15:            0015-tests-py-any-tcpopt.t.json-Fix-JSON-equivalent.patch
Patch16:            0016-tests-py-any-ct.t.json.output-Drop-leftover-entry.patch
Patch17:            0017-tests-py-inet-osf.t-Fix-element-ordering-in-JSON-equ.patch
Patch18:            0018-tests-shell-fix-typo-in-vmap_timeout-test-script.patch
Patch19:            0019-build-don-t-install-ancillary-files-without-systemd-.patch
Patch20:            0020-doc-don-t-suggest-to-disable-GSO.patch
Patch21:            0021-doc-libnftables-json-Describe-RULESET-object.patch
Patch22:            0022-mnl-Support-simple-wildcards-in-netdev-hooks.patch
Patch23:            0023-parser_bison-Accept-ASTERISK_STRING-in-flowtable_exp.patch
Patch24:            0024-tests-shell-Test-ifname-based-hooks.patch
Patch25:            0025-mnl-Drop-asterisk-from-end-of-NFTA_DEVICE_PREFIX-str.patch
Patch26:            0026-tests-monitor-Fix-for-out-of-path-call.patch
Patch27:            0027-segtree-Fix-range-aggregation-on-Big-Endian.patch
Patch28:            0028-mergesort-Fix-sorting-of-string-values.patch
Patch29:            0029-mergesort-Align-concatenation-sort-order-with-Big-En.patch
Patch30:            0030-intervals-Convert-byte-order-implicitly.patch
Patch31:            0031-expression-Set-range-expression-len-field.patch
Patch32:            0032-netlink-Introduce-struct-nft_data_linearize-byteorde.patch
Patch33:            0033-netlink-Introduce-struct-nft_data_linearize-sizes.patch
Patch34:            0034-netlink-No-need-to-reference-array-when-passing-as-p.patch
Patch35:            0035-netlink-Make-use-of-nftnl_-expr-set_elem-_set_imm.patch
Patch36:            0036-tests-py-tools-Add-regen_payloads.sh.patch
Patch37:            0037-tests-py-objects.t-must-use-input-not-output.patch
Patch38:            0038-tests-py-Update-payload-records.patch
Patch39:            0039-tests-py-Adjust-payloads-to-changed-userdata-printin.patch
Patch40:            0040-intervals-Fix-for-inconsistent-union-field-use.patch
Patch41:            0041-parser_json-fix-map-set-type-confusion-crash-in-map-.patch
Patch42:            0042-tests-Prepare-exit-codes-for-automake.patch

BuildRequires: autoconf
BuildRequires: automake
BuildRequires: libtool
BuildRequires: make
BuildRequires: gcc
BuildRequires: flex
BuildRequires: bison
BuildRequires: pkgconfig(libmnl) >= 1.0.4
BuildRequires: gmp-devel
BuildRequires: libnftnl-devel >= 1.3.0-3
BuildRequires: systemd
BuildRequires: asciidoc
BuildRequires: pkgconfig(xtables) >= 1.6.1
BuildRequires: jansson-devel
BuildRequires: python3-devel
BuildRequires: readline-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires: libnftnl >= 1.3.0-3

%generate_buildrequires
cd py/
%pyproject_buildrequires

%description
Netfilter Tables userspace utilities.

%package        devel
Summary:        Development library for nftables / libnftables
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       pkgconfig

%description devel
Development tools and static libraries and header files for the libnftables library.

%package -n     python3-nftables
Summary:        Python module providing an interface to libnftables
Requires:       %{name} = %{epoch}:%{version}-%{release}
%{?python_provide:%python_provide python3-nftables}

%description -n python3-nftables
The nftables python module provides an interface to libnftables via ctypes.

%prep
%autosetup -p1
cp -a %{SOURCE6} ./tests/py/
cp -a %{SOURCE7} ./tests/shell/
cp -a %{SOURCE8} ./tests/monitor/run-tests.stderr.expect

%build
autoreconf -fi
rm -Rf autom4te*.cache config.h.in~
%configure --disable-silent-rules --with-xtables --with-json --with-cli=readline
%make_build
cd py/
%pyproject_wheel

%install
%make_install
find $RPM_BUILD_ROOT -name '*.la' -exec rm -f {} ';'

rm -f $RPM_BUILD_ROOT/%{_libdir}/libnftables.a

rm -f $RPM_BUILD_ROOT/%{_datadir}/nftables/*.nft

chmod 644 $RPM_BUILD_ROOT/%{_mandir}/man8/nft*

mkdir -p $RPM_BUILD_ROOT/%{_unitdir}
cp -a %{SOURCE1} $RPM_BUILD_ROOT/%{_unitdir}/

mkdir -p $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig
cp -a %{SOURCE2} $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/

cp %{SOURCE3} %{SOURCE4} %{SOURCE5} \
	$RPM_BUILD_ROOT/%{_sysconfdir}/nftables/

find $RPM_BUILD_ROOT/%{_sysconfdir} \
	\( -type d -exec chmod 0700 {} \; \) , \
	\( -type f -exec chmod 0600 {} \; \)

cd py/
%pyproject_install
%pyproject_save_files nftables

%post
%systemd_post nftables.service
%ldconfig_post

%preun
%systemd_preun nftables.service

%postun
%systemd_postun_with_restart nftables.service
%ldconfig_postun

%files
%license COPYING
%config(noreplace) %{_sysconfdir}/nftables/
%config(noreplace) %{_sysconfdir}/sysconfig/nftables.conf
%{_sbindir}/nft
%{_libdir}/libnftables.so.*
%{_mandir}/man5/libnftables-json.5*
%{_mandir}/man8/nft*
%{_unitdir}/nftables.service
%{_docdir}/nftables/examples/*.nft

%files devel
%{_libdir}/libnftables.so
%{_libdir}/pkgconfig/libnftables.pc
%{_includedir}/nftables/libnftables.h
%{_mandir}/man3/libnftables.3*

%files -n python3-nftables -f %{pyproject_files}
