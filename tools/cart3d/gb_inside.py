# What a see-through Game Boy / GBA pak shows inside: the board with its chips, battery, traces
# and gold contacts, the screw boss, the rails that hold the board, and the inside of the back
# shell, modelled at the real size behind the face Slot draws, and rendered straight on through
# the (hidden) front.
#   blender -b -P tools/cart3d/gb_inside.py -- <gb|gba> <outdir> [samples]
# Writes col.png (what lies inside, lit by the light coming in through the front; plastic grey),
# cover.png (alpha: the board and its parts, which let no light through), plastic.png (alpha: the
# moulded plastic inside, the boss and rails: thicker than the walls) and depth.png (grey: how far
# behind the front each pixel is, 0 = the front, 255 = DEPTH_MM). inside_post.py packs them into
# crates/slot-ui/assets/inside_<shape>.png. Slot clips them to the face's own outline and works out
# the walls' thickness from it, so the outline here is only roughly the cart's.
import bpy, sys, os, math
import numpy as np

ARGS = sys.argv[sys.argv.index('--') + 1:]
shape, out = ARGS[0], os.path.abspath(os.path.expanduser(ARGS[1]))
samples = int(ARGS[2]) if len(ARGS) > 2 else 96
os.makedirs(out, exist_ok=True)

# The face Slot draws, in px (cart.rs GB_CART_W x GB_CART_H, CART_W x CART_H), and the real
# width it stands for; the face's height is in the same mm, so the board lines up with it.
FACE = {'gb': (312, 337, 57.0, 7.8), 'gba': (360, 212, 57.0, 8.0)}[shape]
W_PX, H_PX, W_MM, THICK = FACE
MM = W_MM / W_PX                    # mm per face px
H_MM = H_PX * MM
WALL = 1.2                          # the shell's walls
DEPTH_MM = THICK                    # depth.png's full scale
SS = 2                              # rendered at twice the face, post.py halves it

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W_PX * SS, H_PX * SS
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'

def P(fx, fy, z=0.0):
    """A point on the face (fractions, y down) at depth z mm (0 = the front's outer surface)."""
    return (fx * W_MM, (1.0 - fy) * H_MM, z)

def mat(name, rgb, rough=0.45, metal=0.0, spec=0.5, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if tex is not None:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = tex
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m

def box(name, fx0, fy0, fx1, fy1, z0, z1, m, bevel=0.0):
    x0, y1, _ = P(fx0, fy0); x1, y0, _ = P(fx1, fy1)
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name
    o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    o.data.materials.append(m)
    return o

def cyl(name, fx, fy, r, z0, z1, m, verts=48):
    x, y, _ = P(fx, fy)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=abs(z1 - z0), location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    return o

def cut(o, cutter):
    mod = o.modifiers.new('cut', 'BOOLEAN'); mod.object = cutter; mod.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(cutter, do_unlink=True)

def board_texture(px_w, px_h, seed):
    """Solder mask green with lighter copper traces running down to the contacts, vias and a
    little white silkscreen: a Game Boy board's look, not any one game's."""
    rng = np.random.default_rng(seed)
    img = np.zeros((px_h, px_w, 4), np.float32)
    base = np.array([0.15, 0.31, 0.06]); trace = np.array([0.27, 0.47, 0.11])
    img[..., :3] = base; img[..., 3] = 1
    n = 32
    for k in range(n):
        x = int((0.06 + 0.88 * (k + 0.5) / n) * px_w)
        top = int(px_h * rng.uniform(0.35, 0.8))
        bend = int(rng.integers(-px_w // 10, px_w // 10))
        y_bend = top + int((px_h - top) * 0.25)
        for y in range(top, px_h):
            xx = x + (bend if y < y_bend else int(bend * (1 - (y - y_bend) / max(1, (px_h - y_bend) * 0.4)))) if y < y_bend + (px_h - y_bend) * 0.4 else x
            xx = int(min(max(xx, 2), px_w - 3))
            img[px_h - 1 - y, xx - 1:xx + 2, :3] = trace
        ty = px_h - 1 - top
        img[max(ty - 3, 0):ty + 3, max(x + bend - 3, 0):x + bend + 3, :3] = trace
    for _ in range(140):       # horizontal runs between parts
        y = int(rng.uniform(0.15, 0.85) * px_h); x0 = int(rng.uniform(0.05, 0.8) * px_w)
        img[y:y + 2, x0:x0 + int(rng.uniform(0.04, 0.2) * px_w), :3] = trace
    for _ in range(90):        # vias: a copper ring with a dark hole
        y = int(rng.uniform(0.05, 0.95) * px_h); x = int(rng.uniform(0.04, 0.96) * px_w)
        img[y - 3:y + 4, x - 3:x + 4, :3] = [0.55, 0.45, 0.18]
        img[y - 1:y + 2, x - 1:x + 2, :3] = [0.03, 0.05, 0.03]
    for _ in range(25):        # silkscreen part outlines
        y = int(rng.uniform(0.1, 0.9) * px_h); x = int(rng.uniform(0.05, 0.9) * px_w)
        w, h = int(rng.uniform(8, 30)), int(rng.uniform(5, 14))
        for (a, b, c, d) in [(y, y + 1, x, x + w), (y + h, y + h + 1, x, x + w), (y, y + h, x, x + 1), (y, y + h, x + w, x + w + 1)]:
            img[max(a, 0):min(b, px_h), max(c, 0):min(d, px_w), :3] = [0.85, 0.88, 0.82]
    im = bpy.data.images.new('board', px_w, px_h, alpha=True)
    im.pixels.foreach_set(img.ravel()); im.pack()
    return im

def chip(name, fx0, fy0, fx1, fy1, z_board, legs_x, m_body, m_leg, h=1.3):
    """A plastic package with its legs down the long sides (legs_x: along x, else along y)."""
    body = box(name, fx0, fy0, fx1, fy1, z_board, z_board + h, m_body, bevel=0.15)
    n = 14 if max(fx1 - fx0, fy1 - fy0) > 0.15 else 8
    for k in range(n):
        t = (k + 0.5) / n
        if legs_x:
            fx = fx0 + (fx1 - fx0) * t; lw = 0.35 / W_MM
            for (a, b) in [(fy0 - 1.0 / H_MM, fy0), (fy1, fy1 + 1.0 / H_MM)]:
                box(name + 'leg', fx - lw, a, fx + lw, b, z_board, z_board + 0.35, m_leg)
        else:
            fy = fy0 + (fy1 - fy0) * t; lw = 0.35 / H_MM
            for (a, b) in [(fx0 - 1.0 / W_MM, fx0), (fx1, fx1 + 1.0 / W_MM)]:
                box(name + 'leg', a, fy - lw, b, fy + lw, z_board, z_board + 0.35, m_leg)
    return body

PLASTIC = mat('inside plastic', (0.8, 0.8, 0.8), rough=0.35)
SOLDER = mat('board', (1, 1, 1), rough=0.32, tex=board_texture(1024, int(1024 * H_MM / W_MM), 7))
EPOXY = mat('chip', (0.025, 0.025, 0.028), rough=0.5)
LEG = mat('leg', (0.85, 0.85, 0.82), rough=0.25, metal=1.0)
GOLD = mat('gold', (1.0, 0.72, 0.30), rough=0.2, metal=1.0)
CELL = mat('battery', (0.42, 0.43, 0.45), rough=0.55, metal=0.5)
SMD = mat('smd', (0.42, 0.30, 0.16), rough=0.5)
SCREW = mat('screw', (0.6, 0.6, 0.62), rough=0.3, metal=1.0)

plastic, parts = [], []
# the inside of the back shell, across the whole face (Slot clips it to the outline)
back_in = -(THICK - WALL)
plastic.append(box('back', -0.05, -0.05, 1.05, 1.05, back_in - 0.5, back_in, PLASTIC))

if shape == 'gb':
    # DMG-type board (MBC with battery-backed RAM), components towards the front, as real paks.
    zb0, zb1 = -4.6, -3.8
    pcb = box('pcb', 0.085, 0.13, 0.915, 1.0, zb0, zb1, SOLDER, bevel=0.3)
    boss = (0.5, 0.62)
    hole = cyl('hole', *boss, 3.0, zb0 - 1, zb1 + 1, PLASTIC); cut(pcb, hole)
    parts.append(pcb)
    for k in range(32):                                    # gold contacts at the bottom edge
        fx = 0.1 + 0.8 * (k + 0.5) / 32
        parts.append(box('finger', fx - 0.009, 0.905, fx + 0.009, 0.997, zb1, zb1 + 0.05, GOLD))
    parts.append(chip('mbc', 0.56, 0.17, 0.80, 0.27, zb1, True, EPOXY, LEG, h=1.1))
    parts.append(chip('rom', 0.52, 0.42, 0.88, 0.70, zb1, False, EPOXY, LEG, h=1.4))
    parts.append(chip('ram', 0.14, 0.62, 0.42, 0.78, zb1, True, EPOXY, LEG, h=1.2))
    parts.append(cyl('cell', 0.30, 0.35, 8.0, zb1, zb1 + 2.5, CELL, 96))
    parts.append(box('tab', 0.24, 0.20, 0.36, 0.25, zb1 + 2.5, zb1 + 2.8, LEG))
    rng = np.random.default_rng(3)
    for k in range(10):                                    # small parts near the top
        fx = 0.13 + 0.38 * rng.random(); fy = 0.15 + 0.06 * rng.random()
        if (fx - 0.30) ** 2 + ((fy - 0.35) * H_MM / W_MM) ** 2 < 0.17 ** 2:
            continue
        parts.append(box('smd', fx, fy, fx + 0.025, fy + 0.012, zb1, zb1 + 0.5, SMD))
    # the screw boss (moulded in the front, through the board to the back) and its screw
    plastic.append(cyl('boss', *boss, 2.6, back_in, -WALL, PLASTIC))
    parts.append(cyl('screw', *boss, 1.1, back_in, back_in + 4.5, SCREW))
    # rails down both sides that hold the board, and the rib across the top
    for (a, b) in [(0.055, 0.08), (0.92, 0.945)]:
        plastic.append(box('rail', a, 0.12, b, 0.97, back_in, -WALL, PLASTIC))
    plastic.append(box('rib', 0.08, 0.095, 0.92, 0.115, back_in, -WALL - 0.4, PLASTIC))
else:
    # GBA: a smaller board low in the pak, its contacts in the open bottom lip.
    zb0, zb1 = -4.4, -3.6
    pcb = box('pcb', 0.15, 0.33, 0.85, 1.0, zb0, zb1, SOLDER, bevel=0.3)
    parts.append(pcb)
    for k in range(32):
        fx = 0.17 + 0.67 * (k + 0.5) / 32
        parts.append(box('finger', fx - 0.006, 0.86, fx + 0.006, 0.995, zb1, zb1 + 0.05, GOLD))
    parts.append(chip('rom', 0.27, 0.42, 0.73, 0.74, zb1, True, EPOXY, LEG, h=1.2))
    rng = np.random.default_rng(5)
    for k in range(8):
        fx = 0.2 + 0.6 * rng.random(); fy = 0.36 + 0.03 * rng.random()
        parts.append(box('smd', fx, fy, fx + 0.02, fy + 0.02, zb1, zb1 + 0.5, SMD))
    boss = (0.5, 0.17)                                     # the back screw, above the board
    plastic.append(cyl('boss', *boss, 2.4, back_in, -WALL, PLASTIC))
    parts.append(cyl('screw', *boss, 1.0, back_in, back_in + 4.0, SCREW))
    for (a, b) in [(0.12, 0.145), (0.855, 0.88)]:
        plastic.append(box('rail', a, 0.3, b, 0.98, back_in, -WALL, PLASTIC))
    plastic.append(box('rib', 0.08, 0.30, 0.92, 0.315, back_in, -WALL - 0.4, PLASTIC))

# light: the room's, coming in through the clear front from above and a little left
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
L = bpy.data.lights.new('key', 'AREA'); L.energy = 2.2e5; L.size = 120
lo = bpy.data.objects.new('key', L); sc.collection.objects.link(lo)
lo.location = (W_MM * 0.3, H_MM * 1.6, 180); lo.rotation_euler = (math.radians(-32), math.radians(-8), 0)
F = bpy.data.lights.new('fill', 'AREA'); F.energy = 6e4; F.size = 200
fo = bpy.data.objects.new('fill', F); sc.collection.objects.link(fo); fo.location = (W_MM * 0.5, H_MM * 0.5, 250)

cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = W_MM
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (W_MM / 2, H_MM / 2, 100); cam.clip_end = 400

def render(f):
    sc.render.filepath = os.path.join(out, f); bpy.ops.render.render(write_still=True)

# everything not moulded plastic is the board and what is on it (chip legs included)
parts = [o for o in sc.objects if o.type == 'MESH' and o not in plastic]
render('col.png')

def flat(name, rgb=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1)
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m, nt, e

def holdout():
    m = bpy.data.materials.new('holdout'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeHoldout'); nt.links.new(h.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m

def every(objs, m):
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)

sc.render.film_transparent = True
sc.cycles.samples = 16; sc.cycles.use_denoising = False
white, _, _ = flat('white'); ho = holdout()
every(parts, white); every(plastic, ho); render('cover.png')
every(parts, ho); every([o for o in plastic if o.name != 'back'], white)
every([o for o in plastic if o.name == 'back'], ho); render('plastic.png')
# depth: emission = how far behind the front's outer surface (z = 0) the surface seen is
dm, nt, e = flat('depth')
g = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0
mr.inputs['From Max'].default_value = -DEPTH_MM; mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 1
nt.links.new(g.outputs['Position'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], e.inputs['Color']); sc.render.film_transparent = False
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
every(parts + plastic, dm); render('depth.png')
print('INSIDE_DONE', shape, out)
