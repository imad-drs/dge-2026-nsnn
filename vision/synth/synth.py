"""Synthetic defect dataset generator for tissue sheets (DGE 2026, Smart QC).

Turns a few real photos into a YOLO dataset (images + box labels + pixel masks).

    python vision/synth/synth.py --input data/raw --out data/synth --n 800 --seed 42
    python vision/synth/synth.py --demo            # self-test with fake photos

Input layout (photos on a DARK backdrop, ring light, same camera height):
    raw/good/*.jpg                       defect-free sheets
    raw/defects/<class>/*.jpg            real defects, class in CLASSES
        optional <name>.png  mask  (white = defect)  or  <name>.txt YOLO box(es)
        no label file -> auto-label (check out/label_check/ !)
    raw/test/good/*.jpg, raw/test/defects/<class>/*.jpg   optional held-out test set

Output (ready for Ultralytics YOLO):
    out/images/{train,val,test}/*.jpg   out/labels/...  *.txt   out/masks/... *.png
    out/data.yaml  out/manifest.csv  out/preview.jpg  out/label_check/*.jpg

Principle: see vision/synth/README.md.
"""
import argparse
import csv
import shutil
import tempfile
from pathlib import Path

import cv2
import numpy as np

CLASSES = ["hole", "tear", "fold", "stain", "shape"]
SEVERITY = {  # defect size as a fraction of the sheet's short side
    "small": (0.03, 0.06),
    "medium": (0.06, 0.12),
    "large": (0.12, 0.25),
}
SHAPE_SEVERITY = {"small": (0.03, 0.06), "medium": (0.06, 0.12), "large": (0.12, 0.20)}
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


# ----------------------------------------------------------------- helpers
def odd(x):
    x = max(3, int(x))
    return x if x % 2 else x + 1


def load(path, size):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"cannot read {path}")
    s = size / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return img


def sheet_mask(img):
    """Paper region = bright blob on a dark backdrop (convex hull, so edge tears stay inside)."""
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (7, 7), 0)
    _, th = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros(g.shape, np.uint8)
    if not cnts or cv2.contourArea(max(cnts, key=cv2.contourArea)) < 0.1 * g.size:
        m[:] = 255  # light backdrop or sheet fills the frame: use the whole image
        return m
    cv2.drawContours(m, [cv2.convexHull(max(cnts, key=cv2.contourArea))], -1, 255, -1)
    return m


def backdrop_color(img, sheet):
    out = img[sheet == 0]
    return np.median(out, axis=0) if len(out) > 100 else np.array([25.0, 25.0, 25.0])


def short_side(sheet):
    x, y, w, h = cv2.boundingRect(sheet)
    return max(10, min(w, h))


def auto_defect_mask(img, sheet, box=None):
    """Pixels that differ strongly from the local paper background (median filter)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    paper = np.median(g[sheet > 0])
    g_fill = g.copy()
    g_fill[sheet == 0] = paper  # hide the backdrop so the sheet border is not seen as a defect
    bg = cv2.medianBlur(g_fill.astype(np.uint8), odd(min(g.shape) / 12)).astype(np.float32)
    d = cv2.GaussianBlur(np.abs(g_fill - bg), (5, 5), 0)
    ss = short_side(sheet)
    # holes/tears show the dark backdrop through the paper. Opening removes the thin dark slivers
    # between a wavy/perforated sheet edge and its convex hull (not defects).
    dark = ((sheet > 0) & (g < 0.5 * paper)).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((odd(ss * 0.015),) * 2, np.uint8)) > 0
    border = odd(ss * 0.03)  # the edge band is shadowy and jagged: texture test only inside it
    region = (cv2.erode(sheet, np.ones((border, border), np.uint8)) > 0) | dark
    if box is not None:
        x0, y0, x1, y1 = box
        r = np.zeros_like(region)
        r[y0:y1, x0:x1] = True
        region &= r
    vals = d[region]
    if vals.size == 0:
        return np.zeros(g.shape, np.uint8)
    thr = max(vals.mean() + 4 * vals.std(), 18.0)
    m = ((d > thr) & region) | (dark & region)
    m = m.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 0.0003 * m.size:
            keep[lab == i] = 255
    return keep


def boxes_from_mask(mask):
    """mask holds class_id+1 per pixel -> list of (cls, x0, y0, x1, y1). Nearby fragments merge."""
    out = []
    k = odd(min(mask.shape) * 0.02)
    for c in np.unique(mask):
        if c == 0:
            continue
        b = (mask == c).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(b, np.ones((k, k), np.uint8)))
        for i in range(1, n):
            ys, xs = np.where((lab == i) & (b > 0))
            if len(xs) < 16:
                continue
            out.append((int(c) - 1, xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return out


def yolo_lines(mask):
    h, w = mask.shape
    return [
        f"{c} {(x0 + x1) / 2 / w:.6f} {(y0 + y1) / 2 / h:.6f} {(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}"
        for c, x0, y0, x1, y1 in boxes_from_mask(mask)
    ]


def fractal_noise(h, w, rng, octaves=4):
    n = np.zeros((h, w), np.float32)
    for o in range(octaves):
        s = 2 ** (o + 2)
        g = rng.random((s, s)).astype(np.float32)
        n += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) / 2 ** o
    n -= n.min()
    return n / (n.max() + 1e-6)


def random_point(mask, rng, margin=0):
    m = cv2.erode(mask, np.ones((odd(2 * margin + 1),) * 2, np.uint8)) if margin else mask
    ys, xs = np.where(m > 0)
    if len(xs) == 0:
        ys, xs = np.where(mask > 0)
    i = rng.integers(len(xs))
    return int(xs[i]), int(ys[i])


VIS_LOG = []


def visibility(before, after, m):
    """Mean grey-level change inside the defect mask (0-255). Below ~12 a person can't see it either."""
    sel = m > 0
    if not sel.any():
        return 0.0
    gb = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ga = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.abs(ga - gb)[sel].mean())


def fibre_fringe(img, m, rng, px=3):
    """Torn paper edges are whiter and fluffy: brighten a thin ring around the cut."""
    ring = cv2.dilate(m, np.ones((odd(px * 2 + 1),) * 2, np.uint8)) & ~m
    ring = cv2.GaussianBlur(ring.astype(np.float32), (5, 5), 0) / 255 * rng.uniform(0.1, 0.25)
    img[:] = np.clip(img + ring[..., None] * (255 - img), 0, 255)


# --------------------------------------------------- procedural defects
def draw_hole(img, sheet, size, rng):
    h, w = sheet.shape
    R = size / 2
    cx, cy = random_point(sheet, rng, margin=int(R * 1.3))
    th = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    wob = np.convolve(rng.normal(0, 1, 64), np.ones(7) / 7, mode="same")
    r = R * (1 + 0.35 * wob) * rng.uniform(0.7, 1.3, 1)
    ax = rng.uniform(0.6, 1.4)  # elongation = "tweak dimensions" in x vs y
    pts = np.stack([cx + r * np.cos(th) * ax, cy + r * np.sin(th) / ax], 1).astype(np.int32)
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [pts], 255)
    m &= sheet
    fibre_fringe(img, m, rng)
    bd = backdrop_color(img, sheet)
    img[m > 0] = np.clip(bd + rng.normal(0, 6, (int((m > 0).sum()), 3)), 0, 255)
    return m


def draw_tear(img, sheet, size, rng):
    h, w = sheet.shape
    cnts, _ = cv2.findContours(sheet, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    edge = max(cnts, key=cv2.contourArea)[:, 0, :]
    sx, sy = edge[rng.integers(len(edge))]
    M = cv2.moments(sheet)
    cx, cy = M["m10"] / (M["m00"] + 1e-6), M["m01"] / (M["m00"] + 1e-6)
    ang = np.arctan2(cy - sy, cx - sx) + rng.uniform(-0.6, 0.6)
    steps = 20
    L = size * rng.uniform(1.0, 2.0)
    w0 = max(2, size * rng.uniform(0.08, 0.25))
    m = np.zeros((h, w), np.uint8)
    x, y = float(sx), float(sy)
    for i in range(steps):
        ang += rng.normal(0, 0.25)
        nx, ny = x + L / steps * np.cos(ang), y + L / steps * np.sin(ang)
        t = max(1, int(w0 * (1 - i / steps)))
        cv2.line(m, (int(x), int(y)), (int(nx), int(ny)), 255, t)
        x, y = nx, ny
    m &= cv2.dilate(sheet, np.ones((5, 5), np.uint8))
    fibre_fringe(img, m, rng, px=4)
    img[m > 0] = backdrop_color(img, sheet)
    return m


def draw_fold(img, sheet, size, rng):
    h, w = sheet.shape
    cx, cy = random_point(sheet, rng)
    ang = rng.uniform(0, np.pi)
    L = size * rng.uniform(2.0, 4.0)
    d = np.array([np.cos(ang), np.sin(ang)])
    p0 = (np.array([cx, cy]) - d * L / 2).astype(int)
    p1 = (np.array([cx, cy]) + d * L / 2).astype(int)
    band = max(4, int(size * rng.uniform(0.15, 0.4)))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = np.array([-d[1], d[0]])
    dist = (xx - cx) * n[0] + (yy - cy) * n[1]  # signed distance to the crease line
    along = np.abs((xx - cx) * d[0] + (yy - cy) * d[1])
    inside = (along < L / 2) & (sheet > 0)
    shade = np.zeros((h, w), np.float32)
    k = rng.uniform(0.2, 0.4)
    side = (dist > 0) & (dist < band) & inside
    shade[side] = -k * (1 - dist[side] / band)  # shadow on one side
    crease = (np.abs(dist) < 1.5) & inside
    shade[crease] = k * 0.8  # bright crease line
    shade = cv2.GaussianBlur(shade, (5, 5), 0)
    img[:] = np.clip(img * (1 + shade[..., None]), 0, 255)
    m = np.zeros((h, w), np.uint8)
    cv2.line(m, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 255, band)
    return m & sheet


def draw_flap(img, sheet, size, rng):
    """Folded-over flap (what most real folds look like): the paper beyond a crease line is mirrored
    onto the sheet, the place it came from shows the backdrop, the flap is a bit darker."""
    h, w = sheet.shape
    cnts, _ = cv2.findContours(sheet, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    edge = max(cnts, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    M = cv2.moments(sheet)
    C = np.array([M["m10"], M["m01"]]) / (M["m00"] + 1e-6)
    area = (sheet > 0).sum()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(8):
        P = edge[rng.integers(len(edge))]
        u = (C - P) / (np.linalg.norm(C - P) + 1e-6)
        Q = P + u * size * rng.uniform(0.8, 2.0)
        a = rng.uniform(-0.6, 0.6)
        n = np.array([u[0] * np.cos(a) - u[1] * np.sin(a), u[0] * np.sin(a) + u[1] * np.cos(a)])
        d = (xx - Q[0]) * n[0] + (yy - Q[1]) * n[1]
        R = (d < 0) & (sheet > 0)  # the part that gets folded over
        if 0.01 * area < R.sum() < 0.25 * area:
            break
    else:
        return draw_fold(img, sheet, size, rng)
    rx, ry = (xx - 2 * d * n[0]).astype(np.float32), (yy - 2 * d * n[1]).astype(np.float32)  # mirror across the crease
    src_in = (rx >= 0) & (rx < w - 1) & (ry >= 0) & (ry < h - 1)
    rxi, ryi = np.clip(rx.astype(int), 0, w - 1), np.clip(ry.astype(int), 0, h - 1)
    Rp = (d >= 0) & src_in & R[ryi, rxi]
    flap = cv2.remap(img, rx, ry, cv2.INTER_LINEAR)
    bd = backdrop_color(img, sheet)
    img[R] = np.clip(bd + rng.normal(0, 5, (int(R.sum()), 3)), 0, 255)
    shade = rng.uniform(0.78, 0.95)
    img[Rp] = np.clip(flap[Rp] * shade, 0, 255)
    crease = (np.abs(d) < 1.5) & (Rp | (sheet > 0))
    img[crease] = np.clip(img[crease] * rng.uniform(1.03, 1.12), 0, 255)
    sheet[R] = 0
    sheet[Rp] = 255
    return ((R | Rp).astype(np.uint8)) * 255


def draw_fold_any(img, sheet, size, rng):
    """Half flaps (folded corner/edge), half creases (stronger shading than before)."""
    return draw_flap(img, sheet, size, rng) if rng.random() < 0.5 else draw_fold(img, sheet, size, rng)


def draw_stain(img, sheet, size, rng):
    h, w = sheet.shape
    s = int(size * rng.uniform(0.8, 1.5))
    cx, cy = random_point(sheet, rng, margin=s // 2)
    x0, y0 = max(0, cx - s), max(0, cy - s)
    x1, y1 = min(w, cx + s), min(h, cy + s)
    ph, pw = y1 - y0, x1 - x0
    noise = fractal_noise(ph, pw, rng)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    rad = np.sqrt(((xx - (cx - x0)) / (s * rng.uniform(0.5, 1))) ** 2 + ((yy - (cy - y0)) / (s * rng.uniform(0.5, 1))) ** 2)
    a = np.clip(noise * 1.2 - rad, 0, 1)
    a = cv2.GaussianBlur(a, (odd(s / 8),) * 2, 0)
    a = a / (a.max() + 1e-6) * rng.uniform(0.25, 0.7)
    tints = [(70, 120, 170), (40, 140, 190), (110, 110, 110), (60, 80, 120)]  # BGR: coffee, tea, dirt, rust
    tint = np.array(tints[rng.integers(len(tints))], np.float32)
    patch = img[y0:y1, x0:x1].astype(np.float32)
    patch = patch * (1 - a[..., None]) + patch * (tint / 255) * a[..., None]
    img[y0:y1, x0:x1] = np.clip(patch, 0, 255)
    m = np.zeros((h, w), np.uint8)
    m[y0:y1, x0:x1] = (a > 0.08).astype(np.uint8) * 255
    return m & sheet


def draw_shape(img, sheet, frac, rng):
    """Wrong size or shape: cut a corner, cut a wedge along an edge, or shrink the sheet."""
    bd = backdrop_color(img, sheet)
    x, y, w, h = cv2.boundingRect(sheet)
    mode = rng.choice(["corner", "wedge", "shrink"])
    if mode == "corner":
        c = int(min(w, h) * frac * 3)
        corners = [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]
        px, py, sx, sy = corners[rng.integers(4)]
        tri = np.array([[px, py], [px + sx * c, py], [px, py + sy * int(c * rng.uniform(0.6, 1.4))]], np.int32)
        cut = np.zeros_like(sheet)
        cv2.fillPoly(cut, [tri], 255)
    elif mode == "wedge":
        d = int(min(w, h) * frac * 2)
        side = rng.integers(4)
        quad = {
            0: [[x, y], [x + w, y], [x + w, y + d], [x, y]],
            1: [[x, y + h], [x + w, y + h], [x + w, y + h - d], [x, y + h]],
            2: [[x, y], [x, y + h], [x + d, y + h], [x, y]],
            3: [[x + w, y], [x + w, y + h], [x + w - d, y + h], [x + w, y]],
        }[side]
        cut = np.zeros_like(sheet)
        cv2.fillPoly(cut, [np.array(quad, np.int32)], 255)
    else:  # shrink one axis: the sheet is the wrong size
        s = 1 - frac * 1.5
        crop, cm = img[y:y + h, x:x + w].copy(), sheet[y:y + h, x:x + w].copy()
        nw, nh = (int(w * s), h) if rng.random() < 0.5 else (w, int(h * s))
        img[sheet > 0] = bd
        crop = cv2.resize(crop, (nw, nh), interpolation=cv2.INTER_AREA)
        cm = cv2.resize(cm, (nw, nh), interpolation=cv2.INTER_NEAREST)
        ox, oy = x + (w - nw) // 2, y + (h - nh) // 2
        roi = img[oy:oy + nh, ox:ox + nw]
        roi[cm > 0] = crop[cm > 0]
        sheet[:] = 0
        sheet[oy:oy + nh, ox:ox + nw] = cm
        return sheet.copy()
    cut &= sheet
    img[cut > 0] = bd
    sheet[cut > 0] = 0
    return sheet.copy()  # label = the whole (bad) sheet


DRAW = {"hole": draw_hole, "tear": draw_tear, "fold": draw_fold_any, "stain": draw_stain}


# ------------------------------------------- transplant of real defects
def transplant(dst, dst_sheet, src, src_mask, target_size, rng, free=True):
    """Cut a real defect, resize it (x and y independently), rotate, flip, blend it in.
    free=False (folds: the patch carries emboss pattern): keep the size within ±20% and turn by
    multiples of 90° only, so the pasted pattern still matches the sheet's pattern."""
    ys, xs = np.where(src_mask > 0)
    if len(xs) == 0:
        return None
    pad = 12
    x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
    x1, y1 = min(src.shape[1], xs.max() + pad), min(src.shape[0], ys.max() + pad)
    patch, pm = src[y0:y1, x0:x1].copy(), src_mask[y0:y1, x0:x1].copy()
    cur = max(xs.max() - xs.min(), ys.max() - ys.min(), 4)
    if free:
        s = target_size / cur
        sx, sy = s * rng.uniform(0.75, 1.33), s * rng.uniform(0.75, 1.33)
    else:
        sx = sy = rng.uniform(0.85, 1.2)
    patch = cv2.resize(patch, None, fx=sx, fy=sy, interpolation=cv2.INTER_LINEAR)
    pm = cv2.resize(pm, (patch.shape[1], patch.shape[0]), interpolation=cv2.INTER_NEAREST)
    ang = rng.uniform(0, 360) if free else 90 * rng.integers(4) + rng.uniform(-4, 4)
    ph, pw = pm.shape
    D = int(np.hypot(ph, pw)) + 4
    Mr = cv2.getRotationMatrix2D((pw / 2, ph / 2), ang, 1.0)
    Mr[:, 2] += [(D - pw) / 2, (D - ph) / 2]
    patch = cv2.warpAffine(patch, Mr, (D, D), borderMode=cv2.BORDER_REFLECT)
    pm = cv2.warpAffine(pm, Mr, (D, D), flags=cv2.INTER_NEAREST)
    if rng.random() < 0.5:
        patch, pm = patch[:, ::-1].copy(), pm[:, ::-1].copy()
    H, W = dst_sheet.shape
    if not pm.any() or D + 4 >= min(H, W):
        return None
    for _ in range(40):
        cx = int(rng.integers(D // 2 + 2, W - D // 2 - 2))
        cy = int(rng.integers(D // 2 + 2, H - D // 2 - 2))
        ox, oy = cx - D // 2, cy - D // 2
        region = dst_sheet[oy:oy + D, ox:ox + D]
        if (region[pm > 0] > 0).mean() > 0.9:
            break
    else:
        return None
    blend = cv2.dilate(pm, np.ones((9, 9), np.uint8))
    blend[:2, :] = blend[-2:, :] = 0
    blend[:, :2] = blend[:, -2:] = 0
    if rng.random() < 0.6:  # Poisson blending: keeps the defect's gradients, adopts target lighting
        out = cv2.seamlessClone(patch, dst, blend, (ox + D // 2, oy + D // 2), cv2.NORMAL_CLONE)
        dst[:] = out
    else:  # feathered alpha paste: a different blending fingerprint (domain randomisation)
        a = cv2.GaussianBlur(blend.astype(np.float32) / 255, (7, 7), 0)[..., None]
        roi = dst[oy:oy + D, ox:ox + D].astype(np.float32)
        dst[oy:oy + D, ox:ox + D] = np.clip(roi * (1 - a) + patch * a, 0, 255).astype(np.uint8)
    m = np.zeros((H, W), np.uint8)
    m[oy:oy + D, ox:ox + D] = pm
    return m


# ------------------------------------------------- photometric jitter
def photometric(img, rng):
    f = img.astype(np.float32)
    f = f * rng.uniform(0.85, 1.15) + rng.uniform(-15, 15)  # contrast, brightness
    f *= np.array([rng.uniform(0.94, 1.06) for _ in range(3)], np.float32)  # white balance
    f = 255 * (np.clip(f, 0, 255) / 255) ** rng.uniform(0.85, 1.15)  # gamma
    if rng.random() < 0.5:  # uneven light: ring-light vignette or a side gradient
        h, w = f.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        if rng.random() < 0.5:
            cx, cy = w * rng.uniform(0.3, 0.7), h * rng.uniform(0.3, 0.7)
            r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / np.hypot(w, h)
            g = 1 - rng.uniform(0.1, 0.35) * r ** 2 * 4
        else:
            a = rng.uniform(0, 2 * np.pi)
            g = 1 + rng.uniform(0.05, 0.15) * ((xx / w - 0.5) * np.cos(a) + (yy / h - 0.5) * np.sin(a)) * 2
        f *= g[..., None]
    if rng.random() < 0.4:
        f = cv2.GaussianBlur(f, (0, 0), rng.uniform(0.3, 1.2))  # focus
    f += rng.normal(0, rng.uniform(0, 4), f.shape)  # sensor noise
    return np.clip(f, 0, 255).astype(np.uint8)


def geometric(img, mask, rng, max_deg=8, zoom=0.0, persp=0.01):
    """Sheet slightly turned on the conveyor + tiny perspective. Mask follows.
    No zoom and almost no perspective on purpose: the camera height is fixed on the line, so sheet size
    and squareness ARE the signal for the "shape" class. Zooming would teach the model to ignore them."""
    h, w = mask.shape
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    jit = rng.uniform(-persp, persp, (4, 2)) * [w, h]
    M = cv2.getPerspectiveTransform(src, np.float32(src + jit))
    R = cv2.getRotationMatrix2D((w / 2, h / 2), rng.uniform(-max_deg, max_deg), rng.uniform(1 - zoom, 1 + zoom))
    M = np.vstack([R, [0, 0, 1]]) @ M
    bd = tuple(float(v) for v in np.median(np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]]), axis=0))
    img = cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=bd)
    mask = cv2.warpPerspective(mask, M, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)
    return img, mask


FLIPS = {"orig": lambda a: a, "flipx": lambda a: a[:, ::-1], "flipy": lambda a: a[::-1, :], "flipxy": lambda a: a[::-1, ::-1]}
ROTS = {  # with FLIPS: all 8 orientations of a sheet (90° turns swap width and height)
    "rot90": lambda a: np.rot90(a, 1), "rot270": lambda a: np.rot90(a, 3),
    "rot90_flipx": lambda a: np.rot90(a, 1)[:, ::-1], "rot90_flipy": lambda a: np.rot90(a, 1)[::-1, :],
}


def orientations(rot):
    return {**FLIPS, **ROTS} if rot else dict(FLIPS)


# ------------------------------------------------------------- loading
class Photo:
    def __init__(self, path, cls, size):
        self.path, self.cls = path, cls
        self.img = load(path, size)
        self.sheet = sheet_mask(self.img)
        self.mask = np.zeros(self.img.shape[:2], np.uint8)  # class_id+1 per pixel
        self.cut = self.mask  # region a transplant cuts out (tighter than the label for hand boxes)
        if cls is None:
            return
        cid = CLASSES.index(cls) + 1
        h, w = self.mask.shape
        png, txt = path.with_suffix(".png"), path.with_suffix(".txt")
        if png.exists() and png != path:
            m = cv2.resize(cv2.imread(str(png), 0), (w, h), interpolation=cv2.INTER_NEAREST)
            self.mask[m > 127] = cid
            self.label_src = "mask"
        elif cls == "shape":
            self.mask[self.sheet > 0] = cid
            self.label_src = "sheet"
        elif txt.exists():
            self.cut = np.zeros_like(self.mask)
            for line in txt.read_text().split("\n"):
                p = line.split()
                if len(p) < 5:
                    continue
                xc, yc, bw, bh = (float(v) for v in p[1:5])
                x0, y0 = max(0, int((xc - bw / 2) * w)), max(0, int((yc - bh / 2) * h))
                x1, y1 = min(w, int((xc + bw / 2) * w)), min(h, int((yc + bh / 2) * h))
                # a hand-drawn box is trusted (class from the line, so one photo can hold several classes).
                # For holes/tears keep only the opening (dark backdrop) + a fringe, so a transplant carries
                # the defect and not a block of emboss pattern.
                c_line = int(p[0])
                self.mask[y0:y1, x0:x1] = c_line + 1  # label = the box exactly as drawn
                m = np.zeros((h, w), np.uint8)
                m[y0:y1, x0:x1] = 1
                if CLASSES[c_line] in ("hole", "tear"):
                    g = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY)
                    dark = (g < 0.5 * np.median(g[self.sheet > 0])) & (m > 0)
                    if dark.sum() > 0.05 * m.sum():
                        k = odd(short_side(self.sheet) * 0.02)
                        m = cv2.dilate(dark.astype(np.uint8), np.ones((k, k), np.uint8)) & m
                self.cut[m > 0] = c_line + 1  # what a transplant cuts out
            self.label_src = "box"
        else:
            self.mask[auto_defect_mask(self.img, self.sheet) > 0] = cid
            self.label_src = "auto"


class Crop:
    """A defect-free rectangle cut from a defect photo, used as an extra clean sheet."""
    def __init__(self, photo, rng, tries=60):
        self.cls, self.path, self.ok = None, photo.path, False
        x, y, w, h = cv2.boundingRect(photo.sheet)
        inner = cv2.erode(photo.sheet, np.ones((odd(min(w, h) * 0.05),) * 2, np.uint8))
        bad = cv2.dilate((photo.mask > 0).astype(np.uint8), np.ones((odd(min(w, h) * 0.06),) * 2, np.uint8))
        for _ in range(tries):
            cw, ch = int(w * rng.uniform(0.35, 0.7)), int(h * rng.uniform(0.35, 0.7))
            cx, cy = x + int(rng.integers(0, max(1, w - cw))), y + int(rng.integers(0, max(1, h - ch)))
            if inner[cy:cy + ch, cx:cx + cw].min() > 0 and bad[cy:cy + ch, cx:cx + cw].max() == 0:
                H, W = photo.img.shape[:2]
                s = min(W / cw, H / ch)  # zoom the crop back to the photo size: paper fills the frame
                self.img = cv2.resize(photo.img[cy:cy + ch, cx:cx + cw], (int(cw * s), int(ch * s)), interpolation=cv2.INTER_LINEAR)
                self.sheet = np.full(self.img.shape[:2], 255, np.uint8)
                self.mask = np.zeros(self.img.shape[:2], np.uint8)
                self.ok = True
                return


def list_imgs(d):
    return sorted(p for p in d.glob("*") if p.suffix.lower() in IMG_EXT and not (p.suffix.lower() == ".png" and p.with_suffix(".jpg").exists()))


def load_set(root, size):
    good = [Photo(p, None, size) for p in list_imgs(root / "good")] if (root / "good").exists() else []
    defects = {}
    for c in CLASSES:
        d = root / "defects" / c
        if d.exists():
            defects[c] = [Photo(p, c, size) for p in list_imgs(d)]
    return good, defects


# --------------------------------------------------------------- writer
class Writer:
    def __init__(self, out):
        self.out = out
        self.rows = []
        self.count = 0
        for s in ("train", "val", "test"):
            for k in ("images", "labels", "masks"):
                (out / k / s).mkdir(parents=True, exist_ok=True)

    def save(self, split, img, mask, **meta):
        name = f"{split}_{self.count:05d}"
        self.count += 1
        cv2.imwrite(str(self.out / "images" / split / f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(str(self.out / "masks" / split / f"{name}.png"), mask)
        lines = yolo_lines(mask)
        (self.out / "labels" / split / f"{name}.txt").write_text("\n".join(lines) + ("\n" if lines else ""))
        self.rows.append({"file": name, "split": split, "n_boxes": len(lines), **meta})

    def finish(self):
        keys = ["file", "split", "method", "source", "cls", "severity", "transform", "n_boxes"]
        with open(self.out / "manifest.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
            w.writeheader()
            w.writerows(self.rows)
        names = "\n".join(f"  {i}: {c}" for i, c in enumerate(CLASSES))
        (self.out / "data.yaml").write_text(
            f"# no path: line on purpose, Ultralytics then uses this file's folder (zip-friendly)\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n{names}\n"
        )


def dataset_stats(out):
    """Boxes per class and split, defect-free share, box size: check the balance before training."""
    rows = []
    for split in ("train", "val", "test"):
        files = list((out / "labels" / split).glob("*.txt"))
        n_empty = 0
        for f in files:
            lines = [l.split() for l in f.read_text().split("\n") if l.strip()]
            n_empty += not lines
            for p in lines:
                rows.append((split, CLASSES[int(p[0])], float(p[3]) * float(p[4])))
        rows.append((split, "_images", len(files)))
        rows.append((split, "_defect_free", n_empty))
    st = {}
    for split, c, v in rows:
        d = st.setdefault(split, {})
        if c.startswith("_"):
            d[c[1:]] = int(v)
        else:
            e = d.setdefault(c, {"boxes": 0, "area": []})
            e["boxes"] += 1
            e["area"].append(v)
    lines = ["split   class        boxes  median box (% of image)"]
    for split, d in st.items():
        lines.append(f"{split:7s} images={d.get('images', 0)}  defect-free={d.get('defect_free', 0)}")
        for c in CLASSES:
            if c in d:
                lines.append(f"{'':7s} {c:12s} {d[c]['boxes']:5d}  {np.median(d[c]['area']) * 100:6.2f}")
    txt = "\n".join(lines)
    (out / "stats.txt").write_text(txt + "\n")
    print(txt)
    return txt


def preview(out, n=12, seed=0):
    files = sorted((out / "images" / "train").glob("*.jpg"))
    files = [files[i] for i in np.random.default_rng(seed).permutation(len(files))[:n]]
    tiles = []
    colors = [(0, 0, 255), (0, 165, 255), (255, 0, 0), (0, 200, 0), (255, 0, 255)]
    for f in files:
        img = cv2.imread(str(f))
        h, w = img.shape[:2]
        for line in (out / "labels" / "train" / f"{f.stem}.txt").read_text().split("\n"):
            p = line.split()
            if len(p) == 5:
                c, xc, yc, bw, bh = int(p[0]), *map(float, p[1:])
                cv2.rectangle(img, (int((xc - bw / 2) * w), int((yc - bh / 2) * h)), (int((xc + bw / 2) * w), int((yc + bh / 2) * h)), colors[c], 3)
                cv2.putText(img, CLASSES[c], (int((xc - bw / 2) * w), max(20, int((yc - bh / 2) * h) - 6)), 0, 0.9, colors[c], 2)
        tiles.append(cv2.resize(img, (400, 300)))
    while len(tiles) % 4:
        tiles.append(np.zeros((300, 400, 3), np.uint8))
    if tiles:
        grid = np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)])
        cv2.imwrite(str(out / "preview.jpg"), grid)


def label_check(out, photos):
    d = out / "label_check"
    d.mkdir(exist_ok=True)
    for p in photos:
        img = p.img.copy()
        img[p.mask > 0] = (0.5 * img[p.mask > 0] + [0, 0, 127]).astype(np.uint8)
        for c, x0, y0, x1, y1 in boxes_from_mask(p.mask):
            cv2.rectangle(img, (int(x0), int(y0)), (int(x1), int(y1)), (0, 0, 255), 2)
        cv2.putText(img, f"{p.cls} [{p.label_src}]", (10, 30), 0, 1, (0, 255, 255), 2)
        cv2.imwrite(str(d / f"{p.cls}_{p.path.stem}.jpg"), img)


# ----------------------------------------------------------------- main
def split_list(items, rng, fr):
    idx = rng.permutation(len(items))
    n_tr = int(round(len(items) * fr[0]))
    n_va = int(round(len(items) * fr[1]))
    if len(items) >= 3:
        n_va = max(1, n_va)
        n_tr = min(n_tr, len(items) - n_va - (1 if fr[2] > 0 else 0))
    pick = lambda a, b: [items[i] for i in idx[a:b]]
    return pick(0, n_tr), pick(n_tr, n_tr + n_va), pick(n_tr + n_va, len(items))


def generate(args):
    rng = np.random.default_rng(args.seed)
    inp, out = Path(args.input), Path(args.out)
    if out.exists() and args.clean:
        shutil.rmtree(out)
    W = Writer(out)

    good, defects = load_set(inp, args.size)
    label_check(out, [p for v in defects.values() for p in v])
    empty = [f"{p.cls}/{p.path.name}" for v in defects.values() for p in v if not p.mask.any()]
    if empty:  # a defect photo without a label would teach the model "this defect is good": drop it
        print(f"WARNING: no defect found in {len(empty)} photo(s), SKIPPED. Label them by hand (.txt box): {empty}")
        for c in defects:
            defects[c] = [p for p in defects[c] if p.mask.any()]
    has_test = (inp / "test").exists()
    # 1. split by PHYSICAL photo, before any augmentation, so no flip of a test photo leaks into train
    fr = (0.75, 0.25, 0.0) if has_test else tuple(args.split)
    pools = {s: {"good": [], **{c: [] for c in CLASSES}} for s in ("train", "val", "test")}
    for key, items in [("good", good)] + list(defects.items()):
        tr, va, te = split_list(items, rng, fr)
        pools["train"][key], pools["val"][key], pools["test"][key] = tr, va, te
    if has_test:
        tg, td = load_set(inp / "test", args.size)
        pools["test"]["good"] = tg
        for c, v in td.items():
            pools["test"][c] = v

    # 2. real photos: x/y flips for train and val; test keeps originals only (honest KPI count)
    for split in ("train", "val", "test"):
        ORI = orientations(getattr(args, "rot", False))
        flips = ["orig"] if split == "test" and not args.test_flips else list(ORI)
        for key, items in pools[split].items():
            for p in items:
                for fname in flips:
                    f = ORI[fname]
                    W.save(split, np.ascontiguousarray(f(p.img)), np.ascontiguousarray(f(p.mask)),
                           method="real", source=p.path.name, cls=key, severity="", transform=fname)

    # 3. synthetic train images: real defects transplanted at new sizes + procedural defects
    train_good = pools["train"]["good"]
    train_def = [p for k in CLASSES for p in pools["train"].get(k, [])]
    # Few clean sheets? Two more sources of backgrounds, both honest about their labels:
    #  - defect photos as canvases: their own real defects stay labelled, synthetic ones are added;
    #  - clean crops: rectangles of a defect photo that touch no labelled defect -> extra negatives.
    clean = [Crop(p, rng) for p in train_def for _ in range(getattr(args, "crops", 3))]
    clean = [c for c in clean if c.ok]
    canvases = train_good + (train_def if getattr(args, "defect_canvas", True) else [])
    # Crops are ALSO canvases for defects: otherwise "zoomed-in paper" would only ever be defect-free
    # and the model could learn the shortcut "zoomed = good" instead of looking for defects.
    canvases_crop = clean
    negatives = train_good + clean
    print(f"Canvases: {len(train_good)} clean sheets + {len(canvases) - len(train_good)} defect photos "
          f"+ {len(clean)} clean crops; negatives: {len(train_good)} clean sheets + {len(clean)} clean crops")
    if not canvases:
        print("No photos in train: skipping synthetic images.")
    classes = [c for c in args.classes if c in CLASSES]
    for i in range(args.n if canvases else 0):
        neg = negatives and rng.random() < args.good_frac  # defect-free example (fights false rejects)
        # Same crop share (50%) among defect and defect-free images, so zoom level says nothing about the label.
        use_crop = bool(clean) and rng.random() < 0.5
        if neg:
            pool = clean if use_crop or not train_good else train_good
        else:
            pool = canvases_crop if use_crop else canvases
        base = pool[rng.integers(len(pool))]
        img, sheet = base.img.copy(), base.sheet.copy()
        mask = base.mask.copy()  # real defects already on the canvas stay labelled
        if neg:
            cls_tag, sev, method = "good", "", "clean_crop" if isinstance(base, Crop) else "aug_good"
        else:
            n_def = 2 if rng.random() < 0.15 else 1
            n_added = 0
            for _ in range(n_def * 4):  # up to 4 tries per defect to get a VISIBLE one
                if n_added >= n_def:
                    break
                before = img.copy()
                c = classes[rng.integers(len(classes))]
                sev = args.severities[rng.integers(len(args.severities))]
                if c == "fold" and sev == "small":  # a 3-6% crease is invisible on embossed paper: unlearnable label
                    sev = "medium"
                lo, hi = (SHAPE_SEVERITY if c == "shape" else SEVERITY)[sev]
                frac = rng.uniform(lo, hi)
                size = frac * short_side(sheet)
                cid = CLASSES.index(c) + 1
                donors = [p for k in CLASSES for p in pools["train"].get(k, []) if (p.mask == cid).any()]
                m, method = None, "procedural"
                if c != "shape" and donors and rng.random() < args.transplant_frac:
                    d = donors[rng.integers(len(donors))]
                    n_c, lab = cv2.connectedComponents((d.cut == cid).astype(np.uint8))
                    one = (lab == rng.integers(1, n_c)).astype(np.uint8) * 255  # one defect of that class
                    if c == "fold":  # keep the donor's sheet edge and backdrop out of the patch
                        one &= cv2.erode(d.sheet, np.ones((odd(short_side(d.sheet) * 0.04),) * 2, np.uint8))
                        if not one.any():
                            one = None
                    m = None if one is None else transplant(img, sheet, d.img, one, size, rng, free=(c != "fold"))
                    method = "transplant"
                if m is None:
                    method = "procedural"
                    if c == "shape":
                        if mask.any() or isinstance(base, Crop):  # real defects would lose their labels / no sheet outline
                            continue
                        m = draw_shape(img, sheet, frac, rng)
                        mask[mask > 0] = 0  # sheet changed: keep only the shape label
                    else:
                        m = DRAW[c](img, sheet, size, rng)
                if c != "shape" and visibility(before, img, m) < getattr(args, "min_vis", 0):
                    img[:] = before  # the label would be a defect nobody can see: undo and retry
                    VIS_LOG.append(0)
                    continue
                VIS_LOG.append(1)
                mask[(m > 0) & (mask == 0)] = CLASSES.index(c) + 1
                n_added += 1
            if base.cls is not None:
                method += "_on_defect_photo"
            cls_tag = "+".join(sorted({CLASSES[v - 1] for v in np.unique(mask) if v}))
        ORI = orientations(getattr(args, "rot", False))
        fname = list(ORI)[rng.integers(len(ORI))]
        img, mask = np.ascontiguousarray(ORI[fname](img)), np.ascontiguousarray(ORI[fname](mask))
        if getattr(args, "geo", True):
            img, mask = geometric(img, mask, rng)
        img = photometric(img, rng)
        W.save("train", img, mask, method=method, source=base.path.name, cls=cls_tag, severity=sev, transform=fname)

    if VIS_LOG:
        print(f"Visibility filter (min {getattr(args, 'min_vis', 0)}): dropped {VIS_LOG.count(0)} of {len(VIS_LOG)} synthetic defects as invisible")
    W.finish()
    preview(out, seed=args.seed)
    stats = dataset_stats(out)
    counts = {}
    for r in W.rows:
        counts.setdefault(r["split"], {}).setdefault(r["method"], 0)
        counts[r["split"]][r["method"]] += 1
    print(f"Wrote {W.count} images to {out}")
    for s, c in counts.items():
        print(f"  {s}: {c}")
    print("Check out/label_check/ (auto labels) and out/preview.jpg before training.")
    return counts


# ------------------------------------------------------------- demo data
def make_fake_raw(root, rng, n_good=12, n_per=10):
    """Fake 'photos' (embossed white sheet on dark cloth) only to test the plumbing."""
    def sheet_photo():
        h, w = 768, 1024
        img = np.full((h, w, 3), 28, np.uint8) + rng.integers(0, 8, (h, w, 3)).astype(np.uint8)
        sw, sh = int(w * rng.uniform(0.55, 0.7)), int(h * rng.uniform(0.6, 0.75))
        x, y = (w - sw) // 2 + rng.integers(-40, 40), (h - sh) // 2 + rng.integers(-30, 30)
        paper = np.full((sh, sw), 235, np.float32) + rng.normal(0, 4, (sh, sw))
        yy, xx = np.mgrid[0:sh, 0:sw]
        paper -= 10 * ((np.sin(xx / 6) * np.sin(yy / 6)) > 0.7)  # emboss dot pattern
        img[y:y + sh, x:x + sw] = np.clip(paper, 0, 255).astype(np.uint8)[..., None]
        return img
    (root / "good").mkdir(parents=True)
    for i in range(n_good):
        cv2.imwrite(str(root / "good" / f"g{i:02d}.jpg"), sheet_photo())
    for c in CLASSES:
        d = root / "defects" / c
        d.mkdir(parents=True)
        for i in range(n_per):
            img = sheet_photo()
            sheet = sheet_mask(img)
            size = rng.uniform(0.06, 0.15) * short_side(sheet)
            (draw_shape(img, sheet, 0.08, rng) if c == "shape" else DRAW[c](img, sheet, size, rng))
            cv2.imwrite(str(d / f"{c}{i:02d}.jpg"), img)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default="data/raw")
    ap.add_argument("--out", default="data/synth")
    ap.add_argument("--n", type=int, default=800, help="synthetic train images")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--size", type=int, default=1024, help="max image side in px")
    ap.add_argument("--split", type=float, nargs=3, default=[0.6, 0.2, 0.2], help="train val test, by physical photo")
    ap.add_argument("--classes", nargs="+", default=CLASSES)
    ap.add_argument("--severities", nargs="+", default=list(SEVERITY))
    ap.add_argument("--good-frac", type=float, default=0.3, help="share of synthetic images left defect-free")
    ap.add_argument("--transplant-frac", type=float, default=0.6, help="share of defects cut from real photos")
    ap.add_argument("--no-geo", dest="geo", action="store_false", help="turn off small tilt/zoom/perspective on synthetic images")
    ap.add_argument("--crops", type=int, default=3, help="clean-crop attempts per training defect photo (extra negatives)")
    ap.add_argument("--no-defect-canvas", dest="defect_canvas", action="store_false", help="paste synthetic defects on clean sheets only")
    ap.add_argument("--min-vis", type=float, default=12, help="drop synthetic defects whose mean grey change is below this (0 = keep all)")
    ap.add_argument("--rot", action="store_true", help="add 90/270 deg rotations: 8 orientations per real photo instead of 4")
    ap.add_argument("--test-flips", action="store_true", help="also flip test photos (inflates n, off by default)")
    ap.add_argument("--clean", action="store_true", help="delete --out first")
    ap.add_argument("--demo", action="store_true", help="run on fake photos to test the script")
    args = ap.parse_args()
    if args.demo:
        tmp = Path(tempfile.mkdtemp())
        make_fake_raw(tmp / "raw", np.random.default_rng(0))
        args.input, args.clean = str(tmp / "raw"), True
        args.out = args.out if args.out != "data/synth" else str(tmp / "synth")
        args.n = min(args.n, 2000)
    generate(args)


if __name__ == "__main__":
    main()
