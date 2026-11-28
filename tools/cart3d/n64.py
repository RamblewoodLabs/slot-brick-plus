# Nintendo 64 Game Pak, v2: a full 3D model (front, sides, top, bottom and back).
# build(m) is a CARTS entry for tools/cart3d (shelf.py, turn.py): it leaves only solid meshes
# (booleans applied, cutters removed) and one object flagged ['label'] = True, the front label.
# Measurements: ConsoleMods (shell 116 x 76.6 x 18.5 mm; label 54.5 x 62.5 mm, corners 4 mm top /
# 3 mm bottom, top edge on a 325 mm diameter arc). The back: two polished 3.8 mm GameBit screws in
# recesses by the connector edge, the big printed back sticker, the dust-cover notches.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, T = 116.0, 76.6, 18.5
R_TOP = 220.0
LW, LH = 54.5, 62.5
LR_TOP, LR_BOT, L_ARC_R = 4.0, 3.0, 162.5
L_TOP = H - 4.8
L_BOT = L_TOP - LH
RECESS = 0.75
WELL_MARGIN = 0.9

# ---------------------------------------------------------------- geometry helpers
def fillet(pts, radii, seg=10):
    n = len(pts); out = []
    for i in range(n):
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        p = Vector(pts[i]); a = Vector(pts[i - 1]); b = Vector(pts[(i + 1) % n])
        if r <= 0:
            out.append(p); continue
        d1 = (a - p).normalized(); d2 = (b - p).normalized()
        ang = math.acos(max(-1.0, min(1.0, d1.dot(d2))))
        if ang < 1e-3 or ang > math.pi - 1e-3:
            out.append(p); continue
        t = min(r / math.tan(ang / 2), (a - p).length * 0.5, (b - p).length * 0.5)
        r2 = t * math.tan(ang / 2)
        p1 = p + d1 * t; p2 = p + d2 * t
        c = p + (d1 + d2).normalized() * (r2 / math.sin(ang / 2))
        a1 = math.atan2(p1.y - c.y, p1.x - c.x); a2 = math.atan2(p2.y - c.y, p2.x - c.x)
        da = a2 - a1
        while da > math.pi: da -= 2 * math.pi
        while da < -math.pi: da += 2 * math.pi
        for k in range(seg + 1):
            aa = a1 + da * k / seg
            out.append(Vector((c.x + r2 * math.cos(aa), c.y + r2 * math.sin(aa))))
    return out

def rr(x0, y0, x1, y1, r, seg=6):
    return fillet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, seg)

def arc(x0, x1, ytop, R, n):
    """Points along a downward arc of radius R peaking at (0, ytop), from x1 back to x0."""
    return [(x, ytop - (R - math.sqrt(R * R - x * x))) for x in [x1 + (x0 - x1) * k / n for k in range(n + 1)]]

def arch(hw, yb, ytop, R, r_top, r_bot, n_arc=64, n_corner=16):
    """Outline (CCW) of a box hw either side of x = 0 from yb up to an arc of radius R peaking at
    ytop, its top corners rounded r_top (tangent to side and arc) and bottom corners r_bot."""
    cy = ytop - R                                   # big arc centre
    sx = hw - r_top                                 # small corner centre x
    sy = cy + math.sqrt((R - r_top) ** 2 - sx ** 2)  # ... and y, so it touches the arc inside
    phi = math.atan2(sy - cy, sx)                   # where they touch, seen from the big centre
    pts = []
    for k in range(n_corner + 1):                   # bottom-left corner
        a = math.pi + (math.pi / 2) * k / n_corner
        pts.append((-hw + r_bot + r_bot * math.cos(a), yb + r_bot + r_bot * math.sin(a)))
    for k in range(n_corner + 1):                   # bottom-right corner
        a = 1.5 * math.pi + (math.pi / 2) * k / n_corner
        pts.append((hw - r_bot + r_bot * math.cos(a), yb + r_bot + r_bot * math.sin(a)))
    for k in range(n_corner + 1):                   # top-right corner, side -> arc
        a = phi * k / n_corner
        pts.append((sx + r_top * math.cos(a), sy + r_top * math.sin(a)))
    for k in range(1, n_arc):                       # the arc
        a = phi + (math.pi - 2 * phi) * k / n_arc
        pts.append((R * math.cos(a), cy + R * math.sin(a)))
    for k in range(n_corner + 1):                   # top-left corner, arc -> side
        a = (math.pi - phi) + phi * k / n_corner
        pts.append((-sx + r_top * math.cos(a), sy + r_top * math.sin(a)))
    return pts

def top_y(x):
    return H - (R_TOP - math.sqrt(R_TOP * R_TOP - x * x))

def curve_obj(name, loops, z0, z1, mat, bevel=0.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for loop in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(loop) - 1)
        for i, p in enumerate(loop):
            sp.points[i].co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True; sp.use_smooth = True
    h = (z1 - z0) / 2
    bevel = min(bevel, h * 0.95) if h > 0 else 0
    cu.extrude = max(h - bevel, 0.0)
    cu.bevel_depth = bevel; cu.bevel_resolution = 5
    try: cu.offset = -bevel
    except Exception: pass
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    ob.location.z = (z0 + z1) / 2
    return ob

def to_mesh(ob, sharp_deg=32):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mats = list(ob.data.materials)
    nob = bpy.data.objects.new(ob.name, me); bpy.context.scene.collection.objects.link(nob)
    nob.matrix_world = ob.matrix_world.copy()
    for k in ob.keys(): nob[k] = ob[k]
    bpy.data.objects.remove(ob)
    if not me.materials:
        for m in mats: me.materials.append(m)
    me.shade_smooth()
    try: me.set_sharp_from_angle(angle=math.radians(sharp_deg))
    except Exception as e: print('sharp_from_angle:', e)
    flat_caps(me)
    return nob

def flat_caps(me):
    # big flat ngon caps shade flat; smoothing them against the bevel smears light across the face
    for p in me.polygons:
        if abs(p.normal.z) > 0.9999 or abs(p.normal.x) > 0.9999 or abs(p.normal.y) > 0.9999:
            p.use_smooth = False

def prism(name, loops, z0, z1, mat, bevel=0.0, sharp_deg=32):
    return to_mesh(curve_obj(name, loops, z0, z1, mat, bevel), sharp_deg)

def box(name, x0, x1, y0, y1, z0, z1, mat):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

def cutter(ob):
    ob.hide_render = True; ob.display_type = 'WIRE'; ob['cutter'] = True
    return ob

def subtract(target, cut):
    md = target.modifiers.new('cut_' + cut.name, 'BOOLEAN')
    md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = cut
    return md

def finish(target):
    # face-area weighted normals after the cuts: crisp hard-surface shading on every bevel
    md = target.modifiers.new('weighted', 'WEIGHTED_NORMAL')
    md.mode = 'FACE_AREA'; md.keep_sharp = True; md.weight = 100
    return md

# ---------------------------------------------------------------- materials
def principled(name, rgb, rough=0.45, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.1
    return m

def n64_plastic():
    # Nintendo's light grey, with the fine matte grain moulded into every Game Pak.
    m = principled('n64 grey', (0.245, 0.245, 0.255), rough=0.5)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    grain = nt.nodes.new('ShaderNodeTexNoise'); grain.inputs['Scale'].default_value = 4.0
    grain.inputs['Detail'].default_value = 3.0
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.1
    bump.inputs['Distance'].default_value = 0.025
    nt.links.new(tc.outputs['Object'], grain.inputs['Vector'])
    nt.links.new(grain.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # broad, faint roughness variation so flat faces don't read as CG-perfect
    var = nt.nodes.new('ShaderNodeTexNoise'); var.inputs['Scale'].default_value = 0.05
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 0.45; mr.inputs['To Max'].default_value = 0.56
    nt.links.new(tc.outputs['Object'], var.inputs['Vector'])
    nt.links.new(var.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m

def polished_steel():
    # bright nickel-plated screw steel: near-mirror, so it throws real highlights in the turn
    m = principled('screw steel polished', (0.93, 0.93, 0.95), rough=0.16, metal=1.0)
    b = m.node_tree.nodes['Principled BSDF']
    try:
        b.inputs['Anisotropic'].default_value = 0.35
    except Exception: pass
    return m

def printed(path, name):
    m = principled(name, (1, 1, 1), rough=0.42, coat=0.15)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = 'Cubic'; tex.extension = 'EXTEND'
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    return m

def gamebit(x, y, z, steel, dark, r=2.15):
    """A 3.8 mm GameBit screw head facing -z at depth z: a domed round head with the bit's
    annular groove and centre pin, so it reads as the security screw it is."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=24, radius=r, location=(x, y, z))
    head = bpy.context.active_object; head.name = 'screw'; head.scale.z = 0.42
    for p in head.data.polygons: p.use_smooth = True
    head.data.materials.append(steel)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r * 0.5, depth=0.5, location=(x, y, z - r * 0.42 + 0.12))
    groove = bpy.context.active_object; groove.name = 'screwgroove'
    for p in groove.data.polygons: p.use_smooth = True
    groove.data.materials.append(dark)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r * 0.2, depth=0.6, location=(x, y, z - r * 0.42 + 0.02))
    pin = bpy.context.active_object; pin.name = 'screwpin'
    for p in pin.data.polygons: p.use_smooth = True
    pin.data.materials.append(steel)
    for o in (head, groove, pin):
        o.data.update()

def emission(name, rgb=(1, 1, 1), strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def holdout():
    m = bpy.data.materials.new('holdout'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeHoldout')
    nt.links.new(h.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def label_art(path):
    m = principled('label art', (1, 1, 1), rough=0.36, coat=0.25)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path)
    tex.interpolation = 'Cubic'; tex.extension = 'EXTEND'
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    return m, tex.image.size[0] / max(1, tex.image.size[1])

# ---------------------------------------------------------------- the cart
def build(m=None):
    grey = n64_plastic()
    paper = principled('label paper', (0.86, 0.86, 0.86), rough=0.4, coat=0.3)
    pcb = principled('pcb', (0.02, 0.09, 0.04), rough=0.45)
    gold = principled('gold', (1.0, 0.74, 0.36), rough=0.22, metal=1.0)
    dark = principled('screw recess', (0.02, 0.02, 0.022), rough=0.6)
    sticker = principled('back sticker', (0.80, 0.80, 0.77), rough=0.45)

    # shell: straight sides, square connector edge, arched top with rounded shoulders
    body = prism('body', [arch(W / 2, 0.0, H, R_TOP, 7.5, 1.2)], -T, 0, grey, bevel=2.6)

    # front label well, arched top like the label itself
    def label_outline(off=0.0):
        return arch(LW / 2 + off, L_BOT - off, L_TOP + off, L_ARC_R + off, LR_TOP + off, LR_BOT + off)
    well = cutter(prism('well', [label_outline(WELL_MARGIN)], -RECESS, 4.0, None))
    subtract(body, well)

    # vertical grip lines framing the label (as on the US SNES cart, Nintendo's own lineage)
    lines = []
    for side in (-1, 1):
        for k in range(7):
            x = side * (LW / 2 + WELL_MARGIN + 3.0 + k * 1.75)
            y1 = top_y(x) - 9.0 - k * 0.2
            lines.append(rr(x - 0.42, L_BOT + 4.0, x + 0.42, y1, 0.41, 4))
    grooves = cutter(prism('grooves', lines, -0.45, 4.0, None))
    subtract(body, grooves)

    # the two shallow scoops at the lower front corners
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=12.0,
                                             location=(side * 61.0, 3.0, 9.0))
        s = bpy.context.active_object; s.name = 'scoop'
        for p in s.data.polygons: p.use_smooth = True
        subtract(body, cutter(s))

    # connector mouth on the bottom end, and the board inside it
    mouth = cutter(box('mouth', -46.5, 46.5, -2.0, 9.0, -12.6, -5.9, None))
    subtract(body, mouth)
    box('pcb', -45.8, 45.8, 0.9, 9.5, -9.85, -8.65, pcb)
    for i in range(25):
        x = -42.0 + i * 3.5
        for z0, z1 in ((-8.65, -8.6), (-9.9, -9.85)):
            box('finger', x - 1.05, x + 1.05, 1.2, 6.8, z0, z1, gold)

    # --- back -------------------------------------------------------------------------------
    steel = polished_steel()
    # dust-cover notches: two shallow pockets either side low on the back, kept inside the face
    for side in (-1, 1):
        subtract(body, cutter(box('notch', side * 44.0 - 4.0, side * 44.0 + 4.0, 3.0, 13.0, -T - 2.0, -T + 0.9, None)))
    # the two GameBit screws, each at the bottom of a round recess near the connector edge
    for side in (-1, 1):
        x, y = side * 24.0, 9.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.0, depth=4.0, location=(x, y, -T))
        hole = bpy.context.active_object; hole.name = 'screwhole'
        subtract(body, cutter(hole))
        gamebit(x, y, -T + 1.05, steel, dark, r=2.45)
    # the printed back sticker in its shallow well, upright when the cart is turned round
    subtract(body, cutter(box('backwell', -32.6, 32.6, 25.0, 64.6, -T - 2.0, -T + 0.35, None)))
    st = prism('sticker', [rr(-32.0, 25.6, 32.0, 63.6, 1.6)], -T + 0.30, -T + 0.32, sticker)
    tex_mat = printed(os.path.join(HERE, 'textures', 'n64_back.png'), 'n64 back sticker')
    st.data.materials.clear(); st.data.materials.append(tex_mat)
    while st.data.uv_layers: st.data.uv_layers.remove(st.data.uv_layers[0])
    uvl = st.data.uv_layers.new(name='UVMap'); uvl.active = True; uvl.active_render = True
    for poly in st.data.polygons:
        for li in poly.loop_indices:
            co = st.data.vertices[st.data.loops[li].vertex_index].co
            # seen from behind, +x is on the viewer's left
            uvl.data[li].uv = ((32.0 - co.x) / 64.0, (co.y - 25.6) / 38.0)

    # the label: a flat sheet in the well, with u, v over the 54.5 x 62.5 mm label
    lab = prism('label', [label_outline(0.0)], -RECESS + 0.04, -RECESS + 0.05, paper, sharp_deg=80)
    lab['label'] = True
    uv = lab.data.uv_layers.new(name='UVMap')
    for poly in lab.data.polygons:
        for li in poly.loop_indices:
            co = lab.data.vertices[lab.data.loops[li].vertex_index].co
            uv.data[li].uv = ((co.x + LW / 2) / LW, (co.y - L_BOT) / LH)
    finish(body)
    apply_cuts()
    return dict(view_tilt=12, size_mm=(W, H, T), label_mm=(LW, LH),
                notes='N64 Game Pak v2 (tools/cart3d/n64.py): 116 x 76.6 x 18.5 mm; arched top, label well, vertical '
                      'grip lines, lower corner scoops, connector mouth with board; back: two polished GameBit screws '
                      'in recesses, printed back sticker, dust-cover notches.')

def apply_cuts():
    """Bake every boolean, then drop the cutters: the turn renderer frames every mesh it sees."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.modifiers]:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        old = o.data; o.modifiers.clear(); o.data = me
        bpy.data.meshes.remove(old)
    for o in [o for o in bpy.context.scene.objects if o.get('cutter')]:
        bpy.data.objects.remove(o)

