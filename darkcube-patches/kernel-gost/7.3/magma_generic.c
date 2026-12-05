/*
 * Magma block cipher (GOST 34.12-2018) for the Linux Kernel CryptoAPI.
 *
 * Magma is the 64-bit block cipher standardized by GOST 34.12-2018
 * "Information technology. Cryptographic data security. Block ciphers".
 * Algorithmically it is GOST 28147-89 with a fixed S-box set
 * (id-tc26-gost-28147-param-Z) and big-endian key/data parsing.
 *
 * Registers these skcipher algorithms:
 *   "magma"          - raw block cipher
 *   "ecb(magma)"     - ECB mode
 *   "cbc(magma)"     - CBC mode
 *   "magma-ecb"      - dash aliases used by cryptsetup/dm-crypt
 *   "magma-cbc"
 *
 * XTS is intentionally not provided: the XTS mode requires a 128-bit block
 * cipher, and Magma has a 64-bit block.
 *
 * Verified against the test vectors of RFC 8891
 * "GOST 34.12-2018: Block Cipher Magma":
 *   A.1 t(fdb97531)              = 2a196f34
 *   A.2 g[87654321](fedcba98)    = fdcbc20c
 *   A.4 E(key, fedcba9876543210) = 4ee901e5c2d8ca3d
 *   A.5 D(key, 4ee901e5c2d8ca3d) = fedcba9876543210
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
#include <linux/unaligned.h>

#define MAGMA_BLOCK_SIZE	8
#define MAGMA_KEY_SIZE		32
#define MAGMA_ROUNDS		32

/*
 * Nonlinear bijection Pi_0..Pi_7 of GOST 34.12-2018 (RFC 8891, 4.1).
 * Row i is Pi'_i: substitution applied to the i-th 4-bit sub-block.
 */
static const u8 magma_pi[8][16] = {
	{ 12, 4, 6, 2, 10, 5, 11, 9, 14, 8, 13, 7, 0, 3, 15, 1 },
	{ 6, 8, 2, 3, 9, 10, 5, 12, 1, 14, 4, 7, 11, 13, 0, 15 },
	{ 11, 3, 5, 8, 2, 15, 10, 13, 14, 1, 7, 4, 12, 9, 6, 0 },
	{ 12, 8, 2, 1, 13, 4, 15, 6, 7, 0, 10, 5, 3, 14, 9, 11 },
	{ 7, 15, 5, 10, 8, 1, 6, 13, 0, 9, 3, 14, 11, 4, 2, 12 },
	{ 5, 13, 15, 6, 9, 2, 12, 10, 11, 7, 8, 1, 4, 3, 14, 0 },
	{ 8, 14, 2, 5, 6, 9, 1, 12, 15, 4, 11, 0, 13, 10, 3, 7 },
	{ 1, 7, 14, 13, 0, 5, 8, 3, 4, 15, 10, 6, 9, 12, 11, 2 },
};

struct magma_ctx {
	u32 key[8];
};

/* t: substitution Pi_7||...||Pi_0 over the eight 4-bit sub-blocks. */
static u32 magma_t(u32 a)
{
	u32 r = 0;
	unsigned int i;

	for (i = 0; i < 8; i++)
		r |= (u32)magma_pi[i][(a >> (4 * i)) & 0xf] << (4 * i);

	return r;
}

/* g[k](a) = (t(a [+] k)) <<< 11 */
static u32 magma_g(u32 a, u32 k)
{
	u32 r = magma_t(a + k);

	return (r << 11) | (r >> 21);
}

/* Single-block operations on the raw byte buffers. */
static void magma_encrypt_block(const struct magma_ctx *mctx,
				u8 *out, const u8 *in)
{
	u32 a1, a0, tmp;
	unsigned int i;

	a1 = get_unaligned_be32(in);
	a0 = get_unaligned_be32(in + 4);

	for (i = 0; i < MAGMA_ROUNDS; i++) {
		u32 k = (i < 24) ? (i % 8) : (7 - (i - 24));

		tmp = magma_g(a0, mctx->key[k]) ^ a1;
		a1 = a0;
		a0 = tmp;
	}

	put_unaligned_be32(a0, out);
	put_unaligned_be32(a1, out + 4);
}

static void magma_decrypt_block(const struct magma_ctx *mctx,
				u8 *out, const u8 *in)
{
	u32 a1, a0, tmp;
	unsigned int i;

	a1 = get_unaligned_be32(in);
	a0 = get_unaligned_be32(in + 4);

	for (i = 0; i < MAGMA_ROUNDS; i++) {
		u32 k = (i < 8) ? i : (7 - ((i - 8) % 8));

		tmp = magma_g(a0, mctx->key[k]) ^ a1;
		a1 = a0;
		a0 = tmp;
	}

	put_unaligned_be32(a0, out);
	put_unaligned_be32(a1, out + 4);
}

static int magma_setkey(struct crypto_skcipher *tfm, const u8 *key,
			unsigned int keylen)
{
	struct magma_ctx *mctx = crypto_skcipher_ctx(tfm);
	unsigned int i;

	if (keylen != MAGMA_KEY_SIZE)
		return -EINVAL;

	for (i = 0; i < 8; i++)
		mctx->key[i] = get_unaligned_be32(key + 4 * i);

	return 0;
}

/* --------------------------------------------------------------- */
/* ECB                                                              */
/* --------------------------------------------------------------- */

static int magma_ecb_crypt(struct skcipher_request *req, bool encrypt)
{
	struct crypto_skcipher *tfm = crypto_skcipher_reqtfm(req);
	const struct magma_ctx *mctx = crypto_skcipher_ctx(tfm);
	struct skcipher_walk walk;
	int err;

	err = skcipher_walk_virt(&walk, req, false);
	if (err)
		return err;

	while (walk.nbytes >= MAGMA_BLOCK_SIZE) {
		unsigned int nblocks = walk.nbytes / MAGMA_BLOCK_SIZE;
		const u8 *src = walk.src.virt.addr;
		u8 *dst = walk.dst.virt.addr;
		unsigned int i;

		for (i = 0; i < nblocks; i++) {
			if (encrypt)
				magma_encrypt_block(mctx, dst, src);
			else
				magma_decrypt_block(mctx, dst, src);
			src += MAGMA_BLOCK_SIZE;
			dst += MAGMA_BLOCK_SIZE;
		}

		err = skcipher_walk_done(&walk,
					 walk.nbytes % MAGMA_BLOCK_SIZE);
		if (err)
			return err;
	}

	if (walk.nbytes)
		err = skcipher_walk_done(&walk, -EINVAL);

	return err;
}

static int magma_ecb_encrypt(struct skcipher_request *req)
{
	return magma_ecb_crypt(req, true);
}

static int magma_ecb_decrypt(struct skcipher_request *req)
{
	return magma_ecb_crypt(req, false);
}

/* --------------------------------------------------------------- */
/* CBC                                                              */
/* --------------------------------------------------------------- */

static int magma_cbc_crypt(struct skcipher_request *req, bool encrypt)
{
	struct crypto_skcipher *tfm = crypto_skcipher_reqtfm(req);
	const struct magma_ctx *mctx = crypto_skcipher_ctx(tfm);
	struct skcipher_walk walk;
	u8 iv[MAGMA_BLOCK_SIZE];
	int err;

	if (req->cryptlen < MAGMA_BLOCK_SIZE ||
	    req->cryptlen % MAGMA_BLOCK_SIZE)
		return -EINVAL;

	memcpy(iv, req->iv, MAGMA_BLOCK_SIZE);

	err = skcipher_walk_virt(&walk, req, false);
	if (err)
		return err;

	while (walk.nbytes >= MAGMA_BLOCK_SIZE) {
		unsigned int nblocks = walk.nbytes / MAGMA_BLOCK_SIZE;
		const u8 *src = walk.src.virt.addr;
		u8 *dst = walk.dst.virt.addr;
		u8 prev[MAGMA_BLOCK_SIZE];
		unsigned int i;

		memcpy(prev, iv, MAGMA_BLOCK_SIZE);

		if (encrypt) {
			for (i = 0; i < nblocks; i++) {
				u8 blk[MAGMA_BLOCK_SIZE];
				unsigned int j;

				for (j = 0; j < MAGMA_BLOCK_SIZE; j++)
					blk[j] = src[j] ^ prev[j];
				magma_encrypt_block(mctx, dst, blk);
				memcpy(prev, dst, MAGMA_BLOCK_SIZE);
				src += MAGMA_BLOCK_SIZE;
				dst += MAGMA_BLOCK_SIZE;
			}
			memcpy(iv, prev, MAGMA_BLOCK_SIZE);
		} else {
			u8 next[MAGMA_BLOCK_SIZE];

			for (i = 0; i < nblocks; i++) {
				u8 blk[MAGMA_BLOCK_SIZE];
				unsigned int j;

				memcpy(next, src, MAGMA_BLOCK_SIZE);
				magma_decrypt_block(mctx, blk, src);
				for (j = 0; j < MAGMA_BLOCK_SIZE; j++)
					dst[j] = blk[j] ^ prev[j];
				memcpy(prev, next, MAGMA_BLOCK_SIZE);
				src += MAGMA_BLOCK_SIZE;
				dst += MAGMA_BLOCK_SIZE;
			}
			memcpy(iv, prev, MAGMA_BLOCK_SIZE);
		}

		err = skcipher_walk_done(&walk,
					 walk.nbytes % MAGMA_BLOCK_SIZE);
		if (err)
			return err;
	}

	if (walk.nbytes)
		err = skcipher_walk_done(&walk, -EINVAL);

	return err;
}

static int magma_cbc_encrypt(struct skcipher_request *req)
{
	return magma_cbc_crypt(req, true);
}

static int magma_cbc_decrypt(struct skcipher_request *req)
{
	return magma_cbc_crypt(req, false);
}

/* --------------------------------------------------------------- */
/* Registration                                                     */
/* --------------------------------------------------------------- */

static struct skcipher_alg magma_algs[] = {
	{
		.base.cra_name		= "magma",
		.base.cra_driver_name	= "magma-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= MAGMA_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct magma_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= MAGMA_KEY_SIZE,
		.max_keysize		= MAGMA_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= MAGMA_BLOCK_SIZE,
		.setkey			= magma_setkey,
		.encrypt		= magma_ecb_encrypt,
		.decrypt		= magma_ecb_decrypt,
	}, {
		.base.cra_name		= "ecb(magma)",
		.base.cra_driver_name	= "ecb-magma-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= MAGMA_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct magma_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= MAGMA_KEY_SIZE,
		.max_keysize		= MAGMA_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= MAGMA_BLOCK_SIZE,
		.setkey			= magma_setkey,
		.encrypt		= magma_ecb_encrypt,
		.decrypt		= magma_ecb_decrypt,
	}, {
		.base.cra_name		= "cbc(magma)",
		.base.cra_driver_name	= "cbc-magma-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= MAGMA_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct magma_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= MAGMA_KEY_SIZE,
		.max_keysize		= MAGMA_KEY_SIZE,
		.ivsize			= MAGMA_BLOCK_SIZE,
		.chunksize		= MAGMA_BLOCK_SIZE,
		.setkey			= magma_setkey,
		.encrypt		= magma_cbc_encrypt,
		.decrypt		= magma_cbc_decrypt,
	}, {
		/* dash-separated alias probed by cryptsetup */
		.base.cra_name		= "magma-ecb",
		.base.cra_driver_name	= "magma-ecb-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= MAGMA_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct magma_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= MAGMA_KEY_SIZE,
		.max_keysize		= MAGMA_KEY_SIZE,
		.ivsize			= 0,
		.chunksize		= MAGMA_BLOCK_SIZE,
		.setkey			= magma_setkey,
		.encrypt		= magma_ecb_encrypt,
		.decrypt		= magma_ecb_decrypt,
	}, {
		.base.cra_name		= "magma-cbc",
		.base.cra_driver_name	= "magma-cbc-generic",
		.base.cra_priority	= 200,
		.base.cra_blocksize	= MAGMA_BLOCK_SIZE,
		.base.cra_ctxsize	= sizeof(struct magma_ctx),
		.base.cra_module	= THIS_MODULE,

		.min_keysize		= MAGMA_KEY_SIZE,
		.max_keysize		= MAGMA_KEY_SIZE,
		.ivsize			= MAGMA_BLOCK_SIZE,
		.chunksize		= MAGMA_BLOCK_SIZE,
		.setkey			= magma_setkey,
		.encrypt		= magma_cbc_encrypt,
		.decrypt		= magma_cbc_decrypt,
	},
};

static int __init magma_init(void)
{
	return crypto_register_skciphers(magma_algs, ARRAY_SIZE(magma_algs));
}

static void __exit magma_fini(void)
{
	crypto_unregister_skciphers(magma_algs, ARRAY_SIZE(magma_algs));
}

subsys_initcall(magma_init);
module_exit(magma_fini);

MODULE_DESCRIPTION("Magma (GOST 34.12-2018) Cipher Algorithm");
MODULE_LICENSE("GPL");
MODULE_ALIAS_CRYPTO("magma");
MODULE_ALIAS_CRYPTO("magma-generic");
MODULE_ALIAS_CRYPTO("ecb(magma)");
MODULE_ALIAS_CRYPTO("cbc(magma)");
MODULE_ALIAS_CRYPTO("magma-ecb");
MODULE_ALIAS_CRYPTO("magma-cbc");
