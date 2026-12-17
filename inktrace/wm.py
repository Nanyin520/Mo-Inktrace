# -*- coding: utf-8 -*-
"""Mo-Inktrace watermark engine (pure numpy + Pillow).

Embeds a 7-character code (56 bits) in the luminance channel as the sign of a
DCT coefficient pair per 8x8 block (coefficients (2,1) and (1,2)).
* Scale / screenshot tolerant: only the *sign* of the difference matters, and
  low-frequency coefficients survive down/up-sampling.
* Crop tolerant: the decoder weights blocks individually, so any rectangular
  part of the image can be decoded on its own (erasure-aware).
No OpenCV / blind_watermark dependency.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Optional

import numpy as np
from PIL import Image

N = 8
ENGINE = "v2"
PAYLOAD_CHARS = 7
PAYLOAD_BITS = PAYLOAD_CHARS * 8          # 56
DELTA = 18.0                              # enforced |diff| margin in DCT domain
CAP = 100.0                               # skip blocks whose natural diff is huge
DECODE_LO = 2.0
DECODE_HI = CAP * 0.85


@lru_cache(maxsize=2)
def _dct_mat(n: int) -> np.ndarray:
    d = np.sqrt(2.0 / n) * np.cos(np.pi * (np.arange(n) + 0.5)[None, :] * np.arange(n)[:, None] / n)
    d[0, :] /= np.sqrt(2.0)
    return d


def _perm(pwd: int) -> np.ndarray:
    return np.random.RandomState(int(pwd) & 0x7FFFFFFF).permutation(PAYLOAD_BITS)


def code_to_bits(code: str) -> np.ndarray:
    compact = code.replace("-", "").upper()
    data = compact.encode("ascii")
    if len(data) != PAYLOAD_CHARS:
        raise ValueError("payload must be 7 ASCII chars: %r" % code)
    return np.array([int(b) for b in "".join(format(c, "08b") for c in data)], dtype=np.int8)


def bits_to_compact(bits: np.ndarray) -> Optional[str]:
    try:
        s = "".join(str(int(x)) for x in bits)
        raw = bytes(int(s[i:i + 8], 2) for i in range(0, PAYLOAD_BITS, 8))
        txt = raw.decode("ascii")
        return txt if len(txt) == PAYLOAD_CHARS else None
    except Exception:
        return None


def _to_ycbcr(img: Image.Image) -> np.ndarray:
    if img.mode != "RGB":
        img = img.convert("RGB")
    return np.asarray(img.convert("YCbCr"), dtype=np.float64)


def _from_ycbcr(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "YCbCr").convert("RGB")


def embed(img: Image.Image, code: str, pwd: int) -> Image.Image:
    """Return a new RGB image carrying the watermark of `code`."""
    bits = code_to_bits(code)
    perm = _perm(pwd)
    enc = bits[perm]
    arr = _to_ycbcr(img).copy()
    y = arr[:, :, 0]
    h, w = y.shape
    bh, bw = h // N, w // N
    if bh * bw < PAYLOAD_BITS:
        raise ValueError("image too small to embed: %dx%d" % (w, h))
    d = _dct_mat(N)
    blocks = y[:bh * N, :bw * N].reshape(bh, N, bw, N).transpose(0, 2, 1, 3).reshape(-1, N, N)
    coef = np.einsum("ij,njk,lk->nil", d, blocks, d)
    a = coef[:, 2, 1].copy()
    b = coef[:, 1, 2].copy()
    diff = a - b
    want_sign = np.where(enc[np.arange(bh * bw) % PAYLOAD_BITS] > 0, 1.0, -1.0)
    skip = np.abs(diff) > CAP
    need = (diff * want_sign < DELTA) & (~skip)
    t = np.where(need, (want_sign * DELTA - diff) / 2.0, 0.0)
    coef[:, 2, 1] = a + t
    coef[:, 1, 2] = b - t
    rec = np.einsum("ij,njk,kl->nil", d.T, coef, d)
    y2 = y.copy()
    y2[:bh * N, :bw * N] = rec.reshape(bh, bw, N, N).transpose(0, 2, 1, 3).reshape(bh * N, bw * N)
    arr[:, :, 0] = np.clip(y2, 0.0, 255.0)
    return _from_ycbcr(arr)


def _block_diffs(img: Image.Image) -> np.ndarray:
    arr = _to_ycbcr(img)
    y = arr[:, :, 0]
    h, w = y.shape
    bh, bw = h // N, w // N
    blocks = y[:bh * N, :bw * N].reshape(bh, N, bw, N).transpose(0, 2, 1, 3)
    d = _dct_mat(N)
    coef = np.einsum("ij,nbjk,lk->nbil", d, blocks, d)
    return coef[:, :, 2, 1] - coef[:, :, 1, 2]


def block_diffs(img: Image.Image) -> np.ndarray:
    """Public helper: per-8x8-block signed coefficient differences."""
    return _block_diffs(img)


def extract(img: Image.Image, pwd: int, region: Optional[tuple] = None):
    """Decode watermark. region=(x0,y0,x1,y1) limits decoding to blocks fully
    inside that rectangle (for partial screenshots). Returns (compact_code, score):
    score is the mean absolute per-bit median margin (~5+ is good)."""
    return decode_diffs(_block_diffs(img), pwd, region=region)


def decode_raw(diff: np.ndarray, region: Optional[tuple] = None):
    """Decide the 56 raw (pre-permutation) payload bits from a block-difference
    grid.  Depends only on the image grid, not on the password — the caller can
    reuse the same `enc` for every ledger record, which keeps tracing O(1) in
    image processing even with thousands of records."""
    bh, bw = diff.shape
    bi, bj = np.mgrid[0:bh, 0:bw]
    ok = (np.abs(diff) >= DECODE_LO) & (np.abs(diff) <= DECODE_HI)
    if region is not None:
        x0, y0, x1, y1 = [int(round(v)) for v in region]
        ok &= (bi * N >= y0) & ((bi + 1) * N <= y1) & (bj * N >= x0) & ((bj + 1) * N <= x1)
    idx = (bi * bw + bj) % PAYLOAD_BITS
    ii = idx[ok].ravel()
    dd = diff[ok].ravel()
    enc = np.zeros(PAYLOAD_BITS, dtype=np.int8)
    margins = np.zeros(PAYLOAD_BITS, dtype=np.float64)
    present = np.zeros(PAYLOAD_BITS, dtype=bool)
    order = np.argsort(ii, kind="stable")
    ii_s = ii[order]
    dd_s = dd[order]
    bounds = np.searchsorted(ii_s, np.arange(PAYLOAD_BITS + 1))
    for bit in range(PAYLOAD_BITS):
        vals = dd_s[bounds[bit]:bounds[bit + 1]]
        if vals.size == 0:
            continue
        present[bit] = True
        med = float(np.median(vals))
        if med == 0.0:
            med = float(vals.mean())
        enc[bit] = 1 if med > 0 else 0
        margins[bit] = abs(med)
    if not present.all():
        return None, 0.0
    return enc, float(margins.mean())


def code_from_bits(enc: np.ndarray, pwd: int) -> Optional[str]:
    perm = _perm(pwd)
    bits = np.zeros(PAYLOAD_BITS, dtype=np.int8)
    bits[perm] = enc
    return bits_to_compact(bits)


def decode_diffs(diff: np.ndarray, pwd: int, region: Optional[tuple] = None):
    """Decode a precomputed block-difference grid (see _block_diffs).

    Each payload bit is decided by the median of the signed differences of the
    blocks carrying it.  A median (rather than a mean) means local damage —
    brush strokes, mosaic patches, stickers — only erases those blocks and
    cannot outvote the surviving clean blocks, tolerating up to half the frame
    being painted over."""
    enc, score = decode_raw(diff, region=region)
    if enc is None:
        return None, 0.0
    return code_from_bits(enc, pwd), score


ORIENT_NAMES = ("rot90", "rot180", "rot270", "mirror-h", "mirror-v", "transpose", "transverse")


def orientation_variants(img: Image.Image):
    """Yield (name, image) for the 7 non-identity dihedral transforms.
    Undoing a 90/180/270 rotation or a mirror is pixel-exact, so the 8x8
    watermark grid lines up again with no resampling."""
    T = Image.Transpose
    ops = (
        ("rot90", T.ROTATE_90), ("rot180", T.ROTATE_180), ("rot270", T.ROTATE_270),
        ("mirror-h", T.FLIP_LEFT_RIGHT), ("mirror-v", T.FLIP_TOP_BOTTOM),
        ("transpose", T.TRANSPOSE), ("transverse", T.TRANSVERSE),
    )
    for name, op in ops:
        yield name, img.transpose(op)


def preview_diff(before: Image.Image, after: Image.Image) -> float:
    a = np.asarray(before.convert("RGB"), dtype=np.float32)
    b = np.asarray(after.convert("RGB"), dtype=np.float32)
    return float(np.abs(a - b).mean())