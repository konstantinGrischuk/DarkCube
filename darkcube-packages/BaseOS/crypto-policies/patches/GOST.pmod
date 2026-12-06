# DarkCube OS: GOST cryptographic algorithms policy module
#
# Enables Russian GOST algorithms alongside standard ciphers:
#   GOST 34.12-2018 (Magma, Kuznyechik) - block ciphers
#   GOST 34.11-2012 (Streebog) - hash function
#   GOST 34.10-2012 - digital signature
#
# Use: update-crypto-policies --set DEFAULT:GOST
#
# Requires: openssl-gost-engine

# MACs: add GOST 28147-89 IMIT and Streebog HMAC
mac = HMAC-STREEBOG-256 HMAC-STREEBOG-512 GOST-MAC-28147-89

# Ciphers: add GOST block ciphers
cipher = KUZNYECHIK-ECB KUZNYECHIK-CBC KUZNYECHIK-CTR KUZNYECHIK-OFB \
         KUZNYECHIK-CFB KUZNYECHIK-ACPKM \
         MAGMA-ECB MAGMA-CBC MAGMA-CTR MAGMA-OFB MAGMA-CFB \
         GOST-28147-89

# Key exchange: add GOST VKO
group = VKO-GOST-2012-256 VKO-GOST-2012-512

# Signatures: add GOST 34.10-2012
sign = GOST-2012-256 GOST-2012-512

# TLS 1.2 cipher suites with GOST
tls_cipher = TLS_GOSTR341112_256_WITH_KUZNYECHIK_CTR_OMAC \
             TLS_GOSTR341112_256_WITH_MAGMA_CTR_OMAC \
             TLS_GOSTR341112_256_WITH_28147_CNT_IMIT \
             TLS_GOSTR341112_256_WITH_KUZNYECHIK_MGM_L \
             TLS_GOSTR341112_256_WITH_MAGMA_MGM_L \
             TLS_GOSTR341112_256_WITH_KUZNYECHIK_MGM_S \
             TLS_GOSTR341112_256_WITH_MAGMA_MGM_S
