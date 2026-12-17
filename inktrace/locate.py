# -*- coding: utf-8 -*-
"""Pure-numpy multi-scale registration between an original image and a suspect
screenshot / crop (no OpenCV).

Two directions are tried:
  A) the whole original is visible inside the suspect (screen shot of the image,
     possibly small in a viewer with chrome around it);
  B) the suspect is a crop / zoom-in of the original.
Registration is uniform scale + translation. Coarse NCC on a small pyramid,
then two fine NCC passes on the full-resolution ROI.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image


def _gray_pil(img: Image.Image) -> Image.Image:
    return img.convert("L")


def _integral(a: np.ndarray) -> np.ndarray:
    return np.pad(a.cumsum(0).cumsum(1), ((1, 0), (1, 0)))


def _ncc_map(image: np.ndarray, templ: np.ndarray):
    """Normalised cross-correlation of `image` (H,W) with `templ` (h,w).
    Returns (best_score, x, y) over valid window positions, or None."""
    H, W = image.shape
    h, w = templ.shape
    if h > H or w > W or h < 8 or w < 8:
        return None
    t = templ.astype(np.float32)
    t = t - t.mean()
    t_norm = float(np.sqrt((t * t).sum()))
    if t_norm < 1e-3 * t.size:
        return None
    img = image.astype(np.float32)
    tp = np.zeros_like(img)
    tp[:h, :w] = t
    corr = np.fft.irfft2(np.fft.rfft2(img) * np.conj(np.fft.rfft2(tp)), s=(H, W))
    corr = corr[: H - h + 1, : W - w + 1]
    ii = _integral(img)
    ii2 = _integral(img * img)
    s1 = ii[h:, w:] - ii[:-h, w:] - ii[h:, :-w] + ii[:-h, :-w]
    s2 = ii2[h:, w:] - ii2[:-h, w:] - ii2[h:, :-w] + ii2[:-h, :-w]
    n = h * w
    var = s2 - (s1 * s1) / n
    var = np.maximum(var, 1e-2 * n)
    ncc = corr / (np.sqrt(var) * t_norm)
    pos = int(np.argmax(ncc))
    y, x = divmod(pos, ncc.shape[1])
    return float(ncc[y, x]), int(x), int(y)


def _resize_l(arr8: np.ndarray, size):
    return np.asarray(Image.fromarray(arr8, "L").resize(size, Image.LANCZOS), dtype=np.uint8)


def _pyramid(arr8: np.ndarray, max_side: int = 280):
    h, w = arr8.shape
    f = min(1.0, max_side / max(h, w))
    if f >= 1.0:
        return arr8, 1.0
    nw, nh = max(8, int(round(w * f))), max(8, int(round(h * f)))
    small = np.asarray(Image.fromarray(arr8, "L").resize((nw, nh), Image.BILINEAR), dtype=np.uint8)
    return small, nw / w


def _coverage_factor(tw: int, th: int, sw: int, sh: int) -> float:
    frac = max(0.0, min(1.0, (tw * th) / float(sw * sh)))
    return 0.55 + 0.45 * math.sqrt(frac)


def _fine(search: np.ndarray, tmpl_src: np.ndarray, kind: str, s0: float, ww: int, wh: int,
          pw: int, ph: int, bx: float, by: float, bw: int, bh: int):
    """Refine scale & position: coarse full-res ROI is first searched on a small
    pyramid, then a tight full-res sweep locks the final integer geometry."""
    H, W = search.shape
    mx = max(20, int(bw * 0.10))
    my = max(20, int(bh * 0.10))
    x0 = max(0, int(round(bx - mx)))
    y0 = max(0, int(round(by - my)))
    x1 = min(W, int(round(bx + bw + mx)))
    y1 = min(H, int(round(by + bh + my)))
    roi = search[y0:y1, x0:x1]
    if roi.shape[0] < 8 or roi.shape[1] < 8:
        return None
    rh, rw = roi.shape
    fr = min(1.0, 360.0 / max(rh, rw))
    roi_small = roi if fr >= 1.0 else _resize_l(roi, (max(8, int(round(rw * fr))), max(8, int(round(rh * fr)))))
    best = None

    def sweep(scales, r_img, factor, ox, oy, margin):
        nonlocal best
        lim_w, lim_h = r_img.shape[1], r_img.shape[0]
        for s in scales:
            if s <= 0.02:
                continue
            tw = int(round(s * (ww if kind == "A" else pw) * factor))
            th = int(round(s * (wh if kind == "A" else ph) * factor))
            if tw > lim_w or th > lim_h or tw < 8 or th < 8:
                continue
            if factor == 1.0 and margin is not None:
                lo_x, hi_x, lo_y, hi_y = margin
                tk = _resize_l(tmpl_src, (tw, th))
                r = _ncc_map(r_img[lo_y:hi_y, lo_x:hi_x], tk)
                if r is None:
                    continue
                sc, px, py = r
                px += lo_x
                py += lo_y
            else:
                tk = _resize_l(tmpl_src, (tw, th))
                r = _ncc_map(r_img, tk)
                if r is None:
                    continue
                sc, px, py = r
            cand = (sc, s, px / factor + ox, py / factor + oy,
                    s * (ww if kind == "A" else pw), s * (wh if kind == "A" else ph))
            if best is None or cand[0] > best[0]:
                best = cand

    # pass 1: broad sweep on the small ROI (cheap)
    sweep(list(np.linspace(s0 * 0.94, s0 * 1.06, 11)), roi_small, fr, x0, y0, None)
    if best is None:
        return None
    s1 = best[1]
    # pass 2: tight full-res ROI around the best predicted box
    Wt = int(round(s1 * (ww if kind == "A" else pw)))
    Ht = int(round(s1 * (wh if kind == "A" else ph)))
    pad = 14
    lx0 = max(0, int(round(best[2] - pad)))
    ly0 = max(0, int(round(best[3] - pad)))
    lx1 = min(W, int(round(best[2] + Wt + pad)))
    ly1 = min(H, int(round(best[3] + Ht + pad)))
    if lx1 - lx0 >= Wt and ly1 - ly0 >= Ht:
        p1_best = best
        best = None
        sweep(list(np.linspace(s1 * 0.986, s1 * 1.014, 9)), search, 1.0, 0, 0,
              (lx0, lx1, ly0, ly1))
        if best is None:
            best = p1_best
    sc, s, xf, yf, wf, hf = best
    w, h = int(round(wf)), int(round(hf))
    return {"score": float(sc), "scale": float(s), "x": int(round(xf)), "y": int(round(yf)), "w": w, "h": h}


def _locate_direction(whole8, part8, kind):
    wh, ww = whole8.shape
    ph, pw = part8.shape
    whole_small, fw = _pyramid(whole8)
    part_small, fp = _pyramid(part8)
    if kind == "A":
        search_pyr, f_search = part_small, fp
        tw_full, th_full = ww, wh
        tmpl_src = whole8
        max_s = min(pw / ww, ph / wh)
        smin = max(0.06, 96.0 / min(ww, wh))  # displayed short side >= ~96 px
        min_area = 0.03
    else:
        search_pyr, f_search = whole_small, fw
        tw_full, th_full = pw, ph
        tmpl_src = part8
        max_s = min(ww / pw, wh / ph)
        smin = max(0.06, 40.0 / min(pw, ph))
        min_area = 0.02
    if max_s < smin:
        smin = max_s * 0.6
    scales = list(np.exp(np.linspace(math.log(max_s), math.log(smin), 26))) + [max_s, smin]
    coarse = []
    for s in scales:
        tw = int(round(s * tw_full * f_search))
        th = int(round(s * th_full * f_search))
        if tw > search_pyr.shape[1] or th > search_pyr.shape[0] or tw < 8 or th < 8:
            continue
        # skip tiny template area (relative to the full-res searched image)
        frac = (s * tw_full * s * th_full) / float((pw * ph) if kind == "A" else (ww * wh))
        if frac < min_area:
            continue
        tk = _resize_l(tmpl_src, (tw, th))
        r = _ncc_map(search_pyr, tk)
        if r is None:
            continue
        sc, x, y = r
        bx, by, bw, bh = x / f_search, y / f_search, (s * tw_full), (s * th_full)
        adj = sc * _coverage_factor(s * tw_full, s * th_full, pw, ph) if kind == "A" else \
            sc * _coverage_factor(s * tw_full, s * th_full, ww, wh)
        coarse.append({"score": sc, "adj": adj, "s": s, "x": bx, "y": by, "w": bw, "h": bh})
    if not coarse:
        return []
    # Only the top adjusted scores can miss the true scale when a crop is
    # stretched to cover the whole frame (smooth regions still correlate well),
    # so the best raw NCC scales are always tried as well.
    by_adj = sorted(coarse, key=lambda c: -c["adj"])
    by_raw = sorted(coarse, key=lambda c: -c["score"])
    picks = []
    pool = by_raw[:2] + by_adj[:3] + by_raw[2:4]
    for c in pool:
        if all(abs(c["s"] - p["s"]) / max(p["s"], 1e-6) > 0.03 for p in picks):
            picks.append(c)
        if len(picks) >= 5:
            break
    out = []
    search_full = part8 if kind == "A" else whole8
    for c in picks:
        ref = _fine(search_full, tmpl_src, kind, c["s"], ww, wh, pw, ph, c["x"], c["y"], int(c["w"]), int(c["h"]))
        if ref:
            ref["kind"] = kind
            ref["adj"] = ref["score"] * _coverage_factor(ref["w"], ref["h"], pw, ph) if kind == "A" else \
                ref["score"] * _coverage_factor(ref["w"], ref["h"], ww, wh)
            out.append(ref)
    return out


def locate_candidates(ori: Image.Image, sus: Image.Image, limit: int = 5) -> list:
    """Return candidate geometries sorted by adjusted score.
    kind 'A': box (x,y,w,h) lies in suspect and maps to the whole original.
    kind 'B': box (x,y,w,h) lies in original and the whole suspect maps into it.
    """
    o = np.asarray(_gray_pil(ori), dtype=np.uint8)
    s = np.asarray(_gray_pil(sus), dtype=np.uint8)
    cands = []
    if min(s.shape[0] / o.shape[0], s.shape[1] / o.shape[1]) >= 0.06:
        cands += [c for c in _locate_direction(o, s, "A") if c["score"] >= 0.35]
    cands += [c for c in _locate_direction(o, s, "B") if c["score"] >= 0.35]
    # dedupe by kind+scale
    cands.sort(key=lambda c: -c["adj"])
    out = []
    for c in cands:
        if all(not (c["kind"] == d["kind"] and abs(c["scale"] - d["scale"]) / d["scale"] < 0.02) for d in out):
            out.append(c)
        if len(out) >= limit:
            break
    return out


def locate(ori: Image.Image, sus: Image.Image):
    cs = locate_candidates(ori, sus, 1)
    return cs[0] if cs else None


def restore(ori: Image.Image, sus: Image.Image, geo: dict):
    """Put suspect back on the original pixel grid. Returns (canvas_RGB, region)."""
    W, H = ori.size
    canvas = Image.new("RGB", (W, H), (128, 128, 128))
    x, y, w, h = geo["x"], geo["y"], geo["w"], geo["h"]
    if geo["kind"] == "A":
        box = (max(0, x), max(0, y), min(sus.width, x + w), min(sus.height, y + h))
        crop = sus.convert("RGB").crop(box)
        if crop.size != (W, H):
            crop = crop.resize((W, H), Image.BICUBIC)
        canvas.paste(crop, (0, 0))
        return canvas, (0, 0, W, H)
    sx0, sy0 = max(0, x), max(0, y)
    sx1, sy1 = min(W, x + w), min(H, y + h)
    if sx1 - sx0 < 8 or sy1 - sy0 < 8:
        return canvas, None
    piece = sus.convert("RGB").resize((sx1 - sx0, sy1 - sy0), Image.BICUBIC)
    canvas.paste(piece, (sx0, sy0))
    return canvas, (sx0, sy0, sx1, sy1)