"""v3: the first six systems' Blender models -> assets/carts/model-<variant>/ for Slot's shelf.

Each render is framed on its SVG viewBox (carts_classic.py frame_box), so it is scaled straight to
the box Slot draws that cart in (cart.rs), and the label rectangle is the procedural label panel:
label fitting, layout and shadows stay as they were. The plastic is neutral grey and recoloured
per game at run time: tint.png (grey + alpha) holds how lit the plastic is (128 = as lit as a flat
face) and where it is.
"""
import json, os, sys
import numpy as np
from PIL import Image
OUT = os.path.expanduser('~/Projects/slot-cart-renders/renders')
DST = os.path.expanduser(os.environ.get('SLOT_REPO', '~/sbp-systems2') + '/assets/carts')

def r(n, d):            # round(n * d / 1000) as cart.rs does
    return (n * d + 500) // 1000

def panel(w, h, fx0, fy0, fx1, fy1):
    x0, y0, x1, y1 = r(w, fx0), r(h, fy0), r(w, fx1), r(h, fy1)
    return x0, y0, x1 - x0, y1 - y0

GB = (312, (312 * 259 + 120) // 240); NES = (276, (276 * 288 + 120) // 240)
SNES = (360, (360 * 157 + 120) // 240); GBA = (360, (360 * 141 + 120) // 240)
VARIANTS = {
    'model-gb': ('gb', GB, panel(*GB, 147, 291, 854, 868)),
    'model-gbc': ('gbc', GB, panel(*GB, 147, 291, 854, 868)),
    'model-gba': ('gba', GBA, panel(*GBA, 135, 231, 875, 882)),
    'model-nes': ('nes', NES, panel(*NES, 388, 4, 866, 673)),
    'model-famicom': ('famicom', NES, panel(*NES, 113, 558, 887, 892)),
    'model-snes': ('snes', SNES, panel(*SNES, 196, 3, 797, 425)),
    'model-snes-pal': ('snes_pal', SNES, panel(*SNES, 123, 67, 878, 462)),
    'model-ps1': ('ps1', (300, 300), (0, 0, 300, 300)),
}

def lum(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def scale(im, size):
    return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')

def tint_ref(shell, tint):
    """The plastic's light on a face square to the camera: the shelf render's typical value."""
    sel = (tint[..., 3] > 240) & (shell[..., 3] > 240)
    return float(np.percentile(lum(shell[sel].astype(np.float32)), 70)) if sel.sum() > 100 else 255.0

def tint_map(shell, tint, ref):
    """grey = plastic light / ref * 128, alpha = how much of the pixel is tinted plastic."""
    L = np.clip(lum(shell.astype(np.float32)) / max(ref, 1.0) * 128.0, 0, 255)
    a = np.minimum(tint[..., 3].astype(np.float32), shell[..., 3].astype(np.float32))
    g = np.zeros(shell.shape[:2] + (2,), np.uint8)
    g[..., 0] = np.where(a > 0, L, 0).astype(np.uint8); g[..., 1] = a.astype(np.uint8)
    return g

def export(dirname):
    name, (W, H), (lx, ly, lw, lh) = VARIANTS[dirname]
    d = os.path.join(OUT, name); info = json.load(open(os.path.join(d, 'info.json')))
    out = os.path.join(DST, dirname); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith('.png') or f.endswith('.toml'):
            os.remove(os.path.join(out, f))
    shell_hi = Image.open(os.path.join(d, 'shell.png')).convert('RGBA')
    lit = Image.open(os.path.join(d, 'lit_blank.png')).convert('RGBA')
    mask_hi = Image.open(os.path.join(d, 'mask_raw.png')).convert('RGBA').getchannel('A')
    shell = scale(shell_hi, (W, H)); shell.save(os.path.join(out, 'shell.png'), optimize=True)
    m = mask_hi.resize((W, H), Image.LANCZOS)
    # the label fills its whole panel, as the flat drawing's does: the well's corners are under it
    if dirname != 'model-ps1':
        mm = np.asarray(m).copy(); mm[ly:ly + lh, lx:lx + lw] = 255; m = Image.fromarray(mm)
    mask = Image.new('RGBA', (W, H), (255, 255, 255, 0)); mask.putalpha(m)
    mask.save(os.path.join(out, 'mask.png'), optimize=True)
    # the label's light, as mgt17_export does it
    lum_hi = np.asarray(lit.convert('L'), np.float32); mk = np.asarray(mask_hi)
    vals = lum_hi[mk > 200]
    ref = np.percentile(vals, 90) if len(vals) else 255.0
    shade = Image.fromarray(np.clip(lum_hi * 255.0 / max(ref, 1), 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    shade = Image.composite(shade, Image.new('L', (W, H), 255), m.point(lambda v: 255 if v > 0 else 0))
    Image.merge('RGBA', (shade, shade, shade, Image.new('L', (W, H), 255))).save(os.path.join(out, 'shade.png'), optimize=True)
    lines = [f'# {dirname}: Blender model {name} (~/Projects/slot-cart-renders, scripts/carts_classic.py), v3.',
             f'# Shell is {W}x{H} RGBA, the box cart.rs draws this cart in; real cart {info["size_mm"][0]}x{info["size_mm"][1]} mm.',
             '# Label window: the procedural label panel, so label fitting and layout are unchanged.',
             f'x = {lx}', f'y = {ly}', f'w = {lw}', f'h = {lh}', 'rotation = 0.0', f'aspect = {lw / lh:.4f}']
    tref = None
    if info.get('tint'):
        tint_hi = np.asarray(Image.open(os.path.join(d, 'tint_raw.png')).convert('RGBA'))
        tref = tint_ref(np.asarray(shell_hi), tint_hi)
        t = Image.fromarray(tint_hi).getchannel('A').resize((W, H), Image.LANCZOS)
        tint = np.zeros((H, W, 4), np.uint8); tint[..., 3] = np.asarray(t)
        Image.fromarray(tint_map(np.asarray(shell), tint, tref), 'LA').save(os.path.join(out, 'tint.png'), optimize=True)
        lines += ['# tint.png: the plastic, recoloured per game (grey 128 = the light on a flat face).', 'tint = true',
                  f'# tint_ref = {tref:.2f} (the grey plastic\'s light on a flat face in the render; reused for the turn)']
    open(os.path.join(out, 'meta.toml'), 'w').write('\n'.join(lines) + '\n')
    print(dirname, (W, H), (lx, ly, lw, lh), 'tint_ref', tref)
    return tref

if __name__ == '__main__':
    refs = {}
    for dn in (sys.argv[1:] or VARIANTS):
        refs[dn] = export(dn)
    p = os.path.join(OUT, 'tint_refs.json')
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(refs); json.dump(old, open(p, 'w'), indent=1)
