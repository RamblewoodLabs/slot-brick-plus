# shelf.py's passes -> assets/carts/<sys>/ (docs/cart-shells.md).
#   python3 tools/cart3d/post.py <renderdir> <assets/carts/sys>
# PNG systems: 360 px wide, or 331 tall at most; the label window is the label's own box.
# model-* dirs: the box cart.rs draws the cart in, label window on the procedural panel, tint.png.
import json, os, sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
info = json.load(open(os.path.join(src, 'info.json')))
name = info['name']
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith('.png') or f.endswith('.toml'): os.remove(os.path.join(out, f))

def r(n, d): return (n * d + 500) // 1000
def panel(w, h, fx0, fy0, fx1, fy1):
    x0, y0, x1, y1 = r(w, fx0), r(h, fy0), r(w, fx1), r(h, fy1); return x0, y0, x1 - x0, y1 - y0
GB = (312, (312 * 259 + 120) // 240); NES = (276, (276 * 288 + 120) // 240)
SNES = (360, (360 * 157 + 120) // 240); GBA = (360, (360 * 141 + 120) // 240)
BOXES = {'model-gb': (GB, panel(*GB, 147, 291, 854, 868)), 'model-gbc': (GB, panel(*GB, 147, 291, 854, 868)),
         'model-gba': (GBA, panel(*GBA, 135, 231, 875, 882)), 'model-nes': (NES, panel(*NES, 388, 4, 866, 673)),
         'model-famicom': (NES, panel(*NES, 113, 558, 887, 892)), 'model-snes': (SNES, panel(*SNES, 196, 3, 797, 425)),
         'model-snes-pal': (SNES, panel(*SNES, 123, 67, 878, 462)), 'model-ps1': ((300, 300), (0, 0, 300, 300))}

def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
def scale(im, size): return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
shell_hi = Image.open(os.path.join(src, 'shell.png')).convert('RGBA')
lit = Image.open(os.path.join(src, 'lit_blank.png')).convert('RGBA')
mask_hi = Image.open(os.path.join(src, 'mask_raw.png')).convert('RGBA').getchannel('A')
if name in BOXES:
    (W, H), (lx, ly, lw, lh) = BOXES[name]
else:
    k = min(360 / shell_hi.width, 331 / shell_hi.height); W, H = round(shell_hi.width * k), round(shell_hi.height * k)
shell = scale(shell_hi, (W, H)); shell.save(os.path.join(out, 'shell.png'), optimize=True)
m = mask_hi.resize((W, H), Image.LANCZOS)
if name in BOXES and name != 'model-ps1':
    mm = np.asarray(m).copy(); mm[ly:ly + lh, lx:lx + lw] = 255; m = Image.fromarray(mm)
mask = Image.new('RGBA', (W, H), (255, 255, 255, 0)); mask.putalpha(m); mask.save(os.path.join(out, 'mask.png'), optimize=True)
lum_hi = np.asarray(lit.convert('L'), np.float32); mk = np.asarray(mask_hi)
vals = lum_hi[mk > 200]; ref = np.percentile(vals, 90) if len(vals) else 255.0
shade = Image.fromarray(np.clip(lum_hi * 255.0 / max(ref, 1), 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
shade = Image.composite(shade, Image.new('L', (W, H), 255), m.point(lambda v: 255 if v > 0 else 0))
if not info.get('backlit'):
    Image.merge('RGBA', (shade, shade, shade, Image.new('L', (W, H), 255))).save(os.path.join(out, 'shade.png'), optimize=True)
if name not in BOXES:
    lx, ly, x1, y1 = m.point(lambda v: 255 if v > 8 else 0).getbbox(); lw, lh = x1 - lx, y1 - ly
real = info['size_mm']
lines = [f'# {name}: cart3d model {info["model"]} (tools/cart3d), seen {info.get("tilt", 0)} degrees from above.',
         f'# Shell is {W}x{H} RGBA, downscaled from a {shell_hi.width} px master. Real cart {real[0]}x{real[1]} mm.',
         '# Label window in shell pixels, origin top-left, y down. mask.png keeps the recess corners;',
         '# shade.png (when present) multiplies the label with the light it would catch on the cart.',
         f'x = {lx}', f'y = {ly}', f'w = {lw}', f'h = {lh}', 'rotation = 0.0', f'aspect = {lw / lh:.4f}']
if info.get('backlit'):
    lines += ['# A lit marquee: the label glows instead of taking shade.', 'backlit = true']
if info.get('tint'):
    tint_hi = np.asarray(Image.open(os.path.join(src, 'tint_raw.png')).convert('RGBA'))
    sh = np.asarray(shell_hi); sel = (tint_hi[..., 3] > 240) & (sh[..., 3] > 240)
    tref = float(np.percentile(lum(sh[sel].astype(np.float32)), 70)) if sel.sum() > 100 else 255.0
    t = np.asarray(Image.fromarray(tint_hi).getchannel('A').resize((W, H), Image.LANCZOS)).astype(np.float32)
    s = np.asarray(shell).astype(np.float32)
    L = np.clip(lum(s) / max(tref, 1.0) * 128.0, 0, 255); a = np.minimum(t, s[..., 3])
    g = np.zeros((H, W, 2), np.uint8); g[..., 0] = np.where(a > 0, L, 0).astype(np.uint8); g[..., 1] = a.astype(np.uint8)
    Image.fromarray(g, 'LA').save(os.path.join(out, 'tint.png'), optimize=True)
    lines += ['# tint.png: the plastic, recoloured per game (grey 128 = the light on a flat face).', 'tint = true',
              f"# tint_ref = {tref:.2f} (the grey plastic's light on a flat face in the render; reused for the turn)"]
open(os.path.join(out, 'meta.toml'), 'w').write('\n'.join(lines) + '\n')
print(name, (W, H), (lx, ly, lw, lh))
