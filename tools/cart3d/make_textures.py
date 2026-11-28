# Printed back stickers for the cart models: generic wording only (no logos, no game art).
#   python3 tools/cart3d/make_textures.py   -> tools/cart3d/textures/*.png
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); os.makedirs(D, exist_ok=True)
SUP = '/System/Library/Fonts/Supplemental/'
def font(name, size):
    for n in (name, 'Arial.ttf'):
        try: return ImageFont.truetype(SUP + n, size)
        except OSError: pass
    return ImageFont.load_default()

def sticker(path, mm, paper, ink, title, blocks, foot, px_per_mm=24, band=None):
    W, H = round(mm[0] * px_per_mm), round(mm[1] * px_per_mm)
    im = Image.new('RGB', (W, H), paper); dr = ImageDraw.Draw(im)
    k = px_per_mm
    y = int(1.6 * k)
    if band:
        dr.rectangle([0, 0, W, int(5.2 * k)], fill=band)
        dr.text((int(2 * k), int(1.1 * k)), title, font=font('Arial Black.ttf', int(2.9 * k)), fill=paper)
        y = int(6.6 * k)
    else:
        dr.text((int(2 * k), y), title, font=font('Arial Black.ttf', int(2.6 * k)), fill=ink); y += int(4.2 * k)
    for head, body in blocks:
        if head:
            dr.text((int(2 * k), y), head, font=font('Arial Bold.ttf', int(1.55 * k)), fill=ink); y += int(2.1 * k)
        for line in body:
            dr.text((int(2 * k), y), line, font=font('Arial.ttf', int(1.25 * k)), fill=ink); y += int(1.65 * k)
        y += int(0.8 * k)
    fy = H - int(3.2 * k)
    dr.line([(int(2 * k), fy - int(0.8 * k)), (W - int(2 * k), fy - int(0.8 * k))], fill=ink, width=max(1, k // 8))
    dr.text((int(2 * k), fy), foot, font=font('Arial Bold.ttf', int(1.3 * k)), fill=ink)
    # a little lot-code block at the bottom right, as printed stickers carry
    bx = W - int(14 * k)
    for i in range(22):
        w = (1, 2, 1, 3, 1, 2)[i % 6] * max(1, k // 10)
        dr.rectangle([bx + i * int(0.5 * k), fy, bx + i * int(0.5 * k) + w, fy + int(1.6 * k)], fill=ink)
    im.save(path, optimize=True)
    print(path, im.size)

# N64 Game Pak back label (the real one is a big printed sticker with warnings and the part code)
sticker(os.path.join(D, 'n64_back.png'), (64.0, 38.0), (236, 234, 226), (34, 34, 38), 'GAME PAK',
        [('WARNING', ['Please read the instruction booklet before use.',
                      'Turn the power OFF before inserting or removing',
                      'this Game Pak. Do not touch the connector.']),
         ('CARE', ['Keep away from heat, moisture and direct sunlight.',
                   'Store in its dust cover when not in use.'])],
        'NUS-006   MADE IN JAPAN', band=(44, 44, 52))

# generic back stickers for every other cart, by shape (wide, square, tall); wording only
WARN = [('IMPORTANT', ['Always turn the power OFF before inserting',
                       'or removing this cartridge.',
                       'Do not touch the connector or get it wet.']),
        ('CARE', ['Avoid heat, dust and direct sunlight.'])]
sticker(os.path.join(D, 'back_wide.png'), (52.0, 26.0), (238, 233, 218), (36, 32, 28), 'CARTRIDGE', WARN[:1], 'LOT 0417-A')
sticker(os.path.join(D, 'back_square.png'), (44.0, 40.0), (238, 233, 218), (36, 32, 28), 'CARTRIDGE', WARN, 'LOT 0417-A')
sticker(os.path.join(D, 'back_tall.png'), (34.0, 46.0), (238, 233, 218), (36, 32, 28), 'PLEASE NOTE',
        [('', ['Turn the power OFF', 'before inserting or', 'removing this', 'cartridge.']),
         ('', ['Keep the connector', 'clean and dry.'])], 'LOT 0417-A')
