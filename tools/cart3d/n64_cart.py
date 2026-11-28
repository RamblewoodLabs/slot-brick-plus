# Nintendo 64 Game Pak, v2: a full 3D model in bpy, rendered to Slot's shell format.
#
#   blender -b -P tools/cart3d/n64_cart.py -- <outdir> [samples] [label.png ...]
#
# Writes to <outdir>:
#   n64_cart.blend         the model (label = blank white paper)
#   shell.png              shelf face, label hidden (960 px master)
#   lit_blank.png          same, blank white label in place (for shade.png)
#   mask_raw.png           label as white emission, all else held out (for mask.png)
#   hero.png               3/4 beauty shot, blank label, shadow on a catcher plane
#   turn-<label>-NN.png    turn poses with that label as a texture (preview only)
# tools/cart3d/n64_post.py turns the passes into assets/carts/n64/{shell,mask,shade}.png + meta.toml.
#
# Units: 1 BU = 1 mm. Front face looks +Z, cart "up" is +Y (the end that stays out of the console),
# the connector edge is y = 0. Measurements: ConsoleMods (116 x 76.6 x 18.5 mm shell; label
# 54.5 x 62.5 mm, corner radius 4 top / 3 bottom, top edge on a 325 mm diameter arc).
# Label art is never baked into the repo's renders; the turn previews take label paths at run time.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(os.path.expanduser(ARGS[0] if ARGS else '~/Shared-Space/n64-3d/render'))
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 128
LABELS = ARGS[2:]
os.makedirs(OUT, exist_ok=True)
MASTER_W = 960
TILT = 12.0            # the shelf looks down on the cart by this much, so the top and depth read

W, H, T = 116.0, 76.6, 18.5
R_TOP = 220.0          # front-view arc of the top edge (the console's front curve)
LW, LH = 54.5, 62.5
LR_TOP, LR_BOT, L_ARC_R = 4.0, 3.0, 162.5
L_TOP = H - 4.8
L_BOT = L_TOP - LH
RECESS = 0.75          # label well depth
WELL_MARGIN = 0.9      # plastic lip between label edge and well wall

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

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:
        print('GPU setup failed', e)
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    # studio sweep: bright overhead softbox fading to dark below, for a long sheen on the top
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.4; ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.025, 1)
    ramp.color_ramp.elements[1].position = 0.8; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.35
    def sun(name, frm, strength, angle):
        l = bpy.data.lights.new(name, 'SUN'); l.energy = strength; l.angle = math.radians(angle)
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o.rotation_euler = (-Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
    sun('key', (-0.55, 0.62, 0.78), 2.7, 12)   # upper-left front, as every Slot cart is lit
    sun('fill', (0.75, 0.15, 0.6), 0.55, 50)
    sun('top', (0.05, 1.0, -0.25), 1.6, 8)      # grazes the top from behind: a bright top edge
    return sc

# ---------------------------------------------------------------- the cart
def build(sc):
    grey = n64_plastic()
    paper = principled('label paper', (0.86, 0.86, 0.86), rough=0.4, coat=0.3)
    pcb = principled('pcb', (0.02, 0.09, 0.04), rough=0.45)
    gold = principled('gold', (1.0, 0.74, 0.36), rough=0.22, metal=1.0)
    dark = principled('shadowed screw', (0.03, 0.03, 0.032), rough=0.5, metal=0.6)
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

    # back: two security screws and the plain back sticker (the dust-flap notches are left out:
    # their exact shape isn't measured yet, and the exact solver leaked them through the bevel)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.3, depth=8.0,
                                            location=(side * 21.0, 13.0, -T), rotation=(0, 0, 0))
        hole = bpy.context.active_object; hole.name = 'screwhole'
        subtract(body, cutter(hole))
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.25, depth=0.6,
                                            location=(side * 21.0, 13.0, -T + 2.6))
        bpy.context.active_object.data.materials.append(dark)
        bpy.context.active_object['solid'] = True
    back_well = cutter(box('backwell', -24.0, 24.0, 22.0, 52.0, -T - 2.0, -T + 0.4, None))
    subtract(body, back_well)
    finish(body)
    st = prism('sticker', [rr(-23.2, 22.8, 23.2, 51.2, 1.5)], -T + 0.36, -T + 0.38, sticker)

    # the label: a flat sheet in the well, with u, v over the 54.5 x 62.5 mm label
    lab = prism('label', [label_outline(0.0)], -RECESS + 0.04, -RECESS + 0.05, paper, sharp_deg=80)
    lab['label'] = True
    uv = lab.data.uv_layers.new(name='UVMap')
    for poly in lab.data.polygons:
        for li in poly.loop_indices:
            co = lab.data.vertices[lab.data.loops[li].vertex_index].co
            uv.data[li].uv = ((co.x + LW / 2) / LW, (co.y - L_BOT) / LH)
    return body, lab, paper

def set_label_uv(lab, img_aspect):
    """Cover-fit the art to the label, keeping the middle (as Slot fits labels)."""
    la = LW / LH
    uv = lab.data.uv_layers['UVMap']
    for poly in lab.data.polygons:
        for li in poly.loop_indices:
            co = lab.data.vertices[lab.data.loops[li].vertex_index].co
            u = (co.x + LW / 2) / LW; v = (co.y - L_BOT) / LH
            if img_aspect > la: u = 0.5 + (u - 0.5) * la / img_aspect
            else: v = 0.5 + (v - 0.5) * img_aspect / la
            uv.data[li].uv = (u, v)

def solid_objects(sc):
    return [o for o in sc.objects if o.type == 'MESH' and not o.get('cutter')]

def world_points(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for ob in objs:
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        pts += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts

def ortho_camera(sc, tilt, pts, pad=0.025, width=MASTER_W, fixed=None):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    R = Matrix.Rotation(math.radians(-tilt), 4, 'X')
    Rt = R.to_3x3().transposed()
    q = [Rt @ p for p in pts]
    x0, x1 = min(p.x for p in q), max(p.x for p in q)
    y0, y1 = min(p.y for p in q), max(p.y for p in q)
    if fixed: (x0, x1, y0, y1) = fixed
    w, h = x1 - x0, y1 - y0; p = pad * w
    cam.ortho_scale = w + 2 * p
    sc.render.resolution_x = width; sc.render.resolution_y = int(round(width * (h + 2 * p) / (w + 2 * p)))
    sc.render.resolution_percentage = 100
    co.matrix_world = R @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, 600))
    cam.clip_end = 3000
    return co, (x0, x1, y0, y1)

def look_at(eye, tgt, up=Vector((0, 1, 0))):
    f = (tgt - eye).normalized(); r = f.cross(up).normalized(); u = r.cross(f)
    m = Matrix(((r.x, u.x, -f.x, eye.x), (r.y, u.y, -f.y, eye.y), (r.z, u.z, -f.z, eye.z), (0, 0, 0, 1)))
    return m

def render(sc, path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def main():
    sc = reset()
    body, lab, paper = build(sc)
    parts = solid_objects(sc)
    shelf_cam, _ = ortho_camera(sc, TILT, world_points([body]))
    shelf_res = (sc.render.resolution_x, sc.render.resolution_y)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'n64_cart.blend'))

    # 1) shelf passes in Slot's format
    lab.hide_render = True; render(sc, os.path.join(OUT, 'shell.png'))
    lab.hide_render = False; render(sc, os.path.join(OUT, 'lit_blank.png'))

    # 2) hero: 3/4 view, perspective, standing on a shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, -0.02, 0), rotation=(math.radians(-90), 0, 0))
    floor = bpy.context.active_object; floor.is_shadow_catcher = True
    hc = bpy.data.cameras.new('hero'); hc.lens = 85
    ho = bpy.data.objects.new('hero', hc); sc.collection.objects.link(ho)
    tgt = Vector((0, H / 2 - 2, -T / 2)); eye = tgt + Vector((-0.5, 0.3, 0.82)).normalized() * 380
    ho.matrix_world = look_at(eye, tgt); hc.clip_end = 5000
    sc.camera = ho; sc.render.resolution_x, sc.render.resolution_y = 1600, 1200
    render(sc, os.path.join(OUT, 'hero.png'))
    if LABELS:
        mat, aspect = label_art(LABELS[0])
        lab.data.materials.clear(); lab.data.materials.append(mat); set_label_uv(lab, aspect)
        render(sc, os.path.join(OUT, 'hero-label.png'))
        lab.data.materials.clear(); lab.data.materials.append(paper)

    # 3) turn poses with a real label as a texture (preview only; never committed)
    floor.hide_render = True
    pivot = bpy.data.objects.new('cart', None); sc.collection.objects.link(pivot)
    pivot.location = (0, H / 2, -T / 2); bpy.context.view_layer.update()
    for o in parts + [o for o in sc.objects if o.get('cutter')]:
        mw = o.matrix_world.copy(); o.parent = pivot; o.matrix_world = mw
    bpy.context.view_layer.update()
    turn_poses = [0, 35, 70, 90, 140, 180]
    pivot.rotation_euler = (0, 0, 0)
    fixed = None
    # one frame that fits every pose, so the cart's scale stays put while it turns
    allp = []
    for a in turn_poses:
        pivot.rotation_euler.y = math.radians(a); bpy.context.view_layer.update()
        allp += world_points([body])
    pivot.rotation_euler.y = 0
    tcam, _ = ortho_camera(sc, TILT, allp, pad=0.04, width=720)
    for li, path in enumerate(LABELS):
        mat, aspect = label_art(path)
        lab.data.materials.clear(); lab.data.materials.append(mat); set_label_uv(lab, aspect)
        for a in turn_poses:
            pivot.rotation_euler.y = math.radians(a)
            render(sc, os.path.join(OUT, 'turn-%d-%03d.png' % (li, a)))
    pivot.rotation_euler.y = 0
    lab.data.materials.clear(); lab.data.materials.append(paper)
    sc.camera = shelf_cam
    sc.render.resolution_x, sc.render.resolution_y = shelf_res

    # 4) mask: the label as flat white, everything else held out (occlusion stays exact)
    sc.view_settings.view_transform = 'Standard'
    ho_m = holdout(); em = emission('mask')
    for o in sc.objects:
        if o.type == 'MESH' and not o.get('cutter') and o is not floor:
            o.data.materials.clear(); o.data.materials.append(em if o.get('label') else ho_m)
    for l in [o for o in sc.objects if o.type == 'LIGHT']: l.hide_render = True
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    sc.cycles.samples = 16; sc.cycles.use_denoising = False
    render(sc, os.path.join(OUT, 'mask_raw.png'))

main()
