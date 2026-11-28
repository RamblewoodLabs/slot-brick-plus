"""Downscale the 960 px Blender masters into Slot's assets/carts/<sys>/: 360 px wide like CART_W,
or narrower for a tall cart, so none stands taller than the NES cart (NES_CART_H, 331 px) and
every shelf keeps the screen's top clear."""
import json, os, sys
from PIL import Image
SRC = os.path.expanduser('~/Projects/slot-cart-renders/renders')
DST = sys.argv[1]
W = 360
MAX_H = 331
MAP = {'md': 'genesis', 'sms': 'mastersystem_card', 'gg': 'gamegear', 'arcade': 'arcade', 'pce': 'tg16',
       'a2600': 'atari2600', 'intv': 'intellivision', 'lynx': 'atarilynx', 'a7800': 'atari7800'}
VARIANTS = {'sms': ('cart-variant', 'mastersystem')}

def scale(im, size):
    return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')

def export(sys_id, name, out):
    d = os.path.join(SRC, name); info = json.load(open(os.path.join(d, 'info.json')))
    shell = Image.open(os.path.join(d, 'shell.png')).convert('RGBA')
    k = min(W / shell.width, MAX_H / shell.height); size = (round(shell.width * k), round(shell.height * k))
    os.makedirs(out, exist_ok=True)
    scale(shell, size).save(os.path.join(out, 'shell.png'), optimize=True)
    m = Image.open(os.path.join(d, 'mask.png')).convert('L').resize(size, Image.LANCZOS)
    mask = Image.new('RGBA', size, (255, 255, 255, 0)); mask.putalpha(m)
    mask.save(os.path.join(out, 'mask.png'), optimize=True)
    sh = Image.open(os.path.join(d, 'label_shade.png')).convert('L').resize(size, Image.LANCZOS)
    # outside the window the shade is unused; keep it white so a loose rect never darkens
    sh = Image.composite(sh, Image.new('L', size, 255), m.point(lambda v: 255 if v > 0 else 0))
    if not info.get('backlit'):
        Image.merge('RGBA', (sh, sh, sh, Image.new('L', size, 255))).save(os.path.join(out, 'shade.png'), optimize=True)
    x0, y0, x1, y1 = m.point(lambda v: 255 if v > 8 else 0).getbbox()
    w, h = x1 - x0, y1 - y0
    real = info['size_mm']
    lines = [f'# {sys_id}: Blender render of the {name} shell (~/Projects/slot-cart-renders, scripts/carts.py).',
             f'# Shell is {size[0]}x{size[1]} RGBA, downscaled from a 960 px master (360 wide, or 331 tall at most). Real cart {real[0]}x{real[1]} mm.',
             '# Label window in shell pixels, origin top-left, y down. mask.png keeps the recess corners;',
             '# shade.png (when present) multiplies the label with the light it would catch on the cart.',
             f'x = {x0}', f'y = {y0}', f'w = {w}', f'h = {h}', 'rotation = 0.0', f'aspect = {w / h:.4f}']
    if info.get('backlit'):
        lines += ['# A lit marquee: the label glows instead of taking shade.', 'backlit = true']
    open(os.path.join(out, 'meta.toml'), 'w').write('\n'.join(lines) + '\n')
    print(sys_id, size, (x0, y0, w, h), round(w / h, 4))

for sid, name in MAP.items():
    out = os.path.join(DST, sid)
    for f in ('shell.png', 'mask.png', 'shade.png'):
        p = os.path.join(out, f)
        if os.path.exists(p): os.remove(p)
    export(sid, name, out)
for sid, (sub, name) in VARIANTS.items():
    export(sid + '/' + sub, name, os.path.join(DST, sid, sub))
