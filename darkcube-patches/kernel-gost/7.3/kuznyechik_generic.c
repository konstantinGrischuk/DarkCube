/*
 * Kuznyechik block cipher (GOST 34.12-2018) for the Linux Kernel CryptoAPI.
 *
 * Registers four skcipher algorithms directly:
 *   "kuznyechik"        - raw block cipher (dm-crypt cannot use this directly)
 *   "ecb(kuznyechik)"   - ECB mode
 *   "cbc(kuznyechik)"   - CBC mode with plain IV, ready for dm-crypt
 *   "xts(kuznyechik)"   - XTS mode, the default for LUKS2
 *
 * The modes are implemented inside this module instead of relying on the
 * generic ecb/cbc/xts templates: in kernel 6.12 those templates register
 * lskcipher instances, while dm-crypt still requests skcipher, so the
 * generic templates are unusable for dm-crypt.
 *
 * Verified against the test vectors of RFC 7801:
 *   S(ffeeddccbbaa99881122334455667700) = b66cd8887d38e8d77765aeea0c9a7efc
 *   R(00000000000000000000000000000100) = 94000000000000000000000000000001
 *   L(64a59400000000000000000000000000) = d456584dd0e3e84cc3166e4b7fa2890d
 *   E(key, 1122334455667700ffeeddccbbaa9988) = 7f679d90bebc24305a468d42b9d4edcd
 *   D(key, 7f679d90bebc24305a468d42b9d4edcd) = 1122334455667700ffeeddccbbaa9988
 *
 * This program is free software; you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the
 * Free Software Foundation; either version 2 of the License, or (at your
 * option) any later version.
 */

#include <crypto/internal/skcipher.h>
#include <crypto/internal/cipher.h>
#include <linux/module.h>
#include <linux/string.h>
#include <linux/slab.h>

#define KUZ_BLOCK_SIZE		16
#define KUZ_KEY_SIZE		32
#define KUZ_ROUNDS		10

/* Nonlinear bijection Pi (RFC 7801, 4.1). */
static const u8 kuz_pi[256] = {
	252,238,221, 17,207,110, 49, 22,251,196,250,218, 35,197,  4, 77,
	233,119,240,219,147, 46,153,186, 23, 54,241,187, 20,205, 95,193,
	249, 24,101, 90,226, 92,239, 33,129, 28, 60, 66,139,  1,142, 79,
	  5,132,  2,174,227,106,143,160,  6, 11,237,152,127,212,211, 31,
	235, 52, 44, 81,234,200, 72,171,242, 42,104,162,253, 58,206,204,
	181,112, 14, 86,  8, 12,118, 18,191,114, 19, 71,156,183, 93,135,
	 21,161,150, 41, 16,123,154,199,243,145,120,111,157,158,178,177,
	 50,117, 25, 61,255, 53,138,126,109, 84,198,128,195,189, 13, 87,
	223,245, 36,169, 62,168, 67,201,215,121,214,246,124, 34,185,  3,
	224, 15,236,222,122,148,176,188,220,232, 40, 80, 78, 51, 10, 74,
	167,151, 96,115, 30,  0, 98, 68, 26,184, 56,130,100,159, 38, 65,
	173, 69, 70,146, 39, 94, 85, 47,140,163,165,125,105,213,149, 59,
	  7, 88,179, 64,134,172, 29,247, 48, 55,107,228,136,217,231,137,
	225, 27,131, 73, 76, 63,248,254,141, 83,170,144,202,216,133, 97,
	 32,113,103,164, 45, 43,  9, 91,203,155, 37,208,190,229,108, 82,
	 89,166,116,210,230,244,180,192,209,102,175,194, 57, 75, 99,182,
};

/* Inverse bijection Pi^-1 (RFC 7801, 4.1). */
static const u8 kuz_pi_inv[256] = {
	165, 45, 50,143, 14, 48, 56,192, 84,230,158, 57, 85,126, 82,145,
	100,  3, 87, 90, 28, 96,  7, 24, 33,114,168,209, 41,198,164, 63,
	224, 39,141, 12,130,234,174,180,154, 99, 73,229, 66,228, 21,183,
	200,  6,112,157, 65,117, 25,201,170,252, 77,191, 42,115,132,213,
	195,175, 43,134,167,177,178, 91, 70,211,159,253,212, 15,156, 47,
	155, 67,239,217,121,182, 83,127,193,240, 35,231, 37, 94,181, 30,
	162,223,166,254,172, 34,249,226, 74,188, 53,202,238,120,  5,107,
	 81,225, 89,163,242,113, 86, 17,106,137,148,101,140,187,119, 60,
	123, 40,171,210, 49,222,196, 95,204,207,118, 44,184,216, 46, 54,
	219,105,179, 20,149,190, 98,161, 59, 22,102,233, 92,108,109,173,
	 55, 97, 75,185,227,186,241,160,133,131,218, 71,197,176, 51,250,
	150,111,110,194,246, 80,255, 93,169,142, 23, 27,151,125,236, 88,
	247, 31,251,124,  9, 13,122,103, 69,135,220,232, 79, 29, 78,  4,
	235,248,243, 62, 61,189,138,136,221,205, 11, 19,152,  2,147,128,
	144,208, 36, 52,203,237,244,206,153, 16, 68, 64,146, 58,  1, 38,
	 18, 26, 72,104,245,129,139,199,214, 32, 10,  8,  0, 76,215,116,
};

/* Coefficients of the linear transformation l (RFC 7801, 4.2). */
static const u8 kuz_lvec[16] = {
	148, 32, 133, 16, 194, 192, 1, 251, 1, 192, 194, 16, 133, 32, 148, 1,
};

struct kuz_ctx {
	u8 key[KUZ_ROUNDS][KUZ_BLOCK_SIZE];
};

/* XTS mode context: two keys. */
struct kuz_xts_ctx {
	struct kuz_ctx k1;
	struct kuz_ctx k2;
};

/* One table entry: a transformed 128-bit block as two 64-bit words. */
struct kuz_table {
	u64 hi;
	u64 lo;
};

static struct kuz_table *kuz_tab;	/* L lookup:    16 x 256 */
static struct kuz_table *kuz_tab_inv;	/* L^-1 lookup: 16 x 256 */

static u8 kuz_gf_mul(u8 a, u8 b)
{
	u8 r = 0;
	int i;

	for (i = 0; i < 8; i++) {
		if (b & 1)
			r ^= a;
		b >>= 1;
		if (a & 0x80)
			a = (u8)((a << 1) ^ 0xC3);
		else
			a <<= 1;
	}

	return r;
}

static void kuz_r(u8 *a)
{
	u8 t = 0;
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		t ^= kuz_gf_mul(a[i], kuz_lvec[i]);

	memmove(a + 1, a, KUZ_BLOCK_SIZE - 1);
	a[0] = t;
}

static void kuz_r_inv(u8 *a)
{
	u8 s = 0, x0 = a[0];
	int i;

	memmove(a, a + 1, KUZ_BLOCK_SIZE - 1);
	for (i = 0; i < KUZ_BLOCK_SIZE - 1; i++)
		s ^= kuz_gf_mul(a[i], kuz_lvec[i]);
	a[KUZ_BLOCK_SIZE - 1] = x0 ^ s;
}

static void kuz_l_ref(u8 *a)
{
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		kuz_r(a);
}

static void kuz_l_inv_ref(u8 *a)
{
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		kuz_r_inv(a);
}

static void kuz_pack(const u8 *b, struct kuz_table *t)
{
	u64 hi = 0, lo = 0;
	int i;

	for (i = 0; i < 8; i++)
		hi = (hi << 8) | b[i];
	for (i = 8; i < KUZ_BLOCK_SIZE; i++)
		lo = (lo << 8) | b[i];

	t->hi = hi;
	t->lo = lo;
}

static void kuz_unpack(u8 *b, const struct kuz_table *t)
{
	u64 hi = t->hi, lo = t->lo;
	int i;

	for (i = 7; i >= 0; i--) {
		b[i] = (u8)hi;
		hi >>= 8;
	}
	for (i = KUZ_BLOCK_SIZE - 1; i >= 8; i--) {
		b[i] = (u8)lo;
		lo >>= 8;
	}
}

static int kuz_build_tables(void)
{
	u8 b[KUZ_BLOCK_SIZE];
	int pos, x;

	kuz_tab = kvmalloc_array(KUZ_BLOCK_SIZE * 256, sizeof(struct kuz_table),
				 GFP_KERNEL);
	kuz_tab_inv = kvmalloc_array(KUZ_BLOCK_SIZE * 256,
				     sizeof(struct kuz_table), GFP_KERNEL);
	if (!kuz_tab || !kuz_tab_inv)
		return -ENOMEM;

	for (pos = 0; pos < KUZ_BLOCK_SIZE; pos++) {
		for (x = 0; x < 256; x++) {
			memset(b, 0, sizeof(b));
			b[pos] = (u8)x;
			kuz_l_ref(b);
			kuz_pack(b, &kuz_tab[pos * 256 + x]);

			memset(b, 0, sizeof(b));
			b[pos] = (u8)x;
			kuz_l_inv_ref(b);
			kuz_pack(b, &kuz_tab_inv[pos * 256 + x]);
		}
	}

	return 0;
}

static void kuz_l(u8 *a)
{
	struct kuz_table r = { 0, 0 };
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++) {
		r.hi ^= kuz_tab[i * 256 + a[i]].hi;
		r.lo ^= kuz_tab[i * 256 + a[i]].lo;
	}

	kuz_unpack(a, &r);
}

static void kuz_l_inv(u8 *a)
{
	struct kuz_table r = { 0, 0 };
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++) {
		r.hi ^= kuz_tab_inv[i * 256 + a[i]].hi;
		r.lo ^= kuz_tab_inv[i * 256 + a[i]].lo;
	}

	kuz_unpack(a, &r);
}

static void kuz_s(u8 *a)
{
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		a[i] = kuz_pi[a[i]];
}

static void kuz_s_inv(u8 *a)
{
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		a[i] = kuz_pi_inv[a[i]];
}

/* Core single-block operations. */
static void kuz_encrypt_block(const struct kuz_ctx *ctx, u8 *out, const u8 *in)
{
	u8 a[KUZ_BLOCK_SIZE];
	int i;

	memcpy(a, in, KUZ_BLOCK_SIZE);
	for (i = 0; i < KUZ_ROUNDS - 1; i++) {
		u8 j;

		for (j = 0; j < KUZ_BLOCK_SIZE; j++)
			a[j] ^= ctx->key[i][j];
		kuz_s(a);
		kuz_l(a);
	}
	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		a[i] ^= ctx->key[KUZ_ROUNDS - 1][i];

	memcpy(out, a, KUZ_BLOCK_SIZE);
}

static void kuz_decrypt_block(const struct kuz_ctx *ctx, u8 *out, const u8 *in)
{
	u8 a[KUZ_BLOCK_SIZE];
	int i;

	memcpy(a, in, KUZ_BLOCK_SIZE);
	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		a[i] ^= ctx->key[KUZ_ROUNDS - 1][i];

	for (i = KUZ_ROUNDS - 2; i >= 0; i--) {
		u8 j;

		kuz_l_inv(a);
		kuz_s_inv(a);
		for (j = 0; j < KUZ_BLOCK_SIZE; j++)
			a[j] ^= ctx->key[i][j];
	}

	memcpy(out, a, KUZ_BLOCK_SIZE);
}

static void kuz_f(u8 *a1, u8 *a0, const u8 *k)
{
	u8 t[KUZ_BLOCK_SIZE];
	int i;

	memcpy(t, a1, KUZ_BLOCK_SIZE);
	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		t[i] ^= k[i];
	kuz_s(t);
	kuz_l(t);
	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		t[i] ^= a0[i];
	memcpy(a0, a1, KUZ_BLOCK_SIZE);
	memcpy(a1, t, KUZ_BLOCK_SIZE);
}

static void kuz_key_schedule(const u8 *key, u8 K[KUZ_ROUNDS][KUZ_BLOCK_SIZE])
{
	u8 C[32][KUZ_BLOCK_SIZE];
	u8 a1[KUZ_BLOCK_SIZE], a0[KUZ_BLOCK_SIZE];
	int i, j;

	for (i = 0; i < 32; i++) {
		memset(C[i], 0, KUZ_BLOCK_SIZE);
		C[i][KUZ_BLOCK_SIZE - 1] = (u8)(i + 1);
		kuz_l(C[i]);
	}

	memcpy(K[0], key, KUZ_BLOCK_SIZE);
	memcpy(K[1], key + KUZ_BLOCK_SIZE, KUZ_BLOCK_SIZE);
	memcpy(a1, K[0], KUZ_BLOCK_SIZE);
	memcpy(a0, K[1], KUZ_BLOCK_SIZE);

	for (i = 0; i < 4; i++) {
		for (j = 0; j < 8; j++)
			kuz_f(a1, a0, C[8 * i + j]);
		memcpy(K[2 * i + 2], a1, KUZ_BLOCK_SIZE);
		memcpy(K[2 * i + 3], a0, KUZ_BLOCK_SIZE);
	}
}

/* ------------------------------------------------------------------ */
/* Helpers shared by the mode implementations                          */
/* ------------------------------------------------------------------ */

/* XOR src block with tweak into dst. */
static inline void kuz_xor128(u8 *dst, const u8 *a, const u8 *b)
{
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++)
		dst[i] = a[i] ^ b[i];
}

/*
 * XTS tweak update: multiply the tweak by x in GF(2^128) using the
 * polynomial x^128 + x^7 + x^2 + x + 1, little-endian byte order.
 */
static void kuz_xts_update_tweak(u8 *tweak)
{
	u8 carry = 0, next;
	int i;

	for (i = 0; i < KUZ_BLOCK_SIZE; i++) {
		next = tweak[i] >> 7;
		tweak[i] = (u8)((tweak[i] << 1) | carry);
		carry = next;
	}
	if (carry)
		tweak[0] ^= 0x87;
}

/* ------------------------------------------------------------------ */
/* ECB mode                                                            */
/* ------------------------------------------------------------------ */

static int kuz_ecb_setkey(struct crypto_skcipher *tfm, const u8 *key,
			  unsigned int keylen)
{
	struct kuz_ctx *ctx = crypto_skcipher_ctx(tfm);

	if (keylen != KUZ_KEY_SIZE)
		return -EINVAL;

	kuz_key_schedule(key, ctx->key);

	return 0;
}

static int kuz_ecb_crypt(struct skcipher_request *req, bool encrypt)
{
	struct crypto_skcipher *tfm = crypto_skcipher_reqtfm(req);
	const struct kuz_ctx *ctx = crypto_skcipher_ctx(tfm);
	struct skcipher_walk walk;
	int err;

	err = skcipher_walk_virt(&walk, req, false);
	if (err)
		return err;

	while (walk.nbytes >= KUZ_BLOCK_SIZE) {
		unsigned int nblocks = walk.nbytes / KUZ_BLOCK_SIZE;
		const u8 *src = walk.src.virt.addr;
		u8 *dst = walk.dst.virt.addr;
		unsigned int i;

		for (i = 0; i < nblocks; i++) {
			if (encrypt)
				kuz_encrypt_block(ctx, dst, src);
			else
				kuz_decrypt_block(ctx, dst, src);
			src += KUZ_BLOCK_SIZE;
			dst += KUZ_BLOCK_SIZE;
		}

		err = skcipher_walk_done(&walk, walk.nbytes % KUZ_BLOCK_SIZE);
		if (err)
			return err;
	}

	if (walk.nbytes)
		err = skcipher_walk_done(&walk, -EINVAL);

	return err;
}

static int kuz_ecb_encrypt(struct skcipher_request *req)
{
	return kuz_ecb_crypt(req, true);
}

static int kuz_ecb_decrypt(struct skcipher_request *req)
{
	return kuz_ecb_crypt(req, false);
}

/* ------------------------------------------------------------------ */
/* CBC mode                                                            */
/* ------------------------------------------------------------------ */

static int kuz_cbc_crypt(struct skcipher_request *req, bool encrypt)
{
	struct crypto_skcipher *tfm = crypto_skcipher_reqtfm(req);
	const struct kuz_ctx *ctx = crypto_skcipher_ctx(tfm);
	struct skcipher_walk walk;
	u8 iv[KUZ_BLOCK_SIZE];
	int err;

	if (req->cryptlen < KUZ_BLOCK_SIZE || req->cryptlen % KUZ_BLOCK_SIZE)
		return -EINVAL;

	memcpy(iv, req->iv, KUZ_BLOCK_SIZE);

	err = skcipher_walk_virt(&walk, req, false);
	if (err)
		return err;

	while (walk.nbytes >= KUZ_BLOCK_SIZE) {
		unsigned int nblocks = walk.nbytes / KUZ_BLOCK_SIZE;
		const u8 *src = walk.src.virt.addr;
		u8 *dst = walk.dst.virt.addr;
		u8 prev[KUZ_BLOCK_SIZE];
		unsigned int i;

		memcpy(prev, iv, KUZ_BLOCK_SIZE);

		if (encrypt) {
			for (i = 0; i < nblocks; i++) {
				u8 blk[KUZ_BLOCK_SIZE];

				kuz_xor128(blk, src, prev);
				kuz_encrypt_block(ctx, dst, blk);
				memcpy(prev, dst, KUZ_BLOCK_SIZE);
				src += KUZ_BLOCK_SIZE;
				dst += KUZ_BLOCK_SIZE;
			}
			memcpy(iv, prev, KUZ_BLOCK_SIZE);
		} else {
			u8 next[KUZ_BLOCK_SIZE];

			for (i = 0; i < nblocks; i++) {
				u8 blk[KUZ_BLOCK_SIZE];

				memcpy(next, src, KUZ_BLOCK_SIZE);
				kuz_decrypt_block(ctx, blk, src);
				kuz_xor128(dst, blk, prev);
				memcpy(prev, next, KUZ_BLOCK_SIZE);
				src += KUZ_BLOCK_SIZE;
				dst += KUZ_BLOCK_SIZE;
			}
			memcpy(iv, prev, KUZ_BLOCK_SIZE);
		}

		err = skcipher_walk_done(&walk, walk.nbytes % KUZ_BLOCK_SIZE);
		if (err)
			return err;
	}

	if (walk.nbytes)
		err = skcipher_walk_done(&walk, -EINVAL);

	return err;
}

static int kuz_cbc_encrypt(struct skcipher_request *req)
{
	return kuz_cbc_crypt(req, true);
}

static int kuz_cbc_decrypt(struct skcipher_request *req)
{
	return kuz_cbc_crypt(req, false);
}

/* ------------------------------------------------------------------ */
/* XTS mode                                                            */
/* ------------------------------------------------------------------ */

static int kuz_xts_setkey(struct crypto_skcipher *tfm, const u8 *key,
			  unsigned int keylen)
{
	struct kuz_xts_ctx *ctx = crypto_skcipher_ctx(tfm);

	if (keylen != 2 * KUZ_KEY_SIZE)
		return -EINVAL;

	kuz_key_schedule(key, ctx->k1.key);
	kuz_key_schedule(key + KUZ_KEY_SIZE, ctx->k2.key);

	return 0;
}

static int kuz_xts_crypt(struct skcipher_request *req, bool encrypt)
{
	struct crypto_skcipher *tfm = crypto_skcipher_reqtfm(req);
	const struct kuz_xts_ctx *ctx = crypto_skcipher_ctx(tfm);
	struct skcipher_walk walk;
	u8 tweak[KUZ_BLOCK_SIZE];
	int err;

	if (req->cryptlen < KUZ_BLOCK_SIZE)
		return -EINVAL;

	/* tweak = E_key2(iv) */
	kuz_encrypt_block(&ctx->k2, tweak, req->iv);

	err = skcipher_walk_virt(&walk, req, false);
	if (err)
		return err;

	while (walk.nbytes >= KUZ_BLOCK_SIZE) {
		unsigned int nblocks = walk.nbytes / KUZ_BLOCK_SIZE;
		const u8 *src = walk.src.virt.addr;
		u8 *dst = walk.dst.virt.addr;
		unsigned int i;

		for (i = 0; i < nblocks; i++) {
			u8 blk[KUZ_BLOCK_SIZE];

			kuz_xor128(blk, src, tweak);
			if (encrypt)
				kuz_encrypt_block(&ctx->k1, dst, blk);
			else
				kuz_decrypt_block(&ctx->k1, dst, blk);
			kuz_xor128(dst, dst, tweak);
			kuz_xts_update_tweak(tweak);
			src += KUZ_BLOCK_SIZE;
			dst += KUZ_BLOCK_SIZE;
		}

		err = skcipher_walk_done(&walk, walk.nbytes % KUZ_BLOCK_SIZE);
		if (err)
			return err;
	}

	/* XTS with ciphertext stealing is not supported here: whole blocks only */
	if (walk.nbytes)
		err = skcipher_walk_done(&walk, -EINVAL);

	return err;
}

static int kuz_xts_encrypt(struct skcipher_request *req)
{
	return kuz_xts_crypt(req, true);
}

static int kuz_xts_decrypt(struct skcipher_request *req)
{
	return kuz_xts_crypt(req, false);
}

/* ------------------------------------------------------------------ */
/* Algorithm registration                                              */
/* ------------------------------------------------------------------ */

static struct skcipher_alg kuz_algs[] = {
	{
		.base.cra_name		= "kuznyechik",
		.base.cra_driver_name	= "kuznyechik-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= KUZ_KEY_SIZE,
		.max_keysize		= KUZ_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_ecb_setkey,
		.encrypt		= kuz_ecb_encrypt,
		.decrypt		= kuz_ecb_decrypt,
	}, {
		.base.cra_name		= "ecb(kuznyechik)",
		.base.cra_driver_name	= "ecb-kuznyechik-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= KUZ_KEY_SIZE,
		.max_keysize		= KUZ_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_ecb_setkey,
		.encrypt		= kuz_ecb_encrypt,
		.decrypt		= kuz_ecb_decrypt,
	}, {
		.base.cra_name		= "cbc(kuznyechik)",
		.base.cra_driver_name	= "cbc-kuznyechik-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= KUZ_KEY_SIZE,
		.max_keysize		= KUZ_KEY_SIZE,
		.ivsize			= KUZ_BLOCK_SIZE,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_ecb_setkey,
		.encrypt		= kuz_cbc_encrypt,
		.decrypt		= kuz_cbc_decrypt,
	}, {
		.base.cra_name		= "xts(kuznyechik)",
		.base.cra_driver_name	= "xts-kuznyechik-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_xts_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= 2 * KUZ_KEY_SIZE,
		.max_keysize		= 2 * KUZ_KEY_SIZE,
		.ivsize			= KUZ_BLOCK_SIZE,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_xts_setkey,
		.encrypt		= kuz_xts_encrypt,
		.decrypt		= kuz_xts_decrypt,
	}, {
		/*
		 * Dash-separated aliases.  cryptsetup probes cipher
		 * availability under the "cipher-mode" name (for example
		 * "kuznyechik-xts") before calling dm-crypt, which itself
		 * builds "xts(kuznyechik)".  Registering both spellings
		 * makes the userspace probe succeed.
		 */
		.base.cra_name		= "kuznyechik-ecb",
		.base.cra_driver_name	= "kuznyechik-ecb-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= KUZ_KEY_SIZE,
		.max_keysize		= KUZ_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_ecb_setkey,
		.encrypt		= kuz_ecb_encrypt,
		.decrypt		= kuz_ecb_decrypt,
	}, {
		.base.cra_name		= "kuznyechik-cbc",
		.base.cra_driver_name	= "kuznyechik-cbc-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= KUZ_KEY_SIZE,
		.max_keysize		= KUZ_KEY_SIZE,
		.ivsize			= KUZ_BLOCK_SIZE,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_ecb_setkey,
		.encrypt		= kuz_cbc_encrypt,
		.decrypt		= kuz_cbc_decrypt,
	}, {
		.base.cra_name		= "kuznyechik-xts",
		.base.cra_driver_name	= "kuznyechik-xts-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= KUZ_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct kuz_xts_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= 2 * KUZ_KEY_SIZE,
		.max_keysize		= 2 * KUZ_KEY_SIZE,
		.ivsize			= KUZ_BLOCK_SIZE,
		.chunksize		= KUZ_BLOCK_SIZE,
		.setkey			= kuz_xts_setkey,
		.encrypt		= kuz_xts_encrypt,
		.decrypt		= kuz_xts_decrypt,
	},
};

static int __init kuz_init(void)
{
	int ret;

	ret = kuz_build_tables();
	if (ret)
		return ret;

	ret = crypto_register_skciphers(kuz_algs, ARRAY_SIZE(kuz_algs));
	if (ret) {
		kvfree(kuz_tab);
		kvfree(kuz_tab_inv);
		return ret;
	}

	return 0;
}

static void __exit kuz_fini(void)
{
	crypto_unregister_skciphers(kuz_algs, ARRAY_SIZE(kuz_algs));
	kvfree(kuz_tab);
	kvfree(kuz_tab_inv);
}

subsys_initcall(kuz_init);
module_exit(kuz_fini);

MODULE_DESCRIPTION("Kuznyechik (GOST 34.12-2018) Cipher Algorithm");
MODULE_LICENSE("GPL");
MODULE_ALIAS_CRYPTO("kuznyechik");
MODULE_ALIAS_CRYPTO("kuznyechik-generic");
MODULE_ALIAS_CRYPTO("ecb(kuznyechik)");
MODULE_ALIAS_CRYPTO("cbc(kuznyechik)");
MODULE_ALIAS_CRYPTO("xts(kuznyechik)");
MODULE_ALIAS_CRYPTO("kuznyechik-ecb");
MODULE_ALIAS_CRYPTO("kuznyechik-cbc");
MODULE_ALIAS_CRYPTO("kuznyechik-xts");
