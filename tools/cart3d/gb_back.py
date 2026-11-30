"""The backs of the Game Boy and Game Boy Color paks, drawn as Slot draws their fronts.

Slot draws a pak's face as flat plastic (`shell_face`) with its mouldings laid on as a shadow and a
highlight layer (`mould_detail`): lettering is embossed one pixel down and right (`emboss`), and
the shadow darkens to 0.62 while the highlight lifts 24 % toward white (crates/slot-ui/src/cart.rs,
silhouette.rs). This draws the back the same way, on the bare plastic Slot itself gives
(`<shape>_bare_<plastic>.png` from `tests/cart3d_gb_textures.rs`, mirrored, as seen from behind):

  * the full-width lower band, stepped down, over the bottom 10.7 mm;
  * MADE IN JAPAN in a raised frame and PAT. PEND. under it at the top;
  * two shallow vertical channels; the ejector-pin mark 33 mm down;
  * the 3.8 mm GameBit screw 17 mm up from the bottom, in its well.

Measured on real North American paks (Wikimedia Commons: Nintendo_Game_Boy_Color_Game_Pak_Back.jpg,
PokemonRedBlueYellowBack.jpg, GBCartridges_Back.jpg). Writes `<shape>_back_<plastic>.png` beside its
inputs (every `_bare_` plastic there), and `<shape>_board_back.png`, the board a clear shell shows
from behind. Run with Pillow and numpy:  python3 tools/cart3d/gb_back.py tools/cart3d/textures
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TEX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures')
W, H = 312, 337                  # the pak face's size in Slot (GB_CART_W x GB_CART_H)
SS = 4                           # supersampling for the masks
KX, KY = 240 / 57.0 * 57.0 / 227.0, 259 / 65.5   # view units per mm (the face's 240 x 259 viewBox)
FONTS = ['/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         '/Library/Fonts/Arial Bold.ttf']

def mm(a, b):
    """mm from the left and top edges of the back (as seen from behind) -> supersampled pixels"""
    return ((6.5 + a * (227 / 57.0)) * W * SS / 240, b * KY * H * SS / 259)

def mask():
    im = Image.new('L', (W * SS, H * SS), 0); return im, ImageDraw.Draw(im)

def down(im):
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)

def emboss(m, raised=True, k=1.0):
    """Slot's emboss: light where the mask rises toward the lower right of the pixel before, shade where it falls."""
    before = np.zeros_like(m); before[1:, 1:] = m[:-1, :-1]
    up, dn = np.clip(m - before, 0, 255), np.clip(before - m, 0, 255)
    return (up * k, dn * k) if raised else (dn * k, up * k)

def font(px):
    for f in FONTS:
        if os.path.exists(f): return ImageFont.truetype(f, int(px))
    return ImageFont.load_default()

def back(shape, plastic):
    bare = Image.open(os.path.join(TEX, f'{shape}_bare_{plastic}.png')).convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    px = np.asarray(bare).astype(np.float32)
    lit = np.zeros((H, W), np.float32); shade = np.zeros((H, W), np.float32)
    def add(pair):
        nonlocal lit, shade
        lit += pair[0]; shade += pair[1]
    sx = lambda v: v * W * SS / 240
    # the lower band, stepped down 0.9 mm: its top edge casts a shade, as a cut does
    im, d = mask(); y = mm(0, 65.5 - 10.7)[1]; d.rectangle([0, y, W * SS, H * SS], fill=255); add(emboss(down(im), raised=False))
    # two shallow vertical channels, 3.1 mm wide, 13.4 .. 16.5 mm either side of the middle
    im, d = mask()
    for a0 in (28.5 - 16.8, 28.5 + 13.7):
        (x0, y0), (x1, y1) = mm(a0, 1.8), mm(a0 + 3.1, 65.5 - 10.7)
        d.rounded_rectangle([x0, y0, x1, y1], radius=sx(1.2), fill=255)
    add(emboss(down(im), raised=False, k=0.8))
    # MADE IN JAPAN in a raised frame (19.9 x 2.9 mm, 2.8 mm from the top), PAT. PEND. under it
    im, d = mask(); (x0, y0), (x1, y1) = mm(28.5 - 9.95, 2.8), mm(28.5 + 9.95, 5.7)
    d.rounded_rectangle([x0, y0, x1, y1], radius=sx(1.2), outline=255, width=int(sx(1.4)))
    for text, b, cap in (('MADE IN JAPAN', 4.25, 1.55), ('PAT. PEND.', 7.6, 1.35)):
        f = font(cap * KY * H * SS / 259 / 0.72)
        cx, cy = mm(28.5, b); d.text((cx, cy), text, font=f, fill=255, anchor='mm')
    add(emboss(down(im)))
    # the ejector-pin mark: a low round pad with a dot
    im, d = mask(); cx, cy = mm(28.5, 33.0); r = sx(1.25 * 227 / 57.0)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255); add(emboss(down(im), k=0.7))
    # mould the plastic exactly as mould_detail does
    sh = np.clip(shade, 0, 255)[..., None] / 255.0; li = np.clip(lit, 0, 255)[..., None] / 255.0
    rgb = px[..., :3]
    rgb = rgb * (1 - sh) + rgb * 0.62 * sh
    rgb = rgb * (1 - li) + (rgb + (255 - rgb) * 0.24) * li
    # the screw, 17 mm up from the bottom, in its well: steel head with a GameBit socket round a pin
    cx, cy = mm(28.5, 65.5 - 17.0); u = sx(227 / 57.0)
    paint = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(paint)
    def disc(r, col): d.ellipse([cx - r * u, cy - r * u, cx + r * u, cy + r * u], fill=col)
    disc(2.45, (0, 0, 0, 120))                  # the well's shade
    disc(1.9, (172, 174, 180, 255)); disc(1.7, (214, 216, 222, 255))
    d.ellipse([cx - 1.7 * u, cy - 1.7 * u, cx + 0.9 * u, cy + 0.9 * u], fill=(236, 238, 242, 255))
    disc(0.9, (70, 72, 78, 255)); disc(0.36, (200, 202, 208, 255))
    p = np.asarray(paint.resize((W, H), Image.LANCZOS)).astype(np.float32); a = p[..., 3:] / 255.0
    rgb = rgb * (1 - a) + p[..., :3] * a
    out = np.concatenate([np.clip(rgb, 0, 255), px[..., 3:]], -1).round().astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(os.path.join(TEX, f'{shape}_back_{plastic}.png'), optimize=True)

import glob
for f in sorted(glob.glob(os.path.join(TEX, '*_bare_*.png'))):
    shape, p = os.path.basename(f)[:-4].split('_bare_')
    back(shape, p); print(shape, p)
# what a clear shell shows from behind: the same board, seen from the other side (mirrored)
for shape in ('gb', 'gbc'):
    f = os.path.join(TEX, f'{shape}_board.png')
    if os.path.exists(f):
        Image.open(f).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(TEX, f'{shape}_board_back.png'), optimize=True)
