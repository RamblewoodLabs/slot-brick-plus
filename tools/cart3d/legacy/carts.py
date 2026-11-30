# Parametric cartridge shells for Slot. Run: blender -b -P carts.py -- <name|all> [samples]
# Units: 1 BU = 1 mm. Front face looks +Z, cart "up" is +Y (the end that sticks out of the console).
import bpy, math, json, os, sys
from mathutils import Vector, Matrix

OUT = os.path.expanduser('~/Projects/slot-cart-renders')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WHICH = ARGS[0] if ARGS else 'all'
try:
    SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 128
except ValueError:
    SAMPLES = 128  # imported by qa_measure.py / other tools whose argv is not <name> <samples>

WIDTH_PX = 960
FONT = '/System/Library/Fonts/Supplemental/Arial Black.ttf'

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

def rr(x0, y0, x1, y1, r):
    return fillet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)

def prism(name, pts, z0, z1, mat, bevel=0.5, mw=None, coll=None, holes=()):
    """Outline pts (2D, CCW) extruded from z0 to z1 with a rounded edge; holes are inner outlines."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for loop in [pts, *holes]:
        sp = cu.splines.new('POLY'); sp.points.add(len(loop) - 1)
        for i, p in enumerate(loop):
            sp.points[i].co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True; sp.use_smooth = True
    h = (z1 - z0) / 2
    bevel = min(bevel, h * 0.95) if h > 0 else 0
    cu.extrude = max(h - bevel, 0.0)
    cu.bevel_depth = bevel; cu.bevel_resolution = 4
    try: cu.offset = -bevel
    except Exception: pass
    ob = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob.data.materials.append(mat)
    ob.location.z = (z0 + z1) / 2
    if mw is not None:
        ob.matrix_world = mw @ Matrix.Translation((0, 0, (z0 + z1) / 2))
    return ob

def flat(name, pts, z, mat, mw=None):
    """Flat sheet (a label): zero-thickness filled outline at depth z."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], 0, 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat); ob.location.z = z
    if mw is not None:
        ob.matrix_world = mw @ Matrix.Translation((0, 0, z))
    ob['label'] = True
    return ob

def text(s, size, x, y, z, depth, mat, rot=0.0, font=FONT, spacing=1.0):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = s; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = depth / 2; cu.space_character = spacing
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    ob = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat); ob.location = (x, y, z + depth / 2); ob.rotation_euler.z = rot
    return ob

# side profile (Y,Z) extruded along X from x0..x1: local X->world Y, local Y->world Z, local Z->world X
def yz_matrix():
    return Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

# ---------------------------------------------------------------- materials
def principled(name, rgb, rough=0.4, metal=0.0, coat=0.0, bump=0.0, bump_scale=1.6, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.08
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bump_scale
        nz.inputs['Detail'].default_value = 6.0
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.08
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[0], 1)
        b.inputs['Emission Strength'].default_value = emit[1]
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

class M:  # palette built per scene
    def __init__(self):
        self.black = principled('black plastic', (0.011, 0.011, 0.012), rough=0.42, bump=0.12)
        self.black_gloss = principled('black gloss', (0.014, 0.014, 0.016), rough=0.22, bump=0.05)
        self.black_matte = principled('black matte', (0.02, 0.02, 0.022), rough=0.62, bump=0.2, bump_scale=3.0)
        self.intv = principled('intv brown-black', (0.02, 0.016, 0.014), rough=0.58, bump=0.12)
        self.white = principled('hucard white', (0.80, 0.80, 0.78), rough=0.32, bump=0.03)
        self.gold = principled('gold contacts', (1.0, 0.72, 0.32), rough=0.22, metal=1.0)
        # HuCard pins lie flat, face-on to the camera: polished metal there mirrors the dark
        # backdrop, so they get a brushed finish that catches the key light and reads as gold.
        self.hucard_gold = principled('hucard gold', (1.0, 0.62, 0.2), rough=0.42, metal=0.9)
        self.alu = principled('brushed aluminium', (0.62, 0.62, 0.64), rough=0.28, metal=1.0, bump=0.05, bump_scale=0.3)
        self.paper = principled('label paper', (0.86, 0.86, 0.86), rough=0.4, coat=0.35)
        self.plexi = principled('marquee plexi', (0.9, 0.9, 0.9), rough=0.08, coat=1.0)
        self.smoke = principled('dark plexi', (0.01, 0.01, 0.012), rough=0.06, coat=1.0)

# ---------------------------------------------------------------- carts
# Each returns dict(notes, sources, view_tilt_deg)
def _genesis_family(m, label_h, notes, label_w=74.0, size=(109.0, 70.0, 17.0), grips=True):
    # Shared Sega Genesis / Mega Drive / 32X shell. The 32X label is a shorter 75 x 43 mm
    # well with a taller apron; Genesis uses the full 74 x 60 mm face (7 mm fold over the top).
    W, H, T = size
    body = fillet([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], [6, 6, 5, 5])
    prism('body', body, -T, -1.6, m.black, bevel=3.2)
    bulge = 15.6
    for side in (-1, 1):
        x0, x1 = (W / 2 - bulge, W / 2) if side > 0 else (-W / 2, -W / 2 + bulge)
        flank = fillet([(x0, 0.0), (x1, 0.0), (x1, H), (x0, H)],
                       [0.6, 6, 5, 0.6] if side > 0 else [6, 0.6, 0.6, 5])
        prism('flank', flank, -4.0, 0.0, m.black, bevel=2.4)
        for k in range(6 if grips else 0):   # the 32X shell has no grip ridges (Sega Hard Encyclopedia: fewer surface accents)
            y = H - 4.5 - k * 2.6
            prism('grip', rr(x0 + 2.2, y - 0.55, x1 - 2.2, y + 0.55, 0.4), -0.05, 0.35, m.black, bevel=0.3)
    lab_top = H - 0.3
    lab_bot = lab_top - label_h
    well_half = label_w / 2.0
    # apron from the connector up to the label; 32X has a much taller apron
    prism('apron', rr(-well_half - 1.4, 0.0, well_half + 1.4, lab_bot - 0.8, 1.0), -2.0, -0.4, m.black, bevel=0.5)
    prism('toplip', rr(-well_half - 1.4, H - 1.4, well_half + 1.4, H, 0.6), -2.2, -1.05, m.black, bevel=0.4)
    # 32X corners are 3 mm at the top, 6 mm at the bottom; Genesis is a milder 1.5 / 0.5
    r_top, r_bot = (3.0, 6.0) if label_h <= 45 else (0.5, 1.5)
    lab = flat('label', fillet([(-well_half, lab_bot), (well_half, lab_bot), (well_half, lab_top), (-well_half, lab_top)],
                               [r_bot, r_bot, r_top, r_top]), -1.0, m.paper)
    return dict(view_tilt=8, size_mm=(W, H, T), label_mm=(label_w, label_h), notes=notes)

def genesis(m):
    # US Sega Genesis cart (Sega shell, 1989-on): 109 x 70 x 17 mm, label 74 x 60 mm face.
    return _genesis_family(
        m, label_h=60.0, label_w=74.0,
        notes='US Sega Genesis shell (shared with PAL Mega Drive; no Japanese lock notch). The label '
              '(74x67 mm incl. 7 mm top fold, ConsoleMods; 74 x 60 mm face) sits in a recessed well between two raised, rounded side '
              'bulges with ridged grips at the top, over a plain apron. Rendered 8 degrees from above to show its depth.')

def mastersystem(m):
    W, H, T = 109.1, 69.3, 16.9
    body = fillet([(-50, 0), (50, 0), (54.5, 5), (54.5, H), (-54.5, H), (-54.5, 5)], [3, 4, 5, 5, 5, 4])
    prism('body', body, -T, 0, m.black, bevel=1.6)
    # shallow horizontal grooves across the lower face (photo-matched)
    for i in range(5):
        y = 6 + i * 3.0
        prism('groove', rr(-50, y - 0.35, 50, y + 0.35, 0.3), -0.25, 0.05, m.black_matte, bevel=0.1)
    # top label band (title strip, the rest of the 80.5x77 label wraps over the top and down the back)
    prism('recess', rr(-52.2, H - 15.6, 52.2, H + 0.5, 1.0), -0.35, 0.02, m.black, bevel=0.15)
    flat('label', rr(-51.5, H - 14.8, 51.5, H + 0.01, 1.5), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(103, 14.8),
                notes='US/EU Master System cart 109.1x69.3x16.9 mm (SMS Power caliper). Only the title strip of the wrap-around '
                      'label shows on the face (as on real carts). Groove count/spacing estimated from photos.')

def mastersystem_card(m):
    # US Sega Card, matched to the card photographed on the Teddy Boy US box (SMS Power scan):
    # black card, white grid label over the top ~60 %, plain black lower half with a shallow
    # recessed panel, two staggered rows of gold contacts at the connector edge.
    W, H, T = 54.0, 85.5, 2.0
    prism('card', rr(-27, 0, 27, H, 3.0), -T, 0, m.black, bevel=0.45)
    # photo (Evan-Amos Super Tennis card): a tall matte contact band at the bottom holding two
    # separate, staggered rows of large pads, with the printed serial panel above it
    prism('padband', rr(-24.0, 1.6, 24.0, 13.6, 1.0), -0.25, 0.01, m.black_matte, bevel=0.08)
    prism('panel', rr(-23.5, 15.0, 23.5, 28.0, 1.2), -0.25, 0.01, m.black_matte, bevel=0.08)
    for row, (y0, y1, off) in enumerate(((2.6, 6.8, 0.0), (8.0, 12.2, 1.2))):
        for i in range(18):
            x = -20.4 + off + i * 2.4
            if abs(x) > 21.6: continue
            prism('pin', rr(x - 0.75, y0, x + 0.75, y1, 0.35), 0.0, 0.06, m.gold, bevel=0.02)
    prism('recess', rr(-24.6, 29.6, 24.6, 83.2, 2.2), -0.2, 0.02, m.black, bevel=0.1)
    flat('label', rr(-24.0, 30.2, 24.0, 82.6, 2.0), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(48, 52.4),
                notes='US Sega Card 54x85.5x2 mm (Wikipedia, SMS Power caliper). Layout matched to the card shown on the Teddy Boy '
                      'US box scan (SMS Power): label over the top ~60 %, two staggered rows of contacts at the bottom.')

def gamegear(m):
    W, H, T = 66.0, 68.0, 10.0
    body = fillet([(-31, 0), (31, 0), (33, 3), (33, H - 2), (31, H), (-31, H), (-33, H - 2), (-33, 3)],
                  [3, 2, 8, 6, 6, 8, 2, 3])
    prism('body', body, -T, -1.0, m.black, bevel=1.2)
    # thicker grip lip along the top edge
    # photo (CC0): the top grip is a thick lip whose lower edge arches down toward the sides
    # pass 4: it is an inverted U - a band ~9.4 mm deep across the top whose 4 mm arms run down both sides to
    # ~25 mm below the top, the window's top corners sitting inside them (4 mm inner radius, clear of the label corners); 3 grip grooves on the band
    lip = [(32.5, H), (-32.5, H), (-32.5, H - 25.0), (-28.5, H - 25.0), (-28.5, H - 9.4), (28.5, H - 9.4), (28.5, H - 25.0), (32.5, H - 25.0)]
    prism('lip', fillet(lip, [6, 6, 1.5, 1.5, 4, 4, 1.5, 1.5]), -1.2, 1.3, m.black, bevel=0.6)
    for y in (H - 4.6, H - 6.0, H - 7.4):
        prism('lipgroove', rr(-16, y - 0.28, 16, y + 0.28, 0.28), 1.0, 1.32, m.black_matte, bevel=0.05)
    # face plate with the recessed label window
    prism('face', rr(-31.5, 2, 31.5, H - 9.0, 3), -1.2, 0, m.black, bevel=0.5, holes=[fillet([(-28.3, 16.8), (28.3, 16.8), (28.3, 58.2), (-28.3, 58.2)], [3.0, 3.0, 6.0, 6.0])])
    prism('windowfloor', rr(-29.3, 15.8, 29.3, 59.2, 3.0), -1.3, -0.8, m.black_matte, bevel=0.1)
    # moulded SEGA logo plate at the bottom
    prism('logoplate', rr(-14, 4.5, 14, 11.5, 3.5), 0, 0.35, m.black_matte, bevel=0.15)
    text('SEGA', 4.6, 0, 8.0, 0.35, 0.35, m.black_gloss, spacing=1.2)
    flat('label', rr(-27.5, 17.5, 27.5, 57.5, 2.5), -0.75, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(55.0, 40.0),
                notes='Game Gear cart 66x68x10 mm (ConsoleMods/Reddit measurements). Label 55 x 40 mm (SMS Power caliper; photo window 55.5 x 40.5); '
                      'includes the vertical GAME GEAR stripe, which is printed on the label itself.')

def atari2600(m):
    W, H, T = 82.0, 98.0, 20.0
    # side profile: flat front, the top 9 mm angles back toward the end that sticks out
    prof = fillet([(0, -T), (H, -T), (H, -7.0), (H - 9.0, 0), (0, 0)], [2, 2, 2, 3, 2])
    prism('body', prof, -W / 2, W / 2, m.black, bevel=1.5, mw=yz_matrix())
    # photo (Atari Combat CX-2601, JoRgE-1987 CC BY-SA 4.0): the face borders beside the label are
    # plain, and the angled top carries the recessed end-label frame, not ribs (grip ribs are on the back)
    ang = math.atan2(7.0, 9.0)
    tilt = Matrix.Translation((0, H - 9.0, 0)) @ Matrix.Rotation(-ang, 4, 'X')
    prism('endframe', rr(-35.6, 1.4, 35.6, 10.2, 1.2), -0.25, 0.02, m.black_matte, bevel=0.15, mw=tilt)
    prism('recess', rr(-35.7, 4.1, 35.7, 90.6, 2.4), -0.3, 0.02, m.black, bevel=0.15)
    flat('label', rr(-34.925, 4.6, 34.925, 90.33, 2.0), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(69.85, 85.73),
                notes='Atari CX-style 2600 shell 82x98x20 mm (AtariAge/ConsoleMods). Front label 2.75x3.375 in (AtariAge spec). '
                      'Top 9 mm angled back with the recessed end-label frame; plain face borders; Activision/Parker/US Games shells differ slightly.')

def atari7800(m):
    W, H, T = 82.0, 98.0, 20.0
    prof = fillet([(0, -T), (H, -T), (H, -10.0), (H - 6.0, 0), (0, 0)], [2, 2, 6, 6, 2])
    prism('body', prof, -W / 2, W / 2, m.black, bevel=1.5, mw=yz_matrix())
    # smooth 7800 shell: shallow raised frame instead of ribs, finger dimple at the top
    prism('frame', rr(-38.5, 2.0, 38.5, 93.5, 3.0), 0, 0.3, m.black_gloss, bevel=0.2)
    prism('recess', rr(-35.9, 4.1, 35.9, 90.6, 2.4), 0.0, 0.31, m.black_gloss, bevel=0.1)
    prism('dimple', rr(-14, 94.2, 14, 96.6, 1.2), -1.2, -0.2, m.black_matte, bevel=0.3)
    flat('label', rr(-34.925, 4.6, 34.925, 90.33, 2.0), 0.33, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(69.85, 85.73),
                notes='7800 uses the 2600 footprint and the same 2.75x3.375 in label (AtariAge spec); shell modelled smoother/glossier '
                      'with a rounded top. Fine moulding details (top end text) omitted.')

def tg16(m):
    W, H, T = 53.0, 84.0, 2.0
    prism('card', rr(-26.5, 0, 26.5, H, 2.5), -T, 0, m.white, bevel=0.35)
    # black contact end (the end that goes into the console), with the exposed gold comb
    prism('blackend', fillet([(-26.5, H - 14.5), (26.5, H - 14.5), (26.5, H), (-26.5, H)], [0, 0, 2.5, 2.5]),
          0.0, 0.05, m.black_gloss, bevel=0.02)
    for i in range(38):
        x = -23.5 + i * 47 / 37
        prism('pin', rr(x - 0.42, H - 3.6, x + 0.42, H - 0.6, 0.15), 0.05, 0.09, m.hucard_gold, bevel=0.02)
    flat('label', rr(-23.6, 3.2, 23.6, H - 19.0, 1.5), 0.02, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(47.2, 61.8),
                notes='HuCard/TurboChip 53x84x2 mm (ConsoleMods, ApolloBoy). White TurboChip face with the black contact end; '
                      'label placement from ES-DE scans. Real TurboChips also have a clear top-edge lip, not modelled.')

def intellivision(m):
    W, L, T = 68.0, 88.0, 16.0
    # side profile in (Y,Z): label end at y=0 slopes 45 deg; top is z=0
    s = 13.0
    prof = fillet([(0, -T), (L, -T), (L, 0), (s, 0), (0, -s)], [1.5, 1.5, 1.5, 3.0, 2.5])
    prism('body', prof, -W / 2, W / 2, m.intv, bevel=1.2, mw=yz_matrix())
    # ridged grips: ribs across the top surface behind the sloped end, and down both long edges
    for i in range(10):
        y = s + 3 + i * 2.6
        prism('rib', rr(-31, y - 0.6, 31, y + 0.6, 0.4), -0.2, 0.7, m.intv, bevel=0.35)
    for side in (-1, 1):
        mw = Matrix.Translation((side * W / 2, 0, 0)) @ Matrix.Rotation(side * math.pi / 2, 4, 'Y')
        for i in range(10):
            y = s + 3 + i * 2.6
            prism('siderib', rr(-T + 3, y - 0.5, -3, y + 0.5, 0.3) if side < 0 else rr(3, y - 0.5, T - 3, y + 0.5, 0.3), -0.45, 0.05, m.intv, bevel=0.2, mw=mw)
    # end label on the 45-degree slope, in a raised frame
    ang = math.radians(45)
    slope = Matrix.Translation((0, 0, -s)) @ Matrix.Rotation(ang, 4, 'X')
    sl = s * math.sqrt(2)
    prism('frame', rr(-32, 0.9, 32, sl - 0.9, 1.6), 0, 0.5, m.intv, bevel=0.3, mw=slope)
    prism('window', rr(-30.2, 2.0, 30.2, sl - 2.0, 1.0), 0.0, 0.52, m.black_matte, bevel=0.05, mw=slope)
    flat('label', rr(-30.0, 2.2, 30.0, sl - 2.2, 1.0), 0.54, m.paper, mw=slope)
    return dict(view_tilt=40, size_mm=(W, L, T), label_mm=(60, sl - 4.4),
                notes='Mattel Intellivision cart 68x88x16 mm (ConsoleMods / Science Museum 90x66x16). Mattel carts carry only an end label; '
                      'it sits on the 45-degree sloped end that sticks out of the console side slot. Rendered from 50 deg above so the '
                      'sloped label faces the camera and the ridged top/edges read. Slope angle and rib count estimated from photos.')

def lynx(m):
    W, H = 58.0, 61.0
    prism('card', rr(-29, 0, 29, H - 6, 2.0), -2.4, 0, m.black, bevel=0.4)
    # curved lip at the top end (the grip that stays outside the slot)
    lip = fillet([(-29, H - 8), (29, H - 8), (29, H - 3), (25, H), (-25, H), (-29, H - 3)], [1, 1, 3, 4, 4, 3])
    prism('lip', lip, -5.0, 1.2, m.black, bevel=1.0)
    for i in range(5):
        y = H - 2.0 - i * 1.3
        prism('liprib', rr(-21, y - 0.3, 21, y + 0.3, 0.2), 1.2, 1.45, m.black, bevel=0.12)
    flat('label', rr(-27.5, 1.5, 27.5, H - 9.0, 1.5), 0.02, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, 2.4), label_mm=(55, 50.5),
                notes='Atari Lynx card 58x61 mm, 2.4 mm card with a thicker curved grip lip (ConsoleMods, karri). The striped strip '
                      'at the label foot on ES-DE scans is printed on the label. Lip profile estimated; Lynx II carts are the same.')

def marquee(m):
    W, H = 260.0, 80.0
    prism('backbox', rr(-W / 2, 0, W / 2, H, 2.0), -14, -3, m.black_matte, bevel=1.0)
    prism('plexi', rr(-W / 2 + 4, 4, W / 2 - 4, H - 4, 1.0), -3, -1.2, m.smoke, bevel=0.2)
    # aluminium retainer strips top and bottom (they overlap the plexi edge, as real marquees do)
    for y0, y1 in ((0, 6.5), (H - 6.5, H)):
        prism('retainer', rr(-W / 2, y0, W / 2, y1, 1.0), -1.4, 0.4, m.alu, bevel=0.6)
    for x in (-W / 2 + 0.8, W / 2 - 0.8):
        prism('endcap', rr(x - 2.2, 0, x + 2.2, H, 1.0), -1.6, 0.5, m.black_gloss, bevel=0.6)
    flat('label', rr(-W / 2 + 4.2, 4.2, W / 2 - 4.2, H - 4.2, 0.5), -1.15, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, 14), label_mm=(W - 8.4, H - 8.4), backlit=True,
                notes='Arcade has no carts: a backlit marquee panel (~3.25:1, typical 26x8 in marquee), plexi held by aluminium '
                      'retainers top/bottom, which overlap the art edge (the mask accounts for it). Use MAME marquee art as the "label".')

CARTS = dict(genesis=genesis, mastersystem=mastersystem, mastersystem_card=mastersystem_card, gamegear=gamegear,
             atari2600=atari2600, tg16=tg16, intellivision=intellivision, arcade=marquee, atarilynx=lynx, atari7800=atari7800)


# ---------------------------------------------------------------- MGT-17 systems
def colecovision(m):
    # ColecoVision cart, matched to the ES-DE/ScreenScraper scans (600x692 px): tall black shell,
    # the label (white-bordered, Coleco's black design) over the top 87 %, a plain apron with a
    # shallow step at the connector end.
    W, H, T = 89.0, 103.0, 18.0
    prism('body', rr(-W / 2, 0, W / 2, H, 3.0), -T, 0, m.black, bevel=1.4)
    # photo (DrWhatIKnow, CC BY-SA 3.0): the label is ~80 % of the face width with a plain black
    # border all round and a deeper apron at the connector end
    prism('apron', rr(-W / 2 + 3, 2.5, W / 2 - 3, 15.6, 1.0), -0.35, 0.02, m.black_matte, bevel=0.1)
    prism('recess', rr(-36.8, 18.2, 36.8, 98.8, 2.0), -0.3, 0.02, m.black, bevel=0.15)
    flat('label', rr(-36.0, 19.0, 36.0, 98.0, 1.5), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(72.0, 79.0),
                notes='ColecoVision cart ~89x103x18 mm (scan ratio 0.867 at the 89 mm width, AtariAge/ColecoVision.dk photos). '
                      'Label over the top 87 %, plain stepped apron at the connector end, which goes into the console.')

def atari5200(m):
    # Atari 5200 cart: wide black shell, 112 x 104 x 20 mm (Reddit / axis-corrected ConsoleMods).
    # Landscape 85.73 x 69.85 mm label (AtariAge / Minimax) in the upper middle; ribs outboard.
    W, H, T = 112.0, 104.0, 20.0
    body = fillet([(-W / 2 + 4, 0), (W / 2 - 4, 0), (W / 2, 6), (W / 2, H), (-W / 2, H), (-W / 2, 6)], [2, 3, 4, 4, 4, 3])
    prism('body', body, -T, 0, m.black, bevel=1.6)
    lw, lh = 85.73, 69.85
    lab_top = H - 6.5
    lab_bot = lab_top - lh
    # The real 5200 has rubber-style grip notches on all four edges, not just the sides
    # (Evan-Amos, File:Atari-5200-Cartridge.jpg).
    for side in (-1, 1):
        for i in range(17):
            y = 9 + i * 5.2
            x0, x1 = (lw / 2 + 1.2, W / 2 - 0.4) if side > 0 else (-W / 2 + 0.4, -lw / 2 - 1.2)
            prism('rib', rr(x0, y - 1.1, x1, y + 1.1, 0.8), -0.4, 0.9, m.black, bevel=0.5)
    for i in range(17):
        x = -W / 2 + 9 + i * 5.2
        prism('rib', rr(x - 1.1, H - 6.2, x + 1.1, H - 0.4, 0.8), -0.4, 0.9, m.black, bevel=0.5)
        # bottom band: leave a clear apron in the middle for the molded mark and the two slots
        if abs(x) > 22:
            prism('rib', rr(x - 1.1, 0.4, x + 1.1, 6.2, 0.8), -0.4, 0.9, m.black, bevel=0.5)
    # two connector openings on the front bottom edge
    for x in (-11.0, 11.0):
        prism('slot', rr(x - 6.0, -0.2, x + 6.0, 3.2, 0.4), -1.2, 0.05, m.black_matte if hasattr(m, 'black_matte') else m.black, bevel=0.1)
    prism('recess', rr(-lw / 2 - 0.8, lab_bot - 0.7, lw / 2 + 0.8, lab_top + 0.7, 2.0), -0.3, 0.02, m.black, bevel=0.15)
    flat('label', rr(-lw / 2, lab_bot, lw / 2, lab_top, 1.5), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(lw, lh),
                notes='Atari 5200 cart 112x104x20 mm (wide face; ConsoleMods 104x112 is the same pair with axes swapped). '
                      'Ribbed grips down both sides, 85.73 x 69.85 mm label in the upper middle; the connector end is the plain bottom.')

def atari800_floppy(m):
    # Atari 400/800 software on this card is disk and tape images (.xex/.atr), not carts, so the
    # shelf shows the 5.25-inch floppy it came on: black jacket, hub hole and head window, a label
    # strip along the top. The head-window edge goes into the drive first.
    S = 133.35
    disc = principled('disk oxide', (0.035, 0.024, 0.018), rough=0.25)
    hub = [(math.cos(a) * 19.0, S / 2 + math.sin(a) * 19.0) for a in [2 * math.pi * k / 64 for k in range(64)]]
    win = rr(-6.0, 6.5, 6.0, 41.5, 6.0)
    idx = [(22.0 + math.cos(a) * 3.0, S / 2 - 6 + math.sin(a) * 3.0) for a in [2 * math.pi * k / 24 for k in range(24)]]
    out = [(-S / 2, 0), (S / 2, 0), (S / 2, S - 32), (S / 2 - 3.5, S - 32), (S / 2 - 3.5, S - 25), (S / 2, S - 25), (S / 2, S), (-S / 2, S)]
    jacket = fillet(out, [1.5, 1.5, 0, 0.4, 0.4, 0, 1.5, 1.5])
    prism('jacket', jacket, -1.6, 0, m.black_matte, bevel=0.3, holes=[hub[::-1], win[::-1], idx[::-1]])
    prism('disc', [(math.cos(a) * 64.0, S / 2 + math.sin(a) * 64.0) for a in [2 * math.pi * k / 96 for k in range(96)]], -1.3, -0.5, disc, bevel=0.05)
    prism('ring', [(math.cos(a) * 17.5, S / 2 + math.sin(a) * 17.5) for a in [2 * math.pi * k / 64 for k in range(64)]], -0.55, -0.4, principled('hub ring', (0.5, 0.5, 0.48), rough=0.5), bevel=0.02,
          holes=[[(math.cos(a) * 14.3, S / 2 + math.sin(a) * 14.3) for a in [2 * math.pi * k / 64 for k in range(64)]][::-1]])
    flat('label', rr(-58.0, S - 41.0, 52.0, S - 5.0, 1.2), 0.05, m.paper)
    return dict(view_tilt=0, size_mm=(S, S, 1.6), label_mm=(110.0, 36.0),
                notes='5.25-inch floppy 133.35 mm square (ECMA-78). Hub hole 38 mm, head window, index hole, write-protect notch on '
                      'the right edge; label strip along the top edge, clear of the notch. Atari 800 disk/tape images go on this shelf.')

def vectrex(m):
    # GCE Vectrex cart: black shell, label over most of the front, ridged grip across the top
    # end that stays out of the console.
    W, H, T = 90.0, 93.0, 16.0
    prism('body', rr(-W / 2, 0, W / 2, H, 3.0), -T, 0, m.black, bevel=1.3)
    for i in range(6):
        y = H - 3.0 - i * 2.0
        prism('grip', rr(-40, y - 0.5, 40, y + 0.5, 0.3), -0.2, 0.55, m.black, bevel=0.25)
    prism('recess', rr(-41.5, 4.5, 41.5, H - 15.5, 2.0), -0.3, 0.02, m.black, bevel=0.15)
    flat('label', rr(-40.8, 5.2, 40.8, H - 16.2, 1.5), 0.04, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(81.6, 71.6),
                notes='GCE Vectrex cart ~90x93x16 mm (photos, AtariAge). Front label, ridged grip band across the top end; '
                      'proportions estimated from photos, no ScreenScraper scans for Vectrex on the EVO.')

def sega32x(m):
    # Same Genesis shell, but the official 32X label is a shorter 75 x 43 mm well (taller apron).
    return _genesis_family(
        m, label_h=43.0, label_w=75.0, size=(111.0, 72.0, 16.0), grips=False,
        notes='Sega 32X cart: Genesis-style shell, but 111 x 72 x 16 mm (ConsoleMods / Reddit calipers; wider so it cannot go straight into a Mega Drive); 75 x 43 mm label with the printed 32X stripe '
              'in the recess between the side bulges; no grip ridges (Sega Hard Encyclopedia: simpler surface than the MD cart); taller apron below; connector end at the bottom.')

def n64(m):
    # Nintendo 64 Game Pak 116x75x18 mm, grey, photo-matched: a wide rectangular body with
    # straight sides all the way down and a straight bottom edge (the connector end); a gently
    # rounded top with ridged grips across it; the label in a recessed window with grip
    # grooves either side.
    W, H, T = 116.0, 75.0, 18.0
    grey = principled('n64 grey', (0.30, 0.30, 0.31), rough=0.48, bump=0.08)
    top = [(58.0 - k * 116.0 / 24, H - 4.0 + 4.0 * (1 - ((58.0 - k * 116.0 / 24) / 58.0) ** 2)) for k in range(25)]
    out = [(-58, 0), (58, 0)] + top
    radii = [2.0, 2.0] + [9] + [0] * 23 + [9]
    prism('body', fillet(out, radii), -T, 0, grey, bevel=1.8)
    groove = principled('groove', (0.2, 0.2, 0.21), rough=0.6)
    for side in (-1, 1):
        for i in range(9):
            y = 22 + i * 4.6
            x0, x1 = (34.0, 54.0) if side > 0 else (-54.0, -34.0)
            prism('groove', rr(x0, y - 0.5, x1, y + 0.5, 0.3), -0.35, 0.03, groove, bevel=0.1)
    # ridged top grip: ribs following the rounded top, above the label window
    for k in range(3):
        yk = H - 1.6 - k * 1.5
        arc = [(x, yk - 4.0 * ((x / 58.0) ** 2)) for x in [-50 + 100 * t / 20 for t in range(21)]]
        rib = [(x, y + 0.45) for x, y in arc] + [(x, y - 0.45) for x, y in arc[::-1]]
        prism('rib', rib, 0.0, 0.6, grey, bevel=0.2)
    # the label window: a raised rim round a shallow well, the label laid in the well
    prism('rim', rr(-29.6, 6.0, 29.6, 66.4, 3.5), 0, 0.7, grey, bevel=0.3, holes=[rr(-28.0, 7.6, 28.0, 64.8, 2.6)[::-1]])
    flat('label', rr(-27.4, 8.2, 27.4, 64.2, 2.2), 0.05, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(54.8, 56.0),
                notes='N64 Game Pak 116x75x18 mm (Nintendo/ConsoleMods). Grey rectangular shell, straight sides and a straight '
                      'connector edge, gently rounded ridged top, label in a recessed window between ribbed grips.')

def nds(m):
    # Nintendo DS Game Card 33 x 35 x 3.64 mm: dark grey, label over the face below a top ridge, a
    # keying notch on the right edge, and the 17 contacts on the back at the bottom edge, which
    # goes into the slot first; they face away once the card is in.
    W, H, T = 33.0, 35.0, 3.64
    dark = principled('ds card', (0.035, 0.035, 0.038), rough=0.4, bump=0.05)
    out = [(-W / 2, 0), (W / 2, 0), (W / 2, 7.0), (W / 2 - 1.0, 7.8), (W / 2 - 1.0, 10.2), (W / 2, 11.0), (W / 2, H), (-W / 2, H)]
    # overall 3.64 mm including the 0.2 mm top ridge and the 0.35 mm moulded back text
    zb = -T + 0.55
    prism('card', fillet(out, [0.8, 0.8, 0.2, 0.3, 0.3, 0.2, 1.6, 1.6]), zb, 0, dark, bevel=0.3)
    # photo: thin frame at the top, label high on the face, a ~5 mm bottom ledge with a small arrow
    prism('ridge', rr(-W / 2, H - 1.4, W / 2, H, 1.2), zb, 0.2, dark, bevel=0.12)
    prism('arrow', [(-1.3, 3.0), (1.3, 3.0), (0.0, 1.7)], -0.02, 0.06, principled('ds arrow', (0.01, 0.01, 0.012), rough=0.6), bevel=0.0)
    for i in range(17):
        x = -14.4 + i * 1.8
        prism('pin', rr(x - 0.6, 0.6, x + 0.6, 4.2, 0.2), zb - 0.05, zb + 0.02, m.gold, bevel=0.02)
    # Nintendo label template NTR-62-0147-001D: 26.3 x 28.5 mm, lower-left corner square-cut
    flat('label', fillet([(-13.15, 4.6), (13.15, 4.6), (13.15, 33.1), (-13.15, 33.1)], [0.0, 1.0, 1.0, 1.0]), 0.03, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(26.3, 28.5),
                notes='Nintendo DS card 33 W x 35 H x 3.64 mm (portrait; GameVerifying caliper 3.64 +/-0.02). Contacts are on the back at the connector end, so the card '
                      'goes in label up with the contacts facing away, as on the DS; label from the ScreenScraper card scans.')

def psp_umd(m):
    # PSP UMD 65x64x4.2 mm: a shell with a round top, the printed disc seen through the front,
    # a white hub. The flat bottom edge goes into the drive first; the read window is on the back.
    W, H, T = 65.0, 64.0, 4.2
    shellm = principled('umd shell', (0.72, 0.72, 0.72), rough=0.3, bump=0.03)
    cy = H - W / 2
    arc = [(math.cos(a) * W / 2, cy + math.sin(a) * W / 2) for a in [math.pi * k / 32 for k in range(33)]]
    out = [(-W / 2, 0), (W / 2, 0)] + arc[:] 
    radii = [3.0, 3.0] + [0] * 33
    dc = (0.0, cy + 0.5)
    hole = [(dc[0] + math.cos(a) * 29.5, dc[1] + math.sin(a) * 29.5) for a in [2 * math.pi * k / 96 for k in range(96)]]
    prism('shell', fillet(out, radii), -T, -T + 1.2, shellm, bevel=0.3)
    prism('front', fillet(out, radii), -1.4, 0, shellm, bevel=0.35, holes=[hole[::-1]])
    hubr = [(dc[0] + math.cos(a) * 10.5, dc[1] + math.sin(a) * 10.5) for a in [2 * math.pi * k / 64 for k in range(64)]]
    prism('hub', hubr, -1.0, -0.6, principled('hub white', (0.85, 0.85, 0.85), rough=0.35), bevel=0.15)
    text('UMD', 3.6, dc[0], dc[1] + 0.8, -0.6, 0.08, m.black_gloss)
    text('PSP', 3.0, -W / 2 + 9.0, 2.6, 0, 0.12, m.black_gloss, spacing=1.1)
    flat('label', [(dc[0] + math.cos(a) * 29.0, dc[1] + math.sin(a) * 29.0) for a in [2 * math.pi * k / 96 for k in range(96)]], -1.2, m.paper)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(58.0, 58.0),
                notes='Sony UMD 65 x 64 x 4.2 mm (SCEI PSP spec sheet, May 2004; 60 mm disc). Round-topped shell; the printed disc shows through the front opening '
                      'around a white hub. No contacts: the read window is on the back, so the flat bottom edge leads into the drive.')

def vectrex_console(m):
    # GCE Vectrex (1982), the console itself, as the Vectrex shelf shows it: a tall black cabinet
    # with its own portrait 9-inch screen behind a bevelled bezel (the label window: the game's
    # art stands in for its coloured overlay), the white VECTREX name under it and the controller
    # docked across the foot. 240 x 360 mm front; the CRT's tapering back is left off (160 mm
    # shown) so the turn reads as a cabinet without dwarfing the shelf.
    W, H, T = 240.0, 360.0, 160.0
    dark = principled('vectrex black', (0.025, 0.025, 0.027), rough=0.42, bump=0.05)
    grey = principled('pad grey', (0.09, 0.09, 0.095), rough=0.5)
    red = principled('stick red', (0.55, 0.04, 0.03), rough=0.35)
    white = principled('logo white', (0.85, 0.85, 0.85), rough=0.5)
    glass = principled('screen glass', (0.01, 0.01, 0.012), rough=0.12)
    prism('body', rr(-W / 2, 0, W / 2, H, 12.0), -T, 0, dark, bevel=6.0)
    # bezel: a raised, bevelled frame round the screen
    prism('bezel', rr(-106, 112, 106, 348, 10.0), 0, 5.0, dark, bevel=2.5, holes=[rr(-96, 122, 96, 338, 6.0)[::-1]])
    prism('glass', rr(-97, 121, 97, 339, 6.5), 0.0, 1.0, glass, bevel=0.4)
    flat('label', rr(-95, 123, 95, 337, 5.5), 1.2, m.paper)
    text('VECTREX', 15, 0, 96, 0, 0.8, white, spacing=1.15)
    # the controller, docked in its recess across the foot
    prism('dock', rr(-112, 8, 112, 80, 6.0), -6.0, 0.4, principled('dock', (0.012, 0.012, 0.013), rough=0.6), bevel=1.0)
    prism('pad', rr(-106, 14, 106, 74, 8.0), -4.0, 6.0, grey, bevel=2.5)
    prism('stickbase', rr(-88, 30, -58, 60, 15.0), 6.0, 9.0, dark, bevel=1.2)
    prism('stick', rr(-79, 39, -67, 51, 6.0), 9.0, 16.0, red, bevel=2.5)
    for i in range(4):
        x = 12 + i * 22
        prism('button', rr(x - 7, 37, x + 7, 51, 7.0), 6.0, 9.5, dark, bevel=1.5)
    return dict(view_tilt=0, size_mm=(W, H, T), label_mm=(190, 214),
                notes='GCE Vectrex console (240 x 360 mm front, GCE/Milton Bradley): portrait screen in a bevelled bezel, '
                      'VECTREX under it, controller docked across the foot. The screen is the label window: the game art '
                      'stands in for its overlay, dim while the console is off and lit once it has turned.')

CARTS.update(colecovision=colecovision, atari5200=atari5200, atari800=atari800_floppy, vectrex=vectrex, sega32x=sega32x,
             n64=n64, nds=nds, psp=psp_umd, vectrex_console=vectrex_console)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carts_classic.py')).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carts_backs.py')).read())

# QA pass 4: hold the *whole* model (raised lettering, screws, ribs, lips included) to the caliper
# thickness. Builders stack mouldings on a full-T body, which made 16 systems 0.5-1.4 mm too
# thick. A caliper reads over those mouldings, so the body is compressed in z about the front
# face until the overall depth equals the declared D. Console stand-ins and the Lynx lip
# (its own declared overhang) are left alone.
_NO_FIT = {'vectrex_console', 'arcade', 'atarilynx', 'lynx'}
def _fit_depth(name, fn):
    def made(m):
        info = fn(m)
        try:
            D = float(info.get('size_mm', (0, 0, 0))[2])
        except Exception:
            return info
        if not D or info.get('kind') in ('console', 'marquee'):
            return info
        dg = bpy.context.evaluated_depsgraph_get(); zs = []
        objs = []
        for o in bpy.context.scene.objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or o.get('label'):
                continue
            n = (o.name or '').lower()
            if n.startswith(('finger', 'gold', 'pcb')):
                continue
            objs.append(o)
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            zs += [(ev.matrix_world @ v.co).z for v in me.vertices]
            ev.to_mesh_clear()
        if not zs:
            return info
        zmax, zmin = max(zs), min(zs)
        got = zmax - zmin
        if got <= D + 0.05:
            return info
        k = D / got
        S = Matrix.Translation((0, 0, zmax)) @ Matrix.Diagonal((1.0, 1.0, k, 1.0)) @ Matrix.Translation((0, 0, -zmax))
        for o in bpy.context.scene.objects:
            if o.type in ('MESH', 'CURVE', 'FONT') and o.parent is None:
                o.matrix_world = S @ o.matrix_world
        bpy.context.view_layer.update()
        info['notes'] = info.get('notes', '') + f' Depth fitted to the {D:g} mm caliper thickness (mouldings included; z x{k:.3f}).'
        return info
    return made
for _n in list(CARTS):
    if _n not in _NO_FIT:
        CARTS[_n] = _fit_depth(_n, CARTS[_n])

# ---------------------------------------------------------------- scene / render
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
    # soft studio gradient: brighter above, so black plastic picks up a top sheen like Slot's carts
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.01, 0.01, 0.012, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.9, 0.9, 0.92, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.14
    def sun(name, rot, strength, angle):
        l = bpy.data.lights.new(name, 'SUN'); l.energy = strength; l.angle = math.radians(angle)
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
    sun('key', (-52, -34, 0), 2.0, 12)     # upper-left front, the light Slot's bevels assume
    sun('fill', (20, 30, 0), 0.5, 40)
    sun('rim', (-78, 0, 180), 2.2, 8)     # grazing from the top edge
    return sc

def frame_camera(sc, tilt_deg, pad=0.025):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    R = Matrix.Rotation(math.radians(tilt_deg), 4, 'X')
    Rt = R.transposed()
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for ob in sc.objects:
        if ob.type not in ('CURVE', 'FONT', 'MESH'): continue
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        for v in me.vertices:
            p = Rt @ (ev.matrix_world @ v.co)
            xs.append(p.x); ys.append(p.y)
        ev.to_mesh_clear()
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0; p = pad * w
    wf, hf = w + 2 * p, h + 2 * p
    cam.ortho_scale = wf
    sc.render.resolution_x = WIDTH_PX; sc.render.resolution_y = int(round(WIDTH_PX * hf / wf))
    sc.render.resolution_percentage = 100
    co.matrix_world = R @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, 500))
    cam.clip_end = 2000
    return co

def frame_box(sc, box):
    # exactly this rectangle (model units), so the render lines up with Slot's drawn cart
    x0, y0, x1, y1 = box
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    cam.ortho_scale = x1 - x0
    sc.render.resolution_x = WIDTH_PX; sc.render.resolution_y = int(round(WIDTH_PX * (y1 - y0) / (x1 - x0)))
    sc.render.resolution_percentage = 100
    co.matrix_world = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, 500)); cam.clip_end = 2000
    return co

def render_to(sc, path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

def build(name):
    sc = reset(); m = M()
    info = CARTS[name](m)
    if 'frame_box' in info:
        frame_box(sc, info['frame_box'])
    else:
        frame_camera(sc, info.get('view_tilt', 0))
    d = os.path.join(OUT, 'renders', name); os.makedirs(d, exist_ok=True)
    labels = [o for o in sc.objects if o.get('label')]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'blend', name + '.blend'))
    # 1) shell: labels hidden (the art goes there)
    for o in labels: o.hide_render = True
    render_to(sc, os.path.join(d, 'shell.png'))
    # 2) lit blank label: white paper under the same light, for the label shading map
    for o in labels: o.hide_render = False
    render_to(sc, os.path.join(d, 'lit_blank.png'))
    # 3) mask: label as flat white emission, everything else held out (keeps occlusion exact)
    sc.view_settings.view_transform = 'Standard'
    ho = holdout(); em = emission('mask')
    tinted = {o.name for o in sc.objects if o.type in ('CURVE', 'FONT', 'MESH') and any(mt and mt.name.startswith('tint plastic') for mt in o.data.materials)}
    for o in sc.objects:
        if o.type in ('CURVE', 'FONT', 'MESH'):
            o.data.materials.clear(); o.data.materials.append(em if o.get('label') else ho)
    for l in [o for o in sc.objects if o.type == 'LIGHT']: l.hide_render = True
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
    sc.cycles.samples = 16; sc.cycles.use_denoising = False
    render_to(sc, os.path.join(d, 'mask_raw.png'))
    if info.get('tint'):
        for o in sc.objects:
            if o.type in ('CURVE', 'FONT', 'MESH'):
                o.data.materials.clear(); o.data.materials.append(em if o.name in tinted else ho)
        render_to(sc, os.path.join(d, 'tint_raw.png'))
    info.update(name=name, render_px=(sc.render.resolution_x, sc.render.resolution_y))
    with open(os.path.join(d, 'info.json'), 'w') as f: json.dump(info, f, indent=1)

if __name__ == '__main__':
    names = list(CARTS) if WHICH == 'all' else WHICH.split(',')
    for n in names:
        build(n)
