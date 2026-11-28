# After pack_turn.py vectrex: the console turns with its screen off (frames 0-47, the label
# light at the shelf's dim OFF level), then the screen comes on (48-63): the label's light
# eases up to full, and a soft phosphor glow spreads onto the bezel round it. The last frame
# (lit) is what sits in the slot (flip = true keeps it as the seated face).
import os
import numpy as np
from PIL import Image, ImageFilter
OFF = 0.30
ON_FROM, N = 48, 64
d = os.path.expanduser(os.environ.get('SLOT_REPO', '~/sbp-systems2') + '/assets/carts/vectrex/insert')
GLOW = np.array([150, 200, 255], np.float32)
for i in range(N):
    t = 0.0 if i < ON_FROM else (i - ON_FROM + 1) / (N - ON_FROM)
    e = t * t * (3 - 2 * t)
    level = OFF + (1 - OFF) * e
    mp = Image.open(f'{d}/{i:02}-map.png').convert('LA')
    a = np.asarray(mp).astype(np.float32)
    a[..., 0] = np.clip(a[..., 0] * level, 0, 255)
    Image.fromarray(a.astype(np.uint8), 'LA').save(f'{d}/{i:02}-map.png', optimize=True)
    if e > 0:
        sh = Image.open(f'{d}/{i:02}.png').convert('RGBA')
        s = np.asarray(sh).astype(np.float32)
        cover = Image.fromarray(np.asarray(mp)[..., 1])
        halo = np.asarray(cover.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255.0
        k = (halo * (1 - np.asarray(cover).astype(np.float32) / 255.0) * 0.55 * e)[..., None]
        k = k * (s[..., 3:4] / 255.0)
        s[..., :3] = s[..., :3] * (1 - k) + GLOW * k
        Image.fromarray(np.clip(s, 0, 255).astype(np.uint8), 'RGBA').save(f'{d}/{i:02}.png', optimize=True)
print('vectrex: screen off to frame', ON_FROM - 1, 'then on by', N - 1)
