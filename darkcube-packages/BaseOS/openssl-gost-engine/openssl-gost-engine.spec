Name:           openssl-gost-engine
Version:        3.0.5
Release:        2%{?dist}
Summary:        GOST cryptographic algorithms for OpenSSL 3.x
License:        Apache-2.0
URL:            https://github.com/gost-engine/engine
Source0:        https://github.com/gost-engine/engine/archive/refs/tags/v%{version}.tar.gz#/openssl-gost-engine-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  openssl-devel >= 3.0.0
BuildRequires: darkcube-rpm-config
BuildRequires: darkcube-release

Requires:       openssl-libs >= 3.0.0

%description
Implementation of GOST cryptographic algorithms for OpenSSL 3.x
as a provider.

Includes:
* Magma (GOST 34.12-2018) - 64-bit block cipher
* Kuznyechik (GOST 34.12-2018) - 128-bit block cipher
* Streebog (GOST 34.11-2012) - 256/512-bit hash function
* GOST 28147-89 - legacy block cipher
* GOST 34.10-2012 - digital signature
* VKO GOST R 34.10-2012 - key agreement

After installation the provider is activated automatically in
/etc/ssl/openssl.cnf. Verify with:
  openssl list -providers

%package devel
Summary:        Development files for openssl-gost-engine
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
CMake configuration files for building applications that link
against the GOST provider library.

%prep
%setup -q -n engine-%{version}

%build
mkdir -p build && cd build
cmake .. \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DCMAKE_INSTALL_LIBDIR=%{_libdir} \
    -DCMAKE_BUILD_TYPE=Release \
    -DOPENSSL_ROOT_DIR=%{_prefix} \
    -DOPENSSL_INCLUDE_DIR=%{_includedir} \
    -DOPENSSL_ENGINES_DIR=%{_libdir}/engines-3 \
    -DGOST_BUILD_ENGINE=OFF \
    -DGOST_BUILD_STATIC_ENGINE=OFF \
    -DBUILD_TESTING=OFF
make %{?_smp_mflags}

%install
cd build
DESTDIR=%{buildroot} make install

# Provider configuration reference file
mkdir -p %{buildroot}%{_sysconfdir}/pki/tls
cat > %{buildroot}%{_sysconfdir}/pki/tls/openssl-gost.cnf <<'EOF'
# GOST provider configuration for OpenSSL
openssl_conf = openssl_init

[openssl_init]
providers = provider_sect

[provider_sect]
default = default_sect
gostprov = gostprov_sect

[default_sect]
activate = 1

[gostprov_sect]
activate = 1
EOF

%post
# DarkCube: подключаем провайдер ГОСТ в openssl.cnf
CNF=""
for f in /etc/pki/tls/openssl.cnf /etc/ssl/openssl.cnf; do
    [ -f "$f" ] && { CNF="$f"; break; }
done

if [ -n "$CNF" ]; then
    if ! grep -q "gostprov_sect" "$CNF" 2>/dev/null; then
        # openssl_conf уже может быть задан — не дублируем
        if ! grep -q "^openssl_conf" "$CNF" 2>/dev/null; then
            printf '\n# DarkCube: GOST provider\nopenssl_conf = openssl_init\n' >> "$CNF"
        fi
        cat >> "$CNF" <<'EOC'

[openssl_init]
providers = provider_sect

[provider_sect]
default = default_sect
gostprov = gostprov_sect

[default_sect]
activate = 1

[gostprov_sect]
activate = 1
module = /usr/lib64/ossl-modules/gostprov.so
EOC
    fi
fi

exit 0

%postun
if [ "$1" -eq 0 ]; then
    for CNF in /etc/pki/tls/openssl.cnf /etc/ssl/openssl.cnf; do
        [ -f "$CNF" ] || continue
        sed -i '/^gostprov = gostprov_sect$/d' "$CNF" 2>/dev/null || true
        sed -i '/^\[gostprov_sect\]$/,+2d' "$CNF" 2>/dev/null || true
    done
fi
exit 0

%files
%{_libdir}/ossl-modules/gostprov.so
%{_libdir}/libgostprov.so*
%{_sysconfdir}/pki/tls/openssl-gost.cnf
%{_bindir}/gostsum
%{_bindir}/gost12sum
%{_mandir}/man1/gostsum.1*
%{_mandir}/man1/gost12sum.1*
%doc README.md README.prov.md

%files devel
%{_datadir}/cmake/GostProvider/

%changelog
* Sat Dec 06 2025 DarkCube Packaging Team <packaging@darkcube.ru> - 3.0.5-2
- Initial package for DarkCube OS 10
- Provider-only build (ENGINE API disabled for OpenSSL 3.5)
- Automatic activation via %%post
