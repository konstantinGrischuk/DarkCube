
Name:    tpm2-tools
Version: 5.7
Release: 6%{?candidate:.%{candidate}}%{?dist}
Summary: A bunch of TPM testing toolS build upon tpm2-tss

License: BSD-3-Clause
URL:     https://github.com/tpm2-software/tpm2-tools
Source0: https://github.com/tpm2-software/tpm2-tools/releases/download/%{version}%{?candidate:-%{candidate}}/%{name}-%{version}%{?candidate:-%{candidate}}.tar.gz

BuildRequires: make
BuildRequires: gcc-c++
BuildRequires: libtool
BuildRequires: autoconf-archive
%if ! 0%{?rhel}
BuildRequires: pandoc
%endif
BuildRequires: pkgconfig(cmocka)
BuildRequires: pkgconfig(libcurl)
BuildRequires: pkgconfig(openssl)
BuildRequires: pkgconfig(tss2-mu) >= 3.1.0
BuildRequires: pkgconfig(tss2-sys) >= 3.1.0
BuildRequires: pkgconfig(tss2-esys) >= 3.1.0
BuildRequires: pkgconfig(uuid)
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release
Patch0001: 0001-Fix-handling-of-testResult-in-tpm2_gettestresult.patch
Patch0002: 0002-tpm2_evictcontrol.c-Fix-segfault-for-output-of-handl.patch
Patch0003: 0003-Fix-calloc-argument-order.patch
Patch0005: 0005-tpm2_policynv.md-Fix-examples.patch
Patch0006: 0006-tpm2_createpolicy-flush-session-for-trial-policy.patch
Patch0008: 0008-Support-high-range-NV-indexes-in-getekcert.patch
Patch0009: 0009-fix-impl-to-prioritize-low-range-certificate.patch
Patch0010: 0010-fix-getekcertificate.sh-regression.patch
Patch0011: 0011-tpm2_getrandom-Fix-force-parameter.patch
Patch0012: 0012-tpm2_eventlog_yaml.c-Fix-output-of-BlobDescription.patch
Patch0013: 0013-tpm2_encode-Fix-setting-emptyAuth-in-generated-pem-f.patch
Patch0014: 0014-man-tpm2_getcap-don-t-mention-non-existing-c-flag.patch
Patch0015: 0015-tpm2_eventlog-Fix-pretty-print-for-efivar-39.patch
Patch0016: 0016-tools-Add-check-whether-fopen-fails.patch
Patch0017: 0017-file-io-Add-fread-error-checks.patch
Patch0018: 0018-tpm2_policy-Do-not-overflow-list-of-policy-digests.patch
patch0101: 0001-tpm2_clockrateadjust-Fix-segfault.patch
Patch0102: 0002-eventlog-TCG-PC-Client-FPF-renumbered-its-sections.patch
Patch0106: 0006-build-remove-trailing-comma.patch
Patch0201: 0001-tpm2_eventlog-Fix-parsing-on-big-endian-systems.patch
Patch0202: 0002-man-tpm2_policysigned-add-parameter-raw-data.patch
Patch0203: 0003-tpm2_loadexternal-Add-option-rsa_exponent_zero.patch
Patch0204: 0004-tpm2_quote-checkquote-Fix-usage-of-little-endian-ser.patch
Patch0205: 0005-tpm2_makecredential-Fix-usage-of-name-parameter.patch
Patch0206: 0006-tpm2_checkquote-Fix-indentation-in-parse_marshaled_s.patch
Patch0207: 0007-tpm2_checkquote-Fix-missing-error-checking.patch
Patch0208: 0008-tpm2_checkquote-Fix-memory-leaks-malloced-buffer-not.patch
Patch0209: 0009-tpm2_makecredential-fix-wrong-tcg-ek-templates.patch
Patch0210: 0010-tools-Fix-several-clang-tidy-errors.patch
Patch0211: 0011-tools-Fix-wrong-type-usage-of-enums.patch
Patch0212: 0012-tpm2_eventlog-Extend-pcrs-using-event-EV_IPL.patch
Patch0213: 0013-tpm2_nvcertify-Set-size-if-the-size-parameter-is-not.patch
Patch0214: 0014-tpm2_create-Fix-creation-of-ctx-file-if-TPM2_CreateL.patch
Patch0215: 0015-fix-checkquote-fix-off-by-one-in-PCR-digest-list-han.patch
Patch0216: 0016-tpm2_checkquote-Add-size-checks-for-PCR-desearializa.patch
Patch0217: 0017-fix-tpm2_send-validate-command_size-before-computing.patch
Patch0218: 0018-fix-tpm2_send-avoid-unintended-stdio-closing-in-clos.patch
Patch0219: 0019-fix-tpm2_util-fix-error-message-in-tpm2_pem_encoded_.patch
Patch0220: 0020-fix-tpm2_util-modify-tpm2_safe_read_from_stdin-to-re.patch
Patch0221: 0021-fix-tools-out-of-bounds-write-with-too-many-auxiliar.patch
Patch0222: 0022-fix-tpm2_alg_util-avoid-mutating-input-scheme-in-han.patch
Patch0223: 0023-fix-tools-add-missing-null-checks-after-malloc.patch
Patch0224: 0024-fix-test-add-missing-null-checks-after-malloc.patch
Patch0225: 0025-fix-tpm2_util-fix-buffer-overflow-in-string-validati.patch
Patch0226: 0026-Allocate-the-right-amount-of-memory-for-auth_policy.patch
Patch0227: 0027-tpm2_util-add-some-checks-to-tpm2_safe_read_from_std.patch
Patch0228: 0028-tpm2_createak-add-attribute-option.patch
Patch0229: 0029-fix-tpm2_loadexternal-check-return-value-of-RAND_byt.patch
Patch0230: 0030-fix-tpm2_identity_util-add-buffer-size-check.patch

Requires: tpm2-tss%{?_isa} >= 3.1.0

%description
tpm2-tools is a batch of tools for tpm2.0. It is based on tpm2-tss.

%prep
%autosetup -p1 -n %{name}-%{version}%{?candidate:-%{candidate}}
touch man/man1/*.1 -c

%build
autoreconf -i
%configure --prefix=/usr --disable-static --disable-silent-rules
%make_build

%install
%make_install

%files
%license docs/LICENSE
%doc docs/README.md docs/CHANGELOG.md
%{_bindir}/tpm2
%{_bindir}/tpm2_*
%{_bindir}/tss2
%{_bindir}/tss2_*
%{_datadir}/bash-completion/completions/tpm2*
%{_datadir}/bash-completion/completions/tss2*
%{_mandir}/man1/tpm2_*.1.gz
%{_mandir}/man1/tpm2.1.gz
%{_mandir}/man1/tss2_*.1.gz
