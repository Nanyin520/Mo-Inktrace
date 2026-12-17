# -*- coding: utf-8 -*-
"""Inktrace 墨隐 — core: embed, trace, ledger, evidence."""
from __future__ import annotations

import base64
import ctypes
import datetime as dt
import hashlib
import hmac
import io
import json
import os
import random
import re
import shutil
import sqlite3
import sys
import tempfile
import uuid
from dataclasses import dataclass
from typing import Optional

import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont

from . import wm, locate

APP_NAME = "Mo-Inktrace"
APP_CN = "墨隐"
VERSION = "0.1.0"

ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # no 0/O/1/I/L
CODE_RE = re.compile(r"^[2-9A-HJ-NP-Z]{4}-[2-9A-HJ-NP-Z]{3}$")

JPEG_QUALITY_LADDER = [95, 93, 90, 88, 85]
JPEG_HARD_MIN = 85


# --------------------------------------------------------------------------
# Paths / settings
# --------------------------------------------------------------------------
def data_dir() -> str:
    override = os.environ.get("INKTRACE_DATA_DIR")
    if override:
        os.makedirs(override, exist_ok=True)
        return override
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "Inktrace")
    os.makedirs(d, exist_ok=True)
    return d


def ledger_path() -> str:
    return os.path.join(data_dir(), "ledger.db")


# --------------------------------------------------------------------------
# Windows DPAPI (bound to current Windows user)
# --------------------------------------------------------------------------
class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi(protect: bool, data: bytes) -> bytes:
    if os.name != "nt":
        return b"RAW:" + data
    try:
        crypt32 = ctypes.windll.crypt32
        kernel32 = ctypes.windll.kernel32
        blob_in = _DATA_BLOB(len(data), ctypes.cast(ctypes.create_string_buffer(data, len(data)),
                                                   ctypes.POINTER(ctypes.c_char)))
        blob_out = _DATA_BLOB()
        fn = crypt32.CryptProtectData if protect else crypt32.CryptUnprotectData
        if not fn(ctypes.byref(blob_in), None, None, None, None, 0x01, ctypes.byref(blob_out)):
            raise OSError("DPAPI call failed")
        try:
            return ctypes.string_at(blob_out.pbData, blob_out.cbData)
        finally:
            kernel32.LocalFree(blob_out.pbData)
    except Exception:
        # Non-Windows or DPAPI unavailable: never silently store plaintext without a marker
        return (b"PLAIN:" if protect else b"") + data if not protect else b"PLAIN:" + data


def _read_secret(name: str) -> Optional[bytes]:
    p = os.path.join(data_dir(), name)
    if not os.path.exists(p):
        return None
    raw = open(p, "rb").read()
    if raw.startswith(b"PLAIN:"):
        return raw[6:]
    if raw.startswith(b"RAW:"):
        return raw[4:]
    try:
        un = _dpapi(False, raw)
        return un
    except Exception:
        return None


def _write_secret(name: str, data: bytes) -> None:
    p = os.path.join(data_dir(), name)
    enc = _dpapi(True, data)
    with open(p, "wb") as f:
        f.write(enc)
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass


def master_key() -> bytes:
    k = _read_secret("master.key")
    if k:
        return k
    k = os.urandom(32)
    _write_secret("master.key", k)
    return k


def _ed25519():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    raw = _read_secret("signing.key")
    if raw and len(raw) == 32:
        return Ed25519PrivateKey.from_private_bytes(raw)
    sk = Ed25519PrivateKey.generate()
    from cryptography.hazmat.primitives import serialization
    raw = sk.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                           serialization.NoEncryption())
    _write_secret("signing.key", raw)
    return sk


def public_key_hex() -> str:
    from cryptography.hazmat.primitives import serialization
    pub = _ed25519().public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return pub.hex()


def sign_hex(data: bytes) -> str:
    return _ed25519().sign(data).hex()


def verify_sig(pub_hex: str, sig_hex: str, data: bytes) -> bool:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex))
        pub.verify(bytes.fromhex(sig_hex), data)
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------
# Code generation
# --------------------------------------------------------------------------
def _check_char(body: str) -> str:
    h = hashlib.sha256(body.encode()).digest()
    return ALPHABET[h[0] % len(ALPHABET)]


def generate_code(rng: Optional[random.Random] = None) -> str:
    r = rng or random.SystemRandom()
    body = "".join(r.choice(ALPHABET) for _ in range(6))
    code = "%s-%s" % (body[:4], body[4:] + _check_char(body))
    return code


def is_valid_code(code: str) -> bool:
    if not code or not CODE_RE.match(code):
        return False
    body = code.replace("-", "")
    if len(body) != 7 or any(c not in ALPHABET for c in body):
        return False
    return _check_char(body[:6]) == body[6]


def derive_password(code: str) -> int:
    digest = hmac.new(master_key(), ("wm:" + code).encode(), hashlib.sha256).digest()
    return int.from_bytes(digest[:4], "big") % (2 ** 31 - 1)


# --------------------------------------------------------------------------
# Hashing / perceptual hash
# --------------------------------------------------------------------------
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def phash_file(path: str) -> str:
    try:
        img = Image.open(path).convert("L").resize((32, 32), Image.LANCZOS)
        arr = np.asarray(img, dtype=np.float64)
        d = wm._dct_mat(32)
        dct = (d @ arr @ d.T)[:8, :8].flatten()
        med = np.median(dct[1:])
        bits = "".join("1" if v > med else "0" for v in dct)
        return "%016x" % int(bits, 2)
    except Exception:
        return ""


def hamming_hex(a: str, b: str) -> int:
    try:
        return bin(int(a, 16) ^ int(b, 16)).count("1")
    except Exception:
        return 64


# --------------------------------------------------------------------------
# blind_watermark wrapper
# --------------------------------------------------------------------------
def _match(got: Optional[str], code: str) -> int:
    """Return 0 for exact match, 1-2 for a few extraction errors, -1 otherwise.
    The payload embedded is the compact code without dashes (7 chars)."""
    if not got:
        return -1
    g = str(got).strip().upper()
    target = code.replace("-", "").upper()
    if g == target:
        return 0
    if len(g) == len(target):
        d = sum(1 for a, b in zip(g, target) if a != b)
        if d <= 2:
            return d
    return -1


def _extract_code(img: Image.Image, pwd: int, region=None) -> Optional[str]:
    got, _score = wm.extract(img, pwd, region=region)
    return got


_ORIENT_LABELS = {
    "zh": {"rot90": "旋转 90°", "rot180": "旋转 180°", "rot270": "旋转 270°",
           "mirror-h": "左右镜像", "mirror-v": "上下镜像",
           "transpose": "主对角翻转", "transverse": "副对角翻转"},
    "en": {"rot90": "rotated 90°", "rot180": "rotated 180°", "rot270": "rotated 270°",
           "mirror-h": "mirrored left-right", "mirror-v": "mirrored top-bottom",
           "transpose": "transposed", "transverse": "anti-transposed"},
}


def format_method(method: str, lang: str = "zh") -> str:
    """Human-readable, bilingual description of how a watermark was recovered.
    `locate:` scores are normalised cross-correlation values shown as %."""
    m = method or ""
    if m == "direct":
        return "原样直接提取" if lang == "zh" else "Extracted as-is"
    if m == "resize":
        return "按原始尺寸缩放还原后提取" if lang == "zh" else "Restored to original size, then extracted"
    if m.startswith("orient:"):
        detail = m.split(":", 1)[1]
        label = _ORIENT_LABELS.get(lang, _ORIENT_LABELS["zh"]).get(detail, detail)
        if lang == "zh":
            return "旋转 / 镜像校正后提取（%s）" % label
        return "Extracted after rotation / mirror correction (%s)" % label
    if m.startswith("locate:"):
        parts = m.split(":")
        raw = parts[-1] if parts else ""
        try:
            pct = "%.1f%%" % (float(raw) * 100.0)
        except Exception:
            pct = raw
        if lang == "zh":
            return "多尺度定位截图区域 + 局部按块提取（定位相似度 %s）" % pct
        return "Multi-scale screenshot registration + partial block decoding (location similarity %s)" % pct
    return m


# --------------------------------------------------------------------------
# SQLite ledger
# --------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    recipient TEXT DEFAULT '',
    channel TEXT DEFAULT '',
    note TEXT DEFAULT '',
    source_path TEXT, source_sha256 TEXT, source_size INTEGER, source_phash TEXT,
    width INTEGER, height INTEGER,
    output_path TEXT, output_sha256 TEXT, output_size INTEGER, output_format TEXT,
    wm_bit_len INTEGER, pwd TEXT,
    created_at TEXT,
    prev_hash TEXT, record_hash TEXT, sig TEXT,
    engine TEXT DEFAULT 'legacy',
    archived INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS trace_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time TEXT, suspect_path TEXT, suspect_sha256 TEXT,
    hit_code TEXT, method TEXT
);
"""


def db() -> sqlite3.Connection:
    con = sqlite3.connect(ledger_path())
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    cols = [r[1] for r in con.execute("PRAGMA table_info(records)")]
    if "engine" not in cols:
        con.execute("ALTER TABLE records ADD COLUMN engine TEXT DEFAULT 'legacy'")
        con.commit()
    if "archived" not in cols:
        con.execute("ALTER TABLE records ADD COLUMN archived INTEGER DEFAULT 0")
        con.commit()
    return con


def _canon(rec: dict) -> bytes:
    # `archived` is local UI state, never part of the signed record, so hiding
    # a record does not change its hash or break the chain.
    payload = {k: rec[k] for k in sorted(rec.keys())
               if k not in ("id", "record_hash", "sig", "archived")}
    if payload.get("engine", "legacy") == "legacy":
        payload.pop("engine", None)  # old records were hashed before this column existed
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def add_record(rec: dict) -> dict:
    con = db()
    row = con.execute("SELECT record_hash FROM records ORDER BY id DESC LIMIT 1").fetchone()
    prev = row["record_hash"] if row else "GENESIS"
    rec = dict(rec)
    rec["prev_hash"] = prev
    rec["record_hash"] = hashlib.sha256(prev.encode() + b"|" + _canon(rec)).hexdigest()
    rec["sig"] = sign_hex(bytes.fromhex(rec["record_hash"]) + pubkey_bytes())
    cols = ["code", "recipient", "channel", "note", "source_path", "source_sha256",
            "source_size", "source_phash", "width", "height", "output_path",
            "output_sha256", "output_size", "output_format", "wm_bit_len", "pwd",
            "created_at", "prev_hash", "record_hash", "sig", "engine"]
    con.execute("INSERT INTO records (%s) VALUES (%s)" % (",".join(cols), ",".join("?" * len(cols))),
                [rec.get(c, "") for c in cols])
    con.commit()
    rec["id"] = con.execute("SELECT last_insert_rowid()").fetchone()[0]
    con.close()
    return rec


def pubkey_bytes() -> bytes:
    from cryptography.hazmat.primitives import serialization
    return _ed25519().public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def list_records(include_archived: bool = False) -> list:
    con = db()
    if include_archived:
        rows = [dict(r) for r in con.execute("SELECT * FROM records ORDER BY id DESC")]
    else:
        rows = [dict(r) for r in con.execute("SELECT * FROM records WHERE archived=0 ORDER BY id DESC")]
    con.close()
    return rows


def list_recipients() -> list:
    con = db()
    rows = [r[0] for r in con.execute(
        "SELECT DISTINCT recipient FROM records WHERE archived=0 AND recipient<>'' ORDER BY recipient")]
    con.close()
    return rows


def archive_records(ids) -> int:
    """Hide records from list / search / tracing without touching the signed
    hash chain (fully reversible by re-enabling archived=0 in the database)."""
    ids = [int(i) for i in ids]
    if not ids:
        return 0
    con = db()
    con.executemany("UPDATE records SET archived=1 WHERE id=?", [(i,) for i in ids])
    con.commit()
    n = con.total_changes
    con.close()
    return n


def delete_records_permanent(ids) -> int:
    """Physically delete records and rebuild the hash chain + Ed25519
    signatures for every remaining record.  This changes record hashes, so old
    exported material that referenced them may no longer verify."""
    ids = [int(i) for i in ids]
    if not ids:
        return 0
    con = db()
    rows = [dict(r) for r in con.execute("SELECT * FROM records ORDER BY id")]
    keep = [r for r in rows if r["id"] not in ids]
    removed = len(rows) - len(keep)
    if not removed:
        con.close()
        return 0
    pub = pubkey_bytes()
    prev = "GENESIS"
    for r in keep:
        rec = dict(r)
        rec["prev_hash"] = prev
        h = hashlib.sha256(prev.encode() + b"|" + _canon(rec)).hexdigest()
        sig = sign_hex(bytes.fromhex(h) + pub)
        con.execute("UPDATE records SET prev_hash=?, record_hash=?, sig=? WHERE id=?",
                    (prev, h, sig, r["id"]))
        prev = h
    con.executemany("DELETE FROM records WHERE id=?", [(i,) for i in ids])
    con.commit()
    try:
        con.execute("VACUUM")
    except Exception:
        pass
    con.close()
    return removed


def log_trace(suspect: str, hit: str, method: str) -> None:
    con = db()
    con.execute("INSERT INTO trace_log (time, suspect_path, suspect_sha256, hit_code, method) VALUES (?,?,?,?,?)",
                (now_str(), os.path.abspath(suspect), sha256_file(suspect), hit or "", method or ""))
    con.commit()
    con.close()


def verify_ledger() -> dict:
    """Verify hash chain + signatures. Returns dict(ok, count, errors)."""
    con = db()
    rows = [dict(r) for r in con.execute("SELECT * FROM records ORDER BY id")]
    con.close()
    pub = public_key_hex()
    errors = []
    prev = "GENESIS"
    for r in rows:
        if r["prev_hash"] != prev:
            errors.append("record %s prev_hash mismatch" % r["id"])
        calc = hashlib.sha256(prev.encode() + b"|" + _canon(r)).hexdigest()
        if calc != r["record_hash"]:
            errors.append("record %s hash mismatch" % r["id"])
        try:
            ok = verify_sig(pub, r["sig"], bytes.fromhex(r["record_hash"]) + bytes.fromhex(pub))
            if not ok:
                errors.append("record %s signature invalid" % r["id"])
        except Exception:
            errors.append("record %s signature unreadable" % r["id"])
        prev = r["record_hash"]
    return {"ok": not errors, "count": len(rows), "errors": errors}


def now_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------
# Embed
# --------------------------------------------------------------------------
@dataclass
class EmbedResult:
    code: str
    output_path: str
    output_size: int
    source_size: int
    width: int
    height: int
    quality: Optional[int]
    warning: Optional[str]
    record: dict


def _out_ext(fmt: str) -> str:
    return ".png" if fmt == "PNG" else ".jpg"


def _unique_path(directory: str, stem: str, ext: str) -> str:
    p = os.path.join(directory, stem + "_wm" + ext)
    i = 2
    while os.path.exists(p):
        p = os.path.join(directory, "%s_wm_%d%s" % (stem, i, ext))
        i += 1
    return p


def embed_image(src: str, recipient: str = "", channel: str = "", note: str = "",
                out_format: str = "same", out_dir: Optional[str] = None,
                code: Optional[str] = None, quality_override: Optional[int] = None,
                ) -> EmbedResult:
    """Embed an invisible watermark into one PNG/JPEG image and write the ledger record."""
    if not os.path.isfile(src):
        raise FileNotFoundError(src)
    pil0 = Image.open(src)
    src_fmt = (pil0.format or "").upper()
    if src_fmt not in ("PNG", "JPEG"):
        raise ValueError("unsupported format: %s" % (src_fmt or "unknown"))
    src_size = os.path.getsize(src)

    # apply EXIF orientation into pixels so the result never turns sideways
    img = ImageOps.exif_transpose(pil0)
    exif = img.info.get("exif")
    if exif is None:
        exif = pil0.info.get("exif")
        if exif:
            # drop stale Orientation so viewers do not rotate twice
            try:
                from PIL import Image as _Im
                ex = _Im.Exif()
                ex.load(exif)
                if 0x0112 in ex:
                    del ex[0x0112]
                exif = ex.tobytes()
            except Exception:
                pass
    icc = pil0.info.get("icc_profile")
    alpha = None
    if img.mode in ("RGBA", "LA"):
        rgba = img.convert("RGBA")
        alpha = rgba.getchannel("A")
        img = rgba.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")
    w, h = img.size

    target_fmt = {"same": "PNG" if src_fmt == "PNG" else "JPEG",
                  "png": "PNG", "jpeg": "JPEG"}.get(out_format.lower())
    if target_fmt not in ("PNG", "JPEG"):
        raise ValueError("bad output format: %s" % out_format)

    out_dir = out_dir or os.path.join(os.path.dirname(os.path.abspath(src)), "watermarked")
    os.makedirs(out_dir, exist_ok=True)

    if code is None:
        code = generate_code()
    if not is_valid_code(code):
        raise ValueError("invalid watermark code: %s" % code)
    pwd = derive_password(code)
    bit_len = wm.PAYLOAD_BITS

    tmpdir = tempfile.mkdtemp(prefix="inktrace_")
    warning = None
    quality = None
    try:
        emb = wm.embed(img, code, pwd)
        if emb.size != (w, h):
            raise RuntimeError("size changed during embedding")

        out_path = _unique_path(out_dir, os.path.splitext(os.path.basename(src))[0], _out_ext(target_fmt))
        save_kw = {"exif": exif} if exif else {}
        if icc:
            save_kw["icc_profile"] = icc

        def save_png(path: str, im: Image.Image):
            if alpha is not None:
                im = im.convert("RGBA")
                im.putalpha(alpha)
            im.save(path, "PNG", compress_level=9, **save_kw)

        def save_jpeg(path: str, im: Image.Image, q: int):
            im.convert("RGB").save(path, "JPEG", quality=q, subsampling=0, optimize=False, **save_kw)

        if target_fmt == "PNG":
            save_png(out_path, emb)
            quality = None
        else:
            budget = max(int(src_size * 1.5), src_size + 256 * 1024)
            chosen = None
            ladder = JPEG_QUALITY_LADDER if quality_override is None else [quality_override]
            for q in ladder:
                if q < JPEG_HARD_MIN:
                    q = JPEG_HARD_MIN
                tmp_jpg = os.path.join(tmpdir, "cand_%d.jpg" % q)
                save_jpeg(tmp_jpg, emb, q)
                got_c = _extract_code(Image.open(tmp_jpg), pwd)
                if _match(got_c, code) < 0:
                    continue
                size = os.path.getsize(tmp_jpg)
                chosen = (q, tmp_jpg, size)
                if size <= budget:
                    break
            if chosen is None:
                raise RuntimeError("watermark did not survive JPEG encoding")
            q, tmp_jpg, size = chosen
            quality = q
            if size > budget:
                warning = "size_over_budget"
            shutil.copyfile(tmp_jpg, out_path)

        out_size = os.path.getsize(out_path)
        if target_fmt == "PNG" and out_size > max(int(src_size * 1.5), src_size + 512 * 1024):
            warning = warning or "size_over_budget"

        # final self-check on the actual delivered file
        with Image.open(out_path) as chk:
            got = _extract_code(chk.convert("RGB"), pwd)
        if _match(got, code) < 0:
            try:
                os.remove(out_path)  # never leave an unverified file behind
            except OSError:
                pass
            raise RuntimeError("self-check failed after save: %r" % got)

        rec = add_record({
            "code": code, "recipient": recipient, "channel": channel, "note": note,
            "source_path": os.path.abspath(src), "source_sha256": sha256_file(src),
            "source_size": src_size, "source_phash": phash_file(src),
            "width": w, "height": h,
            "output_path": os.path.abspath(out_path), "output_sha256": sha256_file(out_path),
            "output_size": out_size, "output_format": target_fmt,
            "wm_bit_len": bit_len, "pwd": str(pwd), "created_at": now_str(),
            "engine": wm.ENGINE,
        })
        return EmbedResult(code=code, output_path=out_path, output_size=out_size,
                           source_size=src_size, width=w, height=h, quality=quality,
                           warning=warning, record=rec)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# --------------------------------------------------------------------------
# Trace
# --------------------------------------------------------------------------
def trace_image(suspect: str) -> dict:
    """Try direct extract, size restore, then multi-scale locate + partial
    (erasure-aware) extraction. Returns
    {hit: record|None, method: str, phash_candidates: [...], suspect: {...}}."""
    suspect = os.path.abspath(suspect)
    sus_pil = ImageOps.exif_transpose(Image.open(suspect)).convert("RGB")
    sw, sh = sus_pil.size
    sus_hash = sha256_file(suspect)
    sus_phash = phash_file(suspect)
    rows = list_records()
    info = {"suspect": suspect, "width": sw, "height": sh, "sha256": sus_hash,
            "size": os.path.getsize(suspect), "phash": sus_phash}

    # rank records by perceptual-hash distance to the suspect
    def dist(r):
        return hamming_hex(r.get("source_phash", ""), sus_phash)

    ranked = sorted(rows, key=dist)
    phash_cands = [{"code": r["code"], "recipient": r.get("recipient", ""),
                    "distance": dist(r), "source_path": r.get("source_path", "")}
                   for r in ranked[:3]]
    # Only report fingerprint candidates as a clue if reasonably close
    phash_cands = [c for c in phash_cands if c["distance"] <= 18]

    # only records made with the current watermark engine can be decoded
    active = [r for r in ranked if r.get("engine", "legacy") == wm.ENGINE]
    hit = None
    method = ""

    def match_enc(enc, records):
        if enc is None:
            return None
        for rr in records:
            if _match(wm.code_from_bits(enc, int(rr["pwd"])), rr["code"]) >= 0:
                return rr
        return None

    try:
        # 1) direct extract (intact / re-encoded / uniformly resized image).
        #    Decode raw bits once; testing each ledger password is then a cheap
        #    bit permutation instead of a full DCT pass.
        enc, _ = wm.decode_raw(wm.block_diffs(sus_pil))
        r = match_enc(enc, active)
        if r is not None:
            hit, method = r, "direct"
        # 1b) rotated (90/180/270) or mirrored whole image: undo each dihedral
        #     transform (pixel-exact, grid re-aligns) and decode once per variant
        if not hit:
            for oname, oimg in wm.orientation_variants(sus_pil):
                enc, _ = wm.decode_raw(wm.block_diffs(oimg))
                r = match_enc(enc, active)
                if r is not None:
                    hit, method = r, "orient:%s" % oname
                    break
        # 2) resize back to the recorded dimensions (one DCT per unique size)
        if not hit:
            by_size = {}
            for rr in active:
                by_size.setdefault((int(rr["width"]), int(rr["height"])), []).append(rr)
            for (w0, h0), group in by_size.items():
                if w0 <= 0 or h0 <= 0:
                    continue
                cand_img = sus_pil.resize((w0, h0), Image.LANCZOS)
                enc, _ = wm.decode_raw(wm.block_diffs(cand_img))
                r = match_enc(enc, group)
                if r is not None:
                    hit, method = r, "resize"
                    break
        # 3) multi-scale registration against the original + partial decode
        if not hit:
            tried = 0
            for r in active:
                if tried >= 4:
                    break
                ori_path = r.get("source_path", "")
                if not ori_path or not os.path.exists(ori_path):
                    continue
                tried += 1
                try:
                    ori = ImageOps.exif_transpose(Image.open(ori_path)).convert("RGB")
                except Exception:
                    continue
                for geo in locate.locate_candidates(ori, sus_pil, limit=4):
                    canvas, region = locate.restore(ori, sus_pil, geo)
                    if region is None:
                        continue
                    got = _extract_code(canvas, int(r["pwd"]), region=region)
                    if _match(got, r["code"]) >= 0:
                        hit = r
                        method = "locate:%s:%d:%d:%d:%d:%.3f" % (
                            geo["kind"], geo["x"], geo["y"], geo["w"], geo["h"], geo["score"])
                        break
                if hit:
                    break
    finally:
        pass

    if hit:
        log_trace(suspect, hit["code"], method)
    return {"hit": hit, "method": method, "phash_candidates": phash_cands, "suspect": info}


# --------------------------------------------------------------------------
# Evidence report (PDF)
# --------------------------------------------------------------------------
def _register_cn_font():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    candidates = [
        ("C:/Windows/Fonts/msyh.ttc", "Microsoft YaHei"),
        ("C:/Windows/Fonts/simhei.ttf", "SimHei"),
        ("C:/Windows/Fonts/simsun.ttc", "SimSun"),
    ]
    for path, name in candidates:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
                return name
            except Exception:
                continue
    return "Helvetica"


def export_evidence_report(trace_result: dict, out_pdf: str, lang: str = "zh") -> str:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                    Image as RLImage)
    from reportlab.lib.utils import ImageReader

    hit = trace_result.get("hit")
    sus = trace_result.get("suspect", {})
    font = _register_cn_font()
    if lang == "zh":
        T = dict(title="电子数据取证报告", sub="墨隐 Mo-Inktrace · 图片盲水印溯源",
                 report_id="报告编号", generated="生成时间", suspect="可疑图片",
                 sha="SHA-256", size="文件大小", dim="尺寸", match="命中水印编号",
                 recipient="接收人", channel="渠道", note="备注", src="原始图片",
                 src_sha="原图 SHA-256", embed_time="嵌入登记时间", method="恢复方式",
                 tool="工具版本", sig="台账签名校验", pass_="通过", fail="未通过",
                 result="溯源结果", none="未能提取到水印。以下为感知指纹线索，仅供参考，不构成同一性证明。",
                 nohit="未命中", phash="感知指纹线索（非铁证）", code_col="编号", dist="指纹距离",
                 img_sus="可疑图片", img_ori="原始图片", footer="本报告由 Mo-Inktrace 墨隐（By Nanyin）自动生成，基于本地台账与哈希链。",
                 time_note="说明：本报告时间为本机时间，未经可信时间戳或第三方存证，仅作为提交材料的一部分。")
        method_map = {"direct": "原样直接提取", "resize": "按原始尺寸缩放还原后提取"}
    else:
        T = dict(title="Digital Evidence Report", sub="Mo-Inktrace · Invisible Image Watermark Tracing",
                 report_id="Report ID", generated="Generated", suspect="Suspect image",
                 sha="SHA-256", size="File size", dim="Dimensions", match="Matched watermark code",
                 recipient="Recipient", channel="Channel", note="Note", src="Original image",
                 src_sha="Original SHA-256", embed_time="Registered at", method="Recovery method",
                 tool="Tool version", sig="Ledger signature", pass_="PASS", fail="FAIL",
                 result="Result", none="No watermark could be extracted. Perceptual-hash candidates below are a lead only, not proof of identity.",
                 nohit="No match", phash="Perceptual fingerprint candidates (lead only)", code_col="Code",
                 dist="Distance", img_sus="Suspect", img_ori="Original", footer="Generated by Mo-Inktrace (By Nanyin).",
                 time_note="Note: timestamps are local system time without trusted timestamping or notarization.")

    def P(text, size=10, bold=False, color=colors.black):
        return Paragraph(str(text), ParagraphStyle("p", fontName=font, fontSize=size,
                                                   leading=size * 1.5, textColor=color))

    story = []
    story.append(P(T["title"], 20, True))
    story.append(P(T["sub"], 10, False, colors.HexColor("#4a6b5a")))
    story.append(Spacer(1, 4 * mm))
    v = verify_ledger()
    rid = dt.datetime.now().strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6].upper()
    rows = [(T["report_id"], rid), (T["generated"], now_str()),
            (T["tool"], "%s %s" % (APP_CN if lang == "zh" else APP_NAME, VERSION)),
            (T["sig"], T["pass_"] if v["ok"] else T["fail"])]
    if hit:
        method = format_method(trace_result.get("method", ""), "zh" if lang == "zh" else "en")
        rows += [(T["suspect"], sus.get("suspect", "")),
                 (T["sha"], sus.get("sha256", "")),
                 (T["size"], "%s bytes" % sus.get("size", "")),
                 (T["dim"], "%s x %s" % (sus.get("width", ""), sus.get("height", ""))),
                 (T["match"], hit.get("code", "")),
                 (T["recipient"], hit.get("recipient", "")),
                 (T["channel"], hit.get("channel", "")),
                 (T["note"], hit.get("note", "")),
                 (T["src"], hit.get("source_path", "")),
                 (T["src_sha"], hit.get("source_sha256", "")),
                 (T["embed_time"], hit.get("created_at", "")),
                 (T["method"], method)]
    else:
        rows += [(T["suspect"], sus.get("suspect", "")), (T["sha"], sus.get("sha256", "")),
                 (T["result"], T["nohit"])]
    data = [[P(k, 9, True), P(val, 9)] for k, val in rows]
    tbl = Table(data, colWidths=[38 * mm, 135 * mm])
    tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b8c4bc")),
                             ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eff4f0")),
                             ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(tbl)
    story.append(Spacer(1, 5 * mm))
    story.append(P(T["time_note"], 8, False, colors.HexColor("#777777")))

    try:
        import io

        def _flow_image(path, max_w=78 * mm, max_h=58 * mm):
            im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
            iw, ih = im.size
            sc = min(max_w / iw, max_h / ih, 1.0)
            bio = io.BytesIO()
            im.save(bio, format="JPEG", quality=88)
            bio.seek(0)
            return RLImage(bio, width=iw * sc, height=ih * sc)

        imgs = [_flow_image(sus["suspect"])]
        labels = [T["img_sus"]]
        if hit and hit.get("source_path") and os.path.exists(hit["source_path"]):
            imgs.append(_flow_image(hit["source_path"]))
            labels.append(T["img_ori"])
        story.append(Spacer(1, 4 * mm))
        story.append(Table([labels, imgs], colWidths=[75 * mm] * len(imgs)))
    except Exception:
        pass

    if not hit and trace_result.get("phash_candidates"):
        story.append(Spacer(1, 4 * mm))
        story.append(P(T["none"], 9, False, colors.HexColor("#a33")))
        story.append(P(T["phash"], 9, True))
        pd = [[P(T["code_col"], 9, True), P(T["recipient"], 9, True), P(T["dist"], 9, True)]]
        for c in trace_result["phash_candidates"]:
            pd.append([P(c["code"], 9), P(c.get("recipient", ""), 9), P(str(c["distance"]), 9)])
        story.append(Table(pd, colWidths=[40 * mm, 60 * mm, 30 * mm]))

    story.append(Spacer(1, 8 * mm))
    story.append(P(T["footer"], 7, False, colors.HexColor("#999999")))

    doc = SimpleDocTemplate(out_pdf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Mo-Inktrace Evidence Report", author="By Nanyin")
    doc.build(story)
    return out_pdf