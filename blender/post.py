"""Retocs de textures sense Blender (numpy + pillow). S'executa després de build.py:  python3 blender/post.py
  · fulles: branquetes més plenes (cada sprite es repeteix girat a sota) i color estès sota la transparència,
    perquè els mipmaps no s'enfosqueixin (abans les plantes es veien negres de lluny)
  · siluetes d'arbres: ja no cal la imatge (l'app les dibuixa en arrencar a partir dels mateixos models)
  · paret seca mallorquina: pedra calcària poligonal amb junts fosques, relleu i peces de mides diferents
"""
import os, sys, numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')

def bleed(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32); al = a[..., 3:] / 255
    acc, w = a[..., :3] * al, al.copy(); out, ow = acc.copy(), w.copy()
    lv = [(acc, w)]
    while min(lv[-1][0].shape[:2]) > 1:
        c, q = lv[-1]; h, k = c.shape[0] // 2 * 2, c.shape[1] // 2 * 2
        f = lambda m: (m[:h:2, :k:2] + m[1:h:2, :k:2] + m[:h:2, 1:k:2] + m[1:h:2, 1:k:2]) / 4
        lv.append((f(c), f(q)))
    col = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)
    for c, q in lv[-2::-1]:
        up = np.repeat(np.repeat(col, 2, 0), 2, 1)[:c.shape[0], :c.shape[1]]
        t = np.clip(q * 4, 0, 1); col = up * (1 - t) + c / np.maximum(q, 1e-6) * t
    rgb = np.where(al > 0.5, a[..., :3], col)
    return Image.fromarray(np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8), 'RGBA')

def save(im, name, q): im.save(os.path.join(A, name + '.webp'), quality=q, exact=True, method=6)

def leaves():
    im = Image.open(os.path.join(A, 'leaves.webp')).convert('RGBA'); C = 256; out = Image.new('RGBA', im.size)
    full = {0: (-38, 34, -17, 19), 1: (-42, 40, -20, 22), 2: (-40, 38, -20, 18), 3: (-46, 44, -26, 24), 4: (-30, 28)}
    for k in range(8):
        x, y = k % 4 * C, k // 4 * C; cell = im.crop((x, y, x + C, y + C)); acc = Image.new('RGBA', (C, C))
        for i, a in enumerate(full.get(k, ())):
            r = bleed(cell).rotate(a, Image.BICUBIC, center=(C / 2, C * 0.86)); m = np.asarray(r).astype(np.float32).copy()
            m[..., :3] *= 0.74 + 0.07 * i; m[:3, :, 3] = 0; m[-3:, :, 3] = 0; m[:, :3, 3] = 0; m[:, -3:, 3] = 0
            acc.alpha_composite(Image.fromarray(m.astype(np.uint8), 'RGBA'))
        acc.alpha_composite(cell); out.paste(bleed(acc), (x, y))
    save(out, 'leaves', 88)

def stone(W=1024, H=256, seed=4):
    """4 × 1 m, repetible en horitzontal"""
    R = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W * 4, yy / H
    def noise(f, s):
        n = np.random.default_rng(s).random((int(f) + 2, int(4 * f)), dtype=np.float32); n = np.concatenate([n, n[:, :1]], 1)
        a, b = u * f, v * f; i, j = a.astype(int), b.astype(int); p, q = a - i, b - j; p = p * p * (3 - 2 * p); q = q * q * (3 - 2 * q)
        return (n[j, i] * (1 - p) + n[j, i + 1] * p) * (1 - q) + (n[j + 1, i] * (1 - p) + n[j + 1, i + 1] * p) * q
    fb = lambda f, s: noise(f, s) * 0.5 + noise(f * 2, s + 1) * 0.28 + noise(f * 4, s + 2) * 0.15 + noise(f * 8, s + 3) * 0.07
    pts, rad = [], []                                   # pedres grosses primer, després farciment petit
    for r, n in ((0.17, 1500), (0.115, 5000), (0.06, 7000)):
        for _ in range(n):
            p = R.random(2) * (4, 1.0)
            if all(np.hypot(min(abs(p[0] - q[0]), 4 - abs(p[0] - q[0])) * 0.86, (p[1] - q[1]) * 1.15) > (r + s) * 0.86 for q, s in zip(pts, rad)): pts.append(p); rad.append(r)
    wu, wv = u + (fb(5, 1) - 0.5) * 0.09, v + (fb(5, 9) - 0.5) * 0.09
    d1 = np.full((H, W), 9, np.float32); d2 = d1.copy(); idc = np.zeros((H, W), int)
    for i, (p, r) in enumerate(zip(pts, rad)):
        dx = np.abs(wu - p[0]) % 4; dx = np.minimum(dx, 4 - dx); d = np.hypot(dx * 0.86, (wv - p[1]) * 1.15) - r
        m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); idc = np.where(m, i, idc)
    e = (d2 - d1) / 2; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    jw = 0.4 + 2.2 * fb(8, 70) ** 2; inn = sm(0.002, 0.012, e / jw); dome = np.sqrt(np.clip(e / 0.06, 0, 1))
    tilt = R.normal(0, 1, (len(pts), 2)); cu = np.array([p[0] for p in pts]); cv = np.array([p[1] for p in pts])
    du = (wu - cu[idc] + 2) % 4 - 2
    hgt = inn * (0.45 + 0.4 * dome + 0.8 * (tilt[idc, 0] * du + tilt[idc, 1] * (wv - cv[idc])) + 0.25 * fb(9, 20) + 0.12 * fb(28, 30))
    tone = R.uniform(0.5, 1.2, len(pts))[idc]; warm = R.uniform(0, 1, len(pts))[idc][..., None]
    base = np.array([0.47, 0.45, 0.415]) * (1 - warm * 0.6) + np.array([0.52, 0.43, 0.31]) * warm * 0.6
    col = base * (tone * (0.72 + 0.5 * fb(7, 40)) * (0.86 + 0.28 * fb(30, 50)))[..., None]
    li = sm(0.55, 0.66, fb(6, 60))[..., None]; col = col * (1 - li * 0.4) + np.array([0.6, 0.58, 0.5]) * li * 0.4      # líquens
    col = col * (0.62 + 0.38 * dome)[..., None]; col = col * inn[..., None] + np.array([0.085, 0.075, 0.06]) * (1 - inn[..., None])
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.maximum(col, 0), 1 / 2.4) - 0.055)
    save(Image.fromarray((np.clip(srgb, 0, 1) * 255).astype(np.uint8)), 'stone', 84)
    gx = (np.roll(hgt, 1, 1) - np.roll(hgt, -1, 1)) * 3; gy = (np.roll(hgt, 1, 0) - np.roll(hgt, -1, 0)) * 3; L = np.sqrt(gx * gx + gy * gy + 1)
    save(Image.fromarray(((np.dstack([gx / L, gy / L, 1 / L]) * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)), 'stoneN', 88)

if __name__ == '__main__':
    leaves(); stone(); 
    import json; p = os.path.join(A, 'g3.json'); m = json.load(open(p)); m['v'] += 1; m['tex'] = [t for t in m['tex'] if t not in ('impostors', 'cliff')] + ['cliff']   # cliff.webp: blender/cliff.py
    json.dump(m, open(p, 'w'), separators=(',', ':'))
    if os.path.exists(os.path.join(A, 'impostors.webp')): os.remove(os.path.join(A, 'impostors.webp'))
