%global eppic_ver e8844d3793471163ae4a56d8f95897be9e5bd554
%global eppic_shortver %(c=%{eppic_ver}; echo ${c:0:7})
Name: makedumpfile
Version: 1.7.8
Summary: make a small dumpfile of kdump
Release: 2%{?dist}

License: GPL-2.0-only
URL: https://github.com/makedumpfile/makedumpfile
Source0: https://github.com/makedumpfile/makedumpfile/archive/%{version}/%{name}-%{version}.tar.gz
Source1: https://github.com/lucchouina/eppic/archive/%{eppic_ver}/eppic-%{eppic_shortver}.tar.gz
Patch2: 0002-PATCH-v2-1-2-riscv64-Fix-vaddr_to_paddr-for-vmalloc-.patch
Patch3: 0003-PATCH-v2-2-2-riscv64-Fix-huge-page-translation-in-vt.patch
Patch4: 0004-PATCH-Fix-wrong-exclusion-of-compound-tail-pages-on-.patch
Patch5: 0005-PATCH-Fix-error-and-simplify-eppic_scripts-proc_name.patch
Patch6: 0006-PATCH-v6-01-10-Reserve-sections-for-makedumpfile-and.patch
Patch7: 0007-PATCH-v6-02-10-Implement-kernel-kallsyms-resolving.patch
Patch8: 0008-PATCH-v6-03-10-Implement-kernel-btf-resolving.patch
Patch9: 0009-PATCH-v6-04-10-Implement-kernel-module-s-kallsyms-re.patch
Patch10: 0010-PATCH-v6-05-10-Implement-kernel-module-s-btf-resolvi.patch
Patch11: 0011-PATCH-v6-06-10-Add-makedumpfile-extensions-support.patch
Patch12: 0012-PATCH-v6-07-10-Add-sample-extension-as-an-example-re.patch
Patch13: 0013-PATCH-v6-08-10-Add-erase_sample-extension-as-an-data.patch
Patch14: 0014-PATCH-v6-09-10-Doc-Add-extension-option-to-makedumpf.patch
Patch15: 0015-PATCH-arm64-Add-5-level-page-table-support-for-4K-pa.patch
Patch16: 0016-PATCH-Avoid-glibc-lazy-unwind-machinery-in-parallel-.patch
Patch17: 0017-PATCH-1-6-Ensure-page_desc-does-not-exceed-page_size.patch
Patch18: 0018-PATCH-2-6-Add-an-out-of-bounds-check-for-si-block_ta.patch
Patch19: 0019-PATCH-3-6-Prevent-a-multiply-overflow-in-cache_init.patch
Patch20: 0020-PATCH-4-6-Add-an-out-of-bounds-check-for-info-valid_.patch
Patch21: 0021-PATCH-5-6-Ensure-get_smram_cpu_state-does-not-read-b.patch
Patch22: 0022-PATCH-6-6-Ensure-e_phentsize-does-not-exceed-buf-siz.patch

Conflicts: kexec-tools < 2.0.28-5
BuildRequires: make
BuildRequires: gcc
BuildRequires: zlib-devel
BuildRequires: elfutils-devel
BuildRequires: glib2-devel
BuildRequires: bzip2-devel
BuildRequires: ncurses-devel
BuildRequires: bison
BuildRequires: flex
BuildRequires: lzo-devel
BuildRequires: snappy-devel
BuildRequires: libzstd-devel
BuildRequires: pkgconfig
BuildRequires: intltool
BuildRequires: gettext
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%description
makedumpfile is a tool to compress and filter out unneeded data from kernel
dumps to reduce its file size. It is typically used with the kdump mechanism.

%prep
%autosetup -p1
tar -z -x -v -f %{SOURCE1}
sed -r -i 's|/usr/sbin|%_sbindir|g' Makefile

%build
%make_build LINKTYPE=dynamic USELZO=on USESNAPPY=on USEZSTD=on
%make_build -C eppic-%{eppic_ver}/libeppic
%make_build LDFLAGS="$LDFLAGS -Ieppic-%{eppic_ver}/libeppic -Leppic-%{eppic_ver}/libeppic" eppic_makedumpfile.so

%install
%make_install
install -m 644 -D makedumpfile.conf %{buildroot}/%{_sysconfdir}/makedumpfile.conf.sample
rm %{buildroot}/%{_sbindir}/makedumpfile-R.pl

install -m 755 -D eppic_makedumpfile.so %{buildroot}/%{_libdir}/eppic_makedumpfile.so

%files
%{_sbindir}/makedumpfile
%{_mandir}/man5/makedumpfile.conf.5*
%{_mandir}/man8/makedumpfile.8*
%{_sysconfdir}/makedumpfile.conf.sample
%{_libdir}/eppic_makedumpfile.so
%{_datadir}/makedumpfile/
%license COPYING

%changelog
* Mon Aug 24 2026 Tao Liu <ltao@rehdat.com> - 1.7.8-2
- Update to upstream commit 755160b42784

* Mon Nov 03 2025 Lichen Liu <lichliu@rehdat.com> - 1.7.8-1
- Update to upstream 1.7.8

* Mon Jul 21 2025 Tao Liu <ltao@redhat.com> - 1.7.7-2
- Fix a data race in multi-threading mode (--num-threads=N)

* Thu Apr 24 2025 Lichen Liu <lichliu@redhat.com> - 1.7.7-1
- Update to upstream 1.7.7

* Wed Jan 15 2025 Lichen Liu <lichliu@redhat.com> - 1.7.6-4
- Resolves: RHEL-73979

* Thu Jan 09 2025 Lichen Liu <lichliu@redhat.com> - 1.7.6-3
- Add support for kernel 6.12.0

* Tue Oct 29 2024 Troy Dawson <tdawson@redhat.com> - 1.7.6-2
- Bump release for October 2024 mass rebuild:
  Resolves: RHEL-64018

* Wed Oct 23 2024 Lichen Liu <lichliu@redhat.com> - 1.7.6-1
- Update to upstream 1.7.6
- Support for kernels up to v6.11 (x86_64)

* Fri Jul 26 2024 Lichen Liu <lichliu@redhat.com> - 1.7.5-12
- Resolves: RHEL-41117

* Fri Jun 21 2024 Lianbo Jiang <lijiang@redhat.com> - 1.7.5-11
- Fix failure of hugetlb pages exclusion on Linux 6.9 and later
- Fix wrong exclusion of Slab pages on Linux 6.10-rc1 and later

* Thu Nov 23 2023 Coiby Xu <coxu@redhat.com> - 1.7.5-1
- split from kexec-tools
