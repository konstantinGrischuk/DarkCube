%{?commit:%global shortcommit %(c=%{commit}; echo ${c:0:7})}

%global __requires_exclude pkg-config

%global pkgdir %{_prefix}/lib/systemd
%global system_unit_dir %{pkgdir}/system
%global user_unit_dir %{pkgdir}/user

%if 0%{?__isa_bits} == 64
%global elf_bits (64bit)
%global elf_suffix ()%{elf_bits}
%endif

%bcond bzip2     1
%bcond gnutls    1
%bcond lz4       1
%bcond xz        1
%bcond zlib      1
%bcond zstd      1

%bcond bootstrap 0
%bcond tests     1
%bcond lto       1
%bcond docs      1

%bcond upstream  0

%if %{with bootstrap}
%global __meson_auto_features disabled
%endif

%{?release_override:%global autorelease %{release_override}%{?dist}}

Name:           systemd
Url:            https://systemd.io
Version:        %{?version_override}%{!?version_override:257}
Release:        33%{?dist}

%global stable %(c="%version"; [ "$c" = "${c#*.*}" ]; echo $?)

License:        LGPL-2.1-or-later AND MIT AND GPL-2.0-or-later
Summary:        System and Service Manager

%if %{defined commit}
Source0:        https://github.com/systemd/systemd/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
%else
Source0:        https://github.com/systemd/systemd/archive/v%{version_no_tilde}/%{name}-%{version_no_tilde}.tar.gz
%endif
Source1:        triggers.systemd
Source2:        split-files.py
Source3:        purge-nobody-user
Source4:        test_sysusers_defined.py

Source5:        yum-protect-systemd.conf

Source6:        inittab
Source7:        sysctl.conf.README
Source8:        systemd-journal-remote.xml
Source9:        systemd-journal-gatewayd.xml
Source10:       20-yama-ptrace.conf
Source11:       systemd-udev-trigger-no-reload.conf
Source13:       .abignore

Source14:       10-oomd-defaults.conf
Source15:       10-oomd-per-slice-defaults.conf

Source17:       10-map-count.conf

Source21:       macros.sysusers
Source22:       sysusers.attr
Source23:       sysusers.prov
Source24:       sysusers.generate-pre.sh

Source25:       98-default-mac-none.link

Source26:       rc.local
Source27:       systemd-resolved.sysusers

%if 0
GIT_DIR=../../src/systemd/.git git format-patch-ab --no-signature -M -N v235..v235-stable
i=1; for j in 00*patch; do printf "Patch%04d:      %s\n" $i $j; i=$((i+1));done|xclip
GIT_DIR=../../src/systemd/.git git diffab -M v233..master@{2017-06-15} -- hwdb/[67]* hwdb/parse_hwdb.py >hwdb.patch
%endif

%if %{without upstream}

Patch0001: 0001-Create-CNAME.patch
Patch0002: 0002-sd-json-sd-varlink-drop-unexported-functions-from-pu.patch
Patch0003: 0003-test-modernize-generate-sym-test.py.patch
Patch0004: 0004-test-also-generate-list-of-symbols-from-header-files.patch
Patch0005: 0005-man-systemd-cryptenroll-sort-fido2-credential-algori.patch
Patch0006: 0006-analyze-tab-fix.patch
Patch0007: 0007-analyze-add-missing-mask-option-to-help-text.patch
Patch0008: 0008-test-set-nsec3-salt-length-8-in-knot.conf.patch
Patch0009: 0009-test-capability-CAP_LINUX_IMMUTABLE-is-not-available.patch
Patch0010: 0010-test-fd-util-skip-test-when-lacking-privileges-to-cr.patch
Patch0011: 0011-test-fd-util-compare-FDs-to-bin-sh-instead-of-dev-nu.patch
Patch0012: 0012-mkosi-use-inetutils-package-instead-of-hostname-for-.patch
Patch0013: 0013-man-document-unprivileged-is-not-for-reading-propert.patch
Patch0014: 0014-profile.d-don-t-bail-if-SHELL_-variables-are-unset.patch
Patch0015: 0015-Fixing-VLAN-ranges-in-man-systemd.network.patch
Patch0016: 0016-test-bpf-restrict-fs-Migrate-to-new-assertion-macros.patch
Patch0017: 0017-man-update-example-in-systemd-measure.xml-35506.patch
Patch0018: 0018-systemd-cryptenroll.xml-fix-typo.patch
Patch0019: 0019-semaphore-skip-some-tests.patch
Patch0020: 0020-shell-completion-add-systemd-creds.patch
Patch0021: 0021-core-fix-loading-verity-settings-for-MountImages.patch
Patch0022: 0022-test-add-more-coverage-for-extensions-and-verity.patch
Patch0023: 0023-README-drop-darkcube-CI-badges.patch
Patch0024: 0024-meson.version-change-to-257.1.patch
Patch0025: 0025-journalctl-honor-quiet-with-setup-keys.patch
Patch0026: 0026-dbus-log-disconnect-on-api-and-system-busses.patch
Patch0027: 0027-manager-add-list-of-subscribers-to-dump-info.patch
Patch0028: 0028-exec-util-allow-to-invoke-polkit-ask-password-agent-.patch
Patch0029: 0029-mkosi-Fix-opensuse-build.patch
Patch0030: 0030-units-use-PrivateTmp-disconnected-instead-of-yes-if-.patch
Patch0031: 0031-battery-check-parse-options-before-checking-for-kern.patch
Patch0032: 0032-test-loop-block-return-77-on-skip-in-more-places.patch
Patch0033: 0033-mkosi-update-debian-commit-reference.patch
Patch0034: 0034-shell-completion-add-smbios11-verb-to-systemd-analyz.patch
Patch0035: 0035-logind-let-system-wide-idle-begin-at-the-time-logind.patch
Patch0036: 0036-tmpfiles-reduce-quoting-in-warning-message.patch
Patch0037: 0037-semaphore-bump-timeout.patch
Patch0038: 0038-Revert-semaphore-skip-some-tests.patch
Patch0039: 0039-mkosi-fix-section-for-WithNetwork.patch
Patch0040: 0040-test-time-util-fix-truncation-of-usec-to-sec.patch
Patch0041: 0041-network-don-t-warn-with-no-NSID-assigned.patch
Patch0042: 0042-TEST-35-LOGIN-check-only-tty-session.patch
Patch0043: 0043-test-README-Environment-setting-for-mkosi-should-be-.patch
Patch0044: 0044-mkosi-temporarily-disable-panic_on_warn.patch
Patch0045: 0045-networkd-show-wireguard-private-key-read-error-numbe.patch
Patch0046: 0046-systemctl-edit-ignore-ENOENT-from-unit_is_masked.patch
Patch0047: 0047-test-skip-TEST-69-SHUTDOWN-on-ubuntu-too.patch
Patch0048: 0048-mkosi-Fix-tools-image-package-name.patch
Patch0049: 0049-tpm2-util-Also-retry-unsealing-after-policy_pcr-retu.patch
Patch0050: 0050-resolved-if-one-transaction-completes-expect-other-t.patch
Patch0051: 0051-man-Document-generator-sandbox-environment.patch
Patch0052: 0052-ukify-Fix-regression-in-no-sign-kernel-flag.patch
Patch0053: 0053-mkosi-switch-debian-ubuntu-to-ci-v257-stable-branch.patch
Patch0054: 0054-semaphore-switch-debian-ubuntu-to-ci-v257-stable-bra.patch
Patch0055: 0055-Revert-terminal-util-unify-code-that-resets-dev-cons.patch
Patch0056: 0056-mkosi-move-config-options.patch
Patch0057: 0057-mkosi-Update-to-latest.patch
Patch0058: 0058-mkosi-Add-gdb-to-tools-tree.patch
Patch0059: 0059-mkosi-Add-libz1-to-opensuse-tools-tree.patch
Patch0060: 0060-mkosi-Enable-darkcube-for-darkcube-Stream-tools-tree.patch
Patch0061: 0061-mkosi-Use-tools-tree-by-default.patch
Patch0062: 0062-mkosi-Use-build-as-extra-search-path-by-default.patch
Patch0063: 0063-mkosi.clangd-Don-t-pass-host-if-we-re-not-using-flat.patch
Patch0064: 0064-mkosi.clangd-Fail-on-command-errors.patch
Patch0065: 0065-docs-Simplify-hacking-documentation.patch
Patch0066: 0066-mkosi-Fix-authselect-systemd-homed-feature-name.patch
Patch0067: 0067-docs-Use-meson-compile-instead-of-ninja.patch
Patch0068: 0068-docs-Explicitly-mention-.local-bin-in-section-on-ins.patch
Patch0069: 0069-mkosi-update-opensuse-spec-repo-commit.patch
Patch0070: 0070-mkosi-update-openSUSE-commit-reference.patch
Patch0071: 0071-mkosi-add-libopenssl-devel-package-to-openSUSE-tools.patch
Patch0072: 0072-mkosi-switch-to-github-mirror-of-openSUSE-sources-fr.patch
Patch0073: 0073-mkosi-Allow-disabling-vcs-tag-via-environment-variab.patch
Patch0074: 0074-docs-Use-mkosi-sandbox-in-test-documentation-as-well.patch
Patch0075: 0075-test-update-README-s-Ubuntu-CI-section-for-mkosi-cha.patch
Patch0076: 0076-mkosi-Add-docbook-tools.patch
Patch0077: 0077-mkosi-Handle-directories-in-debian-not-installed-cor.patch
Patch0078: 0078-mkosi-Warn-on-unpackaged-files-in-the-debian-package.patch
Patch0079: 0079-mkosi-Update-to-latest.patch
Patch0080: 0080-mkosi-Make-path-exclude-more-generic.patch
Patch0081: 0081-packit-Move-fmf-metadata-into-upstream.patch
Patch0082: 0082-mkosi-replace-deprecated-settings-and-command-with-n.patch
Patch0083: 0083-mkosi-Migrate-more-deprecated-options.patch
Patch0084: 0084-ci-Rename-qemu-variable-to-vm.patch
Patch0085: 0085-fmf-Insist-on-mkosi-sha-being-available.patch
Patch0086: 0086-fmf-Support-being-used-downstream-in-dist-git-tests.patch
Patch0087: 0087-core-fix-assert-when-AddDependencyUnitFiles-is-calle.patch
Patch0088: 0088-repart-Use-streq_ptr.patch
Patch0089: 0089-sd-device-add-missing-debugging-log.patch
Patch0090: 0090-sd-device-fix-validation-for-devices-under-sys-firmw.patch
Patch0091: 0091-resolved-stop-mdns-lnrr-when-config-changes-to-disab.patch
Patch0092: 0092-shared-hibernate-util-don-t-attempt-to-fiemap-fd-if-.patch
Patch0093: 0093-shared-hibernate-util-handle-the-case-where-no-swap-.patch
Patch0094: 0094-locale-setup-do-not-load-locale-from-environemnt-whe.patch
Patch0095: 0095-machine-GC-machine-when-no-leader-PID-is-set.patch
Patch0096: 0096-creds-fix-use-after-free-in-varlink-interface.patch
Patch0097: 0097-core-unit-serialize-fix-serialization-of-markers.patch
Patch0098: 0098-test-answer-2nd-mdadm-create-question-for-compat-wit.patch
Patch0099: 0099-hwdb-comment-out-the-entry-for-Logitech-MX-Keys-for-.patch
Patch0100: 0100-mkosi-Install-which-in-build-image.patch
Patch0101: 0101-packit-Simplify-configuration.patch
Patch0102: 0102-fmf-Check-out-target-branch-in-packit.patch
Patch0103: 0103-stdio-bridge-fix-polled-fds.patch
Patch0104: 0104-Revert-mkosi-Fix-opensuse-build.patch
Patch0105: 0105-CI-add-OBS-workflow-integration-to-build-packages-on.patch
Patch0106: 0106-obs-also-trigger-darkcube-package-builds.patch
Patch0107: 0107-systemctl-also-ignore-ENOENT-in-checking-inhibitors.patch
Patch0108: 0108-systemctl-certainly-ignore-ENOENT-in-checking-inhibi.patch
Patch0109: 0109-journalctl-make-invocation-and-list-invocations-acce.patch
Patch0110: 0110-meson-bump-version-to-257.2.patch
Patch0111: 0111-fmf-Don-t-fail-if-we-can-t-put-selinux-in-permissive.patch
Patch0112: 0112-fmf-Fix-dist-git-example.patch
Patch0113: 0113-fmf-Fix-glob.patch
Patch0114: 0114-fmf-Only-mess-with-etc-yum.repos.d-when-running-with.patch
Patch0115: 0115-fmf-Dump-CPU-and-memory-information.patch
Patch0116: 0116-TEST-06-SELINUX-Add-knob-to-allow-checking-for-AVCs.patch
Patch0117: 0117-fmf-Force-SELinux-relabel-when-running-within-testin.patch
Patch0118: 0118-test-Drop-set-x-from-integration-test-setup.sh.patch
Patch0119: 0119-test-Only-plug-in-integration-test-setup.sh-in-inter.patch
Patch0120: 0120-mkosi-Re-enable-TEST-21-DFUZZER-when-running-with-sa.patch
Patch0121: 0121-fmf-Move-meson-logs-and-failed-test-journals-to-test.patch
Patch0122: 0122-fmf-Log-clock-source.patch
Patch0123: 0123-tree-wide-Fix-python-formatting.patch
Patch0124: 0124-test-Add-option-to-save-in-progress-test-journals-to.patch
Patch0125: 0125-test-Don-t-register-machines-with-machined-unless-we.patch
Patch0126: 0126-test-Move-StateDirectory-directive-into-dropin.patch
Patch0127: 0127-fmf-Bump-inotify-limits-to-avoid-systemd-nspawn-fail.patch
Patch0128: 0128-fmf-Use-different-heuristic-on-beefy-systems.patch
Patch0129: 0129-fmf-Skip-TEST-21-DFUZZER.patch
Patch0130: 0130-test-Fix-bug-in-integration-test-wrapper.patch
Patch0131: 0131-test-Only-move-journal-file-if-we-didn-t-just-unlink.patch
Patch0132: 0132-fmf-Only-move-logs-if-corresponding-directory-exists.patch
Patch0133: 0133-mkosi-Install-libxslt-on-darkcube-darkcube-instead-of-xs.patch
Patch0134: 0134-man-Clarify-systemd-notify-and-sd_notify-PID-documen.patch
Patch0135: 0135-mkosi-Update-to-latest.patch
Patch0136: 0136-test-Drop-sandbox-from-integration-test-wrapper.patch
Patch0137: 0137-ci-Stop-archiving-packages.patch
Patch0138: 0138-sbsign-Make-two-debug-logs-into-error-logs.patch
Patch0139: 0139-sbsign-Make-sure-output-file-mode-respects-umask.patch
Patch0140: 0140-mkosi-Don-t-set-ToolsTreeRepositories-for-darkcube-Str.patch
Patch0141: 0141-mkosi-Update-to-latest.patch
Patch0142: 0142-mkosi-Use-a-bigger-variety-of-tools-tree-distributio.patch
Patch0143: 0143-mkosi-lcov-and-shellcheck-are-not-in-darkcube-10.patch
Patch0144: 0144-mkosi-Don-t-set-O-orphan_file-in-darkcube-stream-9-too.patch
Patch0145: 0145-mkosi-Run-more-commands-as-root.patch
Patch0146: 0146-test-Look-for-qemu-in-usr-libexec-qemu-kvm-as-well.patch
Patch0147: 0147-TEST-74-AUX-UTILS-Move-run0-pcrlock-test-to-TEST-70-.patch
Patch0148: 0148-test-Make-sure-we-run-lcov-from-the-meson-source-dir.patch
Patch0149: 0149-mkosi-Run-two-more-mkosi-commands-with-sudo.patch
Patch0150: 0150-mkosi-Update-to-latest.patch
Patch0151: 0151-mkosi-Add-back-preserve-env-when-running-integration.patch
Patch0152: 0152-mkosi-Drop-usage-of-_systemd_QUIET-in-arch-build-scr.patch
Patch0153: 0153-HACKING-Move-OBS-section-further-down.patch
Patch0154: 0154-docs-HACKING-use-run0-to-indicate-which-commands-req.patch
Patch0155: 0155-HACKING-Drop-run0-from-mkosi-boot-invocation.patch
Patch0156: 0156-boot-Improve-log-message.patch
Patch0157: 0157-efivars-deal-with-uncommitted-efi-variables.patch
Patch0158: 0158-core-device-do-not-drop-backslashes-in-SYSTEMD_WANTS.patch
Patch0159: 0159-test-add-test-cases-for-parsing-SYSTEMD_WANTS-SYSTEM.patch
Patch0160: 0160-process-util-do-not-unblock-unrelated-signals-while-.patch
Patch0161: 0161-stub-drop-PE-sections-parsing-cap.patch
Patch0162: 0162-bus-wait-for-jobs-fix-service-result-table.patch
Patch0163: 0163-man-also-fix-documentation-of-start-limit-hit.patch
Patch0164: 0164-varlink-fix-error-name.patch
Patch0165: 0165-core-job-never-consider-reload-jobs-redundant.patch
Patch0166: 0166-mount-util-make-path_get_mount_info_at-also-read-uta.patch
Patch0167: 0167-machine-revert-type-change-of-leader-in-io.systemd.M.patch
Patch0168: 0168-resolved-do-not-disable-mdns-llmnr-globally-if-it-s-.patch
Patch0169: 0169-resolved-stop-mdns-llmnr-if-no-interface-request-it-.patch
Patch0170: 0170-man-fix-reference-to-non-existing-ukify-parameter.patch
Patch0171: 0171-ukify-add-loongarch64-to-efi-arch.patch
Patch0172: 0172-ukify-add-riscv32-to-efi-arch.patch
Patch0173: 0173-tools-add-loongarch64-to-debug-sd-boot-script.patch
Patch0174: 0174-systemctl-fix-memleak.patch
Patch0175: 0175-random-util-fix-compilation-error.patch
Patch0176: 0176-mkosi-Update-to-latest.patch
Patch0177: 0177-mkosi-Bump-minimum-version-to-25.patch
Patch0178: 0178-mkosi-Add-VCS_TAG-to-PassEnvironment.patch
Patch0179: 0179-mkosi-add-loongarch64-to-Debian-s-list-of-EFI-arches.patch
Patch0180: 0180-kbd-model-map-add-a-georgian-mapping.patch
Patch0181: 0181-core-add-trigger-to-path-unit-debug-log.patch
Patch0182: 0182-test-cleanup-after-testcase_12_resolvectl2.patch
Patch0183: 0183-test-install-stub-package-for-test-ukify-unit-test.patch
Patch0184: 0184-test-use-local-stub-if-available-in-test-ukify.patch
Patch0185: 0185-test-support-slow-test-ukify-on-Debian-Ubuntu.patch
Patch0186: 0186-man-Update-nss-myhostname.xml-to-reflect-files.patch
Patch0187: 0187-ukify-Fix-two-typing-issues.patch
Patch0188: 0188-meson-generate-keyboard-keys-list-from-local-input.h.patch
Patch0189: 0189-Fix-inversion-of-timesyncd_usec-epoch_usec-variables.patch
Patch0190: 0190-pe-do-not-warn-about-.initrd-addons.patch
Patch0191: 0191-Fix-tense-in-SD_MESSAGE_SHUTDOWN_STR.patch
Patch0192: 0192-firstboot-fix-crash-when-hostname-question-is-skippe.patch
Patch0193: 0193-build-deps-bump-coverallsapp-github-action-from-2.3..patch
Patch0194: 0194-build-deps-bump-softprops-action-gh-release-from-2.1.patch
Patch0195: 0195-build-deps-bump-super-linter-super-linter-from-7.1.0.patch
Patch0196: 0196-homectl-Fix-empty-checks.patch
Patch0197: 0197-ukify-measure-Revert-changes-to-use-SizeOfImage-from.patch
Patch0198: 0198-sysupdate-Update-example-mode-to-644-instead-of-444.patch
Patch0199: 0199-meson-add-install-tag-for-systemctl.patch
Patch0200: 0200-test-Drop-Dremote-enabled-instructions-from-readme.patch
Patch0201: 0201-test-Move-NO_BUILD-instructions-to-a-separate-sectio.patch
Patch0202: 0202-test-Move-external-packages-section-down-and-reword-.patch
Patch0203: 0203-repart-Don-t-fail-when-we-re-unable-to-read-file-att.patch
Patch0204: 0204-homectl-fix-typo-in-help-text.patch
Patch0205: 0205-homectl-fix-typo-in-man-page.patch
Patch0206: 0206-resolved-fix-DNSSEC-missing-key-error.patch
Patch0207: 0207-docs-Add-an-examples-for-command-line-access.patch
Patch0208: 0208-mkosi-Only-make-build-sources-ephemeral-if-NO_BUILD-.patch
Patch0209: 0209-vmspawn-ignore-failure-from-sshd-vsock-unit.patch
Patch0210: 0210-mkosi-extend-util-linux-script-config-drop-in-to-F43.patch
Patch0211: 0211-meson-Skip-getent-when-it-s-not-found.patch
Patch0212: 0212-meson-also-skip-uid-gid-check-for-nobody-user-group-.patch
Patch0213: 0213-core-namespace-relabel-bind-mount-source-based-on-th.patch
Patch0214: 0214-mkosi-Install-strace-in-build-image.patch
Patch0215: 0215-mkosi-Fix-section-for-BuildSourcesEphemeral.patch
Patch0216: 0216-mkosi-Work-around-regression-in-opensuse-rpm-4.20-re.patch
Patch0217: 0217-userdbctl-don-t-expect-argument-to-fuzzy.patch
Patch0218: 0218-userdb-reset-errno-before-getpwent.patch
Patch0219: 0219-network-routing-policy-rule-fix-compare-func.patch
Patch0220: 0220-test-network-add-test-case-for-issue-35874.patch
Patch0221: 0221-network-allow-to-configure-routing-policy-rule-even-.patch
Patch0222: 0222-test-network-add-test-case-for-requesting-routing-po.patch
Patch0223: 0223-meson-allow-to-customize-the-access-mode-for-tty-pts.patch
Patch0224: 0224-meson-fix-suite-of-alignment-check-tests.patch
Patch0225: 0225-hwdb-Make-remote-controllable-lights-work-out-of-the.patch
Patch0226: 0226-hwdb-update-to-main-2025-02-07.patch
Patch0227: 0227-udevadm-test-fix-gid-check.patch
Patch0228: 0228-update-utmp-do-not-give-up-if-the-first-attempt-at-c.patch
Patch0229: 0229-bootctl-fix-potential-uninitialized-memory-access.patch
Patch0230: 0230-bootctl-also-shown-whether-stub-loader-partition-dat.patch
Patch0231: 0231-bootctl-suppress-output-of-empty-partition-info-if-w.patch
Patch0232: 0232-bootctl-minor-reordering-of-fields-in-output.patch
Patch0233: 0233-missing_sched-add-CLONE_PIDFD.patch
Patch0234: 0234-stub-Mention-that-VirtualSize-should-be-SizeOfRawDat.patch
Patch0235: 0235-import-pubring.gpg-add-openSUSE-build-key.patch
Patch0236: 0236-import-update-to-current-darkcube-keyring.patch
Patch0237: 0237-ukify-do-not-fail-if-pefile-complains-about-hardcode.patch
Patch0238: 0238-tmpfiles-fix-copypasta-in-create_symlink-FIFO-symlin.patch
Patch0239: 0239-udev-worker-add-debugging-log-about-success-of-flock.patch
Patch0240: 0240-udev-watch-mention-that-the-failure-is-ignored.patch
Patch0241: 0241-udev-watch-do-not-try-to-remove-invalid-watch-handle.patch
Patch0242: 0242-login-Continue-watching-leader-pidfd-after-stop.patch
Patch0243: 0243-login-Queue-session-for-garbage-collection-on-leader.patch
Patch0244: 0244-ukify-print-debug-progress-messages-to-stderr.patch
Patch0245: 0245-ukify-Calculate-section-size-more-correctly.patch
Patch0246: 0246-mkosi-Update-to-latest.patch
Patch0247: 0247-core-condition-fix-segfault-when-key-not-found-in-os.patch
Patch0248: 0248-meson-bump-version-to-257.3.patch
Patch0249: 0249-ci-update-workflows-to-run-on-source-git-setup.patch
Patch0250: 0250-ci-setup-source-git-automation.patch
Patch0251: 0251-ci-reconfigure-Packit-for-darkcube-10.patch
Patch0252: 0252-journal-again-create-user-journals-for-users-with-hi.patch
Patch0253: 0253-tmpfiles-make-purge-hard-to-mis-use.patch
Patch0254: 0254-darkcube-use-system-auth-in-pam-systemd-user.patch
Patch0255: 0255-net-naming-scheme-start-darkcube10-naming-and-include-rh.patch
Patch0256: 0256-rules-copy-40-darkcube.rules-from-darkcube-9.patch
Patch0257: 0257-logind-set-RemoveIPC-to-false-by-default.patch
Patch0258: 0258-tmpfiles-don-t-create-resolv.conf-stub-resolv.conf-s.patch
Patch0259: 0259-rc-local-order-after-network-online.target.patch
Patch0260: 0260-random-util-increase-random-seed-size-to-1024.patch
Patch0261: 0261-journal-don-t-enable-systemd-journald-audit.socket-b.patch
Patch0262: 0262-journald.conf-don-t-touch-current-audit-settings.patch
Patch0263: 0263-rules-add-elevator-kernel-command-line-parameter.patch
Patch0264: 0264-pid1-bump-DefaultTasksMax-to-80-of-the-kernel-pid.ma.patch
Patch0265: 0265-udev-net-setup-link-change-the-default-MACAddressPol.patch
Patch0266: 0266-core-decrease-log-level-of-messages-about-use-of-Kil.patch
Patch0267: 0267-taint-remove-unmerged-bin.patch
Patch0268: 0268-presets-remove-resolved.patch
Patch0269: 0269-ci-run-mkosi-test-only-for-darkcube-and-darkcube-Stream.patch
Patch0270: 0270-taint-remove-unused-variable-usr_sbin.patch
Patch0271: 0271-packit-drop-the-libarchive-workaround.patch
Patch0272: 0272-coredump-by-default-process-and-store-core-files-up-.patch
Patch0273: 0273-Avoid-tmp-being-mounted-as-tmpfs-without-the-user-s-.patch
Patch0274: 0274-unit-don-t-add-Requires-for-tmp.mount.patch
Patch0275: 0275-units-add-Install-section-to-tmp.mount.patch
Patch0276: 0276-units-don-t-enable-tmp.mount-statically-in-local-fs..patch
Patch0277: 0277-netif-naming-scheme-add-darkcube-9.5-scheme.patch
Patch0278: 0278-netif-naming-scheme-rename-darkcube-10.0-to-darkcube-10.0.be.patch
Patch0279: 0279-net-naming-scheme-disable-NAMING_FIRMWARE_NODE_SUN.patch
Patch0280: 0280-netif-naming-scheme-introduce-darkcube-10.0-scheme.patch
Patch0281: 0281-udev-net_id-introduce-naming-scheme-for-darkcube-9.6.patch
Patch0282: 0282-ci-use-ubuntu-22-04-for-deploy-of-man-pages.patch
Patch0283: 0283-ci-fix-Packit.patch
Patch0284: 0284-ci-drop-testing-farm-test.patch
Patch0285: 0285-dbus-stash-the-subscriber-list-when-we-disconenct-fr.patch
Patch0286: 0286-manager-s-deserialized_subscribed-subscribed_as_strv.patch
Patch0287: 0287-shared-bus-util-move-bus_message_read_id128-to-bus-m.patch
Patch0288: 0288-shared-bus-util-move-bus_message_hash_ops-to-bus-mes.patch
Patch0289: 0289-shared-bus-util-move-string-set-append-get-funcs-to-.patch
Patch0290: 0290-shared-serialize-make-input-params-const.patch
Patch0291: 0291-shared-serialize-introduce-serialize_id128.patch
Patch0292: 0292-bus-util-do-not-reset-the-count-returned-by-sd_bus_t.patch
Patch0293: 0293-core-manager-use-FOREACH_ARRAY-at-one-more-place.patch
Patch0294: 0294-core-manager-drop-duplicate-bus-track-deserializatio.patch
Patch0295: 0295-bus-util-introduce-bus_get_instance_id.patch
Patch0296: 0296-core-serialize-API-bus-id-and-validate-before-deseri.patch
Patch0297: 0297-core-manager-restore-bus-track-deserialization-clean.patch
Patch0298: 0298-shared-bus-util-add-missing-set.h-include.patch
Patch0299: 0299-udevadm-test-add-missing-oom-check.patch
Patch0300: 0300-udev-rules-replace-type-func-type-func.patch
Patch0301: 0301-udev-rules-do-not-change-maximum-log-level-when-runn.patch
Patch0302: 0302-udevadm-test-introduce-v-verbose-option-to-show-verb.patch
Patch0303: 0303-udev-rules-show-original-token-string-in-log_event_e.patch
Patch0304: 0304-udev-rules-logs-result-of-format-substitution.patch
Patch0305: 0305-udev-rules-add-more-trace-logs-for-string-match.patch
Patch0306: 0306-udev-rules-introduce-udev_replace_chars_and_log.patch
Patch0307: 0307-udev-rules-ignore-whole-command-result-if-it-is-too-.patch
Patch0308: 0308-udev-rules-update-log-messages.patch
Patch0309: 0309-udev-rules-add-trace-logs-for-GOTO-and-parent-condit.patch
Patch0310: 0310-udev-move-enums-to-udev-def.h.patch
Patch0311: 0311-udev-move-listen_fds-to-udev-manager.c.patch
Patch0312: 0312-udev-several-coding-style-fixes.patch
Patch0313: 0313-udev-builtin-make-udev_builtin_add_property-and-frie.patch
Patch0314: 0314-udev-introduce-reference-counter-for-UdevEvent.patch
Patch0315: 0315-udev-net-make-Link-object-take-reference-to-UdevEven.patch
Patch0316: 0316-udev-move-parsers-for-config-file-kerenel-command-li.patch
Patch0317: 0317-udev-config-introduce-UdevConfig.patch
Patch0318: 0318-udev-reload-.rules-files-and-builtins-only-when-nece.patch
Patch0319: 0319-udev-also-reload-udev.conf-when-explicitly-requested.patch
Patch0320: 0320-TEST-17-use-udevadm-control-reload-or-systemctl-relo.patch
Patch0321: 0321-udevd-add-missing-header-for-glibc-2.34.patch
Patch0322: 0322-meson-sort-source-files.patch
Patch0323: 0323-sd-json-introduce-json_dispatch_log_level.patch
Patch0324: 0324-varlink-invert-uid-check-to-reduce-call-of-getuid.patch
Patch0325: 0325-string-util-modernize-split_pair.patch
Patch0326: 0326-udev-split-manager_init-and-manager_main-into-small-.patch
Patch0327: 0327-udev-config-split-on_ctrl_msg-into-small-pieces.patch
Patch0328: 0328-udev-introduce-udev_property_name_is_valid-and-frien.patch
Patch0329: 0329-udev-ctrl-refuse-ENV-control-message-with-invalid-en.patch
Patch0330: 0330-varlink-add-comments-for-io.systemd.service-interfac.patch
Patch0331: 0331-sd-varlink-introduce-sd_varlink_get_current_method.patch
Patch0332: 0332-TEST-17-UDEV-wait-for-udevd-being-restarted-after-ex.patch
Patch0333: 0333-udev-make-worker-event-source-take-file-descriptor.patch
Patch0334: 0334-udev-dump-split-out-dump_event-from-udevadm-test.c.patch
Patch0335: 0335-udev-rules-introduce-OPTIONS-dump-token.patch
Patch0336: 0336-udev-control-move-setting-of-log-level-to-manager_ad.patch
Patch0337: 0337-udev-config-allow-to-enable-trace-logging-through-ke.patch
Patch0338: 0338-udev-dump-voidify-one-function-call.patch
Patch0339: 0339-udev-dump-also-show-written-sysfs-attributes-and-sys.patch
Patch0340: 0340-udevadm-test-allow-to-specify-extra-directories-to-l.patch
Patch0341: 0341-shell-completion-udevadm-add-net_driver.patch
Patch0342: 0342-udev-sort-builtins.patch
Patch0343: 0343-udev-rules-log-the-first-line-number-when-continued.patch
Patch0344: 0344-chase-introduce-flags-that-verify-that-chased-inode-.patch
Patch0345: 0345-udevadm-verify-chase-specified-paths.patch
Patch0346: 0346-bash-completion-udevadm-verify-suggest-found-udev-ru.patch
Patch0347: 0347-udevadm-introduce-cat-command.patch
Patch0348: 0348-resolved-pick-up-new-DNSSEC-KSC-from-2024.patch
Patch0349: 0349-test_ukify-Skip-on-riscv64.patch
Patch0350: 0350-fuzz-journal-remote-use-ASSERT_OK-and-friends.patch
Patch0351: 0351-logs-show-skip-journal-entry-with-an-invalid-timesta.patch
Patch0352: 0352-man-mention-that-darkcube-9.0-net-naming-scheme-is-the-s.patch
Patch0353: 0353-backlight-Drop-support-for-actual_brightness.patch
Patch0354: 0354-mkosi-use-C10S-repo-for-building-RPMs.patch
Patch0355: 0355-test-adapt-TEST-22-to-the-downstream-purge-behavior.patch
Patch0356: 0356-mkosi-reconfigure-the-CI-for-darkcube-Stream-10.patch
Patch0357: 0357-test-skip-tests-for-components-not-shipped-in-darkcube-1.patch
Patch0358: 0358-ci-add-a-unique-identifier-to-each-GH-Actions-job.patch
Patch0359: 0359-test-limit-logging-when-running-TEST-21-DFUZZER.patch
Patch0360: 0360-man-mention-darkcube-documentation-in-systemctl-s-man-pa.patch
Patch0361: 0361-ukify-switch-from-zstd-to-zstandard.patch
Patch0362: 0362-ukify-fix-zboot-parsing-with-zstd.patch
Patch0363: 0363-ukify-if-the-specified-kernel-is-not-a-valid-PE-file.patch
Patch0364: 0364-ukify-fix-version-detection-for-aarch64-zboot-kernel.patch
Patch0365: 0365-ukify-when-decompressing-kernel-before-signing-call-.patch
Patch0366: 0366-udev-net_id-introduce-naming-scheme-for-darkcube-10.1.patch
Patch0367: 0367-udev-net_id-introduce-naming-scheme-for-darkcube-9.7.patch
Patch0368: 0368-sd-event-drop-inotify-event-from-buffer-when-no-even.patch
Patch0369: 0369-test-add-test-case-for-issue-38265.patch
Patch0370: 0370-tree-wide-check-more-log-message-format-in-log_struc.patch
Patch0371: 0371-core-output-log-cycle-path-in-one-log-message-not-ma.patch
Patch0372: 0372-core-make-log-cycle-messages-recognizable-via-messag.patch
Patch0373: 0373-core-change-ordering-cycle-log-message-log-levels.patch
Patch0374: 0374-core-cast-log_oom-got-void.patch
Patch0375: 0375-core-when-removing-a-job-from-a-transaction-include-.patch
Patch0376: 0376-catalog-add-entries-for-the-order-cycle-log-messages.patch
Patch0377: 0377-flush_ports-flush-POSIX-message-queues-properly.patch
Patch0378: 0378-Add-entry-type-type1-type2-option-to-kernel-install.patch
Patch0379: 0379-kernel-install-regroup-options-in-help-meesage.patch
Patch0380: 0380-kernel-install-do-not-mix-and.patch
Patch0381: 0381-man-kernel-install-mention-entry-type-option-in-the-.patch
Patch0382: 0382-bootspec-rename-boot_entry_type_to_string-to-boot_en.patch
Patch0383: 0383-bootspec-include-UKI-in-descriptive-name-for-type-2.patch
Patch0384: 0384-bootspec-rename-BootEntryType-values.patch
Patch0385: 0385-bootspec-rename-boot_entry_source_to_string-to-boot_.patch
Patch0386: 0386-bootspec-boot_entry_source_to_json_string-to-boot_en.patch
Patch0387: 0387-90-uki-copy.install-Skip-removing-UKI-related-when-B.patch
Patch0388: 0388-hwdb-add-front-button-support-for-MSI-Claw-7-AI-A2VM.patch
Patch0389: 0389-hwdb-add-accel-orientation-and-location-for-the-BMAX.patch
Patch0390: 0390-hwdb.d-add-support-for-Akoya-P15645.patch
Patch0391: 0391-hwdb.d-add-ANP09-Intel-n100-tablet-sensor-configurat.patch
Patch0392: 0392-hwdb-add-axis-range-corrections-for-the-Lenovo-Yoga-.patch
Patch0393: 0393-hwdb-add-GOLD-WARRIOR-SIM-PhoenixRC-10411R.patch
Patch0394: 0394-hwdb-add-Code-Mercenaries-Hard-und-Software-GmbH-Vir.patch
Patch0395: 0395-hwdb-Add-accel-orientation-quirk-for-the-GPD-Pocket-.patch
Patch0396: 0396-hwdb-add-rotation-profile-matrix-for-Rog-Ally-X-2024.patch
Patch0397: 0397-hwdb-fix-backspace-not-working-on-HP-Pavilion-laptop.patch
Patch0398: 0398-hwdb-keyboard-Map-FN-key-on-TUXEDO-NB02-devices.patch
Patch0399: 0399-hwdb-keyboard-Map-FN-key-on-TUXEDO-InfinityFlex-14-G.patch
Patch0400: 0400-hwdb-add-G-Mode-key-support-37175.patch
Patch0401: 0401-Add-emulated-release-to-G-Mode-key.patch
Patch0402: 0402-hwdb-keyboard-Add-Alienware-special-keys.patch
Patch0403: 0403-hwdb-add-bladeRF-SDR-devices.patch
Patch0404: 0404-hwdb-append-ID_SOFTWARE_RADIO-to-hwdb-parser.patch
Patch0405: 0405-hwdb.d-reword-and-simplify-boilerplate-texts.patch
Patch0406: 0406-hwdb.d-update-expand-boilerplate-on-various-hwdb-fil.patch
Patch0407: 0407-hwdb-say-that-settings-can-be-also-set-to-0.patch
Patch0408: 0408-hwdb-add-Analog-Devices-PLUTO-SDR.patch
Patch0409: 0409-hwdb-append-ID_MM_DEVICE_IGNORE-to-hwdb-parser.patch
Patch0410: 0410-hwdb-run-update-hwdb.patch
Patch0411: 0411-hwdb-run-update-hwdb-autosuspend.patch
Patch0412: 0412-hwdb-add-missing-PLUTO-SDR-vendor-name.patch
Patch0413: 0413-hwdb-add-Ettus-Research-SDR-devices.patch
Patch0414: 0414-hwdb-add-RTL-SDR-devices.patch
Patch0415: 0415-hwdb-merge-entries-for-Ettus-Research-B200.patch
Patch0416: 0416-hwdb-make-Saitek-PLC-Pro-Flight-Rudder-Pedals-a-joys.patch
Patch0417: 0417-hwdb-fix-touchpad-for-ASUS-X1504ZA-37696.patch
Patch0418: 0418-hwdb-add-support-for-Loupedeck-devices.patch
Patch0419: 0419-hwdb-Acer-Nitro-ANV15-51-Mic-Toggle.patch
Patch0420: 0420-hwdb-Added-Beacn-and-TC-Helicon-Audio-controllers-37.patch
Patch0421: 0421-hwdb-Add-support-for-Lenovo-IdeaPad-Slim-5-series.patch
Patch0422: 0422-hwdb-Add-hwbd-definitions-for-maker-tools.patch
Patch0423: 0423-hwdb-Add-accel-orientation-quirk-for-the-Microtech-e.patch
Patch0424: 0424-hwdb-add-70-maker-tools.hwdb-to-meson.build.patch
Patch0425: 0425-hwdb-fix-typo-in-70-maker-tools.hwdb.patch
Patch0426: 0426-hwdb-update.patch
Patch0427: 0427-Fix-Positivo-K116J-search-key-and-www-shortcut.patch
Patch0428: 0428-hwdb-Acer-Nitro-ANV15-51-Nitro-Sense-Toggle.patch
Patch0429: 0429-hwdb-several-cleanups.patch
Patch0430: 0430-hwdb-disable-Asus-ROG-keyboards-sending-poweroff.patch
Patch0431: 0431-hwdb-update.patch
Patch0432: 0432-hwdb-update-autosuspend-rules.patch
Patch0433: 0433-hwdb-set-touchpad-resolution-for-ThinkPad-T14-Gen2a.patch
Patch0434: 0434-Revert-hwdb-disable-Asus-ROG-keyboards-sending-power.patch
Patch0435: 0435-hwdb-Add-launch-emoji-keyboard-mapping-for-Asus-M160.patch
Patch0436: 0436-Enable-KEY_PERFORMANCE-key-present-on-Linux-6.17.patch
Patch0437: 0437-hwdb-add-HP-150-Wired-Mouse-37341.patch
Patch0438: 0438-core-transaction-do-not-attempt-to-log-n-a-as-a-jour.patch
Patch0439: 0439-test-add-test-case-for-AddDependencyUnitFiles-assert.patch
Patch0440: 0440-TEST-17-drop-unnecessary-PATH-setting.patch
Patch0441: 0441-chase-check-the-result-is-a-directory-or-regular-fil.patch
Patch0442: 0442-bootctl-stop-printing-Stub-Boot-loader-set-partition.patch
Patch0443: 0443-ukify-rstrip-and-escape-binary-null-characters-from-.patch
Patch0444: 0444-coredump-drop-RestrictSUIDSGID-option-38640.patch
Patch0445: 0445-ukify-fix-insertion-of-padding-in-merged-sections.patch
Patch0446: 0446-core-introduce-Unit.dependency_generation-counter-an.patch
Patch0447: 0447-core-unit-use-UNIT_FOREACH_DEPENDENCY_SAFE-at-severa.patch
Patch0448: 0448-test-rename-TEST-53-ISSUE-16347-to-TEST-53-TIMER.patch
Patch0449: 0449-test-restarting-elapsed-timer-shouldn-t-trigger-the-.patch
Patch0450: 0450-test-check-the-next-elapse-timer-timestamp-after-des.patch
Patch0451: 0451-timer-don-t-run-service-immediately-after-restart-of.patch
Patch0452: 0452-test-store-and-compare-just-the-property-value.patch
Patch0453: 0453-pam_systemd-honor-session-class-provided-via-PAM-env.patch
Patch0454: 0454-udev-net_id-introduce-naming-scheme-for-darkcube-10.2.patch
Patch0455: 0455-udev-net_id-introduce-naming-scheme-for-darkcube-9.8.patch
Patch0456: 0456-test-split-VM-only-subtests-from-TEST-74-AUX-UTILS-t.patch
Patch0457: 0457-core-transaction-first-drop-unmergable-jobs-for-anch.patch
Patch0458: 0458-test-add-test-case-for-issue-38765.patch
Patch0459: 0459-strv-add-strv_equal_ignore_order-helper.patch
Patch0460: 0460-pam-minor-coding-style-tweaks.patch
Patch0461: 0461-user-record-add-helper-that-checks-if-a-provided-use.patch
Patch0462: 0462-user-record-add-support-for-alias-user-names-to-user.patch
Patch0463: 0463-pam_systemd_home-use-right-field-name-in-error-messa.patch
Patch0464: 0464-pam_systemd_home-support-login-with-alias-names-user.patch
Patch0465: 0465-homed-support-user-record-aliases.patch
Patch0466: 0466-homectl-add-support-for-creating-users-with-alias-na.patch
Patch0467: 0467-test-add-test-for-homed-alias-and-realm-user-resolut.patch
Patch0468: 0468-update-TODO.patch
Patch0469: 0469-udev-create-symlinks-for-s390-PTP-devices.patch
Patch0470: 0470-test-build-the-crashing-test-binary-outside-of-the-t.patch
Patch0471: 0471-test-exclude-test-stacktrace-not-symbolized-from-the.patch
Patch0472: 0472-mkosi-install-test-dependencies-for-EnterNamespace-t.patch
Patch0473: 0473-coredump-verify-pidfd-after-parsing-data-in-usermode.patch
Patch0474: 0474-coredump-restore-compatibility-with-older-patterns.patch
Patch0475: 0475-coredump-wrap-long-lines-fix-grammar-in-comments.patch
Patch0476: 0476-coredump-get-rid-of-_META_MANDATORY_MAX.patch
Patch0477: 0477-coredump-use-d-in-kernel-core-pattern.patch
Patch0478: 0478-coredump-also-stop-forwarding-non-dumpable-processes.patch
Patch0479: 0479-coredump-get-rid-of-a-bogus-assertion.patch
Patch0480: 0480-coredump-add-support-for-new-F-PIDFD-specifier.patch
Patch0481: 0481-coredump-when-F-pidfd-is-used-again-allow-forwarding.patch
Patch0482: 0482-coredump-introduce-an-enum-to-wrap-dumpable-constant.patch
Patch0483: 0483-Define-helper-to-call-PR_SET_DUMPABLE.patch
Patch0484: 0484-coredump-fix-0-passed-as-pointer-warning.patch
Patch0485: 0485-man-fix-a-missing-word.patch
Patch0486: 0486-sd_bus_open_user_machine-Don-t-shortcut-without-nece.patch
Patch0487: 0487-udev-set-clock-group-for-PTP-and-RTC-devices.patch
Patch0488: 0488-coredump-handle-ENOBUFS-and-EMSGSIZE-the-same-way.patch
Patch0489: 0489-strv-introduce-string_strv_hashmap_remove.patch
Patch0490: 0490-unit-file-introduce-unit_file_remove_from_name_map.patch
Patch0491: 0491-core-unit-remove-path-to-transient-unit-file-from-un.patch
Patch0492: 0492-TEST-07-PID1-add-reprudcer-for-issue-35190.patch
Patch0493: 0493-tools-check-version-history-avoid-DeprecationWarning.patch
Patch0494: 0494-man-don-t-duplicate-version-in-History-section.patch
Patch0495: 0495-tools-ignore-root-element-explicitly-in-check-versio.patch
Patch0496: 0496-systemd-logind-Add-signal-section-in-man-systemd-log.patch
Patch0497: 0497-timer-rebase-the-next-elapse-timestamp-only-if-timer.patch
Patch0498: 0498-timer-rebase-last_trigger-timestamp-if-needed.patch
Patch0499: 0499-fstab-generator-fix-options-in-systemd.mount-extra-a.patch
Patch0500: 0500-hwdb-Add-Accelerometer-mount-matrix-for-Irbis-TW43.patch
Patch0501: 0501-hwdb-map-FN-key-on-TongFang-X4SP4NAL-laptops.patch
Patch0502: 0502-hwdb-update-rules.patch
Patch0503: 0503-hwdb-update-autosuspend-rules.patch
Patch0504: 0504-Add-Razer-Cobra-mouse-to-hwdb.patch
Patch0505: 0505-hwdb-enable-autosuspend-for-Dell-DW5826e-WWAN-modem.patch
Patch0506: 0506-hwdb-sort-SDR-devices-by-vendor-name.patch
Patch0507: 0507-70-mouse.hwdb-Add-Razer-Basilisk-V3-Asus-Cerberus-2-.patch
Patch0508: 0508-hwdb-run-update-hwdb.patch
Patch0509: 0509-Add-Hantek-DSO-6022-oscilloscopes-and-compatible-dev.patch
Patch0510: 0510-Update-60-sensor.hwdb-Add-support-for-Lenovo-Legion-.patch
Patch0511: 0511-hwdb-add-Airspy-devices.patch
Patch0512: 0512-hwdb-add-more-devices.patch
Patch0513: 0513-hwdb-add-MiriSDR-MSi2500-devices.patch
Patch0514: 0514-hwdb-add-missing-Ettus-Research-B200-rule.patch
Patch0515: 0515-hwdb-add-LimeSDR-XTRX-devices.patch
Patch0516: 0516-hwdb-add-HydraSDR-RFOne.patch
Patch0517: 0517-hwdb-add-SDRplay-devices.patch
Patch0518: 0518-hwdb-update.patch
Patch0519: 0519-hwdb-fix-calibrate-rotation-sensor-for-Positivo-K116.patch
Patch0520: 0520-Add-Nulea-M501-trackball-to-hwdb.patch
Patch0521: 0521-add-comment-to-70-mouse.hwdb-regarding-generic-name-.patch
Patch0522: 0522-remove-extra-space-from-new-hwdb.d-70-mouse.hwdb-ent.patch
Patch0523: 0523-remove-bonus-line.patch
Patch0524: 0524-hwdb-drop-trailing-whitespace.patch
Patch0525: 0525-remove-Nulea-M501-usb-entry-from-hwdb.patch
Patch0526: 0526-test-parse_hwdb-wrap-Or-inside-an-And-in-a-Group.patch
Patch0527: 0527-rules-extend-60-input-id.rules-to-allow-for-bus-vid-.patch
Patch0528: 0528-hwdb-don-t-tag-a-named-Mouse-device-as-pointingstick.patch
Patch0529: 0529-hwdb-Add-V64x_V65xAU-to-list-of-Clevo-models-where-s.patch
Patch0530: 0530-hwdb-gpd-micropc2-sensor-39493.patch
Patch0531: 0531-hwdb-add-support-for-the-Logitech-MX-Master-4-39490.patch
Patch0532: 0532-hwdb-add-entry-for-Acer-Switch-One-10-SW1-011-39716.patch
Patch0533: 0533-keymap-Ignore-brightness-keys-on-Dell-Inspiron-3505-.patch
Patch0534: 0534-Update-hwdb.patch
Patch0535: 0535-hwdb-Add-Elecom-IST-Pro-trackball-39762.patch
Patch0536: 0536-hwdb-Fix-keyboard-backlight-keys-on-Acer-Nitro-5-AN5.patch
Patch0537: 0537-hwdb-Add-alternative-mode-for-Beacn-Mic-39868.patch
Patch0538: 0538-Update-hwdb.patch
Patch0539: 0539-hwdb-add-ProtoArc-EM01-NL-mouse-configuration.patch
Patch0540: 0540-hwdb-add-Magic-Trackpad-v2-USB-C-2024-to-quirks-4003.patch
Patch0541: 0541-hwdb-sensor-Remove-Lenovo-IdeaPad-D330-accel-mount-m.patch
Patch0542: 0542-Update-hwdb.patch
Patch0543: 0543-hwdb-update-autosuspend-rules.patch
Patch0544: 0544-hwdb-Add-ACCEL_MOUNT_MATRIX-for-variant-of-TERRA-PAD.patch
Patch0545: 0545-hwdb-sensor-Add-HP-OmniBook-Ultra-Flip-14-accel-moun.patch
Patch0546: 0546-hwdb-sensor-Remove-Lenovo-IdeaPad-Duet-3-accel-mount.patch
Patch0547: 0547-hwdb-Fix-ACCEL_MOUNT_MATRIX-for-Lenovo-Ideapad-MIIX-.patch
Patch0548: 0548-hwdb-fix-unstable-button-triggering-on-Mipad-2-under.patch
Patch0549: 0549-Update-hwdb.patch
Patch0550: 0550-hwdb-touchpad-config-for-Apple-MacbookPro12-1-Early-.patch
Patch0551: 0551-Add-Lenovo-Y50-70-touchpad-to-60-evdev.hwdb.patch
Patch0552: 0552-quirks-sensor-add-info-about-ACPI-accel_matrix.patch
Patch0553: 0553-quirks-Re-add-D330-accel_matrix-as-identity-one-4022.patch
Patch0554: 0554-quirks-touchpad-Set-Duet-3-bt-touchpad-internal.patch
Patch0555: 0555-hwdb-Add-missing-scancodes-for-Lenovo-Legion-devices.patch
Patch0556: 0556-hwdb-Add-missing-vendor-names-for-older-AYANEO-devic.patch
Patch0557: 0557-hwdb-add-matrix-for-ASUS-2-in-1-T101HA.patch
Patch0558: 0558-hwdb-add-HP-EliteBoard-Mic-mute-key-mapping.patch
Patch0559: 0559-hwdb-Add-GPD-Pocket-4-chassis-quirk.patch
Patch0560: 0560-hwdb-make-three-more-hwdb-files-parsed-by-parse_hwdb.patch
Patch0561: 0561-hwdb-set-touchpad-resolution-for-all-ThinkPad-T49x-c.patch
Patch0562: 0562-hwdb-Update-Lenovo-Legion-Go-Models.patch
Patch0563: 0563-hwdb-Add-extended-SteelSeries-Arctis-headset-device-.patch
Patch0564: 0564-hwdb-keyboard-fix-typo-CAPSLOCK-to-NUMLOCK.patch
Patch0565: 0565-hwdb-keyboard-uppercase-apple-id.patch
Patch0566: 0566-integritysetup-Add-support-for-hmac-sha512.patch
Patch0567: 0567-integritysetup-Add-PHMAC-algorithm-to-list-of-known-.patch
Patch0568: 0568-core-increment-start-limit-counter-only-when-we-can-.patch
Patch0569: 0569-TEST-07-PID1-wait-for-systemd-resolved-being-stopped.patch
Patch0570: 0570-test-extend-start-limit-interval.patch
Patch0571: 0571-userdbctl-optionally-show-user-group-data-from-JSON-.patch
Patch0572: 0572-man-fix-typo.patch
Patch0573: 0573-test-fix-test-with-Dnetworkd-false.patch
Patch0574: 0574-ci-run-apt-get-update-before-running-mkosi.patch
Patch0575: 0575-test-journal-dump-dump-the-headers-of-journal-files.patch
Patch0576: 0576-journal-store-counts-not-byte-sizes-in-table-size-co.patch
Patch0577: 0577-journal-treble-field-hash-table-size.patch
Patch0578: 0578-nspawn-move-uid-shift-chown-code-into-shared.patch
Patch0579: 0579-user-classification-add-new-foreign-UID-range.patch
Patch0580: 0580-userdb-synthesize-stub-user-records-for-the-foreign-.patch
Patch0581: 0581-dissect-add-new-shift-command.patch
Patch0582: 0582-userdb-optionally-parse-numeric-UIDs-GIDs-where-a-us.patch
Patch0583: 0583-userdbd-separate-parameter-structure-of-GetMembershi.patch
Patch0584: 0584-userdb-move-setting-of-service-varlink-parameter-int.patch
Patch0585: 0585-user-record-make-a-NULL-UserDBMatch-be-equivalent-to.patch
Patch0586: 0586-sd-varlink-add-sd_varlink_get_description-call.patch
Patch0587: 0587-user-record-add-helper-for-dispatching-a-disposition.patch
Patch0588: 0588-user-record-rename-USER_DISPOSITION_MASK_MAX-USER_DI.patch
Patch0589: 0589-user-record-add-some-helpers-for-working-with-UserDB.patch
Patch0590: 0590-varlink-add-new-calls-for-server-side-user-record-fi.patch
Patch0591: 0591-userdb-move-UserDBMatch-handling-from-userdbctl-into.patch
Patch0592: 0592-userdbd-implement-server-side-filtering-in-the-Multi.patch
Patch0593: 0593-homectl-port-has_regular_user-acquire_group_list-to-.patch
Patch0594: 0594-update-TODO.patch
Patch0595: 0595-JSON-User-Group-records-Add-properties-for-UUIDs.patch
Patch0596: 0596-userdb-add-support-for-printing-the-UUID-from-user-a.patch
Patch0597: 0597-userdb-add-support-for-looking-up-users-or-groups-by.patch
Patch0598: 0598-userdbctl-add-uuid-filtering-option.patch
Patch0599: 0599-userdbctl-add-missing-uuid-to-help-text.patch
Patch0600: 0600-userdb-fix-typo.patch
Patch0601: 0601-man-userdbctl-fixup-version-info.patch
Patch0602: 0602-user-record-add-a-concept-of-inverting-per-host-matc.patch
Patch0603: 0603-homectl-add-interface-for-controlling-storage-for-ne.patch
Patch0604: 0604-logind-also-save-pidfdid-as-part-of-session-state-ev.patch
Patch0605: 0605-logind-support-deserializing-session-leader-through-.patch
Patch0606: 0606-TEST-35-LOGIN-test-coldplug-without-fdstore-on-kerne.patch
Patch0607: 0607-logind-fix-potential-fd-leak-in-deliver_session_lead.patch
Patch0608: 0608-Revert-coredump-lock-down-EnterNamespace-mount-even-.patch
Patch0609: 0609-coredump-add-compat-support-for-SYSTEMD_COREDUMP_ALL.patch
Patch0610: 0610-ci-re-enable-bpf-framework-option-for-build-and-unit.patch
Patch0611: 0611-ci-add-bpftool-workaround-to-codeql-job-too.patch
Patch0612: 0612-ci-fix-workaround-about-bpftool-for-codeql.patch
Patch0613: 0613-ci-add-bpftool-workaround-to-coverity-too.patch
Patch0614: 0614-Revert-man-mention-darkcube-documentation-in-systemctl-s.patch
Patch0615: 0615-path-util-add-flavour-of-path_startswith-that-leaves.patch
Patch0616: 0616-cgroup-port-some-code-over-to-path_startswith_full.patch
Patch0617: 0617-path-util-invert-PATH_STARTSWITH_ACCEPT_DOT_DOT-flag.patch
Patch0618: 0618-sd-json-fix-off-by-one-issue-when-updating-parent-fo.patch
Patch0619: 0619-core-cgroup-avoid-one-unnecessary-strjoina.patch
Patch0620: 0620-core-validate-input-cgroup-path-more-prudently.patch
Patch0621: 0621-nspawn-apply-BindUser-Ephemeral-from-settings-file-o.patch
Patch0622: 0622-nspawn-normalize-pivot_root-paths.patch
Patch0623: 0623-udev-check-for-invalid-chars-in-various-fields-recei.patch
Patch0624: 0624-udev-ensure-there-is-space-for-trailing-NUL-before-c.patch
Patch0625: 0625-udev-ensure-tag-parsing-stays-within-bounds.patch
Patch0626: 0626-udev-fix-review-mixup.patch
Patch0627: 0627-udev-scsi-id-check-for-invalid-chars-in-various-fiel.patch
Patch0628: 0628-udev-builtin-net-id-print-cescaped-bad-attributes.patch
Patch0629: 0629-core-only-activate-transaction-that-contain-useful-j.patch
Patch0630: 0630-journald-extend-STDOUT_STREAMS_MAX-to-64k.patch
Patch0631: 0631-string-util-introduce-strprepend-helper.patch
Patch0632: 0632-missing-add-quotactl_fd-wrapper.patch
Patch0633: 0633-homed-always-use-quotactl_fd-if-its-available.patch
Patch0634: 0634-pid1-add-GracefulOptions-setting-to-.mount-units.patch
Patch0635: 0635-pid1-enable-usrquota-support-on-dev-shm.patch
Patch0636: 0636-units-enable-usrquota-support-on-tmp.patch
Patch0637: 0637-nspawn-enable-usrquota-support-on-tmp-and-dev-shm.patch
Patch0638: 0638-nspawn-downgrade-log-message-about-usrquota-to-debug.patch
Patch0639: 0639-mount-setup-drop-outdated-comment.patch
Patch0640: 0640-mount-setup-tune-down-log-level-if-usrquota-is-not-s.patch
Patch0641: 0641-devnum-util-add-macros-to-safely-convert-dev_t-to-po.patch
Patch0642: 0642-user-record-add-fields-for-setting-limits-on-tmp-and.patch
Patch0643: 0643-user-runtime-dir-some-smaller-modernizations-refacto.patch
Patch0644: 0644-user-runtime-dir-enforce-tmp-and-dev-shm-quota.patch
Patch0645: 0645-homectl-add-support-for-configuring-tmpfs-limits.patch
Patch0646: 0646-test-add-test-case-for-tmpfs-quota-logic-PAMName-ask.patch
Patch0647: 0647-update-TODO.patch
Patch0648: 0648-core-dbus-service-fix-alignment.patch
Patch0649: 0649-core-mount-filter-out-fail-option-as-well.patch
Patch0650: 0650-core-mount-check-parameters_fragment-first-in-mount_.patch
Patch0651: 0651-core-mount-report-accurate-can_start-and-can_reload.patch
Patch0652: 0652-core-mount-trivial-coding-style-cleanups.patch
Patch0653: 0653-core-dbus-mount-add-missing-ReloadResult-and-CleanRe.patch
Patch0654: 0654-bus-unit-util-add-missing-assertions.patch
Patch0655: 0655-core-mount-rework-GracefulOptions-to-be-just-x-syste.patch
Patch0656: 0656-mountpoint-util-assume-fsopen-works-in-mount_option_.patch
Patch0657: 0657-core-mount-log-only-once-about-fs-not-supporting-new.patch
Patch0658: 0658-user-runtime-dir-correct-quota-size-calculation.patch
Patch0659: 0659-test-display-quota-add-a-little-helper-binary-to-sho.patch
Patch0660: 0660-TEST-46-HOMED-check-for-support-on-dev-shm-and-tmp-s.patch
Patch0661: 0661-TEST-46-HOMED-conditionally-skip-usrquota-tests.patch
Patch0662: 0662-core-cleanup-unit-s-dropin-directories-from-global-c.patch
Patch0663: 0663-libsystemd-drop-const-decorators-on-public-inline-fu.patch
Patch0664: 0664-sd-id128-Drop-_sd_const_-from-sd_id128_in_setv.patch
Patch0665: 0665-test-wrap-mount-umount-when-running-with-sanitizers.patch
Patch0666: 0666-test-wrap-even-more-binaries-when-running-with-sanit.patch
Patch0667: 0667-test-temporarily-ignore-sanitizer-warning-about-bloc.patch
Patch0668: 0668-test-slightly-reduce-the-performance-memory-overhead.patch
Patch0669: 0669-fstab-generator-support-swap-on-network-block-device.patch
Patch0670: 0670-man-add-tags-for-the-next-few-versions.patch
Patch0671: 0671-test-drop-some-extraneous-whitespaces.patch
Patch0672: 0672-shared-fix-segfault-when-processing-matchHostname-fi.patch
Patch0673: 0673-shared-don-t-exclude-valid-min-max-values-for-cgroup.patch
Patch0674: 0674-shared-don-t-leak-memory-from-array-fields.patch
Patch0675: 0675-man-fix-short-option-for-userdbctl-s-from-file.patch
Patch0676: 0676-fuzz-add-a-fuzzer-for-user-records.patch
Patch0677: 0677-user-record-extract-user_record_image_is_blockdev-co.patch
Patch0678: 0678-udev-net_id-introduce-naming-scheme-for-darkcube-9.9.patch
Patch0679: 0679-udev-net_id-introduce-naming-scheme-for-darkcube-10.3.patch
Patch0680: 0680-Tag-accel-devices-for-uaccess-render.patch
Patch0681: 0681-udev-tag-kfd-devices-for-xaccess-render-40888.patch
Patch0682: 0682-fstab-generator-fix-spurious-quota-warning-for-xfs.patch
Patch0683: 0683-man-reword-the-description-of-secure-pager-handling.patch
Patch0684: 0684-pager-also-check-for-SUDO_UID.patch
Patch0685: 0685-Revert-mount-setup-tune-down-log-level-if-usrquota-i.patch
Patch0686: 0686-Revert-nspawn-enable-usrquota-support-on-tmp-and-dev.patch
Patch0687: 0687-Revert-units-enable-usrquota-support-on-tmp.patch
Patch0688: 0688-Revert-pid1-enable-usrquota-support-on-dev-shm.patch
Patch0689: 0689-Revert-udev-builtin-net-id-print-cescaped-bad-attrib.patch
Patch0690: 0690-homectl-apply-all-member-of-groups-from-a-comma-sepa.patch
Patch0691: 0691-udevadm-gracefully-handle-when-a-maked-file-is-speci.patch
Patch0692: 0692-udev-drop-redundant-checks.patch
Patch0693: 0693-TEST-71-HOSTNAME-specify-job-mode-for-the-stop-job-3.patch
Patch0694: 0694-test-wait-for-coredump-to-appear-before-parsing.patch
Patch0695: 0695-TEST-87-AUX-UTILS-VM-make-coredumps-stored-in-archiv.patch
Patch0696: 0696-TEST-87-AUX-UTILS-VM-rotate-journal-at-one-more-plac.patch
Patch0697: 0697-udev-rules-add-missing-device-name-prefix-in-log-mes.patch
Patch0698: 0698-nss-systemd-avoid-ELF-TLS-for-recursion-guard.patch
Patch0699: 0699-core-make-manager-event-loop-rate-limit-configurable.patch
Patch0700: 0700-resolved-replace-assert-with-error-return-in-DNSSEC-.patch
Patch0701: 0701-pid1-normalize-oom-error-handling-a-bit.patch
Patch0702: 0702-sd-path-don-t-chop-off-trailing-slash-in-sd_path-api.patch
Patch0703: 0703-systemd-path-order-all-listed-paths-by-their-ID-alph.patch
Patch0704: 0704-systemd-path-guarantee-that-tool-exit-status-is-zero.patch
Patch0705: 0705-systemd-path-add-the-usual-ANSI-sequences-to-help-te.patch
Patch0706: 0706-sd-path-expose-credential-store-in-sd-path.patch
Patch0707: 0707-execute-introduce-a-user-scoped-credstore.patch
Patch0708: 0708-pid1-add-support-for-decrypting-per-user-credentials.patch
Patch0709: 0709-test-add-integration-test-that-makes-sure-unpriv-cre.patch
Patch0710: 0710-man-document-the-new-per-use-credstore-paths.patch
Patch0711: 0711-update-TODO.patch
Patch0712: 0712-cryptenroll-repart-creds-no-longer-default-to-bindin.patch
Patch0713: 0713-cryptenroll-repart-print-a-log-message-if-no-access-.patch
Patch0714: 0714-repart-correct-argument-comment.patch
Patch0715: 0715-repart-use-iovec-structure-for-key-file.patch
Patch0716: 0716-repart-make-tpm2-pcrs-also-configurable-in-repart.d.patch
Patch0717: 0717-repart-make-key-file-also-configurable-in-repart.d.patch
Patch0718: 0718-man-repart-fix-typo.patch
Patch0719: 0719-man-systemd-measure.-Remove-tpm2-pcrs-from-cryptenro.patch
Patch0720: 0720-hwdb-rules-add-82-net-auto-link-local.-hwdb-rules-to.patch
Patch0721: 0721-Expand-hwdb-entries-for-additional-hardware-wallets.patch
Patch0722: 0722-hwdb-keyboard-hp-omnibook-ultra-flip.patch
Patch0723: 0723-quirks-keyboard-d330-keyboard-rework.patch
Patch0724: 0724-hwdb-sensor-correct-D330-respecting-panel-mount.patch
Patch0725: 0725-hwdb-sensor-recover-Duet-3-10IGL5-normal-and-LTE.patch
Patch0726: 0726-hwdb-sensor-remove-Asus-T101HA-and-T101HAF.patch
Patch0727: 0727-hwdb-quote-invalid-patterns-in-error-messages.patch
Patch0728: 0728-Add-sensor-entry-for-Toshiba-Encore-WT10A-108.patch
Patch0729: 0729-quirks-sensor-squash-toshiba-tablets.patch
Patch0730: 0730-Revert-hwdb-fix-arrow-keys-on-HP-Elite-Dragonfly-G3.patch
Patch0731: 0731-hwdb-don-t-error-on-empty-hwdb-file.patch
Patch0732: 0732-udev-rules-guess-devices-if-internal-or-external.patch
Patch0733: 0733-udev-rules-integration-add-spi-bus-for-input-dev.patch
Patch0734: 0734-udev-rules-integration-fix.patch
Patch0735: 0735-hwdb-update.patch
Patch0736: 0736-hwdb-update-autosuspend-rules.patch
Patch0737: 0737-hwdb-sensor-say-that-model-sort-is-groupped.patch
Patch0738: 0738-hwdb-sensor-acer-refactor-and-rework.patch
Patch0739: 0739-hwdb-sensor-aquarius-rework.patch
Patch0740: 0740-hwdb-sensor-archos-in-line-commenting.patch
Patch0741: 0741-hwdb-sensor-asus-refactor-and-rework.patch
Patch0742: 0742-hwdb-sensor-axxo-fix-previous-search-and-replace.patch
Patch0743: 0743-hwdb-sensor-ayaneo-refactor-and-rework.patch
Patch0744: 0744-hwdv-sensor-bmax-add-fixme-notes.patch
Patch0745: 0745-hwdb-sensor-bush-minor-changes.patch
Patch0746: 0746-hwdb-sensor-chuwi-refactor.patch
Patch0747: 0747-hwdb-sensor-connect-fix.patch
Patch0748: 0748-hwdb-sensor-csl-fix.patch
Patch0749: 0749-hwdb-sensor-cyberbook-add-comment.patch
Patch0750: 0750-hwdb-sensor-cytrix-fix.patch
Patch0751: 0751-hwdb-sensor-cube-refactor.patch
Patch0752: 0752-hwdb-sensor-dell-rework.patch
Patch0753: 0753-hwdb-sensor-dere-add-comments.patch
Patch0754: 0754-hwdb-sensor-dexp-rework.patch
Patch0755: 0755-hwdb-sensor-digibras-in-line-comment.patch
Patch0756: 0756-hwdb-sensor-digma-in-line-comment.patch
Patch0757: 0757-hwdb-sensor-endless-add-comment.patch
Patch0758: 0758-hwdb-sensor-estar-add-comment.patch
Patch0759: 0759-hwdb-sensor-eve-in-line-comment.patch
Patch0760: 0760-hwdb-sensor-exo-add-in-line-comment.patch
Patch0761: 0761-hwdb-sensor-geo-add-in-line-comment.patch
Patch0762: 0762-hwdb-sensor-glavey-add-colon-to-sensor-dmi.patch
Patch0763: 0763-hwdb-sensor-gp-add-colon-to-sensor-dmi.patch
Patch0764: 0764-hwdb-sensor-gpd-refactor.patch
Patch0765: 0765-hwdb-sensor-hometech-fix-formatting.patch
Patch0766: 0766-hwdb-sensor-hp-refactor.patch
Patch0767: 0767-hwdb-sensor-huawei-add-in-line-comment.patch
Patch0768: 0768-hwdb-sensor-iota-360-is-the-model.patch
Patch0769: 0769-hwdb-sensor-it-works-refactor.patch
Patch0770: 0770-hwdb-sensor-irbis-in-line-comentting.patch
Patch0771: 0771-hwdb-sensor-jumper-prefer-bios-version-over-ct.patch
Patch0772: 0772-hwdb-sensor-kazam-add-in-line-comment.patch
Patch0773: 0773-hwdb-sensor-kd-kurio-add-in-line-comment.patch
Patch0774: 0774-hwdb-sensor-lamina-add-comments.patch
Patch0775: 0775-hwdb-sensor-lenovo-refactor.patch
Patch0776: 0776-hwdb-sensor-linx-in-line-comment.patch
Patch0777: 0777-hwdb-sensor-mediacom-in-line-comment.patch
Patch0778: 0778-hwdb-sensor-medion-add-fixme-notes.patch
Patch0779: 0779-hwdb-sensor-metaphyuni-in-line-comment.patch
Patch0780: 0780-hwdb-sensor-microtech-in-line-comment.patch
Patch0781: 0781-hwdb-sensor-mpman-in-line-comment.patch
Patch0782: 0782-hwdb-sensor-msi-add-comment.patch
Patch0783: 0783-hwdb-sensor-myria-in-line-comment.patch
Patch0784: 0784-hwdb-sensor-nuvision-refactor.patch
Patch0785: 0785-hwdb-sensor-odys-add-comment.patch
Patch0786: 0786-hwdb-sensor-onda-refactor.patch
Patch0787: 0787-hwdb-sensor-one-netbook-refactor.patch
Patch0788: 0788-hwdb-sensor-orangepi-in-line-comment.patch
Patch0789: 0789-hwdb-sensor-passion-in-line-comment.patch
Patch0790: 0790-hwdb-sensor-peaq-add-comment.patch
Patch0791: 0791-hwdb-sensor-pine64-in-line-comment.patch
Patch0792: 0792-hwdb-sensor-pipo-refactor.patch
Patch0793: 0793-hwdb-sensor-ployer-in-line-comment.patch
Patch0794: 0794-hwdb-sensor-point-of-view-refactor.patch
Patch0795: 0795-hwdb-sensor-positivo-simplify-dmi-matches.patch
Patch0796: 0796-hwdb-sensor-predia-reformat-dmi-match.patch
Patch0797: 0797-hwdb-sensor-prowise-add-comment.patch
Patch0798: 0798-hwdb-sensor-purism-in-line-comment.patch
Patch0799: 0799-hwdb-sensor-reeder-in-line-comment.patch
Patch0800: 0800-hwdb-sensor-rca-in-line-comment.patch
Patch0801: 0801-hwdb-sensor-schneider-remove-number-part-match.patch
Patch0802: 0802-hwdb-sensor-teclast-refactor.patch
Patch0803: 0803-hwdb-sensor-thundersoft-reformat-dmi-match.patch
Patch0804: 0804-hwdb-sensor-toshiba-refactor.patch
Patch0805: 0805-hwdb-sensor-trekstor-in-line-comment.patch
Patch0806: 0806-hwdb-sensor-voyo-fix-dmi-match-format.patch
Patch0807: 0807-hwdb-sensor-wortmann-in-line-comment.patch
Patch0808: 0808-hwdb-sensor-yours-add-comment.patch
Patch0809: 0809-hwdb-sensor-unknown-add-colon-to-sensor-match.patch
Patch0810: 0810-hwdb-add-Vernier-Go-Direct-sensors.patch
Patch0811: 0811-hwdb-sensor-hp-use-board-product-name-as-hp-wmi.patch
Patch0812: 0812-hwdb-fix-typos.patch
Patch0813: 0813-Add-BNCF-NewBook-11-ACCEL_MOUNT_MATRIX-to-60-sensor..patch
Patch0814: 0814-udev-hwdb-replace-ID_INPUT_JOYSTICK_INTEGRATION.patch
Patch0815: 0815-udev-rules-improve-usb-integration-detection.patch
Patch0816: 0816-Update-hwdb.patch
Patch0817: 0817-Update-hwdb-autosuspend.patch
Patch0818: 0818-hwdb-drop-trailing-whitespace.patch
Patch0819: 0819-hwdb-fix-typos-reported-by-Copilot-reword-comment.patch
Patch0820: 0820-hwdb-use-more-modern-python-syntax-in-one-more-place.patch
Patch0821: 0821-hwdb-add-one-more-USB-ID-for-3D-Connexion-SpaceMouse.patch
Patch0822: 0822-hwdb-keyboard-Map-FN-key-on-Positron-Proxima-15.patch
Patch0823: 0823-Update-hwdb.patch
Patch0824: 0824-hwdb-map-Xiaomi-Mi-Notebook-Pro-star-key-to-KEY_MACR.patch
Patch0825: 0825-Fix-media-keys-for-Lenovo-ThinkBook-14-2-in-1-G5-IAU.patch
Patch0826: 0826-hwdb-sensor-bncf-reformat-match.patch
Patch0827: 0827-hwdb-update-HP-Envy-x360-patterns-to-cover-newer-14-.patch
Patch0828: 0828-Update-hwdb.patch
Patch0829: 0829-hwdb-keyboard-fix-Positron-vendor-location.patch
Patch0830: 0830-Update-hwdb.patch
Patch0831: 0831-hwdb-fix-ABS_PRESSURE-axis-range-for-Goodix-GXTP5100.patch
Patch0832: 0832-hwdb-keyboard-Map-FN-key-on-Wareus-B15.patch
Patch0833: 0833-sensor-gpd-fix-matches.patch
Patch0834: 0834-hwdb-sensor-fix-bncf-newbook-11.patch
Patch0835: 0835-hwdb-keyboard-erase-entry-that-will-never-match.patch
Patch0836: 0836-hwdb-Add-PXN-HB-S-handbrake.patch
Patch0837: 0837-hwdb-Add-keymaps-for-Acer-Nitro-5-AN517-54.patch
Patch0838: 0838-hwdb-Silence-spurrious-F23-key-press-from-Fn-key-on-.patch
Patch0839: 0839-hwdb-keyboard-fix-enter-key-for-X-piccolo.patch
Patch0840: 0840-hwdb-sensor-aquarius-improve-comments.patch
Patch0841: 0841-hwdb-cooler-master-rgb-controller-is-not-a-mouse.patch
Patch0842: 0842-hwdb-Add-extended-SteelSeries-Arctis-headset-device-.patch
Patch0843: 0843-sensor-gpd-remove-pocket-3-and-4.patch
Patch0844: 0844-hwdb-sensor-add-accel-mount-matrix-for-GPD-WIN-5.patch
Patch0845: 0845-hwdb-Add-missing-Steelseries-Arctis-Pro-Wireless.patch
Patch0846: 0846-hwdb-add-correct-keyboard-mapping-for-touchpad_toggl.patch
Patch0847: 0847-hwdb-add-SOUND_FORM_FACTOR-for-Edifier-M60-and-Fract.patch
Patch0848: 0848-hwdb-add-Fn-key-mappings-for-MSI-GE76-Raider-10UG.patch
Patch0849: 0849-hwdb-add-force-release-to-Nitro-AN515-58-backlight-k.patch
Patch0850: 0850-hwdb-keyboard-fix-KP_Enter-on-Clevo-PA70ES.patch
Patch0851: 0851-hwdb-keyboard-use-vendor-product-specific-match-for-.patch
Patch0852: 0852-Revert-hwdb-keyboard-fix-KP_Enter-on-Clevo-PA70ES.patch
Patch0853: 0853-hwdb-keyboard-Map-f21-key-on-Wareus-B15.patch
Patch0854: 0854-60-sensor.hwdb-iio-accel-fix-for-Advan-Evo-X-13-4203.patch
Patch0855: 0855-hwdb-Add-keymap-for-Lenovo-15IRX9-42141.patch
Patch0856: 0856-parse_hwdb-introduce-local-variable-for-boolean-synt.patch
Patch0857: 0857-hwdb-acpi-update-apply-ruff-format.patch
Patch0858: 0858-hwdb-ids_parser-apply-ruff-format-and-ruff-check-fix.patch
Patch0859: 0859-hwdb-parse_hwdb-apply-ruff-format-and-ruff-check-fix.patch
Patch0860: 0860-hwdb-ids_parser-make-text_eol-a-proper-function.patch
Patch0861: 0861-Update-hwdb.patch
Patch0862: 0862-Update-hwdb-autosuspend-rules.patch
Patch0863: 0863-hwdb-keyboard-fix-match-for-for-X-Piccolo-again.patch
Patch0864: 0864-hwdb-add-Infinix-Y3-Max-YL-613-touchpad-properties.patch
Patch0865: 0865-hwdb-add-Infinix-Y3-Max-YL-613-keys.patch
Patch0866: 0866-hwdb-Add-Native-Instruments-Traktor-MX2.patch
Patch0867: 0867-Update-hwdb.patch
Patch0868: 0868-hwdb-add-Griffin-PowerMate.patch
Patch0869: 0869-hwdb-Update-MSI-Claw-Entries.patch
Patch0870: 0870-Update-60-sensor.hwdb.patch
Patch0871: 0871-hwdb-fix-match-for-MSI-Claw-entries.patch
Patch0872: 0872-Update-60-sensor.hwdb-Add-support-for-Juno-Tab-4-Wif.patch
Patch0873: 0873-hwdb-Make-Samsung-download-mode-work-out-of-the-box.patch
Patch0874: 0874-Add-Elecom-Huge-Plus-information-for-wired-usb-wirel.patch
Patch0875: 0875-Update-hwdb.patch
Patch0876: 0876-Update-hwdb-autosuspend.patch
Patch0877: 0877-Steam-deck-lcd-screen-is-a-tablet-LCD-rotated-in-the.patch
Patch0878: 0878-Update-hwdb.patch
Patch0879: 0879-Update-hwdb-autosuspend.patch
Patch0880: 0880-hwdb-Map-Acer-Nitro-AN515-58-NitroSense-button-to-pr.patch
Patch0881: 0881-hwdb-map-Brazilian-ThinkPad-T14-Gen-1-slash-key-to-K.patch
Patch0882: 0882-hwbd-correctly-map-Bluetooth-Key-on-MSI-Modern-15-H-.patch
Patch0883: 0883-hwdb-add-touchpad-toggle-mapping-for-MSI-Katana-GF66.patch
Patch0884: 0884-hwdb-map-mic-mute-key-on-Logitech-K950-Bluetooth.patch
Patch0885: 0885-hwdb-Make-Amlogic-burn-mode-work-out-of-box.patch
Patch0886: 0886-hwdb-add-MSI-Claw-8-EX-AI-CG3EM-to-keyboard-hwdb-lis.patch
Patch0887: 0887-hwdb-sensor-Add-Odys-Windesk-X10-accel-mount-matrix.patch
Patch0888: 0888-hwdb-classify-PlayStation-controller-audio-as-contro.patch
Patch0889: 0889-hwdb-add-numlock-mapping-for-PATEN-Labtec-USB-Numpad.patch
Patch0890: 0890-hwdb-Add-accelerometer-matrix-for-OneXPlayer-Super-X.patch
Patch0891: 0891-hwdb-Fix-Brazilian-ABNT2-KEY_RO-scancode-for-HP-ProB.patch
Patch0892: 0892-hwdb-mark-Microsoft-Surface-Type-Cover-touchpad-as-i.patch
Patch0893: 0893-hwdb-mark-Adesso-wireless-keyboard-trackball-as-trac.patch
Patch0894: 0894-hwdb-fix-Lenovo-B570e-touchpad-ABS-ranges-for-edge-s.patch
Patch0895: 0895-hwdb-mark-ASUS-ROG-Flow-Z13-GZ302EA-touchpad-as-inte.patch
Patch0896: 0896-hwdb-Add-accelerometer-matrix-for-SHIFTbook-1.patch
Patch0897: 0897-hwdb-Add-HP-EliteBook-845-G7-Fn-F11-airplane-mode-ke.patch
Patch0898: 0898-hwdb-Make-Apple-DebugUSB-work-out-of-box.patch
Patch0899: 0899-hwdb-mark-Razer-BlackShark-V3-Pro-as-headset.patch
Patch0900: 0900-Update-hwdb.patch

%endif

%ifarch x86_64 aarch64 riscv64
%global want_bootloader 1
%endif

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  clang
BuildRequires:  coreutils
BuildRequires:  git-core
BuildRequires:  libcap-devel
BuildRequires:  libmount-devel
BuildRequires:  libfdisk-devel
BuildRequires:  libpwquality-devel
BuildRequires:  pam-devel
BuildRequires:  libselinux-devel
BuildRequires:  audit-libs-devel
%if %{without bootstrap}
BuildRequires:  cryptsetup-devel
%endif
BuildRequires:  dbus-devel
BuildRequires:  util-linux
BuildRequires:  acl
BuildRequires:  libacl-devel
BuildRequires:  gobject-introspection-devel
BuildRequires:  libblkid-devel
%if %{with xz}
BuildRequires:  xz-devel
BuildRequires:  xz
%endif
%if %{with lz4}
BuildRequires:  lz4-devel
BuildRequires:  lz4
%endif
%if %{with bzip2}
BuildRequires:  bzip2-devel
%endif
%if %{with zstd}
BuildRequires:  libzstd-devel
%endif
BuildRequires:  libidn2-devel
BuildRequires:  libcurl-devel
BuildRequires:  kmod-devel
BuildRequires:  elfutils-devel
BuildRequires:  openssl-devel
%if %{with gnutls}
BuildRequires:  gnutls-devel
%endif
%if %{undefined rhel}
BuildRequires:  qrencode-devel
%endif
BuildRequires:  libmicrohttpd-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  iptables-devel
BuildRequires:  pkgconfig(bash-completion)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libfido2)
BuildRequires:  pkgconfig(tss2-esys)
BuildRequires:  pkgconfig(tss2-rc)
BuildRequires:  pkgconfig(tss2-mu)
BuildRequires:  pkgconfig(libbpf)
BuildRequires:  systemtap-sdt-devel
%if %{with docs}
BuildRequires:  libxslt
BuildRequires:  docbook-style-xsl
%endif
BuildRequires:  pkgconfig
BuildRequires:  gperf
BuildRequires:  gawk
BuildRequires:  tree
BuildRequires:  hostname
BuildRequires:  python3
BuildRequires:  python3-devel
BuildRequires:  python3dist(jinja2)
BuildRequires:  python3dist(lxml)
BuildRequires:  python3dist(pefile)
%if %{undefined rhel}
BuildRequires:  python3dist(pillow)
BuildRequires:  python3dist(pytest-flakes)
%endif
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(zstd)
%if 0%{?want_bootloader}
BuildRequires:  python3dist(pyelftools)
%endif
BuildRequires:  firewalld-filesystem
BuildRequires:  libseccomp-devel
BuildRequires:  meson >= 0.43
BuildRequires:  gettext
%ifarch %{valgrind_arches}
BuildRequires:  valgrind-devel
%endif

%ifnarch %ix86
BuildRequires:  bpftool
%global have_bpf 1
%endif

%if 0%{?fedora}
%ifarch x86_64 aarch64
%global have_xen 1
BuildRequires:  xen-devel
%endif
%endif

Requires(post): coreutils
Requires(post): grep
Requires(post): openssl-libs
Requires:       dbus >= 1.9.18
Requires:       %{name}-pam%{_isa} = %{version}-%{release}
Requires(meta): (%{name}-rpm-macros = %{version}-%{release} if rpm-build)
Requires:       %{name}-libs%{_isa} = %{version}-%{release}
%{?fedora:Recommends:     %{name}-resolved = %{version}-%{release}}
Recommends:     diffutils
Requires:       (util-linux-core or util-linux)
Recommends:     libxkbcommon%{_isa}
Provides:       /bin/systemctl
Provides:       /sbin/shutdown
Provides:       syslog
Provides:       systemd-units = %{version}-%{release}
Obsoletes:      system-setup-keyboard < 0.9
Provides:       system-setup-keyboard = 0.9
Obsoletes:      systemd-sysv < 206
Obsoletes:      %{name} < 249~~
Provides:       systemd-sysv = 206
Conflicts:      initscripts < 9.56.1
%if 0%{?fedora}
Conflicts:      fedora-release < 23-0.12
%endif
%if 0%{?fedora} >= 41
BuildRequires:  setup >= 2.15.0-3
BuildRequires:  python3
Conflicts:      setup < 2.15.0-3
Conflicts:      selinux-policy-any < 41.1
%endif

%if 0%{?fedora} >= 41
Conflicts:      dracut < 060-2
%else
Conflicts:      dracut < 059-16
%endif

Obsoletes:      timedatex < 0.6-3
Provides:       timedatex = 0.6-3
Provides:       %{name}-tmpfiles = %{version}-%{release}
Provides:       %{name}-sysusers = %{version}-%{release}
Provides:       %{name}-shutdown = %{version}-%{release}

Recommends:     libidn2.so.0%{?elf_suffix}
Recommends:     libidn2.so.0(IDN2_0.0.0)%{?elf_bits}
Recommends:     libpcre2-8.so.0%{?elf_suffix}
Recommends:     libpwquality.so.1%{?elf_suffix}
Recommends:     libpwquality.so.1(LIBPWQUALITY_1.0)%{?elf_bits}
%if %{undefined rhel}
Recommends:     libqrencode.so.4%{?elf_suffix}
%endif
Recommends:     libbpf.so.1%{?elf_suffix}
Recommends:     libbpf.so.1(LIBBPF_0.4.0)%{?elf_bits}

Recommends:     libdw.so.1%{?elf_suffix}
Recommends:     libdw.so.1(ELFUTILS_0.186)%{?elf_bits}
Recommends:     libelf.so.1%{?elf_suffix}
Recommends:     libelf.so.1(ELFUTILS_1.7)%{?elf_bits}

Recommends:     libcryptsetup.so.12%{?elf_suffix}
Recommends:     libcryptsetup.so.12(CRYPTSETUP_2.4)%{?elf_bits}

Recommends:     libkmod.so.2%{?elf_suffix}
Recommends:     libkmod.so.2(LIBKMOD_5)%{?elf_bits}

Recommends:     libarchive.so.13%{?elf_suffix}

%description
systemd is a system and service manager that runs as PID 1 and starts the rest
of the system. It provides aggressive parallelization capabilities, uses socket
and D-Bus activation for starting services, offers on-demand starting of
daemons, keeps track of processes using Linux control groups, maintains mount
and automount points, and implements an elaborate transactional dependency-based
service control logic. systemd supports SysV and LSB init scripts and works as a
replacement for sysvinit. Other parts of this package are a logging daemon,
utilities to control basic system configuration like the hostname, date, locale,
maintain a list of logged-in users, system accounts, runtime directories and
settings, and a logging daemons.
%if 0%{?stable}
This package was built from the %(c=%version; echo "v${c%.*}-stable") branch of systemd.
%endif

%package libs
Summary:        systemd libraries
License:        LGPL-2.1-or-later AND MIT
Obsoletes:      libudev < 183
Obsoletes:      systemd < 185-4
Conflicts:      systemd < 185-4
Obsoletes:      systemd-compat-libs < 230
Obsoletes:      nss-myhostname < 0.4
Provides:       nss-myhostname = 0.4
Provides:       nss-myhostname%{_isa} = 0.4

%description libs
Libraries for systemd and udev.

%package pam
Summary:        systemd PAM module
Requires:       %{name} = %{version}-%{release}

%description pam
Systemd PAM module registers the session with systemd-logind.

%package rpm-macros
Summary:        Macros that define paths and scriptlets related to systemd
BuildArch:      noarch

%description rpm-macros
Just the definitions of rpm macros.

See
https://docs.fedoraproject.org/en-US/packaging-guidelines/Scriptlets/#_systemd
for information how to use those macros.

%package devel
Summary:        Development headers for systemd
License:        LGPL-2.1-or-later AND MIT
Requires:       %{name}-libs%{_isa} = %{version}-%{release}
Requires(meta): (%{name}-rpm-macros = %{version}-%{release} if rpm-build)
Provides:       libudev-devel = %{version}
Provides:       libudev-devel%{_isa} = %{version}
Obsoletes:      libudev-devel < 183

%description devel
Development headers and auxiliary files for developing applications linking
to libudev or libsystemd.

%package udev
Summary: Rule-based device node and kernel event manager
License:        LGPL-2.1-or-later

Requires:       systemd%{_isa} = %{version}-%{release}
Requires(post):   systemd%{_isa} = %{version}-%{release}
Requires(preun):  systemd%{_isa} = %{version}-%{release}
Requires(postun): systemd%{_isa} = %{version}-%{release}
Requires(post): grep
Requires:       kmod >= 18-4
Obsoletes:      systemd < 245.6-1
Provides:       udev = %{version}
Provides:       udev%{_isa} = %{version}
Obsoletes:      udev < 183
Requires:       (grubby > 8.40-72 if grubby)
Requires:       (sdubby > 1.0-3 if sdubby)

Requires:       libkmod.so.2%{?elf_suffix}
Requires:       libkmod.so.2(LIBKMOD_5)%{?elf_bits}

Recommends:     libcryptsetup.so.12%{?elf_suffix}
Recommends:     libcryptsetup.so.12(CRYPTSETUP_2.4)%{?elf_bits}

Recommends:     libdw.so.1%{?elf_suffix}
Recommends:     libdw.so.1(ELFUTILS_0.186)%{?elf_bits}
Recommends:     libelf.so.1%{?elf_suffix}
Recommends:     libelf.so.1(ELFUTILS_1.7)%{?elf_bits}

Recommends:     libfido2.so.1%{?elf_suffix}
Recommends:     libp11-kit.so.0%{?elf_suffix}
Recommends:     libtss2-esys.so.0%{?elf_suffix}
Recommends:     libtss2-mu.so.0%{?elf_suffix}
Recommends:     libtss2-rc.so.0%{?elf_suffix}

Suggests:       systemd-bootchart
Requires:       kbd

Provides:       u2f-hidraw-policy = 1.0.2-40
Obsoletes:      u2f-hidraw-policy < 1.0.2-40

Obsoletes:      systemd-udev < 252.2^

Provides:       %{name}-repart = %{version}-%{release}

%description udev
This package contains systemd-udev and the rules and hardware database needed to
manage device nodes. This package is necessary on physical machines and in
virtual machines, but not in containers.

This package also provides systemd-timesyncd, a network time protocol daemon.

It also contains tools to manage encrypted home areas and secrets bound to the
machine, and to create or grow partitions and make file systems automatically.

%package ukify
Summary:        Tool to build Unified Kernel Images
Requires:       %{name} = %{version}-%{release}

Requires:       (systemd-boot if %{shrink:(
        filesystem(x86-64) or
        filesystem(aarch64) or
        filesystem(riscv64)
)})
Requires:       python3dist(pefile)
Requires:       python3dist(zstandard)
Requires:       python3dist(cryptography)
%if %{undefined rhel}
Recommends:     python3dist(pillow)
%endif

BuildRequires:  binutils
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

BuildArch:      noarch

%description ukify
This package provides ukify, a script that combines a kernel image, an initrd,
with a command line, and possibly PCR measurements and other metadata, into a
Unified Kernel Image (UKI).

%if 0%{?want_bootloader}
%package boot-unsigned
Summary: UEFI boot manager (unsigned version)

Provides: systemd-boot-unsigned-%{efi_arch} = %version-%release
Provides: systemd-boot = %version-%release
Provides: systemd-boot%{_isa} = %version-%release
Provides: version(systemd-boot-unsigned) = %version
Provides: version(systemd-boot-unsigned)%{_isa} = %version

Obsoletes:      systemd-udev < 252.2^

%description boot-unsigned
systemd-boot (short: sd-boot) is a simple UEFI boot manager. It provides a
graphical menu to select the entry to boot and an editor for the kernel command
line. systemd-boot supports systems with UEFI firmware only.

This package contains the unsigned version. Install systemd-boot instead to get
the version that works with Secure Boot.
%endif

%package container
Summary: Tools for containers and VMs
Requires:       %{name}%{_isa} = %{version}-%{release}
Requires(post):   systemd%{_isa} = %{version}-%{release}
Requires(preun):  systemd%{_isa} = %{version}-%{release}
Requires(postun): systemd%{_isa} = %{version}-%{release}
Obsoletes:      %{name} < 229-5
Suggests:       libcurl-minimal
License:        LGPL-2.1-or-later

%description container
Systemd tools to spawn and manage containers and virtual machines.

This package contains systemd-nspawn, machinectl, systemd-machined,
and systemd-importd.

%package journal-remote
Summary:        Tools to send journal events over the network
Requires:       %{name}%{_isa} = %{version}-%{release}
License:        LGPL-2.1-or-later
Requires:       firewalld-filesystem
Provides:       %{name}-journal-gateway = %{version}-%{release}
Provides:       %{name}-journal-gateway%{_isa} = %{version}-%{release}
Obsoletes:      %{name}-journal-gateway < 227-7
Suggests:       libcurl-minimal

%description journal-remote
Programs to forward journal entries over the network, using encrypted HTTP, and
to write journal files from serialized journal contents.

This package contains systemd-journal-gatewayd, systemd-journal-remote, and
systemd-journal-upload.

%package resolved
Summary:        Network Name Resolution manager
Requires:       %{name}%{_isa} = %{version}-%{release}
Obsoletes:      %{name} < 249~~
Requires:       libidn2.so.0%{?elf_suffix}
Requires:       libidn2.so.0(IDN2_0.0.0)%{?elf_bits}
Requires(posttrans): grep
%{?sysusers_requires_compat}

%description resolved
systemd-resolved is a system service that provides network name resolution to
local applications. It implements a caching and validating DNS/DNSSEC stub
resolver, as well as an LLMNR and MulticastDNS resolver and responder.

%package oomd
Summary:        A userspace out-of-memory (OOM) killer
Requires:       %{name}-udev = %{version}-%{release}
Provides:       %{name}-oomd-defaults = %{version}-%{release}
License:        LGPL-2.1-or-later

%description oomd
systemd-oomd is a system service that uses cgroups-v2 and pressure stall
information (PSI) to monitor and take action on processes before an OOM
occurs in kernel space.

%package tests
Summary:       Internal unit tests for systemd
Requires:      %{name}%{_isa} = %{version}-%{release}
Requires:      %{name}-libs%{_isa} = %{version}-%{release}
Requires:      python3dist(psutil)

License:       LGPL-2.1-or-later

%description tests
"Installed tests" that are usually run as part of the build system. They can be
useful to test systemd internals.

%prep
%autosetup -S git

sed -r -i 's/^u!/u/' sysusers.d/*.conf*

%build
%global ntpvendor %(source /etc/os-release; echo ${ID})
%{!?ntpvendor: echo 'NTP vendor zone is not set!'; exit 1}

CONFIGURE_OPTS=(
        -Dmode=%[%{with upstream}?"developer":"release"]
        -Dsysvinit-path=/etc/rc.d/init.d
        -Drc-local=/etc/rc.d/rc.local
        "-Ddns-servers=77.88.8.8 77.88.8.1"
        -Duser-path=/usr/local/bin:/usr/local/sbin:/usr/bin:/usr/sbin
        -Dservice-watchdog=3min
        -Ddev-kvm-mode=0666
        -Dkmod=enabled
        -Dxkbcommon=enabled
        -Dblkid=enabled
        -Dfdisk=enabled
        -Dseccomp=enabled
        -Dima=true
        -Dselinux=enabled
        -Dbpf-framework=%[0%{?have_bpf}?"enabled":"disabled"]
        -Dapparmor=disabled
        -Dpolkit=enabled
        -Dxz=%[%{with xz}?"enabled":"disabled"]
        -Dzlib=%[%{with zlib}?"enabled":"disabled"]
        -Dbzip2=%[%{with bzip2}?"enabled":"disabled"]
        -Dlz4=%[%{with lz4}?"enabled":"disabled"]
        -Dzstd=%[%{with zstd}?"enabled":"disabled"]
        -Dpam=enabled
        -Dacl=enabled
        -Dsmack=true
        -Dopenssl=enabled
        -Dcryptolib=openssl
        -Dp11kit=enabled
        -Dgcrypt=disabled
        -Daudit=enabled
        -Delfutils=enabled
        -Dlibcryptsetup=%[%{with bootstrap}?"disabled":"enabled"]
        -Delfutils=enabled
        -Drepart=enabled
        -Dpwquality=enabled
        -Dqrencode=%[%{defined rhel}?"disabled":"enabled"]
        -Dmicrohttpd=enabled
        -Dlibiptc=disabled
        -Dlibcurl=enabled
        -Dlibfido2=enabled
        -Dxenctrl=%[0%{?have_xen}?"enabled":"disabled"]
        -Defi=true
        -Dtpm=true
        -Dtpm2=enabled
        -Dhwdb=true
        -Dsysusers=true
        -Ddefault-kill-user-processes=false
        -Dfirst-boot-full-preset=true
        -Ddefault-network=true
        -Dtests=unsafe
        -Dinstall-tests=true
        -Dnobody-user=nobody
        -Dnobody-group=nobody
        -Dcompat-mutable-uid-boundaries=true
        -Dsplit-bin=true
        -Db_ndebug=false
        -Dman=%[%{with docs}?"enabled":"disabled"]
        -Dversion-tag=%{version}%[%{without upstream}?"-%{release}":""]
        -Dshared-lib-tag=%{version_no_tilde}%[%{without upstream}?"-%{release}":""]
        -Dlink-executor-shared=false
        -Dfallback-hostname="localhost"
        -Ddefault-dnssec=no
        -Ddefault-dns-over-tls=no
        -Ddefault-mdns=no
        -Dstatus-unit-format-default=combined
        -Dconfigfiledir=/usr/lib
        -Doomd=true

        -Dadm-gid=4
        -Dtty-gid=5
        -Ddisk-gid=6
        -Dlp-gid=7
        -Dkmem-gid=9
        -Dwheel-gid=10
        -Dcdrom-gid=11
        -Ddialout-gid=18
        -Dutmp-gid=22
        -Dtape-gid=33
        -Dkvm-gid=36
        -Dvideo-gid=39
        -Daudio-gid=63
        -Dusers-gid=100
        -Dclock-gid=103
        -Dinput-gid=104
        -Drender-gid=105
        -Dsgx-gid=106
        -Dsystemd-journal-gid=190
        -Dsystemd-network-uid=192
        -Dsystemd-resolve-uid=193

        -Dbootloader=%[%{?want_bootloader}?"enabled":"disabled"]
        -Dukify=enabled

        -Dstandalone-binaries=false
        -Dnscd=false
        -Dportabled=false
        -Dmountfsd=false
        -Dhomed=disabled
        -Dnetworkd=false
        -Dtimesyncd=false
        -Dcreate-log-dirs=false
        -Dnsresourced=false
        -Dfirstboot=true
        -Dvmspawn=disabled
        -Dstoragetm=false
        -Dhtml=disabled
        -Ddefault-net-naming-scheme=rhel-10.0
        -Ddefault-llmnr=no
        -Ddns-over-tls=openssl
        "-Dntp-servers=ntp.msk-ix.ru ntp1.vniiftri.ru ntp2.vniiftri.ru"
        -Dsupport-url=https://wiki.darkcube.org/Help-and-Support
        -Dlibidn=disabled
        -Dgnutls=disabled
        -Ddefault-compression=zstd
        -Dsbat-distro-url=mailto:security@darkcube.org
        -Dsshconfdir=no
        -Dsshdconfdir=no
        -Duserdb=true
)

%if %{without lto}
%global _lto_cflags %nil
%endif

{ %meson "${CONFIGURE_OPTS[@]}" %{?meson_extra_configure_options} ; }

%meson_build

new_triggers=%{_vpath_builddir}/src/rpm/triggers.systemd.sh
if ! diff -u %{SOURCE1} ${new_triggers}; then
   echo -e "\n\n\nWARNING: triggers.systemd in Source1 is different!"
   echo -e "      cp $PWD/${new_triggers} %{SOURCE1}\n\n\n"
   sleep 5
fi

%install
%meson_install

mkdir -p %{buildroot}/%{_sbindir}
ln -sf ../bin/udevadm %{buildroot}%{_sbindir}/udevadm

touch %{buildroot}/etc/crypttab
chmod 600 %{buildroot}/etc/crypttab

touch %{buildroot}/etc/systemd/coredump.conf \
      %{buildroot}/etc/systemd/journald.conf \
      %{buildroot}/etc/systemd/journal-remote.conf \
      %{buildroot}/etc/systemd/journal-upload.conf \
      %{buildroot}/etc/systemd/logind.conf \
      %{buildroot}/etc/systemd/oomd.conf \
      %{buildroot}/etc/systemd/pstore.conf \
      %{buildroot}/etc/systemd/resolved.conf \
      %{buildroot}/etc/systemd/sleep.conf \
      %{buildroot}/etc/systemd/system.conf \
      %{buildroot}/etc/systemd/user.conf \
      %{buildroot}/etc/udev/udev.conf \
      %{buildroot}/etc/udev/iocost.conf

install -D -t %{buildroot}/usr/lib/systemd/ %{SOURCE3}

install -Dm0644 -t %{buildroot}/etc/ %{SOURCE6}

install -Dm0644 %{SOURCE7} %{buildroot}/etc/sysctl.conf
ln -s ../sysctl.conf %{buildroot}/etc/sysctl.d/99-sysctl.conf

mkdir -p %{buildroot}%{system_unit_dir}/basic.target.wants
mkdir -p %{buildroot}%{system_unit_dir}/default.target.wants
mkdir -p %{buildroot}%{system_unit_dir}/dbus.target.wants
mkdir -p %{buildroot}%{system_unit_dir}/syslog.target.wants
mkdir -p %{buildroot}/run
mkdir -p %{buildroot}%{_localstatedir}/log
touch %{buildroot}%{_localstatedir}/log/lastlog
chmod 0664 %{buildroot}%{_localstatedir}/log/lastlog
touch %{buildroot}/run/utmp
touch %{buildroot}%{_localstatedir}/log/{w,b}tmp

mkdir -p %{buildroot}%{pkgdir}/system-generators
mkdir -p %{buildroot}%{pkgdir}/user-generators

touch %{buildroot}%{_sysconfdir}/hostname
touch %{buildroot}%{_sysconfdir}/vconsole.conf
touch %{buildroot}%{_sysconfdir}/locale.conf
touch %{buildroot}%{_sysconfdir}/machine-id
touch %{buildroot}%{_sysconfdir}/machine-info
touch %{buildroot}%{_sysconfdir}/localtime
mkdir -p %{buildroot}%{_sysconfdir}/X11/xorg.conf.d
touch %{buildroot}%{_sysconfdir}/X11/xorg.conf.d/00-keyboard.conf

mkdir -p %{buildroot}%{pkgdir}/system-shutdown/
mkdir -p %{buildroot}%{pkgdir}/system-sleep/

mkdir -p %{buildroot}%{_localstatedir}/lib/systemd/coredump
mkdir -p %{buildroot}%{_localstatedir}/lib/systemd/catalog
mkdir -p %{buildroot}%{_localstatedir}/lib/systemd/backlight
mkdir -p %{buildroot}%{_localstatedir}/lib/systemd/rfkill
mkdir -p %{buildroot}%{_localstatedir}/lib/systemd/linger
mkdir -p %{buildroot}%{_localstatedir}/lib/private
mkdir -p %{buildroot}%{_localstatedir}/log/private
mkdir -p %{buildroot}%{_localstatedir}/cache/private
mkdir -p %{buildroot}%{_localstatedir}/lib/private/systemd/journal-upload
ln -s ../private/systemd/journal-upload %{buildroot}%{_localstatedir}/lib/systemd/journal-upload
mkdir -p %{buildroot}%{_localstatedir}/log/journal
touch %{buildroot}%{_localstatedir}/lib/systemd/catalog/database
touch %{buildroot}%{_sysconfdir}/udev/hwdb.bin
touch %{buildroot}%{_localstatedir}/lib/systemd/random-seed
touch %{buildroot}%{_localstatedir}/lib/private/systemd/journal-upload/state

mkdir -p %{buildroot}%{_sysconfdir}/rc.d/
install -m 0644 %{SOURCE26} %{buildroot}%{_sysconfdir}/rc.d/rc.local
ln -s rc.d/rc.local %{buildroot}%{_sysconfdir}/rc.local

install -Dm0644 %{SOURCE5} %{buildroot}/etc/dnf/protected.d/systemd.conf

install -Dm0644 -t %{buildroot}/usr/lib/firewalld/services/ %{SOURCE8} %{SOURCE9}

install -Dm0644 -t %{buildroot}%{_pkgdocdir}/ %{SOURCE10}

install -Dm0644 -t %{buildroot}%{system_unit_dir}/systemd-udev-trigger.service.d/ %{SOURCE11}

install -Dm0644 -t %{buildroot}%{_prefix}/lib/systemd/ %{SOURCE13}

install -Dm0644 -t %{buildroot}%{_prefix}/lib/systemd/oomd.conf.d/ %{SOURCE14}
install -Dm0644 -t %{buildroot}%{system_unit_dir}/system.slice.d/ %{SOURCE15}
install -Dm0644 -t %{buildroot}%{user_unit_dir}/slice.d/ %{SOURCE15}

install -Dm0644 -t %{buildroot}%{_prefix}/lib/sysctl.d/ %{SOURCE17}

sed -i 's|#!/usr/bin/env python3|#!%{__python3}|' %{buildroot}/usr/lib/systemd/tests/run-unit-tests.py || :

install -m 0644 -D -t %{buildroot}%{_rpmconfigdir}/macros.d/ %{SOURCE21}
%if ! (0%{?fedora} >= 39 || 0%{?rhel} >= 10)
install -m 0644 -D -t %{buildroot}%{_rpmconfigdir}/fileattrs/ %{SOURCE22}
install -m 0755 -D -t %{buildroot}%{_rpmconfigdir}/ %{SOURCE23}
%endif
install -m 0755 -D -t %{buildroot}%{_rpmconfigdir}/ %{SOURCE24}

install -Dm0644 -t %{buildroot}%{_prefix}/lib/systemd/network/ %{SOURCE25}

ln -s --relative %{buildroot}%{_bindir}/kernel-install %{buildroot}%{_sbindir}/installkernel

%if "%{_sbindir}" == "%{_bindir}"
mv -v %{buildroot}/usr/sbin/* %{buildroot}%{_bindir}/
%endif

%if 0%{?fedora} >= 41
%{python3} %{SOURCE4} /usr/lib/sysusers.d/20-setup-{users,groups}.conf %{buildroot}/usr/lib/sysusers.d/basic.conf
rm %{buildroot}/usr/lib/sysusers.d/basic.conf
%endif

%find_lang %{name}

python3 %{SOURCE2} %buildroot %{!?want_bootloader:--no-bootloader}

%check
%if %{with tests}
meson test -C %{_vpath_builddir} -t 6 --print-errorlogs
%endif

%include %{SOURCE1}

%post
systemd-machine-id-setup &>/dev/null || :

[ $1 -eq 1 ] || exit 0

[ -w %{_localstatedir} ] && journalctl --update-catalog || :
systemd-sysusers || :
systemd-tmpfiles --create &>/dev/null || :

systemctl preset-all &>/dev/null || :
systemctl --global preset-all &>/dev/null || :

%postun
if [ $1 -ge 1 ]; then
  [ -w %{_localstatedir} ] && journalctl --update-catalog || :

  systemctl daemon-reexec || :

  systemd-tmpfiles --create &>/dev/null || :
fi

%systemd_postun_with_restart systemd-timedated.service systemd-hostnamed.service systemd-journald.service systemd-localed.service

if [ $1 -ge 1 ] && [ -x "/usr/lib/systemd/systemd-update-helper" ]; then
    /usr/lib/systemd/systemd-update-helper user-reexec || :
fi

%triggerun -- systemd < 256
systemctl daemon-reexec || :

%triggerpostun -- systemd < 256-9
if [ -L /etc/ssh/sshd_config.d/20-systemd-userdb.conf ] && \
   [ "$(readlink -m /etc/ssh/sshd_config.d/20-systemd-userdb.conf)" = "/usr/lib/systemd/sshd_config.d/20-systemd-userdb.conf" ] ; then
  rm -f /etc/ssh/sshd_config.d/20-systemd-userdb.conf || :
fi

%global udev_services systemd-udev{d,-settle,-trigger}.service systemd-udevd-{control,kernel}.socket %{?want_bootloader:systemd-boot-update.service} systemd-pstore.service remote-cryptsetup.target

%post udev
mv %{_localstatedir}/lib/random-seed %{_localstatedir}/lib/systemd/random-seed &>/dev/null
mv %{_localstatedir}/lib/backlight %{_localstatedir}/lib/systemd/backlight &>/dev/null

udevadm hwdb --update &>/dev/null

%systemd_post %udev_services

/usr/lib/systemd/systemd-random-seed save 2>&1 | \
    grep -v 'Failed to open /dev/urandom' || :

grep -q -E '^KEYMAP="?fi-latin[19]"?' /etc/vconsole.conf 2>/dev/null &&
    sed -i.rpm.bak -r 's/^KEYMAP="?fi-latin[19]"?/KEYMAP="fi"/' /etc/vconsole.conf || :

%preun udev
%systemd_preun %udev_services

%postun udev
%systemd_postun_with_restart systemd-udevd.service

%global journal_remote_units_restart systemd-journal-gatewayd.service systemd-journal-remote.service systemd-journal-upload.service
%global journal_remote_units_norestart systemd-journal-gatewayd.socket systemd-journal-remote.socket
%post journal-remote
%systemd_post %journal_remote_units_restart %journal_remote_units_norestart
%firewalld_reload

%preun journal-remote
%systemd_preun %journal_remote_units_restart %journal_remote_units_norestart
if [ $1 -eq 1 ] ; then
    if [ -f %{_localstatedir}/lib/systemd/journal-upload/state -a ! -L %{_localstatedir}/lib/systemd/journal-upload ] ; then
        mkdir -p %{_localstatedir}/lib/private/systemd/journal-upload
        mv %{_localstatedir}/lib/systemd/journal-upload/state %{_localstatedir}/lib/private/systemd/journal-upload/.
        rmdir %{_localstatedir}/lib/systemd/journal-upload || :
    fi
fi

%postun journal-remote
%systemd_postun_with_restart %journal_remote_units_restart
%firewalld_reload

%pre resolved
%sysusers_create_compat %{SOURCE27}

%post resolved
%systemd_post systemd-resolved.service

%preun resolved
if [ $1 -eq 0 ] ; then
        systemctl disable --quiet \
                systemd-resolved.service \
                >/dev/null || :
        if [ -L /etc/resolv.conf ] && \
            realpath /etc/resolv.conf | grep ^/run/systemd/resolve/; then
                rm -f /etc/resolv.conf # no longer useful
                [ -f /run/NetworkManager/resolv.conf ] && \
                systemctl -q is-enabled NetworkManager.service &>/dev/null && \
                    ln -fsv ../run/NetworkManager/resolv.conf /etc/resolv.conf
        fi
fi

%postun resolved
%systemd_postun_with_restart systemd-resolved.service

%pre
getent group systemd-oom &>/dev/null || groupadd -r systemd-oom 2>&1 || :
getent passwd systemd-oom &>/dev/null || useradd -r -l -g systemd-oom -d / -s /sbin/nologin -c "systemd Userspace OOM Killer" systemd-oom &>/dev/null || :

%preun oomd
%systemd_preun systemd-oomd.service

%post oomd
%systemd_post systemd-oomd.service

%postun oomd
%systemd_postun_with_restart systemd-oomd.service

%global _docdir_fmt %{name}

%files -f %{name}.lang -f .file-list-main
%doc %{_pkgdocdir}
%exclude %{_pkgdocdir}/LICENSE*
%license LICENSE.GPL2
%license LICENSES/MIT.txt
%ghost %dir %attr(0755,-,-) /etc/systemd/system/basic.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/bluetooth.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/default.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/getty.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/graphical.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/local-fs.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/machines.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/multi-user.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/network-online.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/printer.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/remote-fs.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/sockets.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/sysinit.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/system-update.target.wants
%ghost %dir %attr(0755,-,-) /etc/systemd/system/timers.target.wants
%ghost %dir %attr(0700,-,-) /var/lib/portables
%ghost %dir %attr(0755,-,-) /var/lib/rpm-state/systemd

%files libs -f .file-list-libs
%license LICENSE.LGPL2.1

%files pam -f .file-list-pam

%files rpm-macros -f .file-list-rpm-macros

%files resolved -f .file-list-resolve

%files devel -f .file-list-devel

%files udev -f .file-list-udev

%files ukify -f .file-list-ukify
%if 0%{?want_bootloader}
%files boot-unsigned -f .file-list-boot
%endif

%files container -f .file-list-container
%ghost %dir %attr(0700,-,-) /var/lib/machines

%files journal-remote -f .file-list-remote

%files oomd -f .file-list-oomd

%files tests -f .file-list-tests

%clean
rm -rf $RPM_BUILD_ROOT
rm -f 10-timeout-abort.conf.user
rm -f .file-list-*
rm -f %{name}.lang
