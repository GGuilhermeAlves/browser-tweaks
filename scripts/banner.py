# Run from the repository root: python3 scripts/banner.py  (needs numpy, pillow and the Unifont font)
# Pixel-art banner for the collection: the three icons as "cartridges" under a
# night sky, title in Unifont. Painted at 400x132 and scaled 4x (nearest).
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, S = 400, 84, 4
hexc = lambda h: np.array([int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)], float)
B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
TH = np.tile(B, (H // 4 + 1, W // 4 + 1))[:H, :W]
yy, xx = np.mgrid[0:H, 0:W]
def ramp(t, cols):
    cols = [hexc(c) for c in cols]; n = len(cols) - 1
    v = np.clip(t, 0, 1) * n; i = np.minimum(np.floor(v).astype(int), n - 1); f = v - i
    return np.stack(cols)[i + (f > TH)]
# sky: the three brand colours blended left→right (teal, night blue, wine) over a dark top
base = ramp(yy / H, ['#0c0d14', '#121628', '#1a1f38'])
img = base.copy()
for cx, col in ((200, '#2b3a6b'),):
    g = np.clip(1 - np.hypot((xx - cx) / 190, (yy - 92) / 60), 0, 1) ** 1.4
    lit = ramp(g, ['#000000', col]) if False else None
    mix = (g[..., None] > TH[..., None] * 1.0) & (g[..., None] > .08)
    img = np.where(mix, img * .45 + hexc(col) * .55, img)
rng = np.random.default_rng(3)
for _ in range(70):
    x, y = rng.integers(0, W), rng.integers(0, 60)
    if TH[y, x] < .5: img[y, x] = hexc('#d9dcf0') * (.4 + .6 * rng.random())
FONT = ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf', 16)
def text_mask(t):
    tmp = Image.new('1', (600, 18), 0); d = ImageDraw.Draw(tmp); d.fontmode = '1'
    d.text((0, 0), t, font=FONT, fill=1); bb = tmp.getbbox()
    return np.array(tmp.crop((bb[0], 0, bb[2], 17)))
def put_text(t, cy, scale=1, col='#F3EFE8', shadow='#05060a'):
    m = text_mask(t)
    if scale > 1: m = m.repeat(scale, 0).repeat(scale, 1)
    h, w = m.shape; x0 = (W - w) // 2
    for dy, dx, c in ((1, 1, shadow), (0, 0, col)):
        ys, xs = np.nonzero(m)
        img[cy + ys + dy, x0 + xs + dx] = hexc(c)
def icon(path, cx, cy):
    big = Image.open(path).convert('RGBA'); n = 56
    a = np.array(big); idx = ((np.arange(n) + .5) * a.shape[0] / n).astype(int)
    px = a[idx][:, idx]
    x0, y0 = cx - n // 2, cy - n // 2
    # soft shadow under the cartridge
    for x in range(x0 + 4, x0 + n - 4):
        for y in (y0 + n + 2, y0 + n + 3):
            if TH[y, x] < .6: img[y, x] = img[y, x] * .55
    al = px[..., 3] > 128
    # 1px light rim so dark tiles (Lampyris' night blue) stand out from the sky
    rim = np.zeros((n + 2, n + 2), bool)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            rim[dy:dy + n, dx:dx + n] |= al
    rim[1:n + 1, 1:n + 1] &= ~al
    ys, xs = np.nonzero(rim)
    img[y0 - 1 + ys, x0 - 1 + xs] = hexc('#5a6185')
    img[y0:y0 + n, x0:x0 + n][al] = px[..., :3][al]

put_text('Browser Tweaks', 24, 2)
out = Image.fromarray(img.astype(np.uint8), 'RGB').resize((W * S, H * S), Image.NEAREST)
out.save('docs/banner.png')
