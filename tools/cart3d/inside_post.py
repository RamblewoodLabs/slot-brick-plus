# Packs gb_inside.py's passes into what Slot lays behind a see-through pak's plastic:
#   python3 tools/cart3d/inside_post.py <renders/inside/<gb|gba>> crates/slot-ui/assets/inside_<gb|gba>
# <out>.png: RGB what lies inside, seen through a little clear plastic (the deeper, the softer:
# blurred by its depth behind the front), A the board and its parts (light does not pass them).
# <out>_ribs.png: grey, the moulded plastic inside (boss, rails, rib), which is thicker than the
# walls and so denser. Both at the face's own size (rendered at twice it).
import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
DEPTH_MM = 8.0          # depth.png's full scale (gb_inside.py THICK, roughly)

def load(name):
    return Image.open(f'{src}/{name}.png').convert('RGBA')

col, cover, ribs, depth = load('col'), load('cover'), load('plastic'), load('depth')
w, h = col.size[0] // 2, col.size[1] // 2
half = lambda im: im.resize((w, h), Image.BOX)
col, cover, ribs, depth = half(col), half(cover), half(ribs), half(depth)
d = np.asarray(depth, np.float32)[..., 0] / 255.0 * DEPTH_MM
# blur by depth: a sharp front, the board a little soft, the back shell's inside softer
sigmas = [0.0, 0.6, 1.2, 1.8, 2.4]
stack = [np.asarray(col if s == 0 else col.filter(ImageFilter.GaussianBlur(s)), np.float32)[..., :3] for s in sigmas]
want = np.clip(0.33 * d - 0.45, 0, sigmas[-1])
idx = np.clip(np.searchsorted(sigmas, want) - 1, 0, len(sigmas) - 2)
lo = np.take(sigmas, idx); hi = np.take(sigmas, idx + 1)
t = ((want - lo) / (hi - lo))[..., None]
S = np.stack(stack)
yy, xx = np.mgrid[0:h, 0:w]
rgb = S[idx, yy, xx] * (1 - t) + S[idx + 1, yy, xx] * t
a = np.asarray(cover.filter(ImageFilter.GaussianBlur(0.6)), np.float32)[..., 3]
r = np.asarray(ribs.filter(ImageFilter.GaussianBlur(1.0)), np.float32)[..., 3]
Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), 'RGBA').save(out + '.png', optimize=True)
Image.fromarray(np.dstack([r, np.full_like(r, 255)]).clip(0, 255).astype(np.uint8), 'LA').save(out + '_ribs.png', optimize=True)
print(out, w, h)
