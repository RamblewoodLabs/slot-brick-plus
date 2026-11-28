# Turn n64_cart.py's passes into Slot's shell format (docs/cart-shells.md):
#   python3 tools/cart3d/n64_post.py <renderdir> <assetdir> [shell_width=360]
# writes <assetdir>/shell.png, mask.png, shade.png, meta.toml (all shell_width wide).
import os, sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
SW = int(sys.argv[3]) if len(sys.argv) > 3 else 360
os.makedirs(dst, exist_ok=True)
shell = Image.open(os.path.join(src, 'shell.png')).convert('RGBA')
lit = Image.open(os.path.join(src, 'lit_blank.png')).convert('RGBA')
mask = Image.open(os.path.join(src, 'mask_raw.png')).convert('RGBA').getchannel('A')
W, H = shell.size
sh = round(H * SW / W)
def down(im): return im.resize((SW, sh), Image.LANCZOS)
# shade: the blank label's light, normalised so the brightest paper (90th pct) is 255
lum = lit.convert('L')
vals = sorted(v for v, a in zip(lum.get_flattened_data(), mask.get_flattened_data()) if a > 200)
ref = vals[int(len(vals) * 0.9)] if vals else 255
shade = lum.point(lambda v: min(255, int(v * 255 / max(ref, 1))))
shell_s, mask_s, shade_s = down(shell), down(mask), down(shade)
bbox = mask_s.point(lambda v: 255 if v >= 128 else 0).getbbox()
x0, y0, x1, y1 = bbox
shell_s.save(os.path.join(dst, 'shell.png'))
Image.merge('RGBA', [Image.new('L', (SW, sh), 255)] * 3 + [mask_s]).save(os.path.join(dst, 'mask.png'))
Image.merge('RGBA', [shade_s] * 3 + [Image.new('L', (SW, sh), 255)]).save(os.path.join(dst, 'shade.png'))
with open(os.path.join(dst, 'meta.toml'), 'w') as f:
    f.write(f"""# n64: Blender model v2 (tools/cart3d/n64_cart.py), seen 12 degrees from above.
# Shell is {SW}x{sh} RGBA, downscaled from a {W} px master. Real cart 116.0x76.6x18.5 mm; label 54.5x62.5 mm.
# Label window in shell pixels, origin top-left, y down. mask.png keeps the label's arched top and
# rounded corners; shade.png multiplies the label with the light it catches in its well.
x = {x0}
y = {y0}
w = {x1 - x0}
h = {y1 - y0}
rotation = 0.0
aspect = {(x1 - x0) / (y1 - y0):.4f}
""")
print(SW, sh, bbox, ref)
