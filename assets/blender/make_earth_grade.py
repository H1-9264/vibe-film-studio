# -*- coding: utf-8 -*-
"""Bake the V2 'Earth actor' textures from the Apollo-17 un-projection (assets/earth_equirect.jpg):
   assets/earth_day.jpg    graded day map: sea #0E3A78->#1E63B4, land desaturated grey-green #6E7C5A, clouds pale blue-white
   assets/earth_lights.jpg night city-light emission map (warm gold #FFE9B0), clustered along coasts, sparse inland
"""
import numpy as np, os
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
SRC = os.path.join(ASSETS, "earth_equirect.jpg")
rng = np.random.default_rng(20261219)
W, H = 4096, 2048

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def hex3(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)

def gblur(arr, sigma):
    if sigma <= 0: return arr
    r = max(1, int(round(sigma * 1.7)))
    out = arr.astype(np.float32)
    for ax in (0, 1):
        for _ in range(3):
            pad = [(0, 0), (0, 0)]; pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode='edge'), axis=ax, dtype=np.float64)
            n = out.shape[ax]
            if ax == 0: out = ((c[2 * r + 1:2 * r + 1 + n] - c[0:n]) / (2 * r + 1)).astype(np.float32)
            else:       out = ((c[:, 2 * r + 1:2 * r + 1 + n] - c[:, 0:n]) / (2 * r + 1)).astype(np.float32)
    return out

def blur8(arr, r):
    a = np.clip(arr * 255, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0

def fbm(shape, octaves):
    h, w = shape
    out = np.zeros(shape, dtype=np.float32); tot = 0.0
    for (cx, wt) in octaves:
        cy = max(1, int(round(cx * h / w)))
        g = rng.random((cy, cx)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += wt * np.asarray(im).astype(np.float32) / 255.0
        tot += wt
    return out / tot

a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32) / 255.0
R, G, B = a[..., 0], a[..., 1], a[..., 2]
lum = 0.2126 * R + 0.7152 * G + 0.0722 * B
blueish = (B - R) / (lum + 0.02)          # ocean haze ~ +0.25, clouds ~ +0.05..0.15, land ~ -0.3

# ------------------------------------------------------------------ day grade
cloud_w = smoothstep(0.50, 0.80, lum) * (1 - smoothstep(0.20, 0.36, blueish))
sea_raw = smoothstep(0.22, 0.36, blueish)
sea_w = sea_raw * (1 - cloud_w)
land_raw = smoothstep(0.105, 0.005, blueish)
land_w = land_raw * (1 - cloud_w) * (1 - sea_w)

sea_lo, sea_mid, sea_hi = hex3("#08265C"), hex3("#0E3A78"), hex3("#1E63B4")
t = np.clip((lum - 0.24) / (0.52 - 0.24), 0, 1)[..., None]
sea_col = np.where(t < 0.5, sea_lo + (sea_mid - sea_lo) * (t * 2), sea_mid + (sea_hi - sea_mid) * (t * 2 - 1))
# keep the photo's ocean texture detail (swirls / cloud shadows): modulate around the palette colour
detail = np.clip(lum / 0.36, 0.35, 1.9)[..., None]
sea_col = np.clip(sea_col * (0.55 + 0.55 * detail), 0, 1)

land_lo, land_hi = hex3("#39432F"), hex3("#8A9672")
t_land = np.clip((lum - 0.22) / (0.55 - 0.22), 0, 1)[..., None]
land_col = land_lo + (land_hi - land_lo) * t_land

cl_lo, cl_hi = hex3("#93ADD8"), hex3("#E3EDFC")
t_cl = np.clip((lum - 0.52) / (0.30), 0, 1)[..., None]
cloud_col = cl_lo + (cl_hi - cl_lo) * t_cl

out = a.copy()
out = out * (1 - land_w[..., None]) + land_col * land_w[..., None]
out = out * (1 - sea_w[..., None]) + sea_col * sea_w[..., None]
out = out * (1 - cloud_w[..., None]) + cloud_col * cloud_w[..., None]
out = np.clip(out, 0, 1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(os.path.join(ASSETS, "earth_day.jpg"), quality=94, subsampling=0)

# ------------------------------------------------------------------ night lights
land_b = gblur(land_w, 3.0)
sea_b = gblur(sea_w, 16.0)
land_m = smoothstep(0.18, 0.52, land_b)
coast = np.clip(1.0 - np.abs(sea_b - 0.5) * 2.7, 0, 1)            # 1 at coastline
coast_m = smoothstep(0.35, 0.95, gblur(coast, 9.0))

c1 = fbm((H, W), [(16, 1.0), (34, 0.55), (72, 0.30)])
c2 = fbm((H, W), [(64, 1.0), (140, 0.5)])
clusters = 0.62 + 0.38 * smoothstep(0.22, 0.52, c1) * (0.50 + 0.50 * smoothstep(0.30, 0.70, c2))
uu = (np.arange(W, dtype=np.float32) + 0.5) / W
front = smoothstep(0.02, 0.30, np.cos((uu - 0.5) * 2 * np.pi))     # no lights on the smeared back hemisphere
vv = (np.arange(H, dtype=np.float32) + 0.5) / H
lat = (0.5 - vv) * 180.0
latm = smoothstep(66, 56, np.abs(lat)) * (0.35 + 0.65 * smoothstep(-12, 8, lat))   # no polar lights, fewer in the far south
density = np.clip(land_m * clusters * (0.30 + 0.85 * coast_m) * front[None, :] * latm[:, None], 0, 1)
sel = (land_m > 0.5) & (front[None, :] > 0.5) & (latm[:, None] > 0.3)
print("land coverage: %.3f  density>0.05: %.3f  mean density on visible land: %.3f  coverage_visible_land: %.2f%%" % ((land_m > 0.5).mean(), (density > 0.05).mean(), density[sel].mean(), 100.0 * sel.mean()))

def points(n, sigma):
    g = np.zeros((H, W), dtype=np.float32)
    ys = rng.integers(0, H, n); xs = rng.integers(0, W, n)
    keep = rng.random(n) < np.clip(density[ys, xs] * 1.5, 0, 1)
    ys, xs = ys[keep], xs[keep]
    amp = 0.30 + 0.70 * rng.random(len(ys)) ** 1.8
    np.add.at(g, (ys, xs), amp.astype(np.float32))
    return gblur(g, sigma) * (2 * np.pi * sigma * sigma)

L1 = points(1900000, 0.95)   # fine dust of small towns
L2 = points(280000, 1.9)     # city cores
L3 = points(34000, 4.2)      # metros glow
L = np.clip(0.50 * L1 + 0.95 * L2 + 1.30 * L3, 0, 1.6)
core = smoothstep(0.55, 1.1, L)
gold_hi, gold_mid, gold_lo = hex3("#FFE9B0"), hex3("#FFC061"), hex3("#E8892A")
t1 = smoothstep(0.04, 0.42, L)[..., None]
col = gold_lo[None, None, :] * (1 - t1) + gold_mid[None, None, :] * t1
col = col * (1 - core[..., None]) + gold_hi[None, None, :] * core[..., None]
lights = np.clip(col * np.clip(L, 0, 1)[..., None], 0, 1)
halo = gblur(L, 6.0) * 0.55
lights = np.clip(lights + gold_mid[None, None, :] * halo[..., None] * 0.8, 0, 1)
Image.fromarray((lights * 255 + 0.5).astype(np.uint8)).save(os.path.join(ASSETS, "earth_lights.jpg"), quality=94, subsampling=0)

# previews
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).resize((1400, 700), Image.LANCZOS).save(os.path.join(HERE, "_tmp", "prev_day.jpg"), quality=86)
Image.fromarray((lights * 255 + 0.5).astype(np.uint8)).resize((1400, 700), Image.LANCZOS).save(os.path.join(HERE, "_tmp", "prev_lights.jpg"), quality=86)
# crop of the front-hemisphere centre (Africa) 1:1 at 700 px
cx, cy = int(W * 0.465), int(H * 0.44)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).crop((cx - 350, cy - 350, cx + 350, cy + 350)).save(os.path.join(HERE, "_tmp", "prev_day_crop.jpg"), quality=88)
Image.fromarray((lights * 255 + 0.5).astype(np.uint8)).crop((cx - 350, cy - 350, cx + 350, cy + 350)).save(os.path.join(HERE, "_tmp", "prev_lights_crop.jpg"), quality=88)
print("done", out.shape)
