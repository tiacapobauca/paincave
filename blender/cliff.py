"""Textura repetible de penya calcària de Mallorca (assets/cliff.webp): esquetlleres i canals verticals,
forats, estrats i taques d'òxid. Tot procedural (soroll periòdic), sense cap foto."""
import numpy as np
from PIL import Image
N = 1024
rng = np.random.default_rng(7)
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
def noise(kx, ky, p=1.6, hi=200):            # kx, ky: freqüències característiques (més ky baix = més vertical)
    r = np.sqrt((fx / kx) ** 2 + (fy / ky) ** 2)
    a = np.where((r > 0) & (np.hypot(fx, fy) < hi), 1 / (1 + r ** 2) ** p, 0) * (1 - np.exp(-(r * 1.5) ** 2))
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * a).real
    return (n - n.mean()) / n.std()
def warp(a, dx, dy):
    y, x = np.mgrid[0:N, 0:N]; return a[(y + dy).astype(int) % N, (x + dx).astype(int) % N]
big, w1, w2 = noise(3, 3), noise(5, 5), noise(5, 5)
flute = warp(-np.abs(noise(16, 3.2, 1.8)), w1 * 14, w2 * 14)      # arestes agudes verticals
fine = warp(-np.abs(noise(46, 12, 1.6)), w1 * 8, w2 * 8)
strat = warp(-np.abs(noise(2.2, 13, 2.0)), w2 * 12, w1 * 16)
crack = np.clip(1 - np.abs(warp(noise(9, 5, 1.9), w1 * 20, w2 * 20)) * 28, 0, 1) * (noise(4, 4) > 0.1)
holes = np.clip((warp(noise(30, 24, 2.2), w1 * 6, w2 * 6) - 1.75) * 2.2, 0, 1) * np.clip(big + 0.6, 0, 1)
h = big * 0.5 + flute * 1.0 + strat * 0.55 + fine * 0.35 + noise(110, 90, 1.2, 400) * 0.1 - crack * 0.9 - holes * 2.0
def blur(a, s): return np.fft.ifft2(np.fft.fft2(a) * np.exp(-(fx ** 2 + fy ** 2) * 2 * (np.pi * s / N) ** 2)).real
ao = np.clip(1 + (h - blur(h, 9)) * 0.11 + (h - blur(h, 34)) * 0.085, 0.38, 1.2)
g = np.clip(0.60 + 0.035 * big + 0.03 * noise(60, 60), 0, 1)
rgb = np.stack([g * 1.0, g * 0.985, g * 0.945], -1)
ox = np.clip(warp(noise(10, 2.6, 1.8), w1 * 10, 0) - 1.1, 0, 1)[..., None] * 0.4        # taques d'òxid que regalimen
rgb = rgb * (1 - ox) + np.array([0.66, 0.53, 0.40]) * ox
dk = np.clip(warp(noise(20, 2.2, 1.8), w2 * 8, 0) - 0.9, 0, 1)[..., None] * 0.4          # regalims foscos (algues)
rgb = rgb * (1 - dk) + np.array([0.36, 0.36, 0.35]) * dk
Image.fromarray((np.clip(rgb * ao[..., None], 0, 1) * 255).astype('uint8')).save('assets/cliff.webp', quality=84, method=6)
