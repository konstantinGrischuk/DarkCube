%global libfdt_version 1.6.0
%global libseccomp_version 2.4.0
%global libusbx_version 1.0.23
%global meson_version 0.61.3
%global usbredir_version 0.7.1
%global ipxe_version 20200823-5.git4bd064de

%ifnarch x86_64
    %global _lto_cflags %%{nil}
%endif

%global have_usbredir 1
%global have_opengl   1
%global have_fdt      1
%global have_modules_load 0
%global have_memlock_limits 0
%global have_block_rbd 1
%global enable_werror 1
%global have_clang 1
%global have_safe_stack 0

%global have_spice    0
%if 0%{?darkcube}
%global have_spice    1
%ifnarch x86_64 aarch64
%global have_spice    0
%endif
%endif

%if %{have_clang}
%global toolchain clang
%ifarch x86_64
%global have_safe_stack 1
%endif
%else
%global toolchain gcc
%global cc_suffix .gcc
%endif

%if 0%{?rcver:1}
%global rcrel .%{rcver}
%global rcstr -%{rcver}
%endif

%global have_pmem 0
%global have_librdma 0

%global have_numactl 1
%ifarch s390x
    %global have_numactl 0
%endif

%global tools_only 0
%if 0%{?darkcube} < 10
%ifarch %{power64}
    %global tools_only 1
%endif
%endif

%ifnarch x86_64 aarch64
    %global have_usbredir 0
%endif

%global modprobe_kvm_conf %{_sourcedir}/kvm.conf
%ifarch s390x
    %global modprobe_kvm_conf %{_sourcedir}/kvm-s390x.conf
%endif
%ifarch x86_64
    %global modprobe_kvm_conf %{_sourcedir}/kvm-x86.conf
%endif

%ifarch x86_64
    %global kvm_target    x86_64
%else
    %global have_opengl  0
%endif
%ifarch %{power64}
    %global kvm_target    ppc64
    %global have_memlock_limits 1
%endif
%ifarch s390x
    %global kvm_target    s390x
    %global have_modules_load 1
%endif
%ifarch aarch64
    %global kvm_target    aarch64
%endif
%ifarch riscv64
    %global kvm_target    riscv64
%endif

%global target_list %{kvm_target}-softmmu
%global block_drivers_rw_list qcow2,raw,file,host_device,nbd,iscsi,rbd,blkdebug,luks,null-co,nvme,copy-on-read,throttle,compress,virtio-blk-vhost-vdpa,virtio-blk-vfio-pci,virtio-blk-vhost-user,io_uring,nvme-io_uring
%global block_drivers_ro_list vdi,vmdk,vhdx,vpc,https
%define qemudocdir %{_docdir}/%{name}
%global firmwaredirs "%{_datadir}/qemu-firmware:%{_datadir}/ipxe/qemu:%{_datadir}/seavgabios:%{_datadir}/seabios"

%global requires_all_modules                                     \
%if %{have_spice}                                                \
Requires: %{name}-ui-spice = %{epoch}:%{version}-%{release}      \
%endif                                                           \
%if %{have_opengl}                                               \
Requires: %{name}-ui-opengl = %{epoch}:%{version}-%{release}     \
Requires: %{name}-ui-egl-headless = %{epoch}:%{version}-%{release}     \
%endif                                                           \
Requires: %{name}-device-display-virtio-gpu = %{epoch}:%{version}-%{release}   \
%ifarch s390x                                                    \
Requires: %{name}-device-display-virtio-gpu-ccw = %{epoch}:%{version}-%{release}   \
%else                                                            \
Requires: %{name}-device-display-virtio-gpu-pci = %{epoch}:%{version}-%{release}   \
%endif                                                           \
%ifarch x86_64 %{power64}                                        \
Requires: %{name}-device-display-virtio-vga = %{epoch}:%{version}-%{release}   \
%endif                                                           \
Requires: %{name}-device-usb-host = %{epoch}:%{version}-%{release}   \
%if %{have_usbredir}                                             \
Requires: %{name}-device-usb-redirect = %{epoch}:%{version}-%{release}   \
%endif                                                           \
Requires: %{name}-block-blkio = %{epoch}:%{version}-%{release}   \
%if %{have_block_rbd} \
Requires: %{name}-block-rbd = %{epoch}:%{version}-%{release}     \
%endif \
Requires: %{name}-audio-pa = %{epoch}:%{version}-%{release}

%global obsoletes_some_modules                                  \
%if !%{have_spice}                                                \
Obsoletes: %{name}-ui-spice <= %{epoch}:%{version}                       \
%endif                                                            \
Obsoletes: %{name}-block-gluster <= %{epoch}:%{version}                  \
Obsoletes: %{name}-block-iscsi <= %{epoch}:%{version}                    \
Obsoletes: %{name}-block-ssh <= %{epoch}:%{version}                    \

Summary: QEMU is a machine emulator and virtualizer
Name: qemu-kvm
Version: 10.1.0
Release: 28%{?rcrel}%{?dist}%{?cc_suffix}
Epoch: 18
License: GPL-2.0-only AND GPL-2.0-or-later AND CC-BY-3.0
URL: http://www.qemu.org/
ExclusiveArch: x86_64 %{power64} aarch64 s390x riscv64

Source0: http://wiki.qemu.org/download/qemu-%{version}%{?rcstr}.tar.xz

Source10: qemu-guest-agent.service
Source11: 99-qemu-guest-agent.rules
Source12: bridge.conf
Source13: qemu-ga.sysconfig
Source21: modules-load.conf
Source26: vhost.conf
Source27: kvm.conf
Source28: 95-kvm-memlock.conf
Source30: kvm-s390x.conf
Source31: kvm-x86.conf
Source36: README.tests
Source40: IORT
Source41: IORT.its_off
Source42: IORT.smmuv3-dev
Source43: IORT.smmuv3-legacy

Patch0004: 0004-Initial-darkcube-build.patch
Patch0005: 0005-Enable-disable-devices-for-darkcube.patch
Patch0006: 0006-Machine-type-related-general-changes.patch
Patch0007: 0007-meson-temporarily-disable-Wunused-function.patch
Patch0008: 0008-Remove-upstream-machine-types-for-aarch64-s390x-and-.patch
Patch0009: 0009-Adapt-versioned-machine-type-macros-for-darkcube.patch
Patch0010: 0010-Increase-deletion-schedule-to-4-releases.patch
Patch0011: 0011-Add-downstream-aarch64-versioned-virt-machine-types.patch
Patch0012: 0012-Add-downstream-s390x-versioned-s390-ccw-virtio-machi.patch
Patch0013: 0013-Add-downstream-x86_64-versioned-pc-q35-machine-types.patch
Patch0014: 0014-Disable-virtio-net-pci-romfile-loading-on-riscv64.patch
Patch0015: 0015-Revert-meson-temporarily-disable-Wunused-function.patch
Patch0016: 0016-Enable-make-check.patch
Patch0017: 0017-vfio-cap-number-of-devices-that-can-be-assigned.patch
Patch0018: 0018-Add-support-statement-to-help-output.patch
Patch0019: 0019-Use-qemu-kvm-in-documentation-instead-of-qemu-system.patch
Patch0020: 0020-qcow2-Deprecation-warning-when-opening-v2-images-rw.patch
Patch0021: 0021-file-posix-Define-DM_MPATH_PROBE_PATHS.patch
Patch22: kvm-e1000e-Prevent-crash-from-legacy-interrupt-firing-af.patch
Patch23: kvm-arm-kvm-report-registers-we-failed-to-set.patch
Patch24: kvm-pcie_sriov-make-pcie_sriov_pf_exit-safe-on-non-SR-IO.patch
Patch25: kvm-target-i386-add-compatibility-property-for-arch_capa.patch
Patch26: kvm-target-i386-add-compatibility-property-for-pdcm-feat.patch
Patch27: kvm-qapi-machine-s390x-add-QAPI-event-SCLP_CPI_INFO_AVAI.patch
Patch28: kvm-tests-functional-add-tests-for-SCLP-event-CPI.patch
Patch29: kvm-darkcube-Add-new-darkcube9.8.0-and-darkcube10.2.0-machine-type.patch
Patch30: kvm-vfio-rename-field-to-num_initial_regions.patch
Patch31: kvm-vfio-only-check-region-info-cache-for-initial-region.patch
Patch32: kvm-arm-create-new-darkcube-10.2-specific-virt-machine-type.patch
Patch33: kvm-arm-create-new-darkcube-9.8-specific-virt-machine-type.patch
Patch34: kvm-x86-create-new-darkcube-10.2-specific-pc-q35-machine-typ.patch
Patch35: kvm-x86-create-new-darkcube-9.8-specific-pc-q35-machine-type.patch
Patch36: kvm-rh-enable-CONFIG_USB_STORAGE_BOT.patch
Patch37: kvm-io-move-websock-resource-release-to-close-method.patch
Patch38: kvm-io-fix-use-after-free-in-websocket-handshake-code.patch
Patch39: kvm-vfio-Disable-VFIO-migration-with-MultiFD-support.patch
Patch40: kvm-hw-arm-virt-Use-ACPI-PCI-hotplug-by-default-from-10..patch
Patch41: kvm-hw-arm-smmu-common-Check-SMMU-has-PCIe-Root-Complex-.patch
Patch42: kvm-hw-arm-virt-acpi-build-Re-arrange-SMMUv3-IORT-build.patch
Patch43: kvm-hw-arm-virt-acpi-build-Update-IORT-for-multiple-smmu.patch
Patch44: kvm-hw-arm-virt-Factor-out-common-SMMUV3-dt-bindings-cod.patch
Patch45: kvm-hw-arm-virt-Add-an-SMMU_IO_LEN-macro.patch
Patch46: kvm-hw-pci-Introduce-pci_setup_iommu_per_bus-for-per-bus.patch
Patch47: kvm-hw-arm-virt-Allow-user-creatable-SMMUv3-dev-instanti.patch
Patch48: kvm-qemu-options.hx-Document-the-arm-smmuv3-device.patch
Patch49: kvm-bios-tables-test-Allow-for-smmuv3-test-data.patch
Patch50: kvm-qtest-bios-tables-test-Add-tests-for-legacy-smmuv3-a.patch
Patch51: kvm-qtest-bios-tables-test-Update-tables-for-smmuv3-test.patch
Patch52: kvm-qtest-Do-not-run-bios-tables-test-on-aarch64.patch
Patch53: kvm-ram-block-attributes-fix-interaction-with-hugetlb-me.patch
Patch54: kvm-ram-block-attributes-Unify-the-retrieval-of-the-bloc.patch
Patch55: kvm-hw-s390x-Fix-a-possible-crash-with-passed-through-vi.patch
Patch56: kvm-Fix-the-typo-of-vfio-pci-device-s-enable-migration-o.patch
Patch57: kvm-pcie_sriov-Fix-broken-MMIO-accesses-from-SR-IOV-VFs.patch
Patch58: kvm-arm-fix-oob-access-in-compat-handling.patch
Patch59: kvm-block-backend-Fix-race-when-resuming-queued-requests.patch
Patch60: kvm-file-posix-Handle-suspended-dm-multipath-better-for-.patch
Patch61: kvm-accel-Add-Meson-and-config-support-for-MSHV-accelera.patch
Patch62: kvm-target-i386-emulate-Allow-instruction-decoding-from-.patch
Patch63: kvm-target-i386-mshv-Add-x86-decoder-emu-implementation.patch
Patch64: kvm-hw-intc-Generalize-APIC-helper-names-from-kvm_-to-ac.patch
Patch65: kvm-include-hw-hyperv-Add-MSHV-ABI-header-definitions.patch
Patch66: kvm-linux-headers-linux-Add-mshv.h-headers.patch
Patch67: kvm-accel-mshv-Add-accelerator-skeleton.patch
Patch68: kvm-accel-mshv-Register-memory-region-listeners.patch
Patch69: kvm-accel-mshv-Initialize-VM-partition.patch
Patch70: kvm-treewide-rename-qemu_wait_io_event-qemu_wait_io_even.patch
Patch71: kvm-accel-mshv-Add-vCPU-creation-and-execution-loop.patch
Patch72: kvm-accel-mshv-Add-vCPU-signal-handling.patch
Patch73: kvm-target-i386-mshv-Add-CPU-create-and-remove-logic.patch
Patch74: kvm-target-i386-mshv-Implement-mshv_store_regs.patch
Patch75: kvm-target-i386-mshv-Implement-mshv_get_standard_regs.patch
Patch76: kvm-target-i386-mshv-Implement-mshv_get_special_regs.patch
Patch77: kvm-target-i386-mshv-Implement-mshv_arch_put_registers.patch
Patch78: kvm-target-i386-mshv-Set-local-interrupt-controller-stat.patch
Patch79: kvm-target-i386-mshv-Register-CPUID-entries-with-MSHV.patch
Patch80: kvm-target-i386-mshv-Register-MSRs-with-MSHV.patch
Patch81: kvm-target-i386-mshv-Integrate-x86-instruction-decoder-e.patch
Patch82: kvm-target-i386-mshv-Write-MSRs-to-the-hypervisor.patch
Patch83: kvm-target-i386-mshv-Implement-mshv_vcpu_run.patch
Patch84: kvm-accel-mshv-Handle-overlapping-mem-mappings.patch
Patch85: kvm-qapi-accel-Allow-to-query-mshv-capabilities.patch
Patch86: kvm-target-i386-mshv-Use-preallocated-page-for-hvcall.patch
Patch87: kvm-docs-Add-mshv-to-documentation.patch
Patch88: kvm-MAINTAINERS-Add-maintainers-for-mshv-accelerator.patch
Patch89: kvm-accel-mshv-initialize-thread-name.patch
Patch90: kvm-accel-mshv-use-return-value-of-handle_pio_str_read.patch
Patch91: kvm-monitor-generalize-query-mshv-info-mshv-to-query-acc.patch
Patch92: kvm-block-Improve-comments-in-BlockLimits.patch
Patch93: kvm-block-Expose-block-limits-for-images-in-QMP.patch
Patch94: kvm-qemu-img-info-Optionally-show-block-limits.patch
Patch95: kvm-qemu-img-info-Add-cache-mode-option.patch
Patch96: kvm-rh-configs-enable-CONFIG_TDX-for-x86_64.patch
Patch97: kvm-block-Fix-BDS-use-after-free-during-shutdown.patch
Patch98: kvm-fix-pc_darkcube_10_2_compat_len.patch
Patch99: kvm-q35-increase-default-tseg-size.patch
Patch100: kvm-hw-intc-ioapic-Fix-ACCEL_KERNEL_GSI_IRQFD_POSSIBLE-t.patch
Patch101: kvm-darkcube-allow-5-level-paging-for-TDX-VMs.patch
Patch102: kvm-rbd-Run-co-BH-CB-in-the-coroutine-s-AioContext.patch
Patch103: kvm-curl-Fix-coroutine-waking.patch
Patch104: kvm-block-io-Take-reqs_lock-for-tracked_requests.patch
Patch105: kvm-qcow2-Re-initialize-lock-in-invalidate_cache.patch
Patch106: kvm-qcow2-Fix-cache_clean_timer.patch
Patch107: kvm-net-bundle-all-offloads-in-a-single-struct.patch
Patch108: kvm-linux-headers-deal-with-counted_by-annotation.patch
Patch109: kvm-linux-headers-Update-to-Linux-v6.17-rc1.patch
Patch110: kvm-virtio-introduce-extended-features-type.patch
Patch111: kvm-virtio-serialize-extended-features-state.patch
Patch112: kvm-virtio-add-support-for-negotiating-extended-features.patch
Patch113: kvm-virtio-pci-implement-support-for-extended-features.patch
Patch114: kvm-vhost-add-support-for-negotiating-extended-features.patch
Patch115: kvm-qmp-update-virtio-features-map-to-support-extended-f.patch
Patch116: kvm-vhost-backend-implement-extended-features-support.patch
Patch117: kvm-vhost-net-implement-extended-features-support.patch
Patch118: kvm-virtio-net-implement-extended-features-support.patch
Patch119: kvm-net-implement-tunnel-probing.patch
Patch120: kvm-net-implement-UDP-tunnel-features-offloading.patch
Patch121: kvm-vhost-user-make-vhost_set_vring_file-synchronous.patch
Patch122: kvm-scsi-generalize-scsi_SG_IO_FROM_DEV-to-scsi_SG_IO.patch
Patch123: kvm-scsi-add-error-reporting-to-scsi_SG_IO.patch
Patch124: kvm-scsi-track-SCSI-reservation-state-for-live-migration.patch
Patch125: kvm-scsi-save-load-SCSI-reservation-state.patch
Patch126: kvm-docs-add-SCSI-migrate-pr-documentation.patch
Patch127: kvm-Revert-hw-arm-virt-Use-ACPI-PCI-hotplug-by-default-f.patch
Patch128: kvm-hw-uefi-add-variable-digest-to-vmstate.patch
Patch129: kvm-block-Never-drop-BLOCK_IO_ERROR-with-action-stop-for.patch
Patch130: kvm-mirror-Fix-missed-dirty-bitmap-writes-during-startup.patch
Patch131: kvm-linux-aio-Put-all-parameters-into-qemu_laiocb.patch
Patch132: kvm-linux-aio-Resubmit-tails-of-short-reads-writes.patch
Patch133: kvm-block-io_uring-avoid-potentially-getting-stuck-after.patch
Patch134: kvm-io-uring-Resubmit-tails-of-short-writes.patch
Patch135: kvm-block-enable-stats-intervals-for-storage-devices.patch
Patch136: kvm-qdev-Free-property-array-on-release.patch
Patch137: kvm-scsi-Don-t-consider-LOGICAL-UNIT-NOT-SUPPORTED-guest.patch
Patch138: kvm-hw-tpm-Factor-tpm_ppi_enabled-out.patch
Patch139: kvm-hw-tpm-Add-TPMIfClass-ppi_enabled-field.patch
Patch140: kvm-hw-tpm-Remove-CRBState-ppi_enabled-field.patch
Patch141: kvm-hw-tpm-Propagate-ppi_enabled-to-tpm_tis_reset-and-re.patch
Patch142: kvm-hw-tpm-Simplify-tpm_ppi_enabled.patch
Patch143: kvm-docs-specs-tpm-document-PPI-support-on-ARM64-virt.patch
Patch144: kvm-hw-acpi-tpm-parameterize-PPI-base-address-in-tpm_bui.patch
Patch145: kvm-hw-tpm-add-PPI-support-to-tpm-tis-device-for-ARM64-v.patch
Patch146: kvm-vmstate-Introduce-VMSTATE_VARRAY_INT32_ALLOC.patch
Patch147: kvm-target-arm-Move-compare_u64-to-helper.c.patch
Patch148: kvm-target-arm-Convert-init_cpreg_list-to-g_hash_table_f.patch
Patch149: kvm-target-arm-machine-Use-VMSTATE_VARRAY_INT32_ALLOC-fo.patch
Patch150: kvm-target-arm-kvm-Export-kvm_print_register_name.patch
Patch151: kvm-target-arm-kvm-Tweak-print_register_name-for-arm64-s.patch
Patch152: kvm-target-arm-machine-Trace-cpreg-names-which-do-not-ma.patch
Patch153: kvm-target-arm-machine-Trace-all-register-mismatches.patch
Patch154: kvm-target-arm-machine-Fix-detection-of-unknown-incoming.patch
Patch155: kvm-target-arm-cpu-Introduce-the-infrastructure-for-cpre.patch
Patch156: kvm-target-arm-machine-Handle-ToleranceNotOnBothEnds-mig.patch
Patch157: kvm-target-arm-machine-Handle-ToleranceOnlySrcTestValue-.patch
Patch158: kvm-target-arm-cpu64-Mitigate-migration-failures-due-to-.patch
Patch159: kvm-target-arm-cpu64-Define-cpreg-migration-tolerance-fo.patch
Patch160: kvm-target-arm-helper-Define-cpreg-migration-tolerance-f.patch
Patch161: kvm-Revert-target-arm-Reinstate-bogus-AArch32-DBGDTRTX-r.patch
Patch162: kvm-hw-pci-host-gpex-acpi-Fix-_DSM-function-0-support-re.patch
Patch163: kvm-vfio-scsi-ui-Error-check-qio_channel_socket_connect_.patch
Patch164: kvm-vfio-igd-Enable-quirks-when-IGD-is-not-the-primary-d.patch
Patch165: kvm-vfio-Remove-vfio-amd-xgbe-device.patch
Patch166: kvm-vfio-Remove-vfio-calxeda-xgmac-device.patch
Patch167: kvm-hw-arm-virt-Include-system-system.h.patch
Patch168: kvm-vfio-Remove-vfio-platform.patch
Patch169: kvm-vfio-Move-vfio-region.h-under-hw-vfio.patch
Patch170: kvm-vfio-container-set-error-on-cpr-failure.patch
Patch171: kvm-vfio-Report-an-error-when-the-dma_max_mappings-limit.patch
Patch172: kvm-hw-vfio-user-add-x-pci-class-code.patch
Patch173: kvm-vfio-Introduce-helper-vfio_pci_from_vfio_device.patch
Patch174: kvm-vfio-vfio-container-base.h-update-VFIOContainerBase-.patch
Patch175: kvm-vfio-vfio-container.h-update-VFIOContainer-declarati.patch
Patch176: kvm-hw-vfio-cpr-legacy.c-use-QOM-casts-where-appropriate.patch
Patch177: kvm-hw-vfio-container.c-use-QOM-casts-where-appropriate.patch
Patch178: kvm-vfio-spapr.c-use-QOM-casts-where-appropriate.patch
Patch179: kvm-vfio-vfio-container.h-rename-VFIOContainer-bcontaine.patch
Patch180: kvm-vfio-user-container.h-update-VFIOUserContainer-decla.patch
Patch181: kvm-vfio-container.c-use-QOM-casts-where-appropriate.patch
Patch182: kvm-vfio-user-container.h-rename-VFIOUserContainer-bcont.patch
Patch183: kvm-vfio-user-pci.c-update-VFIOUserPCIDevice-declaration.patch
Patch184: kvm-vfio-user-pci.c-use-QOM-casts-where-appropriate.patch
Patch185: kvm-vfio-user-pci.c-rename-VFIOUserPCIDevice-device-fiel.patch
Patch186: kvm-vfio-pci.h-update-VFIOPCIDevice-declaration.patch
Patch187: kvm-vfio-pci.c-use-QOM-casts-where-appropriate.patch
Patch188: kvm-vfio-pci-quirks.c-use-QOM-casts-where-appropriate.patch
Patch189: kvm-vfio-cpr.c-use-QOM-casts-where-appropriate.patch
Patch190: kvm-vfio-igd.c-use-QOM-casts-where-appropriate.patch
Patch191: kvm-vfio-user-pci.c-use-QOM-casts-where-appropriate2.patch
Patch192: kvm-vfio-pci.h-rename-VFIOPCIDevice-pdev-field-to-parent.patch
Patch193: kvm-treewide-handle-result-of-qio_channel_set_blocking.patch
Patch194: kvm-vfio-pci-Do-not-unparent-in-instance_finalize.patch
Patch195: kvm-vfio-Do-not-unparent-in-instance_finalize.patch
Patch196: kvm-include-hw-vfio-vfio-container.h-rename-VFIOContaine.patch
Patch197: kvm-include-hw-vfio-vfio-container-base.h-rename-VFIOCon.patch
Patch198: kvm-include-hw-vfio-vfio-container.h-rename-file-to-vfio.patch
Patch199: kvm-include-hw-vfio-vfio-container-base.h-rename-file-to.patch
Patch200: kvm-hw-vfio-container.c-rename-file-to-container-legacy..patch
Patch201: kvm-hw-vfio-container-base.c-rename-file-to-container.c.patch
Patch202: kvm-vfio-iommufd.c-use-QOM-casts-where-appropriate.patch
Patch203: kvm-vfio-cpr-iommufd.c-use-QOM-casts-where-appropriate.patch
Patch204: kvm-vfio-vfio-iommufd.h-rename-VFIOContainer-bcontainer-.patch
Patch205: kvm-vfio-spapr.c-use-QOM-casts-where-appropriate2.patch
Patch206: kvm-vfio-spapr.c-rename-VFIOContainer-bcontainer-field-t.patch
Patch207: kvm-vfio-pci.c-rename-vfio_instance_init-to-vfio_pci_ini.patch
Patch208: kvm-vfio-pci.c-rename-vfio_instance_finalize-to-vfio_pci.patch
Patch209: kvm-vfio-pci.c-rename-vfio_pci_dev_class_init-to-vfio_pc.patch
Patch210: kvm-vfio-pci.c-rename-vfio_pci_dev_info-to-vfio_pci_info.patch
Patch211: kvm-s390x-s390-pci-vfio.c-use-QOM-casts-where-appropriat.patch
Patch212: kvm-hw-vfio-types.h-rename-TYPE_VFIO_PCI_BASE-to-TYPE_VF.patch
Patch213: kvm-vfio-pci.c-rename-vfio_pci_base_dev_class_init-to-vf.patch
Patch214: kvm-vfio-pci.c-rename-vfio_pci_base_dev_info-to-vfio_pci.patch
Patch215: kvm-vfio-pci.c-rename-vfio_pci_dev_properties-to-vfio_pc.patch
Patch216: kvm-vfio-pci.c-rename-vfio_pci_dev_nohotplug_properties-.patch
Patch217: kvm-vfio-pci.c-rename-vfio_pci_nohotplug_dev_class_init-.patch
Patch218: kvm-vfio-pci.c-rename-vfio_pci_nohotplug_dev_info-to-vfi.patch
Patch219: kvm-vfio-user-pci.c-rename-vfio_user_pci_dev_class_init-.patch
Patch220: kvm-vfio-user-pci.c-rename-vfio_user_pci_dev_properties-.patch
Patch221: kvm-vfio-user-pci.c-rename-vfio_user_instance_init-to-vf.patch
Patch222: kvm-vfio-user-pci.c-rename-vfio_user_instance_finalize-t.patch
Patch223: kvm-vfio-user-pci.c-rename-vfio_user_pci_dev_info-to-vfi.patch
Patch224: kvm-include-hw-vfio-vfio-device.h-fix-include-header-gua.patch
Patch225: kvm-vfio-Remove-workaround-for-kernel-DMA-unmap-overflow.patch
Patch226: kvm-system-iommufd-Use-uint64_t-type-for-IOVA-mapping-si.patch
Patch227: kvm-hw-vfio-Reorder-vfio_container_query_dirty_bitmap-tr.patch
Patch228: kvm-hw-vfio-Avoid-ram_addr_t-in-vfio_container_query_dir.patch
Patch229: kvm-hw-vfio-Use-uint64_t-for-IOVA-mapping-size-in-vfio_c.patch
Patch230: kvm-migration-push-Error-errp-into-vmstate_subsection_lo.patch
Patch231: kvm-migration-push-Error-errp-into-vmstate_load_state.patch
Patch232: kvm-migration-Remove-error-variant-of-vmstate_save_state.patch
Patch233: kvm-migration-multi-mode-notifier.patch
Patch234: kvm-migration-add-cpr_walk_fd.patch
Patch235: kvm-oslib-qemu_clear_cloexec.patch
Patch236: kvm-migration-cpr-exec-command-parameter.patch
Patch237: kvm-migration-cpr-exec-save-and-load.patch
Patch238: kvm-migration-cpr-exec-mode.patch
Patch239: kvm-migration-cpr-exec-docs.patch
Patch240: kvm-vfio-cpr-exec-mode.patch
Patch241: kvm-hw-vfio-listener-Include-missing-exec-target_page.h-.patch
Patch242: kvm-hw-Remove-unnecessary-system-ram_addr.h-header.patch
Patch243: kvm-vfio-container-Remap-only-populated-parts-in-a-secti.patch
Patch244: kvm-vfio-cpr-legacy-drop-an-erroneous-assert.patch
Patch245: kvm-vfio-iommufd-Set-cpr.ioas_id-on-source-side-for-CPR-.patch
Patch246: kvm-vfio-iommufd-Restore-vbasedev-s-reference-to-hwpt-af.patch
Patch247: kvm-vfio-container-Support-unmap-all-in-one-ioctl.patch
Patch248: kvm-vfio-iommufd-Support-unmap-all-in-one-ioctl.patch
Patch249: kvm-vfio-listener-Add-an-assertion-for-unmap_all.patch
Patch250: kvm-vfio-Clean-up-includes.patch
Patch251: kvm-migration-set-correct-list-pointer-when-removing-not.patch
Patch252: kvm-vfio-user-simplify-vfio_user_process.patch
Patch253: kvm-vfio-user-clarify-partial-message-handling.patch
Patch254: kvm-vfio-user-refactor-out-header-handling.patch
Patch255: kvm-vfio-user-simplify-vfio_user_recv_one.patch
Patch256: kvm-vfio-user-recycle-msg-on-failure.patch
Patch257: kvm-include-hw-hyperv-Remove-unused-struct-mshv_vp_regis.patch
Patch258: kvm-linux-headers-Update-to-Linux-v6.18-rc3.patch
Patch259: kvm-linux-headers-Update-to-Linux-v6.19-rc1.patch
Patch260: kvm-hw-vfio-Add-helper-to-retrieve-device-feature.patch
Patch261: kvm-hw-vfio-region-Create-dmabuf-for-PCI-BAR-per-region.patch
Patch262: kvm-accel-mshv-Remove-remap-overlapping-mappings-code.patch
Patch263: kvm-accel-mshv-implement-cpu_thread_is_idle-hook.patch
Patch264: kvm-scsi-adjust-error_prepend-formatting.patch
Patch265: kvm-scsi-always-send-valid-PREEMPT-TYPE-field.patch
Patch266: kvm-scsi-register-again-after-PREEMPT-without-reservatio.patch
Patch267: kvm-hw-tpm-tpm_tis_sysbus-defer-resource-allocation-to-r.patch
Patch268: kvm-vfio-container-Restrict-dma_map_file-to-shared-RAM-o.patch
Patch269: kvm-scsi-change-buf_size-to-unsigned-int-in-scsi_SG_IO.patch
Patch270: kvm-scsi-handle-reservation-changes-across-migration.patch
Patch271: kvm-hw-vfio-sort-and-validate-sparse-mmap-regions-by-off.patch
Patch272: kvm-vfio-Add-Error-parameter-to-vfio_region_setup.patch
Patch273: kvm-hw-vfio-align-mmap-to-power-of-2-of-region-size-for-.patch
Patch274: kvm-virtio-blk-add-missing-VIRTIO_BLK_T_SCSI_CMD-size-ch.patch
Patch275: kvm-blkdebug-Add-delay-ns-option.patch
Patch276: kvm-block-Add-blk_co_start-end_request-and-BDRV_REQ_NO_Q.patch
Patch277: kvm-block-Add-flags-parameter-to-blk_-_pdiscard.patch
Patch278: kvm-ide-Minimal-fix-for-deadlock-between-TRIM-and-drain.patch
Patch279: kvm-ide-Clean-up-ide_trim_co_entry-to-be-idiomatic-corou.patch
Patch280: kvm-ide-test-Factor-out-wait_dma_completion.patch
Patch281: kvm-ide-test-Test-reset-during-TRIM.patch
Patch282: kvm-block-graph-lock-fix-missed-wakeup-in-bdrv_graph_co_.patch
Patch283: kvm-block-curl-fix-curl-internal-handles-handling.patch
Patch284: kvm-block-curl.c-Use-explicit-long-constants-in-curl_eas.patch
Patch285: kvm-block-curl.c-Fix-CURLOPT_VERBOSE-parameter-type.patch
Patch286: kvm-block-curl-fix-concurrent-completion-handling.patch
Patch287: kvm-block-curl-free-s-password-in-cleanup-paths.patch
Patch288: kvm-nvme-Kick-and-check-completions-in-BDS-context.patch
Patch289: kvm-nvme-Note-in-which-AioContext-some-functions-run.patch
Patch290: kvm-block-remove-detached-header-option-from-opts-after-.patch
Patch291: kvm-block-fix-luks-amend-when-run-in-coroutine.patch
Patch292: kvm-qed-Don-t-try-to-flush-during-incoming-migration.patch
Patch293: kvm-block-vmdk-fix-OOB-read-in-vmdk_read_extent.patch
Patch294: kvm-block-throttle-groups-fix-deadlock-with-iolimits-and.patch
Patch295: kvm-throttle-group-Fix-race-condition-in-throttle_group_.patch
Patch296: kvm-qemu-img-Fix-amend-option-parse-error-handling.patch
Patch297: kvm-qemu-img-rebase-don-t-exceed-IO_BUF_SIZE-in-one-oper.patch
Patch298: kvm-python-backport-drop-Python3.6-workarounds.patch
Patch299: kvm-python-backport-Remove-deprecated-get_event_loop-cal.patch
Patch300: kvm-python-backport-avoid-creating-additional-event-loop.patch
Patch301: kvm-iotests-147-ensure-temporary-sockets-are-closed-befo.patch
Patch302: kvm-iotests-151-ensure-subprocesses-are-cleaned-up.patch
Patch303: kvm-tests-qemu-iotest-fix-iotest-024-with-qed-images.patch
Patch304: kvm-tests-qemu-iotests-Fix-check-for-existing-file-in-_r.patch
Patch305: kvm-async-access-bottom-half-flags-with-qatomic_read.patch
Patch306: kvm-block-linux-aio-bound-ioq_submit-recursion-depth.patch
Patch307: kvm-block-io-fallback-to-bounce-buffer-if-BLKZEROOUT-is-.patch
Patch308: kvm-file-posix-populate-pwrite_zeroes_alignment.patch
Patch309: kvm-block-use-pwrite_zeroes_alignment-when-writing-first.patch
Patch310: kvm-iotests-add-Linux-loop-device-image-creation-test.patch
Patch311: kvm-virtio-Fix-crash-when-sriov-pf-is-set-for-non-PCI-Ex.patch
Patch312: kvm-virtio-scsi-pass-the-same-cdb_size-to-virtio_scsi_po.patch
Patch313: kvm-hw-scsi-avoid-deadlock-upon-TMF-request-cancelling-w.patch
Patch314: kvm-virtio-blk-fix-zone-report-buffer-out-of-memory-CVE-.patch
Patch315: kvm-ide-Fix-potential-assertion-failure-on-VM-stop-for-P.patch
Patch316: kvm-block-Create-DEFAULT_BLOCK_CONF-macro.patch
Patch317: kvm-block-Add-more-defaults-to-DEFAULT_BLOCK_CONF.patch
Patch318: kvm-block-mirror-check-range-when-setting-zero-bitmap-fo.patch
Patch319: kvm-iotests-test-active-mirror-with-unaligned-small-writ.patch
Patch320: kvm-block-mirror-fix-assertion-failure-upon-duplicate-co.patch
Patch321: kvm-commit-Drain-nodes-across-all-of-bdrv_commit.patch
Patch322: kvm-qemu-io-Add-aio_discard-command.patch
Patch323: kvm-qcow2-Fix-corruption-on-discard-during-write-with-CO.patch
Patch324: kvm-iotests-046-Test-that-discard-write_zeroes-wait-for-.patch
Patch325: kvm-qcow2-Fix-data-loss-on-zero-write-with-detect-zeroes.patch
Patch326: kvm-block-Fix-crash-after-setting-latency-historygram-wi.patch
Patch327: kvm-backends-iommufd-Introduce-iommufd_backend_alloc_vio.patch
Patch328: kvm-backends-iommufd-Introduce-iommufd_backend_alloc_vde.patch
Patch329: kvm-hw-arm-smmu-common-Factor-out-common-helper-function.patch
Patch330: kvm-hw-arm-smmu-add-memory-regions-as-property-for-an-SM.patch
Patch331: kvm-hw-arm-smmuv3-Extract-common-definitions-to-smmuv3-c.patch
Patch332: kvm-hw-arm-smmu-common-Make-iommu-ops-part-of-SMMUState.patch
Patch333: kvm-hw-arm-smmuv3-accel-Introduce-smmuv3-accel-device.patch
Patch334: kvm-hw-arm-smmuv3-accel-Initialize-shared-system-address.patch
Patch335: kvm-hw-pci-pci-Move-pci_init_bus_master-after-adding-dev.patch
Patch336: kvm-hw-pci-Export-pci_device_get_iommu_bus_devfn-and-ret.patch
Patch337: kvm-hw-pci-pci-Add-optional-supports_address_space-callb.patch
Patch338: kvm-hw-pci-bridge-pci_expander_bridge-Move-TYPE_PXB_PCIE.patch
Patch339: kvm-hw-arm-smmuv3-accel-Restrict-accelerated-SMMUv3-to-v.patch
Patch340: kvm-hw-arm-smmuv3-Implement-get_viommu_cap-callback.patch
Patch341: kvm-hw-pci-Introduce-pci_device_get_viommu_flags.patch
Patch342: kvm-hw-pci-Introduce-pci_device_get_host_iommu_quirks.patch
Patch343: kvm-hw-arm-smmuv3-common-Define-STE-CD-fields-via-regist.patch
Patch344: kvm-hw-arm-smmuv3-common-Add-NSCFG-bit-definition-for-CD.patch
Patch345: kvm-hw-arm-smmuv3-common-Add-STE-CD-set-helpers-for-repe.patch
Patch346: kvm-hw-arm-smmuv3-accel-Add-set-unset_iommu_device-callb.patch
Patch347: kvm-hw-arm-smmuv3-propagate-smmuv3_cmdq_consume-errors-t.patch
Patch348: kvm-hw-arm-smmuv3-accel-Add-nested-vSTE-install-uninstal.patch
Patch349: kvm-hw-arm-smmuv3-accel-Install-SMMUv3-GBPA-based-hwpt.patch
Patch350: kvm-hw-pci-pci-Introduce-a-callback-to-retrieve-the-MSI-.patch
Patch351: kvm-hw-arm-smmuv3-accel-Implement-get_msi_direct_gpa-cal.patch
Patch352: kvm-hw-arm-virt-Set-msi-gpa-property.patch
Patch353: kvm-hw-arm-smmuv3-accel-Add-support-to-issue-invalidatio.patch
Patch354: kvm-hw-arm-smmuv3-Initialize-ID-registers-early-during-r.patch
Patch355: kvm-hw-arm-smmuv3-accel-Get-host-SMMUv3-hw-info-and-vali.patch
Patch356: kvm-hw-pci-host-gpex-Allow-to-generate-preserve-boot-con.patch
Patch357: kvm-hw-arm-virt-Set-PCI-preserve_config-for-accel-SMMUv3.patch
Patch358: kvm-tests-qtest-bios-tables-test-Prepare-for-IORT-reviso.patch
Patch359: kvm-hw-arm-virt-acpi-build-Add-IORT-RMR-regions-to-handl.patch
Patch360: kvm-tests-qtest-bios-tables-test-Update-IORT-blobs-after.patch
Patch361: kvm-hw-arm-smmuv3-Block-migration-when-accel-is-enabled.patch
Patch362: kvm-hw-arm-smmuv3-Add-accel-property-for-SMMUv3-device.patch
Patch363: kvm-hw-arm-smmuv3-accel-Add-a-property-to-specify-RIL-su.patch
Patch364: kvm-hw-arm-smmuv3-accel-Add-support-for-ATS.patch
Patch365: kvm-hw-arm-smmuv3-accel-Add-property-to-specify-OAS-bits.patch
Patch366: kvm-backends-iommufd-Retrieve-PASID-width-from-iommufd_b.patch
Patch367: kvm-backends-iommufd-Add-get_pasid_info-callback.patch
Patch368: kvm-hw-pci-Add-helper-to-insert-PCIe-extended-capability.patch
Patch369: kvm-hw-pci-Factor-out-common-PASID-capability-initializa.patch
Patch370: kvm-hw-vfio-pci-Synthesize-PASID-capability-for-vfio-pci.patch
Patch371: kvm-hw-arm-smmuv3-accel-Make-SubstreamID-support-configu.patch
Patch372: kvm-system-memory-Factor-address_space_is_io-out.patch
Patch373: kvm-target-i386-arch_memory_mapping-Use-address_space_me.patch
Patch374: kvm-hw-s390x-sclp-Use-address_space_memory_is_io-in-sclp.patch
Patch375: kvm-system-physmem-Remove-cpu_physical_memory_is_io.patch
Patch376: kvm-backends-iommufd-Introduce-iommufd_backend_alloc_vev.patch
Patch377: kvm-hw-arm-smmuv3-accel-Add-viommu-free-helper.patch
Patch378: kvm-hw-arm-smmuv3-accel-Allocate-vEVENTQ-for-accelerated.patch
Patch379: kvm-hw-arm-smmuv3-Introduce-a-helper-function-for-event-.patch
Patch380: kvm-hw-arm-smmuv3-accel-Read-and-propagate-host-vIOMMU-e.patch
Patch381: kvm-hw-arm-smmuv3-Correct-SMMUEN-field-name-in-CR0.patch
Patch382: kvm-hw-arm-smmuv3-Fix-CFGI_CD-handling-when-stage-1-is-u.patch
Patch383: kvm-hw-arm-smmuv3-accel-Check-ATS-compatibility-between-.patch
Patch384: kvm-hw-arm-smmuv3-accel-Change-ats-property-type-to-OnOf.patch
Patch385: kvm-hw-arm-smmuv3-accel-Change-ril-property-type-to-OnOf.patch
Patch386: kvm-qdev-Add-a-SsidSizeMode-property-type.patch
Patch387: kvm-hw-arm-smmuv3-accel-Change-ssidsize-property-type-to.patch
Patch388: kvm-qdev-Add-an-OasMode-property-type.patch
Patch389: kvm-hw-arm-smmuv3-accel-Change-oas-property-type-to-OasM.patch
Patch390: kvm-qemu-options.hx-Document-arm-smmuv3-device-s-accel-p.patch
Patch391: kvm-hw-arm-smmuv3-Have-smmuv3_accel_init-take-an-Error-p.patch
Patch392: kvm-hw-arm-smmuv3-Update-ATC-invalidation-check.patch
Patch393: kvm-hw-arm-smmuv3-Improve-accel-SMMUv3-usage-documentati.patch
Patch394: kvm-hw-arm-smmuv3-accel-Add-helper-for-resolving-auto-pa.patch
Patch395: kvm-hw-arm-smmuv3-accel-Implement-auto-value-for-ats.patch
Patch396: kvm-hw-arm-smmuv3-accel-Implement-auto-value-for-ril.patch
Patch397: kvm-hw-arm-smmuv3-accel-Implement-auto-value-for-ssidsiz.patch
Patch398: kvm-hw-arm-smmuv3-accel-Implement-auto-value-for-oas.patch
Patch399: kvm-hw-arm-smmuv3-Set-default-ats-ril-ssidsize-oas-to-au.patch
Patch400: kvm-qemu-options.hx-Support-auto-for-accel-SMMUv3-proper.patch
Patch401: kvm-hw-pci-pci-Enforce-pci_setup_iommu_per_bus-is-called.patch
Patch402: kvm-vfio-iommufd-Force-creating-nesting-parent-HWPT.patch
Patch403: kvm-hw-vfio-iommufd-Control-dirty-tracking-for-nesting-p.patch
Patch404: kvm-backends-iommufd-Update-iommufd_backend_get_device_i.patch
Patch405: kvm-iommufd-Rename-all-the-idev-and-idevc-variables-to-h.patch
Patch406: kvm-backends-iommufd-Update-iommufd_backend_alloc_viommu.patch
Patch407: kvm-backends-iommufd-Introduce-iommufd_backend_alloc_hw_.patch
Patch408: kvm-backends-iommufd-Introduce-iommufd_backend_viommu_mm.patch
Patch409: kvm-system-iommufd-Remove-unused-viommu-pointer-from-IOM.patch
Patch410: kvm-hw-arm-smmuv3-accel-Introduce-CMDQV-ops-interface.patch
Patch411: kvm-hw-arm-smmuv3-Avoid-including-CONFIG_DEVICES-in-hw-h.patch
Patch412: kvm-hw-arm-tegra241-cmdqv-Add-Tegra241-CMDQV-ops-backend.patch
Patch413: kvm-hw-arm-smmuv3-accel-Wire-CMDQV-ops-into-accel-lifecy.patch
Patch414: kvm-hw-arm-virt-Use-stored-SMMUv3-device-list-for-IORT-b.patch
Patch415: kvm-hw-arm-tegra241-cmdqv-Probe-host-Tegra241-CMDQV-supp.patch
Patch416: kvm-hw-arm-tegra241-cmdqv-Implement-CMDQV-init.patch
Patch417: kvm-hw-arm-virt-Link-SMMUv3-CMDQV-resources-to-platform-.patch
Patch418: kvm-hw-arm-tegra241-cmdqv-Implement-CMDQV-vIOMMU-alloc-f.patch
Patch419: kvm-hw-arm-tegra241-cmdqv-mmap-host-VINTF-Page0-for-CMDQ.patch
Patch420: kvm-hw-arm-tegra241-cmdqv-Emulate-CMDQ-V-Config-region.patch
Patch421: kvm-hw-arm-tegra241-cmdqv-Emulate-VCMDQ-register-reads.patch
Patch422: kvm-hw-arm-tegra241-cmdqv-Emulate-VCMDQ-register-writes.patch
Patch423: kvm-hw-arm-tegra241-cmdqv-Allocate-HW-VCMDQs-once-config.patch
Patch424: kvm-hw-arm-tegra241-cmdqv-Route-allocated-VCMDQ-Page0-ac.patch
Patch425: kvm-memory-Allow-RAM-device-regions-to-skip-IOMMU-mappin.patch
Patch426: kvm-hw-arm-tegra241-cmdqv-Use-mmap-d-host-VINTF-page0-fo.patch
Patch427: kvm-hw-arm-smmuv3-accel-Introduce-common-helper-for-veve.patch
Patch428: kvm-hw-arm-tegra241-cmdqv-Read-and-propagate-Tegra241-CM.patch
Patch429: kvm-hw-arm-tegra241-cmdqv-Initialize-register-state-on-r.patch
Patch430: kvm-hw-arm-tegra241-cmdqv-Limit-queue-size-based-on-back.patch
Patch431: kvm-hw-arm-smmuv3-Add-per-device-identifier-property.patch
Patch432: kvm-hw-arm-smmuv3-accel-Introduce-helper-to-query-CMDQV-.patch
Patch433: kvm-hw-arm-virt-acpi-Advertise-Tegra241-CMDQV-nodes-in-D.patch
Patch434: kvm-hw-arm-smmuv3-accel-Enforce-viommu-association-when-.patch
Patch435: kvm-hw-arm-tegra241-cmdqv-Document-the-CMDQV-design-and-.patch
Patch436: kvm-hw-arm-smmuv3-Add-cmdqv-property-for-SMMUv3-device.patch
Patch437: kvm-rh-aarch64-rh-devices.mak-Add-CONFIG_TEGRA241_CMDQV.patch
Patch438: kvm-net-tap-linux.c-avoid-abort-when-setting-invalid-fd.patch
Patch439: kvm-crypto-only-verify-CA-certs-in-chain-of-trust.patch
Patch440: kvm-crypto-remove-extraneous-pointer-usage-in-gnutls-cer.patch
Patch441: kvm-crypto-fix-error-reporting-in-cert-chain-checks.patch
Patch442: kvm-crypto-allow-client-server-cert-chains.patch
Patch443: kvm-crypto-stop-requiring-key-encipherment-usage-in-x509.patch
Patch444: kvm-crypto-switch-to-newer-gnutls-API-for-distinguished-.patch
Patch445: kvm-crypto-remove-redundant-parameter-checking-CA-certs.patch
Patch446: kvm-crypto-add-missing-free-of-certs-array.patch
Patch447: kvm-crypto-replace-stat-with-access-for-credential-check.patch
Patch448: kvm-crypto-remove-redundant-access-checks-before-loading.patch
Patch449: kvm-crypto-move-check-for-TLS-creds-dir-property.patch
Patch450: kvm-crypto-use-g_autofree-when-loading-x509-credentials.patch
Patch451: kvm-crypto-remove-needless-indirection-via-parent_obj-fi.patch
Patch452: kvm-crypto-move-release-of-DH-parameters-into-TLS-creds-.patch
Patch453: kvm-crypto-shorten-the-endpoint-server-check-in-TLS-cred.patch
Patch454: kvm-crypto-remove-duplication-loading-x509-CA-cert.patch
Patch455: kvm-crypto-reduce-duplication-in-handling-TLS-priority-s.patch
Patch456: kvm-crypto-introduce-method-for-reloading-TLS-creds.patch
Patch457: kvm-crypto-introduce-a-wrapper-around-gnutls-credentials.patch
Patch458: kvm-crypto-fix-lifecycle-handling-of-gnutls-credentials-.patch
Patch459: kvm-crypto-make-TLS-credentials-structs-private.patch
Patch460: kvm-crypto-deprecate-use-of-external-dh-params.pem-file.patch
Patch461: kvm-crypto-avoid-loading-the-CA-certs-twice.patch
Patch462: kvm-crypto-avoid-loading-the-identity-certs-twice.patch
Patch463: kvm-crypto-expand-logic-to-cope-with-multiple-certificat.patch
Patch464: kvm-crypto-support-upto-5-parallel-certificate-identitie.patch
Patch465: kvm-docs-creation-of-x509-certs-compliant-with-post-quan.patch
Patch466: kvm-iommufd-Introduce-handler-for-device-ATS-support.patch
Patch467: kvm-vfio-pci-Add-ats-property.patch
Patch468: kvm-hw-core-platform-bus-guard-platform_bus_get_mmio_add.patch
Patch469: kvm-hw-tpm-gate-PPI-support-on-tpm-tis-device-behind-a-d.patch
Patch470: kvm-hw-tpm-default-tpm-tis-device-PPI-to-disabled.patch
Patch471: kvm-s390x-css-limit-number-of-CHPIDs-in-description.patch
Patch472: kvm-s390x-ioinst-Require-strict-length-and-format-for-SE.patch
Patch473: kvm-s390x-pci-Shrink-RPCIT-ranges-to-registered-window.patch
Patch474: kvm-s390x-pci-Tighten-region-detection-for-BAR-read-writ.patch
Patch475: kvm-s390x-sclp-reject-invalid-write-event-data-headers.patch
Patch476: kvm-s390x-kvm-clamp-stsi-3.2.2-size.patch
Patch477: kvm-s390x-sclp-prevent-re-reading-the-sclp-header.patch
Patch478: kvm-s390x-sclpcpi-check-event-length-field-before-readin.patch
Patch479: kvm-s390x-css-firm-up-handling-of-chained-TIC-CCWs.patch
Patch480: kvm-vfio-region-Clarify-dma-buf-failure-messages.patch
Patch481: kvm-pc-bios-s390-ccw-Always-reset-virtio-device-on-faile.patch
Patch482: kvm-system-memory-Use-memmove-for-directly-accessible-re.patch
Patch483: kvm-system-memory-Use-qemu_ram_move-for-directly-accessi.patch
Patch484: kvm-system-memory-Make-ram-device-region-directly-access.patch
Patch485: kvm-target-i386-mshv-switch-mmio-pagewalk-to-mshv-mmu.patch
Patch486: kvm-target-i386-mshv-add-soft-mmu-for-pagewalk.patch

Patch2001: 2001-Add-ppc64-support.patch
Patch2002: 2002-Enable-QXL-device-build.patch
Patch2003: 2003-ppc-spapr_pci_vfio.c-use-QOM-casts-where-appropriate.patch

%if %{have_clang}
BuildRequires: clang
%if %{have_safe_stack}
BuildRequires: compiler-rt
%endif
%else
BuildRequires: gcc
%endif
BuildRequires: meson >= %{meson_version}
BuildRequires: ninja-build
BuildRequires: zlib-devel
BuildRequires: libzstd-devel
BuildRequires: glib2-devel
BuildRequires: gnutls-devel
BuildRequires: cyrus-sasl-devel
BuildRequires: libaio-devel
BuildRequires: libblkio-devel
BuildRequires: liburing-devel
BuildRequires: python3-devel
BuildRequires: libattr-devel
BuildRequires: libusbx-devel >= %{libusbx_version}
%if %{have_usbredir}
BuildRequires: usbredir-devel >= %{usbredir_version}
%endif
BuildRequires: texinfo
BuildRequires: python3-sphinx
BuildRequires: python3-sphinx_rtd_theme
BuildRequires: libseccomp-devel >= %{libseccomp_version}
BuildRequires: libcurl-devel
%if %{have_block_rbd}
BuildRequires: librbd-devel
%endif
BuildRequires: systemtap
BuildRequires: systemtap-sdt-devel
BuildRequires: /usr/bin/dtrace
BuildRequires: libpng-devel
BuildRequires: libcap-ng-devel
BuildRequires: pixman-devel
%if %{have_librdma}
BuildRequires: rdma-core-devel
%endif
%if %{have_fdt}
BuildRequires: libfdt-devel >= %{libfdt_version}
%endif
BuildRequires: lzo-devel snappy-devel
%if %{have_numactl}
BuildRequires: numactl-devel
%endif
BuildRequires: device-mapper-multipath-devel
BuildRequires: systemd-devel
%if %{have_pmem}
BuildRequires: libpmem-devel
%endif
BuildRequires: pkgconfig(xkbcommon)
%if %{have_opengl}
BuildRequires: pkgconfig(epoxy)
BuildRequires: pkgconfig(libdrm)
BuildRequires: pkgconfig(gbm)
%endif
BuildRequires: perl-Test-Harness
BuildRequires: libslirp-devel
BuildRequires: pulseaudio-libs-devel
BuildRequires: spice-protocol
BuildRequires: capstone-devel
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

%if %{have_spice}
BuildRequires: spice-server-devel
BuildRequires: libcacard-devel
BuildRequires: nss-devel
%endif
%ifarch %{valgrind_arches}
BuildRequires: valgrind-devel
%endif

Requires: %{name}-core = %{epoch}:%{version}-%{release}
Requires: %{name}-docs = %{epoch}:%{version}-%{release}
Requires: %{name}-tools = %{epoch}:%{version}-%{release}
Requires: qemu-pr-helper = %{epoch}:%{version}-%{release}
Requires: virtiofsd >= 1.5.0
%{requires_all_modules}

%description
%{name} is an open source virtualizer that provides hardware
emulation for the KVM hypervisor. %{name} acts as a virtual
machine monitor together with the KVM kernel modules, and emulates the
hardware for a full system such as a PC and its associated peripherals.

%package core
Summary: %{name} core components
%{obsoletes_some_modules}
Requires: %{name}-common = %{epoch}:%{version}-%{release}
Requires: qemu-img = %{epoch}:%{version}-%{release}
%ifarch x86_64
Requires: edk2-ovmf
%endif
%ifarch aarch64
Requires: edk2-aarch64
%endif
%ifarch riscv64
Requires: edk2-riscv64
%endif

Requires: libseccomp >= %{libseccomp_version}
Requires: libusbx >= %{libusbx_version}
Requires: capstone
%if %{have_fdt}
Requires: libfdt >= %{libfdt_version}
%endif

%description core
%{name} is an open source virtualizer that provides hardware
emulation for the KVM hypervisor. %{name} acts as a virtual
machine monitor together with the KVM kernel modules, and emulates the
hardware for a full system such as a PC and its associated peripherals.
This is a minimalistic installation of %{name}. Functionality provided by
this package is not ensured and it can change in a future version as some
functionality can be split out to separate package.
Before updating this package, it is recommended to check the package
changelog for information on functionality which might have been moved to
a separate package to prevent issues due to the moved functionality.
If apps opt-in to minimalist packaging by depending on %{name}-core, they
explicitly accept that features may disappear from %{name}-core in future
updates.

%package common
Summary: QEMU common files needed by all QEMU targets
Requires(post): /usr/bin/getent
Requires(post): /usr/sbin/groupadd
Requires(post): /usr/sbin/useradd
Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units
%ifarch x86_64
Requires: seabios-bin >= 1.10.2-1
%endif
%ifarch x86_64 %{power64}
Requires: seavgabios-bin >= 1.12.0-3
Requires: ipxe-roms-qemu >= %{ipxe_version}
%endif
Obsoletes: %{name}-device-display-virtio-gpu-gl <= %{epoch}:%{version}
Obsoletes: %{name}-device-display-virtio-gpu-pci-gl <= %{epoch}:%{version}
Obsoletes: %{name}-device-display-virtio-vga-gl <= %{epoch}:%{version}

%description common
%{name} is an open source virtualizer that provides hardware emulation for
the KVM hypervisor.

This package provides documentation and auxiliary programs used with %{name}.

%package tools
Summary: %{name} support tools
Recommends: systemtap-client
Recommends: systemtap-devel
%description tools
%{name}-tools provides various tools related to %{name} usage.

%package docs
Summary: %{name} documentation
%description docs
%{name}-docs provides documentation files regarding %{name}.

%package -n qemu-pr-helper
Summary: qemu-pr-helper utility for %{name}
%description -n qemu-pr-helper
This package provides the qemu-pr-helper utility that is required for certain
SCSI features.

%package -n qemu-img
Summary: QEMU command line tool for manipulating disk images
%description -n qemu-img
This package provides a command line tool for manipulating disk images.

%package -n qemu-guest-agent
Summary: QEMU guest agent
Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units
%description -n qemu-guest-agent
%{name} is an open source virtualizer that provides hardware emulation for
the KVM hypervisor.

This package provides an agent to run inside guests, which communicates
with the host over a virtio-serial channel named "org.qemu.guest_agent.0"

This package does not need to be installed on the host OS.

%package tests
Summary: tests for the %{name} package
Requires: %{name} = %{epoch}:%{version}-%{release}

%define testsdir %{_libdir}/%{name}/tests-src

%description tests
The %{name}-tests rpm contains tests that can be used to verify
the functionality of the installed %{name} package

Install this package if you want access to the qemu tests, 
or qemu-iotests.

%package  block-blkio
Summary: QEMU libblkio block drivers
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description block-blkio
This package provides the additional libblkio block drivers for QEMU.

Install this package if you want to use virtio-blk-vdpa-blk,
virtio-blk-vfio-pci, virtio-blk-vhost-user, io_uring, and nvme-io_uring block
drivers provided by libblkio.

%package  block-curl
Summary: QEMU CURL block driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description block-curl
This package provides the additional CURL block driver for QEMU.

Install this package if you want to access remote disks over
http, https, ftp and other transports provided by the CURL library.

%if %{have_block_rbd}
%package  block-rbd
Summary: QEMU Ceph/RBD block driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description block-rbd
This package provides the additional Ceph/RBD block driver for QEMU.

Install this package if you want to access remote Ceph volumes
using the rbd protocol.
%endif

%package  audio-pa
Summary: QEMU PulseAudio audio driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description audio-pa
This package provides the additional PulseAudio audio driver for QEMU.

%if %{have_spice}
%package  ui-spice
Summary: QEMU spice support
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%if %{have_opengl}
Requires: %{name}-ui-opengl%{?_isa} = %{epoch}:%{version}-%{release}
%endif

%description ui-spice
This package provides spice support.
%endif

%if %{have_opengl}
%package  ui-opengl
Summary: QEMU opengl support
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: mesa-libGL
Requires: mesa-libEGL
Requires: mesa-dri-drivers
%description ui-opengl
This package provides opengl support.

%package  ui-egl-headless
Summary: QEMU EGL headless driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-ui-opengl%{?_isa} = %{epoch}:%{version}-%{release}
%description ui-egl-headless
This package provides the additional egl-headless UI for QEMU.
%endif

%package device-display-virtio-gpu
Summary: QEMU virtio-gpu display device
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description device-display-virtio-gpu
This package provides the virtio-gpu display device for QEMU.

%ifarch s390x
%package device-display-virtio-gpu-ccw
Summary: QEMU virtio-gpu-ccw display device
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-device-display-virtio-gpu = %{epoch}:%{version}-%{release}
%description device-display-virtio-gpu-ccw
This package provides the virtio-gpu-ccw display device for QEMU.
%else
%package device-display-virtio-gpu-pci
Summary: QEMU virtio-gpu-pci display device
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-device-display-virtio-gpu = %{epoch}:%{version}-%{release}
%description device-display-virtio-gpu-pci
This package provides the virtio-gpu-pci display device for QEMU.
%endif

%ifarch x86_64 %{power64}
%package device-display-virtio-vga
Summary: QEMU virtio-vga display device
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description device-display-virtio-vga
This package provides the virtio-vga display device for QEMU.
%endif

%package device-usb-host
Summary: QEMU usb host device
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description device-usb-host
This package provides the USB pass through driver for QEMU.

%if %{have_usbredir}
%package  device-usb-redirect
Summary: QEMU usbredir support
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: usbredir >= 0.7.1
Provides: %{name}-hw-usbredir
Obsoletes: %{name}-hw-usbredir <= %{epoch}:%{version}

%description device-usb-redirect
This package provides usbredir support.
%endif

%package  ui-dbus
Summary: QEMU D-Bus UI driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
%description ui-dbus
This package provides the additional D-Bus UI for QEMU.

%package  audio-dbus
Summary: QEMU D-Bus audio driver
Requires: %{name}-common%{?_isa} = %{epoch}:%{version}-%{release}
Requires: %{name}-ui-dbus = %{epoch}:%{version}-%{release}
%description audio-dbus
This package provides the additional D-Bus audio driver for QEMU.

%prep
%setup -q -n qemu-%{version}%{?rcstr}
%autopatch -p1

cp %{SOURCE40} %{SOURCE41} %{SOURCE42} %{SOURCE43} tests/data/acpi/aarch64/virt/

%global qemu_kvm_build qemu_kvm_build
mkdir -p %{qemu_kvm_build}

%build

ulimit -n 10240

%define disable_everything         \\\
  --audio-drv-list=                \\\
  --disable-alsa                   \\\
  --disable-asan                   \\\
  --disable-attr                   \\\
  --disable-auth-pam               \\\
  --disable-blkio                  \\\
  --disable-block-drv-whitelist-in-tools \\\
  --disable-bochs                  \\\
  --disable-bpf                    \\\
  --disable-brlapi                 \\\
  --disable-bsd-user               \\\
  --disable-bzip2                  \\\
  --disable-cap-ng                 \\\
  --disable-capstone               \\\
  --disable-cfi                    \\\
  --disable-cfi-debug              \\\
  --disable-cloop                  \\\
  --disable-cocoa                  \\\
  --disable-coreaudio              \\\
  --disable-coroutine-pool         \\\
  --disable-crypto-afalg           \\\
  --disable-curl                   \\\
  --disable-curses                 \\\
  --disable-dbus-display           \\\
  --disable-debug-info             \\\
  --disable-debug-mutex            \\\
  --disable-debug-tcg              \\\
  --disable-dmg                    \\\
  --disable-docs                   \\\
  --disable-download               \\\
  --disable-dsound                 \\\
  --disable-fdt                    \\\
  --disable-fuse                   \\\
  --disable-fuse-lseek             \\\
  --disable-gcrypt                 \\\
  --disable-gettext                \\\
  --disable-gio                    \\\
  --disable-glusterfs              \\\
  --disable-gnutls                 \\\
  --disable-gtk                    \\\
  --disable-guest-agent            \\\
  --disable-guest-agent-msi        \\\
  --disable-hvf                    \\\
  --disable-iconv                  \\\
  --disable-jack                   \\\
  --disable-kvm                    \\\
  --disable-l2tpv3                 \\\
  --disable-libdaxctl              \\\
  --disable-libdw                  \\\
  --disable-libiscsi               \\\
  --disable-libnfs                 \\\
  --disable-libpmem                \\\
  --disable-libssh                 \\\
  --disable-libudev                \\\
  --disable-libusb                 \\\
  --disable-libvduse               \\\
  --disable-linux-aio              \\\
  --disable-linux-io-uring         \\\
  --disable-linux-user             \\\
  --disable-lto                    \\\
  --disable-lzfse                  \\\
  --disable-lzo                    \\\
  --disable-malloc-trim            \\\
  --disable-membarrier             \\\
  --disable-modules                \\\
  --disable-module-upgrades        \\\
  --disable-mpath                  \\\
  --disable-multiprocess           \\\
  --disable-netmap                 \\\
  --disable-nettle                 \\\
  --disable-numa                   \\\
  --disable-nvmm                   \\\
  --disable-opengl                 \\\
  --disable-oss                    \\\
  --disable-pa                     \\\
  --disable-parallels              \\\
  --disable-pie                    \\\
  --disable-plugins                \\\
  --disable-pvg                    \\\
  --disable-qcow1                  \\\
  --disable-qed                    \\\
  --disable-qga-vss                \\\
  --disable-qom-cast-debug         \\\
  --disable-rbd                    \\\
  --disable-rdma                   \\\
  --disable-replication            \\\
  --disable-rng-none               \\\
  --disable-safe-stack             \\\
  --disable-sdl                    \\\
  --disable-sdl-image              \\\
  --disable-seccomp                \\\
  --disable-selinux                \\\
  --disable-slirp                  \\\
  --disable-slirp-smbd             \\\
  --disable-smartcard              \\\
  --disable-snappy                 \\\
  --disable-sndio                  \\\
  --disable-sparse                 \\\
  --disable-spice                  \\\
  --disable-spice-protocol         \\\
  --disable-strip                  \\\
  --disable-system                 \\\
  --disable-tcg                    \\\
  --disable-tools                  \\\
  --disable-tpm                    \\\
  --disable-u2f                    \\\
  --disable-ubsan                  \\\
  --disable-usb-redir              \\\
  --disable-user                   \\\
  --disable-valgrind               \\\
  --disable-vde                    \\\
  --disable-vdi                    \\\
  --disable-vduse-blk-export       \\\
  --disable-vhost-crypto           \\\
  --disable-vhost-kernel           \\\
  --disable-vhost-net              \\\
  --disable-vhost-user             \\\
  --disable-vhost-user-blk-server  \\\
  --disable-vhost-vdpa             \\\
  --disable-virglrenderer          \\\
  --disable-virtfs                 \\\
  --disable-vnc                    \\\
  --disable-vnc-jpeg               \\\
  --disable-png                    \\\
  --disable-vnc-sasl               \\\
  --disable-vte                    \\\
  --disable-vvfat                  \\\
  --disable-werror                 \\\
  --disable-whpx                   \\\
  --disable-xen                    \\\
  --disable-xen-pci-passthrough    \\\
  --disable-xkbcommon              \\\
  --disable-zstd                   \\\
  --without-default-devices

run_configure() {
    ../configure \
        --cc=%{__cc} \
        --cxx=/bin/false \
        --prefix="%{_prefix}" \
        --libdir="%{_libdir}" \
        --datadir="%{_datadir}" \
        --sysconfdir="%{_sysconfdir}" \
        --interp-prefix=%{_prefix}/qemu-%M \
        --localstatedir="%{_localstatedir}" \
        --docdir="%{_docdir}" \
        --libexecdir="%{_libexecdir}" \
        --extra-ldflags="%{build_ldflags}" \
        --extra-cflags="%{optflags} -Wno-string-plus-int" \
        --with-pkgversion="%{name}-%{version}-%{release}" \
        --with-suffix="%{name}" \
        --firmwarepath=%{firmwaredirs} \
        --enable-trace-backends=dtrace \
        --with-coroutine=ucontext \
        --tls-priority=@QEMU,SYSTEM \
        %{disable_everything} \
%ifarch aarch64 s390x x86_64 riscv64
        --with-devices-%{kvm_target}=%{kvm_target}-rh-devices \
%endif
%ifarch %{power64}
%if 0%{?darkcube}
        --with-devices-%{kvm_target}=%{kvm_target}-rh-devices \
%endif
%endif
	--rhel-version=10 \
        "$@"

    echo "config-host.mak contents:"
    echo "==="
    cat config-host.mak
    echo "==="
}

pushd %{qemu_kvm_build}
run_configure \
%if %{defined target_list}
  --target-list="%{target_list}" \
%endif
%if %{defined block_drivers_rw_list}
  --block-drv-rw-whitelist=%{block_drivers_rw_list} \
%endif
%if %{defined block_drivers_ro_list}
  --block-drv-ro-whitelist=%{block_drivers_ro_list} \
%endif
  --enable-attr \
  --enable-blkio \
  --enable-cap-ng \
  --enable-capstone \
  --enable-coroutine-pool \
  --enable-curl \
  --enable-dbus-display \
  --enable-debug-info \
  --enable-docs \
%if %{have_fdt}
  --enable-fdt=system \
%endif
  --enable-gio \
  --enable-gnutls \
  --enable-guest-agent \
  --enable-iconv \
  --enable-kvm \
%if %{have_pmem}
  --enable-libpmem \
%endif
  --enable-libusb \
  --enable-libudev \
  --enable-linux-aio \
  --enable-linux-io-uring \
  --enable-lzo \
  --enable-malloc-trim \
  --enable-modules \
  --enable-mpath \
%if %{have_numactl}
  --enable-numa \
%endif
%if %{have_opengl}
  --enable-opengl \
%endif
  --enable-pa \
  --enable-pie \
%if %{have_block_rbd}
  --enable-rbd \
%endif
%if %{have_librdma}
  --enable-rdma \
%endif
  --enable-seccomp \
  --enable-selinux \
  --enable-slirp \
  --enable-snappy \
%if 0%{have_spice}
  --enable-smartcard \
  --enable-spice \
%endif
  --enable-spice-protocol \
  --enable-system \
  --enable-tcg \
  --enable-tools \
  --enable-tpm \
%if %{have_usbredir}
  --enable-usb-redir \
%endif
%ifarch %{valgrind_arches}
  --enable-valgrind \
%endif
  --enable-vdi \
  --enable-vhost-kernel \
  --enable-vhost-net \
  --enable-vhost-user \
  --enable-vhost-user-blk-server \
  --enable-vhost-vdpa \
  --enable-vnc \
  --enable-png \
  --enable-vnc-sasl \
%if %{enable_werror}
  --enable-werror \
%endif
  --enable-xkbcommon \
  --enable-zstd \
%if %{have_safe_stack}
  --enable-safe-stack \
%endif

%if %{tools_only}
%make_build qemu-img
%make_build qemu-io
%make_build qemu-nbd
%make_build storage-daemon/qemu-storage-daemon

%make_build docs/qemu-img.1
%make_build docs/qemu-nbd.8
%make_build docs/qemu-storage-daemon.1
%make_build docs/qemu-storage-daemon-qmp-ref.7

%make_build qga/qemu-ga
%make_build docs/qemu-ga.8
%endif

%if !%{tools_only}
%make_build

%{__python3} scripts/tracetool.py --backend dtrace --format stap \
  --group=all --binary %{_libexecdir}/qemu-kvm --probe-prefix qemu.kvm \
  trace/trace-events-all qemu-kvm.stp

%{__python3} scripts/tracetool.py --backends=dtrace --format=log-stap \
  --group=all --binary %{_libexecdir}/qemu-kvm --probe-prefix qemu.kvm \
  trace/trace-events-all qemu-kvm-log.stp

%{__python3} scripts/tracetool.py --backend dtrace --format simpletrace-stap \
  --group=all --binary %{_libexecdir}/qemu-kvm --probe-prefix qemu.kvm \
  trace/trace-events-all qemu-kvm-simpletrace.stp

cp -a qemu-system-%{kvm_target} qemu-kvm

%ifarch s390x
    cp pc-bios/s390-ccw/s390-ccw.img pc-bios/
%endif

popd
%endif

%install
install -D -m 0644 %{_sourcedir}/qemu-guest-agent.service %{buildroot}%{_unitdir}/qemu-guest-agent.service
install -D -m 0644 %{_sourcedir}/qemu-ga.sysconfig %{buildroot}%{_sysconfdir}/sysconfig/qemu-ga
install -D -m 0644 %{_sourcedir}/99-qemu-guest-agent.rules %{buildroot}%{_udevrulesdir}/99-qemu-guest-agent.rules

mkdir -p %{buildroot}%{_sysconfdir}/qemu-ga/fsfreeze-hook.d
install -p scripts/qemu-guest-agent/fsfreeze-hook %{buildroot}%{_sysconfdir}/qemu-ga/fsfreeze-hook
mkdir -p %{buildroot}%{_datadir}/%{name}/qemu-ga/fsfreeze-hook.d/
install -p -m 0644 scripts/qemu-guest-agent/fsfreeze-hook.d/*.sample %{buildroot}%{_datadir}/%{name}/qemu-ga/fsfreeze-hook.d/
mkdir -p -v %{buildroot}%{_localstatedir}/log/qemu-ga/

%if %{tools_only}
pushd %{qemu_kvm_build}
install -D -p -m 0755 qga/qemu-ga %{buildroot}%{_bindir}/qemu-ga
install -D -p -m 0755 qemu-img %{buildroot}%{_bindir}/qemu-img
install -D -p -m 0755 qemu-io %{buildroot}%{_bindir}/qemu-io
install -D -p -m 0755 qemu-nbd %{buildroot}%{_bindir}/qemu-nbd
install -D -p -m 0755 storage-daemon/qemu-storage-daemon %{buildroot}%{_bindir}/qemu-storage-daemon

mkdir -p %{buildroot}%{_mandir}/man1/
mkdir -p %{buildroot}%{_mandir}/man7/
mkdir -p %{buildroot}%{_mandir}/man8/

install -D -p -m 644 docs/qemu-img.1* %{buildroot}%{_mandir}/man1
install -D -p -m 644 docs/qemu-nbd.8* %{buildroot}%{_mandir}/man8
install -D -p -m 644 docs/qemu-storage-daemon.1* %{buildroot}%{_mandir}/man1
install -D -p -m 644 docs/qemu-storage-daemon-qmp-ref.7* %{buildroot}%{_mandir}/man7
install -D -p -m 644 docs/qemu-ga.8* %{buildroot}%{_mandir}/man8
popd
%endif

%if !%{tools_only}

install -D -p -m 0644 %{_sourcedir}/vhost.conf %{buildroot}%{_sysconfdir}/modprobe.d/vhost.conf
install -D -p -m 0644 %{modprobe_kvm_conf} $RPM_BUILD_ROOT%{_sysconfdir}/modprobe.d/kvm.conf

mkdir -p %{buildroot}%{testsdir}/python
mkdir -p %{buildroot}%{testsdir}/tests
mkdir -p %{buildroot}%{testsdir}/tests/qemu-iotests
mkdir -p %{buildroot}%{testsdir}/scripts/qmp

install -m 0644 scripts/dump-guest-memory.py \
                %{buildroot}%{_datadir}/%{name}

cp -R %{qemu_kvm_build}/python/qemu %{buildroot}%{testsdir}/python
cp -R %{qemu_kvm_build}/scripts/qmp/* %{buildroot}%{testsdir}/scripts/qmp
install -p -m 0644 tests/Makefile.include %{buildroot}%{testsdir}/tests/

cp -R tests/qemu-iotests/* %{buildroot}%{testsdir}/tests/qemu-iotests/
cp -ur %{qemu_kvm_build}/tests/qemu-iotests/* %{buildroot}%{testsdir}/tests/qemu-iotests/

install -p -m 0644 %{_sourcedir}/README.tests %{buildroot}%{testsdir}/README

pushd %{qemu_kvm_build}
%make_install
popd

mkdir -p %{buildroot}%{_datadir}/systemtap/tapset

install -m 0755 %{qemu_kvm_build}/qemu-system-%{kvm_target} %{buildroot}%{_libexecdir}/qemu-kvm
install -m 0644 %{qemu_kvm_build}/qemu-kvm.stp %{buildroot}%{_datadir}/systemtap/tapset/
install -m 0644 %{qemu_kvm_build}/qemu-kvm-log.stp %{buildroot}%{_datadir}/systemtap/tapset/
install -m 0644 %{qemu_kvm_build}/qemu-kvm-simpletrace.stp %{buildroot}%{_datadir}/systemtap/tapset/
install -d -m 0755 "%{buildroot}%{_datadir}/%{name}/systemtap/script.d"
install -c -m 0644 %{qemu_kvm_build}/scripts/systemtap/script.d/qemu_kvm.stp "%{buildroot}%{_datadir}/%{name}/systemtap/script.d/"
install -d -m 0755 "%{buildroot}%{_datadir}/%{name}/systemtap/conf.d"
install -c -m 0644 %{qemu_kvm_build}/scripts/systemtap/conf.d/qemu_kvm.conf "%{buildroot}%{_datadir}/%{name}/systemtap/conf.d/"

rm %{buildroot}/%{_datadir}/applications/qemu.desktop
rm %{buildroot}%{_bindir}/qemu-system-%{kvm_target}
rm %{buildroot}%{_datadir}/systemtap/tapset/qemu-system-%{kvm_target}.stp
rm %{buildroot}%{_datadir}/systemtap/tapset/qemu-system-%{kvm_target}-simpletrace.stp
rm %{buildroot}%{_datadir}/systemtap/tapset/qemu-system-%{kvm_target}-log.stp

install -m 0755 scripts/simpletrace.py %{buildroot}%{_datadir}/%{name}/simpletrace.py
mkdir -p %{buildroot}%{_datadir}/%{name}/tracetool
install -m 0644 -t %{buildroot}%{_datadir}/%{name}/tracetool scripts/tracetool/*.py
mkdir -p %{buildroot}%{_datadir}/%{name}/tracetool/backend
install -m 0644 -t %{buildroot}%{_datadir}/%{name}/tracetool/backend scripts/tracetool/backend/*.py
mkdir -p %{buildroot}%{_datadir}/%{name}/tracetool/format
install -m 0644 -t %{buildroot}%{_datadir}/%{name}/tracetool/format scripts/tracetool/format/*.py

mkdir -p %{buildroot}%{qemudocdir}
install -p -m 0644 -t %{buildroot}%{qemudocdir} README.rst README.systemtap COPYING COPYING.LIB LICENSE

pushd %{buildroot}%{_mandir}/man1/
for fn in qemu.1*; do
     mv $fn "qemu-kvm${fn#qemu}"
done
popd

install -D -p -m 0644 qemu.sasl %{buildroot}%{_sysconfdir}/sasl2/%{name}.conf

rm -rf %{buildroot}%{_datadir}/%{name}/openbios-ppc
rm -rf %{buildroot}%{_datadir}/%{name}/openbios-sparc32
rm -rf %{buildroot}%{_datadir}/%{name}/openbios-sparc64
%ifnarch ppc64le
rm -rf %{buildroot}%{_datadir}/%{name}/slof.bin
%endif

rm -rf %{buildroot}%{_datadir}/%{name}/palcode-clipper
rm -rf %{buildroot}%{_datadir}/%{name}/dtb/petalogix*.dtb
rm -f %{buildroot}%{_datadir}/%{name}/dtb/bamboo.dtb
rm -f %{buildroot}%{_datadir}/%{name}/ppc_rom.bin
rm -rf %{buildroot}%{_datadir}/%{name}/s390-zipl.rom
rm -rf %{buildroot}%{_datadir}/%{name}/u-boot.e500
rm -rf %{buildroot}%{_datadir}/%{name}/qemu_vga.ndrv
rm -rf %{buildroot}%{_datadir}/%{name}/skiboot.lid
rm -rf %{buildroot}%{_datadir}/%{name}/qboot.rom
rm -rf %{buildroot}%{_datadir}/%{name}/pnv-pnor.bin

rm -rf %{buildroot}%{_datadir}/%{name}/s390-ccw.img
rm -rf %{buildroot}%{_datadir}/%{name}/hppa-firmware.img
rm -rf %{buildroot}%{_datadir}/%{name}/hppa-firmware64.img
rm -rf %{buildroot}%{_datadir}/%{name}/dtb/canyonlands.dtb
rm -rf %{buildroot}%{_datadir}/%{name}/u-boot-sam460-20100605.bin

rm -rf %{buildroot}%{_datadir}/%{name}/firmware
rm -rf %{buildroot}%{_datadir}/%{name}/edk2-*.fd
rm -rf %{buildroot}%{_datadir}/%{name}/edk2-licenses.txt

rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv32-sifive_u-fw_jump.bin
rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv32-virt-fw_jump.bin
rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv32-generic-fw_dynamic.*
rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv64-sifive_u-fw_jump.bin
rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv64-virt-fw_jump.bin
rm -rf %{buildroot}%{_datadir}/%{name}/opensbi-riscv64-generic-fw_dynamic.*
rm -rf %{buildroot}%{_datadir}/%{name}/qemu-nsis.bmp
rm -rf %{buildroot}%{_datadir}/%{name}/npcm7xx_bootrom.bin

rm -rf %{buildroot}%{_libdir}/%{name}/ui-spice-app.so
rm -rf %{buildroot}%{_datadir}/%{name}/npcm8xx_bootrom.bin
rm -rf %{buildroot}%{_datadir}/%{name}/ast27x0_bootrom.bin

rm -rf %{buildroot}%{_libexecdir}/virtfs-proxy-helper
rm -rf %{buildroot}%{_mandir}/man1/virtfs-proxy-helper*

%ifarch s390x
    install -m 0644 %{qemu_kvm_build}/pc-bios/s390-ccw/s390-ccw.img %{buildroot}%{_datadir}/%{name}/
    rm -rf %{buildroot}%{_libdir}/%{name}/hw-uefi-vars.so
%else
    rm -rf %{buildroot}%{_libdir}/%{name}/hw-s390x-virtio-gpu-ccw.so
%endif

%ifnarch x86_64
    rm -rf %{buildroot}%{_datadir}/%{name}/kvmvapic.bin
    rm -rf %{buildroot}%{_datadir}/%{name}/linuxboot.bin
    rm -rf %{buildroot}%{_datadir}/%{name}/multiboot.bin
    rm -rf %{buildroot}%{_datadir}/%{name}/multiboot_dma.bin
    rm -rf %{buildroot}%{_datadir}/%{name}/pvh.bin
%else
    rm -rf %{buildroot}%{_bindir}/qemu-vmsr-helper
%endif

rm -rf %{buildroot}%{_datadir}/%{name}/QEMU,tcx.bin
rm -rf %{buildroot}%{_datadir}/%{name}/QEMU,cgthree.bin

rm -rf %{buildroot}%{_bindir}/ivshmem-client
rm -rf %{buildroot}%{_bindir}/ivshmem-server

rm -rf %{buildroot}%{_datadir}/%{name}/efi*.rom

rm -rf %{buildroot}%{_datadir}/%{name}/pxe*rom
rm -rf %{buildroot}%{_datadir}/%{name}/vgabios*bin
rm -rf %{buildroot}%{_datadir}/%{name}/bios*.bin

rm -rf %{buildroot}%{_datadir}/%{name}/vof-nvram.bin
rm -rf %{buildroot}%{_datadir}/%{name}/vof.bin

%if %{have_modules_load}
    install -D -p -m 644 %{_sourcedir}/modules-load.conf %{buildroot}%{_sysconfdir}/modules-load.d/kvm.conf
%endif

%if %{have_memlock_limits}
    install -D -p -m 644 %{_sourcedir}/95-kvm-memlock.conf %{buildroot}%{_sysconfdir}/security/limits.d/95-kvm-memlock.conf
%endif

install -D -m 0644 %{_sourcedir}/bridge.conf %{buildroot}%{_sysconfdir}/%{name}/bridge.conf

install -m 0644 contrib/systemd/qemu-pr-helper.service %{buildroot}%{_unitdir}
install -m 0644 contrib/systemd/qemu-pr-helper.socket %{buildroot}%{_unitdir}

rm -rf %{buildroot}%{_libdir}/%{name}/hw-display-virtio-gpu-gl.so
rm -rf %{buildroot}%{_libdir}/%{name}/hw-display-virtio-gpu-pci-gl.so
rm -rf %{buildroot}%{_libdir}/%{name}/hw-display-virtio-vga-gl.so

chmod +x %{buildroot}%{_libdir}/%{name}/*.so

find %{buildroot}%{qemudocdir} -name .buildinfo -delete
rm -rf %{buildroot}%{qemudocdir}/specs

%endif

%check
%if !%{tools_only}

pushd %{qemu_kvm_build}
echo "Testing %{name}-build"
make V=1 check
popd

%endif

%post -n qemu-guest-agent
%systemd_post qemu-guest-agent.service
%preun -n qemu-guest-agent
%systemd_preun qemu-guest-agent.service
%postun -n qemu-guest-agent
%systemd_postun_with_restart qemu-guest-agent.service

%if !%{tools_only}
%post common
getent group kvm >/dev/null || groupadd -g 36 -r kvm
getent group qemu >/dev/null || groupadd -g 107 -r qemu
getent passwd qemu >/dev/null || \
useradd -r -u 107 -g qemu -G kvm -d / -s /sbin/nologin \
  -c "qemu user" qemu

%if %{have_modules_load}
    if [ "$1" = "1" ]; then
        modprobe -b kvm  &> /dev/null || :
    fi
%endif
%endif

%files -n qemu-img
%{_bindir}/qemu-img
%{_bindir}/qemu-io
%{_bindir}/qemu-nbd
%{_bindir}/qemu-storage-daemon
%{_mandir}/man1/qemu-img.1*
%{_mandir}/man8/qemu-nbd.8*
%{_mandir}/man1/qemu-storage-daemon.1*
%{_mandir}/man7/qemu-storage-daemon-qmp-ref.7*

%files -n qemu-guest-agent
%doc COPYING README.rst
%{_bindir}/qemu-ga
%{_mandir}/man8/qemu-ga.8*
%{_unitdir}/qemu-guest-agent.service
%{_udevrulesdir}/99-qemu-guest-agent.rules
%config(noreplace) %{_sysconfdir}/sysconfig/qemu-ga
%{_sysconfdir}/qemu-ga
%{_datadir}/%{name}/qemu-ga
%dir %{_localstatedir}/log/qemu-ga

%if !%{tools_only}
%files

%files tools
%{_bindir}/qemu-keymap
%{_bindir}/qemu-edid
%{_bindir}/qemu-trace-stap
%{_bindir}/elf2dmp
%{_datadir}/%{name}/simpletrace.py*
%{_datadir}/%{name}/tracetool/*.py*
%{_datadir}/%{name}/tracetool/backend/*.py*
%{_datadir}/%{name}/tracetool/format/*.py*
%{_datadir}/%{name}/dump-guest-memory.py*
%{_datadir}/%{name}/trace-events-all
%{_mandir}/man1/qemu-trace-stap.1*

%files -n qemu-pr-helper
%{_bindir}/qemu-pr-helper
%{_unitdir}/qemu-pr-helper.service
%{_unitdir}/qemu-pr-helper.socket
%{_mandir}/man8/qemu-pr-helper.8*

%files docs
%doc %{qemudocdir}

%files common
%license COPYING COPYING.LIB LICENSE
%{_mandir}/man7/qemu-qmp-ref.7*
%{_mandir}/man7/qemu-cpu-models.7*
%{_mandir}/man7/qemu-ga-ref.7*

%dir %{_datadir}/%{name}/
%{_datadir}/%{name}/keymaps/
%{_mandir}/man1/%{name}.1*
%{_mandir}/man7/qemu-block-drivers.7*
%attr(4755, -, -) %{_libexecdir}/qemu-bridge-helper
%config(noreplace) %{_sysconfdir}/sasl2/%{name}.conf
%ghost %{_sysconfdir}/kvm
%dir %{_sysconfdir}/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/bridge.conf
%config(noreplace) %{_sysconfdir}/modprobe.d/vhost.conf
%config(noreplace) %{_sysconfdir}/modprobe.d/kvm.conf

%ifarch x86_64
    %{_datadir}/%{name}/linuxboot.bin
    %{_datadir}/%{name}/multiboot.bin
    %{_datadir}/%{name}/multiboot_dma.bin
    %{_datadir}/%{name}/kvmvapic.bin
    %{_datadir}/%{name}/pvh.bin
%endif
%ifarch s390x
    %{_datadir}/%{name}/s390-ccw.img
%else
    %{_libdir}/%{name}/hw-uefi-vars.so
%endif
%{_datadir}/icons/*
%{_datadir}/%{name}/linuxboot_dma.bin
%if %{have_modules_load}
    %{_sysconfdir}/modules-load.d/kvm.conf
%endif
%if %{have_memlock_limits}
    %{_sysconfdir}/security/limits.d/95-kvm-memlock.conf
%endif

%files core
%ifarch ppc64le
    %{_datadir}/%{name}/slof.bin
%endif
%{_libexecdir}/qemu-kvm
%{_datadir}/systemtap/tapset/qemu-kvm.stp
%{_datadir}/systemtap/tapset/qemu-kvm-log.stp
%{_datadir}/systemtap/tapset/qemu-kvm-simpletrace.stp
%{_datadir}/%{name}/systemtap/script.d/qemu_kvm.stp
%{_datadir}/%{name}/systemtap/conf.d/qemu_kvm.conf
%{_datadir}/systemtap/tapset/qemu-img*.stp
%{_datadir}/systemtap/tapset/qemu-io*.stp
%{_datadir}/systemtap/tapset/qemu-nbd*.stp
%{_datadir}/systemtap/tapset/qemu-storage-daemon*.stp

%files device-display-virtio-gpu
%{_libdir}/%{name}/hw-display-virtio-gpu.so

%ifarch s390x
%files device-display-virtio-gpu-ccw
    %{_libdir}/%{name}/hw-s390x-virtio-gpu-ccw.so
%else
%files device-display-virtio-gpu-pci
    %{_libdir}/%{name}/hw-display-virtio-gpu-pci.so
%endif

%ifarch x86_64 %{power64}
%files device-display-virtio-vga
    %{_libdir}/%{name}/hw-display-virtio-vga.so
%endif

%files tests
%{testsdir}
%{_libdir}/%{name}/accel-qtest-%{kvm_target}.so

%files block-blkio
%{_libdir}/%{name}/block-blkio.so

%files block-curl
%{_libdir}/%{name}/block-curl.so
%if %{have_block_rbd}
%files block-rbd
%{_libdir}/%{name}/block-rbd.so
%endif
%files audio-pa
%{_libdir}/%{name}/audio-pa.so

%if 0%{have_spice}
%files ui-spice
    %{_libdir}/%{name}/hw-usb-smartcard.so
    %{_libdir}/%{name}/audio-spice.so
    %{_libdir}/%{name}/ui-spice-core.so
    %{_libdir}/%{name}/chardev-spice.so
%ifarch x86_64
    %{_libdir}/%{name}/hw-display-qxl.so
%endif
%endif

%if %{have_opengl}
%files ui-opengl
%{_libdir}/%{name}/ui-opengl.so
%files ui-egl-headless
%{_libdir}/%{name}/ui-egl-headless.so
%endif

%files device-usb-host
%{_libdir}/%{name}/hw-usb-host.so

%if %{have_usbredir}
%files device-usb-redirect
    %{_libdir}/%{name}/hw-usb-redirect.so
%endif

%files audio-dbus
%{_libdir}/%{name}/audio-dbus.so

%files ui-dbus
%{_libdir}/%{name}/ui-dbus.so

%endif
