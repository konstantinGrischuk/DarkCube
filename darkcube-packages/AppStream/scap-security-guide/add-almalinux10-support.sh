#!/bin/bash
# Add AlmaLinux 10 support to scap-security-guide
# This script is intended to run from the unpacked source root during %prep

set -euo pipefail

# 1. Change GRUB EFI dir to /boot/efi/EFI/almalinux everywhere
find ./shared ./linux_os ./tests -type f -exec sed -i 's|EFI/redhat|EFI/almalinux|g' {} \;

# 2. Use ensure_almalinux_gpgkey_installed where applicable in controls
find ./controls -maxdepth 1 -type f -exec sed -i 's|ensure_redhat_gpgkey_installed|ensure_almalinux_gpgkey_installed|g' {} \;

# 3. Add ALMALINUX10 product to build scripts instead of ALMALINUX9
sed -i \
    -e 's/ALMALINUX9/ALMALINUX10/g' \
    -e 's/AlmaLinux OS 9/AlmaLinux OS 10/g' \
    -e 's/almalinux9/almalinux10/g' \
    CMakeLists.txt build_product

# 4. Add AlmaLinux support to linux_os, tests, and shared
find ./linux_os -type d -name ensure_redhat_gpgkey_installed -prune -o -type f -exec sed -i \
    -e '/prodtype:/s/rhel10/rhel10,almalinux10/g' \
    -e '/# platform =/{ /multi_platform_almalinux/! s/multi_platform_rhel/multi_platform_rhel,multi_platform_almalinux/g }' \
    -e '/# platform =/s/Red Hat Enterprise Linux 10/Red Hat Enterprise Linux 10,AlmaLinux OS 10/g' {} \;

find ./tests -type f -exec sed -i \
    -e '/prodtype:/s/rhel10/rhel10,almalinux10/g' \
    -e '/# platform =/{ /multi_platform_almalinux/! s/multi_platform_rhel/multi_platform_rhel,multi_platform_almalinux/g }' \
    -e '/# platform =/s/Red Hat Enterprise Linux 10/Red Hat Enterprise Linux 10,AlmaLinux OS 10/g' {} \;

find ./shared -type f -exec sed -i \
    -e '/prodtype:/s/rhel10/rhel10,almalinux10/g' \
    -e '/# platform =/{ /multi_platform_almalinux/! s/multi_platform_rhel/multi_platform_rhel,multi_platform_almalinux/g }' \
    -e '/# platform =/s/Red Hat Enterprise Linux 10/Red Hat Enterprise Linux 10,AlmaLinux OS 10/g' \
    -e 's|<platform>Red Hat Enterprise Linux 10</platform>|<platform>Red Hat Enterprise Linux 10</platform>\n<platform>AlmaLinux OS 10</platform>|g' \
    -e 's|<platform>multi_platform_rhel</platform>|<platform>multi_platform_rhel</platform>\n<platform>multi_platform_almalinux</platform>|g' {} \;

# 5. Improve Ansible support in conditionals
#    Two product-gating idioms are used in the shared rule templates:
#      - list membership:  {% if product in [..., "rhel10"] %}
#      - equality:         {% if product == "rhel10" %}  (also !=)
#    The list form is rewritten below. The equality form is NOT a substring of
#    the list form, so it must be handled separately, otherwise almalinux10
#    silently falls through to the generic `else` branch of those rules (e.g.
#    configure_custom_crypto_policy_cis emits DEFAULT:NO-SHA1, a module dropped
#    from crypto-policies on EL10, breaking `update-crypto-policies --set`).
#    The list can also follow another condition ({% if x or product in [...] %}),
#    so match "product in" / "product not in" anywhere on the line. Lines where
#    upstream already lists almalinux10 are left alone. product_properties/
#    uses the same lists (audit_binaries, aide_audit_binaries).
find ./linux_os ./shared ./product_properties -type d -name ensure_redhat_gpgkey_installed -prune -o -type f -exec sed -i -E \
    -e '/product (not )?in/{ /almalinux10/! s/"rhel10"/"rhel10", "almalinux10"/g }' \
    -e "/product (not )?in/{ /almalinux10/! s/'rhel10'/'rhel10', 'almalinux10'/g }" {} \;

find ./linux_os ./shared -type d -name ensure_redhat_gpgkey_installed -prune -o -type f -exec sed -i -E \
    -e 's/product == (["'\''])rhel10\1/(product == \1rhel10\1 or product == \1almalinux10\1)/g' \
    -e 's/product != (["'\''])rhel10\1/(product != \1rhel10\1 and product != \1almalinux10\1)/g' {} \;

#    A third idiom gates on the product NAME: {% if ... or 'rhel' in product %}
#    (also 'rhel' not in product, and one {% set ... = 'rhel' in product %}).
#    almalinux10 does not contain "rhel", so every such gate sends it down the
#    non-RHEL branch. Most visibly, require_singleuser_auth and
#    require_emergency_target_auth got the EL7-era
#    `/bin/sh -c "/sbin/sulogin; ..."` form: both rules failed against the
#    vendor rescue.service and emergency.service (which run
#    systemd-sulogin-shell), the rescue remediation errored out leaving an
#    empty 10-oscap.conf, and the emergency remediation rewrote the vendor
#    unit (almalinux/almalinux-deploy#280). The same idiom gates the bootc
#    applicability, kernel_module_disabled, audit, FIPS, grub2 password,
#    journald and sssd content. almalinux10 is in the rhel family
#    (products/almalinux10/product.yml), so check `'rhel' in families`
#    instead, on the Jinja statement lines only.
find ./linux_os ./shared ./applications ./controls ./product_properties \
     -type d -name ensure_redhat_gpgkey_installed -prune -o -type f -exec sed -i -E \
    "/\{\{%-? *(if|elif|set) /s/(['\"])rhel\1 (not )?in product/\1rhel\1 \2in families/g" {} \;

#    A fourth idiom is a product-qualified key in a rule's template variables:
#        pkgname: openssl-pkcs11
#        pkgname@rhel10: pkcs11-provider
#    Without an @almalinux10 twin the unqualified default is used, which names
#    packages and services AlmaLinux OS 10 does not have (openssl-pkcs11 in
#    install_smartcard_packages, cron.service in service_cron_enabled). Give
#    every such key a twin, unless upstream already did. cce@rhel10 and the
#    other identifier/reference keys are not copied: those ids are assigned
#    to RHEL.
python3 - <<'PY'
import os, re

SKIP = {"cce", "stigid", "stigref", "cis", "srg", "nist", "disa", "anssi", "bsi",
        "pcidss", "ospp", "hipaa", "ism", "cui", "ccn"}
KEY = re.compile(r"^(\s*)([A-Za-z_]+)@rhel10:")

for top in ("linux_os", "shared", "applications"):
    for root, _, files in os.walk(top):
        for name in files:
            path = os.path.join(root, name)
            try:
                with open(path, encoding="utf-8") as f:
                    lines = f.readlines()
            except (UnicodeDecodeError, OSError):
                continue
            if not any("@rhel10:" in line for line in lines):
                continue
            text = "".join(lines)
            out, i, changed = [], 0, False
            while i < len(lines):
                m = KEY.match(lines[i])
                if not m or m.group(2) in SKIP or (m.group(2) + "@almalinux10:") in text:
                    out.append(lines[i])
                    i += 1
                    continue
                # the key line plus any more-indented lines (a list or mapping value)
                indent = len(m.group(1))
                block = [lines[i]]
                i += 1
                while i < len(lines) and lines[i].strip() and \
                        len(lines[i]) - len(lines[i].lstrip()) > indent:
                    block.append(lines[i])
                    i += 1
                out += block
                out += [block[0].replace("@rhel10:", "@almalinux10:", 1)] + block[1:]
                changed = True
            if changed:
                with open(path, "w", encoding="utf-8") as f:
                    f.writelines(out)
PY

#    A fifth idiom is a file named after the product: a rule can ship
#    bash/rhel10.sh, ansible/rhel10.yml or oval/rhel10.xml next to (or instead
#    of) the shared.* one, and the build only picks it up for the product of
#    that name. Without an almalinux10.* twin, almalinux10 gets the generic
#    content or none at all. In 0.1.82 only policy/stig/rhel10.yml files are
#    named this way; the step is here so remediations and checks added later
#    are picked up too.
#    An almalinux10.* file that upstream ships is never overwritten.
find ./linux_os ./shared ./applications -type f -name 'rhel10.*' | while IFS= read -r src; do
    twin="$(dirname "$src")/almalinux10.${src##*/rhel10.}"
    if [ ! -e "$twin" ]; then
        cp -p "$src" "$twin"
    fi
done

#    A sixth idiom is an applicability platform that asks for RHEL by name and
#    version:
#        platform: os_linux[rhel]>=8.2 and package[pam]
#    It is evaluated on the scanned system, against ID and VERSION_ID in
#    /etc/os-release, so on AlmaLinux it is never true and the rule is silently
#    reported as notapplicable (accounts_passwords_pam_faillock_audit,
#    accounts_passwords_pam_faillock_deny_root, logind_session_timeout,
#    package_rng-tools_installed, service_rngd_enabled, timer_logrotate_enabled,
#    package_rear_installed). AlmaLinux uses the same version numbers, so
#    define the almalinux flavour of the platform and ask for that one instead.
if ! grep -q '^    almalinux:' shared/applicability/os_linux.yml; then
    cat >> shared/applicability/os_linux.yml <<'EOF'
    almalinux:
        os_name: "AlmaLinux OS"
        os_id: 'almalinux'
        os_id_ansible: "AlmaLinux"
EOF
fi
find ./linux_os ./shared ./applications -type f -exec sed -i 's/os_linux\[rhel\]/os_linux[almalinux]/g' {} +

# 6. Add AlmaLinux 10 constants
sed -i \
    -e 's/ALMALINUX9/ALMALINUX10/g' \
    -e 's/AlmaLinux OS 9/AlmaLinux OS 10/g' \
    -e 's/almalinux9/almalinux10/g' \
    ssg/constants.py

# 7. Add disa references symlinks for AlmaLinux
for xml in $(find shared/references/ -type f -name 'disa-stig-rhel*.xml'); do
    target="$(echo "$xml" | sed 's/rhel/almalinux/g')"
    if [ ! -e "$target" ]; then
        ln -s "$(basename "$xml")" "$target"
    fi
done

# 8. Add AlmaLinux 10 product (copy from rhel10 and rebrand)
rm -fr products/almalinux10
cp -r products/rhel10 products/almalinux10

if [ -d products/almalinux10/kickstart ]; then
    for cfg in $(find products/almalinux10/kickstart/ -type f); do
        mv "$cfg" "$(echo "$cfg" | sed 's/rhel10/almalinux10/g')"
    done
    sed -i 's/Red Hat Enterprise Linux 10.*/AlmaLinux OS 10/g' products/almalinux10/kickstart/*
fi

if [ -d products/almalinux10/transforms ]; then
    sed -i \
        -e 's/Red Hat Enterprise Linux/AlmaLinux OS/g' \
        -e 's/RHEL */AL/g' \
        -e 's/rhel/almalinux/g' \
        -e 's/red_hat_linux/almalinuxos_linux/g' \
        products/almalinux10/transforms/*
fi

if [ -d products/almalinux10/overlays ]; then
    sed -i \
        -e 's/Red Hat Enterprise Linux/AlmaLinux OS/g' \
        -e 's/Red Hat Network or a Satellite Server/Foreman/g' \
        -e 's/Red Hat/AlmaLinux/g' \
        -e 's/RHEL10/AlmaLinux OS 10/g' \
        -e 's/RHEL/AlmaLinux OS/g' \
        products/almalinux10/overlays/*
fi

if [ -d products/almalinux10/controls ]; then
    for ctl in $(find products/almalinux10/controls/ -type f -name '*rhel10*'); do
        mv "$ctl" "$(echo "$ctl" | sed 's/rhel10/almalinux10/g')"
    done
    #    Control ids in stig_almalinux10.yml (- id: RHEL-10-000500) are DISA's own
    #    identifiers, not branding: create-stig-overlay.py matches them against
    #    shared/references/disa-stig-almalinux10-*-xccdf-manual.xml to map each DISA
    #    rule onto an SSG rule. Rewriting them to ALMALINUX-10-* leaves every overlay
    #    unmapped (ruleid="XXXX"), so create_unlinked_stig_xccdf.py copies no
    #    namespaced element into its output, the xccdf-1.2: prefix is left undeclared
    #    and gen_stig_table.py dies with "unbound prefix". Keep the ids verbatim; in
    #    upstream 0.1.82 every RHEL-10 occurrence in products/rhel10/controls sits on
    #    such an id line, so nothing legitimate is left unbranded.
    find products/almalinux10/controls -type f -exec sed -i \
        -e 's/Red Hat Enterprise Linux/AlmaLinux OS/g' \
        -e 's/RHEL10/ALMALINUX10/g' \
        -e '/^ *- id: RHEL-10-/!s/RHEL-10/ALMALINUX-10/g' \
        -e '/^ *- id: RHEL-10-/!s/RHEL/AlmaLinux/g' \
        -e 's/Red Hat/AlmaLinux/g' \
        -e '/^id:/s/rhel10/almalinux10/g' \
        -e '/^product:/s/rhel10/almalinux10/g' \
        -e 's/ensure_redhat_gpgkey_installed/ensure_almalinux_gpgkey_installed/g' {} \;
fi

sed -i \
    -e 's/rhel10/almalinux10/' \
    -e 's/Red Hat Enterprise Linux/AlmaLinux OS/g' \
    -e 's/RHEL-10/ALMALINUX-10/g' \
    -e 's#https://access.redhat.com/security/team/key#https://almalinux.org/security/#' \
    -e 's/^pkg_release:.*/pkg_release: "668fe8ef"/g' \
    -e 's/^pkg_version:.*/pkg_version: "c2a1e572"/g' \
    -e '/^aux_pkg_release:/d' \
    -e '/^aux_pkg_version:/d' \
    -e 's/release_key_fingerprint:.*/release_key_fingerprint: "EE6DB7B98F5BF5EDD9DA0DE5DEE5C11CC2A1E572"/g' \
    -e '/^release_key_fingerprint:/a oval_feed_url: "https://security.almalinux.org/oval/org.almalinux.alsa-10.xml.bz2"' \
    -e '/^auxiliary_key_fingerprint:/d' \
    -e '/^pqc_key_fingerprint:/d' \
    -e '/^pqc_pkg_release:/d' \
    -e '/^pqc_pkg_version:/d' \
    -e 's/redhat:enterprise_linux/almalinux:almalinux/g' \
    -e 's/red_hat_linux/almalinuxos_linux/g' \
    -e '/^centos_/d' \
    products/almalinux10/product.yml

sed -i 's/rhel/almalinux/g' products/almalinux10/CMakeLists.txt

sed -i -z \
    -e 's/Red Hat Enterprise Linux/AlmaLinux OS/g' \
    -e 's/red_hat_linux/almalinuxos_linux/g' \
    -e 's/Red Hat Enterprise\n    Linux/\n    AlmaLinux OS/g' \
    -e 's/released ....-..-../released 2025-09-30/g' \
    -e 's/RHEL/AlmaLinux OS/g' \
    products/almalinux10/profiles/*

sed -i \
    -e 's/ensure_redhat_gpgkey_installed/ensure_almalinux_gpgkey_installed/g' \
    -e 's/rhel10:/almalinux10:/g' \
    -e "s/'\!ensure_almalinux_gpgkey_installed'/ensure_almalinux_gpgkey_installed/g" \
    products/almalinux10/profiles/*
