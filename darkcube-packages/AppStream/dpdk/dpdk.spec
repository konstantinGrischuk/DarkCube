%bcond_with examples
%bcond_without tools

%define ver 25.11
%define rel 2

%define srcname dpdk%(awk -F. '{ if (NF > 2) print "-stable" }' <<<%{version})

%define pyelftoolsver 0.27

Name: dpdk
Version: %{ver}
Release: %{rel}%{?commit0:.%{date}git%{shortcommit0}}%{?dist}
%if 0%{?fedora} || 0%{?rhel} > 8
Epoch: 2
%endif
URL: http://dpdk.org
%if 0%{?commit0:1}
Source: https://dpdk.org/browse/dpdk/snapshot/dpdk-%{commit0}.tar.xz
%else
Source: https://fast.dpdk.org/rel/dpdk-%{ver}.tar.xz
%endif

Source100: dpdk-snapshot.sh

Patch1: 0001-vhost-crypto-fix-TOCTOU-OOB-write-in-finalize-path.patch
Patch2: 0002-vhost-fix-missing-memory-size-validation-before-mmap.patch
Patch3: 0003-vhost-fix-double-fetch-vulnerability-in-control-queu.patch
Patch4: 0004-vhost-fix-out-of-bounds-read-in-control-virtqueue-ha.patch
Patch5: 0005-vhost-fix-log-base-address-mapping-offset.patch
Patch6: 0006-vhost-fix-VDUSE-stale-vring-pointers-after-IOTLB-inv.patch
Patch7: 0007-vhost-fix-header-copy-to-multiple-descriptors.patch
Patch8: 0008-vhost-crypto-catch-incorrect-request-length.patch
Patch9: 0009-vhost-crypto-drop-crypto-session-cache.patch
Patch10: 0010-vhost-crypto-fix-write-back-chains-termination.patch
Patch11: 0011-vhost-check-number-of-queues-for-VDPA.patch
Patch12: 0012-vhost-fix-inflight-descriptor-table-overflow.patch
Patch13: 0013-vhost-fix-indirect-descriptor-table-double-fetch.patch
Patch14: 0014-gso-fix-overflow-when-writing-to-very-small-buffers.patch

Summary: Set of libraries and drivers for fast packet processing

License: BSD-3-Clause AND (BSD-3-Clause OR LGPL-2.1-only) AND (BSD-3-Clause OR GPL-2.0-only) AND MIT

ExclusiveArch: x86_64 aarch64 ppc64le

%define sdkdir  %{_datadir}/%{name}
%define docdir  %{_docdir}/%{name}
%define incdir  %{_includedir}/%{name}
%define pmddir  %{_libdir}/%{name}-pmds

%if 0%{?rhel} && 0%{?rhel} < 9
Conflicts: dpdk-doc < 18.11-2
%endif

BuildRequires: meson
Source1: https://github.com/eliben/pyelftools/archive/refs/tags/v%{pyelftoolsver}.tar.gz#/pyelftools-%{pyelftoolsver}.tar.gz
%if 0%{?rhel} > 8 || 0%{?fedora}
BuildRequires: python3-pyelftools
%endif
BuildRequires: gcc, zlib-devel, numactl-devel, libarchive-devel
BuildRequires: doxygen, python3-sphinx
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
%ifarch aarch64 x86_64
BuildRequires: rdma-core-devel >= 44
%endif

%description
The Data Plane Development Kit is a set of libraries and drivers for
fast packet processing in the user space.

%package devel
Summary: Data Plane Development Kit development files
Requires: %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
%ifarch x86_64
Requires: rdma-core-devel
%endif

%description devel
This package contains the headers and other files needed for developing
applications with the Data Plane Development Kit.

%package doc
Summary: Data Plane Development Kit API documentation
BuildArch: noarch

%description doc
API programming documentation for the Data Plane Development Kit.

%if %{with tools}
%package tools
Summary: Tools for setting up Data Plane Development Kit environment
Requires: %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires: kmod pciutils findutils iproute python3

%description tools
%{summary}
%endif

%if %{with examples}
%package examples
Summary: Data Plane Development Kit example applications
BuildRequires: libvirt-devel

%description examples
Example applications utilizing the Data Plane Development Kit, such
as L2 and L3 forwarding.
%endif

%prep
%if 0%{?rhel} && 0%{?rhel} < 9
%setup -q -a 1 -n %{srcname}-%{?commit0:%{commit0}}%{!?commit0:%{ver}}
%else
%setup -q -n %{srcname}-%{?commit0:%{commit0}}%{!?commit0:%{ver}}
%endif
%autopatch -p1

%build
%if 0%{?rhel} && 0%{?rhel} < 9
export PYTHONPATH=$(pwd)/pyelftools-%{pyelftoolsver}
%endif

ENABLED_APPS=(
    test-pmd
    test-bbdev
)

for app in "${ENABLED_APPS[@]}"; do
    enable_apps="${enable_apps:+$enable_apps,}"$app
done

ENABLED_DRIVERS=(
    bus/pci
    bus/vdev
    mempool/ring
    net/failsafe
    net/i40e
    net/ring
    net/vhost
    net/virtio
    net/tap
)

%ifarch x86_64
ENABLED_DRIVERS+=(
    baseband/acc
    bus/vmbus
    common/nfp
    net/bnxt
    net/ena
    net/enic
    net/iavf
    net/ice
    net/mana
    net/netvsc
    net/nfp
    net/qede
    net/vdev_netvsc
)
%endif

%ifarch aarch64 x86_64
ENABLED_DRIVERS+=(
    bus/auxiliary
    common/mlx5
    net/e1000
    net/ixgbe
    net/mlx5
)
%endif

for driver in "${ENABLED_DRIVERS[@]}"; do
    enable_drivers="${enable_drivers:+$enable_drivers,}"$driver
done

ENABLED_LIBS=(
    bbdev
    bitratestats
    bpf
    cmdline
    cryptodev
    dmadev
    gro
    gso
    hash
    ip_frag
    latencystats
    member
    meter
    metrics
    pcapng
    pdump
    security
    stack
    timer
    vhost
)

for lib in "${ENABLED_LIBS[@]}"; do
    enable_libs="${enable_libs:+$enable_libs,}"$lib
done

ln -s /usr/bin/true mandb
export PATH=$(pwd):$PATH
%meson --includedir=include/dpdk \
       --default-library=shared \
       -Ddeveloper_mode=disabled \
       -Denable_libs="$enable_libs" \
       -Ddrivers_install_subdir=dpdk-pmds \
       -Denable_apps="$enable_apps" \
       -Denable_docs=true \
       -Denable_drivers="$enable_drivers" \
       -Dplatform=generic \
       -Dmax_ethports=32 \
       -Dmax_numa_nodes=8 \
       -Dtests=false

for driver in "${ENABLED_DRIVERS[@]}"; do
	config_token="RTE_$(echo "$driver" | tr [a-z/] [A-Z_])"
	! grep -Fqw "$config_token" */rte_build_config.h || continue
	echo "!!! Could not find $driver in rte_build_config.h, please check dependencies. !!!"
	false
done
for lib in "${ENABLED_LIBS[@]}"; do
	config_token="RTE_LIB_$(echo "$lib" | tr [a-z/] [A-Z_])"
	! grep -Fqw "$config_token" */rte_build_config.h || continue
	echo "!!! Could not find $lib in rte_build_config.h, please check dependencies. !!!"
	false
done
%meson_build

%install
%meson_install

rm -f %{buildroot}%{_libdir}/*.a
rm -f %{buildroot}%{docdir}/html/.buildinfo
rm -f %{buildroot}%{docdir}/html/objects.inv
rm -rf %{buildroot}%{docdir}/html/.doctrees
find %{buildroot}%{_datadir}/man/ -type f -a ! -iname "*rte_*" -exec rm {} \;

%files
%doc README MAINTAINERS
%{_bindir}/dpdk-testpmd
%{_bindir}/dpdk-test-bbdev
%dir %{pmddir}
%{_libdir}/*.so.*
%{pmddir}/*.so.*

%files doc
%exclude %{docdir}/README
%exclude %{docdir}/MAINTAINERS
%{docdir}

%files devel
%{incdir}/
%{sdkdir}/
%if %{with tools}
%exclude %{_bindir}/dpdk-*.py
%endif
%if %{with examples}
%exclude %{sdkdir}/examples/
%endif
%{_libdir}/*.so
%{pmddir}/*.so
%{_libdir}/pkgconfig/libdpdk.pc
%{_libdir}/pkgconfig/libdpdk-libs.pc
%{_datadir}/man
%if %{with examples}
%files examples
%{_bindir}/dpdk-*
%doc %{sdkdir}/examples/
%endif

%if %{with tools}
%files tools
%{_bindir}/dpdk-*.py
%endif
