# The first six systems' carts and disc, modelled from the same outlines Slot draws them with
# (crates/slot-ui/assets/*_cart.svg and *_detail.svg) at their real sizes, with every face
# finished: front (label well, mouldings), back (screws, back sticker, moulded text), sides
# (seam, thickness), top and bottom (the edge connector's gold fingers on the board).
# Exec'd inside carts.py, so its helpers (prism, flat, rr, fillet, text, principled) are here.
#
# The plastic is a neutral grey ('tint plastic'): Slot colours it per game at run time
# (shell.rs shell_for), so one render serves every plastic. Each model's frame_box is its SVG
# viewBox, so the render lines up pixel for pixel with the drawn cart it replaces.

def _map(vw, vh, kx, ky):
    def f(x, y):
        return ((x - vw / 2.0) * kx, (vh - y) * ky)
    return f

def _box(f, x0, y0, x1, y1, r):
    a, b = f(x0, y1); c, d = f(x1, y0)
    return rr(min(a, c), min(b, d), max(a, c), max(b, d), r)

def _pts(f, pts):
    return [f(x, y) for x, y in pts]

def _circle(x, y, r, seg=10):
    return rr(x - r, y - r, x + r, y + r, r * 0.999)

def _rev(p):
    return list(p)[::-1]

class _Mats:
    def __init__(self, m):
        self.tint = principled('tint plastic', (0.40, 0.40, 0.40), rough=0.42, bump=0.05)
        self.steel = principled('screw steel', (0.50, 0.53, 0.60), rough=0.28, metal=1.0)
        self.hole = principled('screw well', (0.012, 0.012, 0.014), rough=0.7)
        self.pcb = principled('pcb green', (0.03, 0.16, 0.06), rough=0.45, coat=0.4)
        self.gold = m.gold
        self.cream = principled('sticker cream', (0.80, 0.77, 0.66), rough=0.5)
        self.ink = principled('sticker ink', (0.10, 0.08, 0.06), rough=0.6)
        self.paper = m.paper

def _screw(M, x, y, zb, r=1.9, bit='gamebit', boss=False):
    """A screw in the back (outer face at zb, facing -z). boss: a low round pad it sits in, as on Game Boy shells."""
    if boss:
        prism('screwboss', rr(x - r * 2.3, y - r * 2.3, x + r * 2.3, y + r * 2.3, r * 2.29), zb - 0.28, zb + 0.1, M.tint, bevel=0.14)
    prism('screwwell', _circle(x, y, r * 1.45), zb - 0.04, zb + 0.4, M.hole, bevel=0.1)
    prism('screw', _circle(x, y, r), zb - 0.30, zb + 0.2, M.steel, bevel=0.22)
    if bit == 'phillips':
        for a in (0, 90):
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = r * 0.62; w = r * 0.13
            q = [(x - c * L - s_ * w, y - s_ * L + c * w), (x + c * L - s_ * w, y + s_ * L + c * w),
                 (x + c * L + s_ * w, y + s_ * L - c * w), (x - c * L + s_ * w, y - s_ * L - c * w)]
            prism('slot', q, zb - 0.34, zb - 0.29, M.hole, bevel=0.0)
    elif bit == 'tri':
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            w = r * 0.16; L = r * 0.75
            q = [(x + c * 0.0 - s * w, y + s * 0.0 + c * w), (x + c * L - s * w, y + s * L + c * w),
                 (x + c * L + s * w, y + s * L - c * w), (x + s * w, y - c * w)]
            prism('slot', q, zb - 0.34, zb - 0.29, M.hole, bevel=0.0)
    else:   # a security (GameBit) socket round a steel pin
        prism('slot', _circle(x, y, r * 0.52), zb - 0.34, zb - 0.29, M.hole, bevel=0.0, holes=[_rev(_circle(x, y, r * 0.2))])

_TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')

def _printed(path):
    m = principled('sticker print ' + os.path.basename(path), (1, 1, 1), rough=0.45, coat=0.15)
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = 'Cubic'; tex.extension = 'EXTEND'
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    return m

def _sticker(M, x0, y0, x1, y1, zb, lines=7, title=True):
    """A printed back sticker on the outer face zb (facing -z). cart3d: real printed wording
    (tools/cart3d/textures/back_*.png, generic text, no logos) instead of ink bars."""
    prism('sticker', rr(x0, y0, x1, y1, 0.8), zb - 0.10, zb + 0.05, M.cream, bevel=0.03)
    w, h = x1 - x0, y1 - y0; a = w / h
    tex = 'back_wide.png' if a > 1.35 else ('back_tall.png' if a < 0.85 else 'back_square.png')
    ins = min(w, h) * 0.035; z = zb - 0.115
    me = bpy.data.meshes.new('sticker_print')
    me.from_pydata([(x0 + ins, y0 + ins, z), (x1 - ins, y0 + ins, z), (x1 - ins, y1 - ins, z), (x0 + ins, y1 - ins, z)], [], [(0, 3, 2, 1)])
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])   # the curve's own UVs would win
    uv = me.uv_layers.new(name='UVMap'); me.uv_layers.active = uv; uv.active_render = True
    # seen from behind, +x is the viewer's left
    for li, (u, v) in enumerate(((1, 0), (1, 1), (0, 1), (0, 0))):
        uv.data[li].uv = (u, v)
    me.materials.append(_printed(os.path.join(_TEX, tex)))
    ob = bpy.data.objects.new('sticker_print', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def etext(s, size, x, y, z, depth, mat, **kw):
    """Moulded lettering: bevelled, so its edges catch the light as raised plastic letters do."""
    ob = text(s, size, x, y, z, depth, mat, **kw)
    ob.data.bevel_depth = min(0.2, depth * 0.45); ob.data.bevel_resolution = 2
    return ob

def _back_text(s, size, x, y, zb, mat, depth=0.35):
    ob = etext(s, size, x, y, zb - depth, depth, mat)
    ob.rotation_euler.y = math.pi
    return ob

def _connector(M, x0, x1, hn, zpcb, pins, both=False, ybot=0.5):
    """The board's edge in the open bottom of the shell: green board, gold fingers. ybot: where the board's edge ends
    (0 = flush with the shell's bottom, so the console's pins reach the fingers with nothing in the way)."""
    t = 1.6 if both else 0.8
    if both: zpcb += 0.2                                # centred in the slot, whose middle is zpcb - 0.6
    prism('pcb', rr(x0 - 1.0, ybot, x1 + 1.0, hn + 5.0, 0.3), zpcb - t, zpcb, M.pcb, bevel=0.05)
    pitch = (x1 - x0) / pins
    for i in range(pins):
        x = x0 + (i + 0.5) * pitch
        prism('pin', rr(x - pitch * 0.32, ybot + 0.12, x + pitch * 0.32, hn - 0.3, 0.08), zpcb - t - 0.03, zpcb - t + 0.01, M.gold, bevel=0.0)
        if both:
            prism('pin', rr(x - pitch * 0.32, ybot + 0.12, x + pitch * 0.32, hn - 0.3, 0.08), zpcb - 0.01, zpcb + 0.03, M.gold, bevel=0.0)


def _clip_above(pts, y0):
    """The part of a polygon with y >= y0 (Sutherland-Hodgman against one line)."""
    res = []; n = len(pts)
    for i in range(n):
        a = pts[i]; b = pts[(i + 1) % n]
        ia, ib = a[1] >= y0, b[1] >= y0
        if ia: res.append((a[0], a[1]))
        if ia != ib:
            t = (y0 - a[1]) / (b[1] - a[1]); res.append((a[0] + (b[0] - a[0]) * t, y0))
    return res

def _fillet_view(f, pts, radii):
    return fillet(_pts(f, pts), radii)

def _notch_bottom(outline, radii, i, xa, xb, hv, r=0.5):
    """Cut a window into a shell outline from its bottom edge (between points i and i+1, x increasing, y down in view
    units): the window is part of the outline itself, so it is open to the bottom edge with nothing left below it."""
    yb = outline[i][1]
    pts = list(outline[:i + 1]) + [(xa, yb), (xa, yb - hv), (xb, yb - hv), (xb, yb)] + list(outline[i + 1:])
    rad = list(radii[:i + 1]) + [0, r, r, 0] + list(radii[i + 1:])
    return pts, rad

def _stepped_back(M, outb, T, zs, band, step, bevel=0.5):
    """The back half of a Game Boy, Color or Advance Game Pak, as the real shells are made: the lower band steps down
    (recessed by `step`) all the way across, and in it the board's edge sits flush with the bottom, its fingers open to
    the back and to the bottom edge (outb already carries the window). No plastic below or in front of them."""
    prism('back', outb, -T + step, zs, M.tint, bevel=bevel)
    prism('backtop', _clip_above(outb, band), -T, -T + step, M.tint, bevel=min(0.3, step * 0.4))

# ------------------------------------------------------------------ Game Boy (DMG / dual / GBC)
# The pak's front is Slot's own drawing of it, exactly as Slot draws it on the shelf (upstream Slot's
# gb_cart.svg / gbc_cart.svg, their _detail.svg mouldings and lettering_gb*.png, rendered by
# crates/slot-ui `drawn_face` into textures/<gb|gbc>_front_tint.png by tests/cart3d_gb_textures.rs).
# The back is drawn in the same style (gb_back.py -> textures/<gb|gbc>_back_tint.png). The model is
# that drawing on a shell of the real size (57 x 65.5 mm, 7.8 mm DMG / 9 mm GBC-only), so a turning
# cart shows the very face the shelf shows, with sides and a back. Slot tints the plastic per game.
def _gb_tex(name):
    return os.path.join(_TEX, name)

def _drawn(name, outline, holes, z, png, frame, mirror, mat_name):
    """A flat sheet in the shell's outline (holes cut out), facing +z (or -z when mirror), carrying `png`
    mapped onto the face's frame box (the drawing's 240 x 259 viewBox)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for loop in [outline, *holes]:
        sp = cu.splines.new('POLY'); sp.points.add(len(loop) - 1)
        for i, p in enumerate(loop): sp.points[i].co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name + '_c', cu); bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    if mirror:
        for poly in me.polygons: poly.flip()
    (fx0, fy0, fx1, fy1) = frame
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])   # the curve's own UVs would win
    uv = me.uv_layers.new(name='UVMap'); me.uv_layers.active = uv; uv.active_render = True
    for li, l in enumerate(me.loops):
        co = me.vertices[l.vertex_index].co
        u = (co.x - fx0) / (fx1 - fx0); v = (co.y - fy0) / (fy1 - fy0)
        uv.data[li].uv = ((1 - u) if mirror else u, v)
    m = principled(mat_name, (1, 1, 1), rough=0.42, bump=0.0)
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(png, check_existing=True)
    tex.interpolation = 'Cubic'; tex.extension = 'EXTEND'
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location.z = z
    return ob

def _gb(m, rounded):
    M = _Mats(m)
    VW, VH = 240.0, 259.0
    kx, ky = 57.0 / 227.0, 65.5 / 259.0                # 57 x 65.5 mm; GBC-only is 9 mm thick, DMG 7.8
    f = _map(VW, VH, kx, ky)
    T = 9.0 if rounded else 7.8
    if rounded:   # gbc_cart.svg
        _ol = [(6.5, 259), (233.5, 259), (233.5, 0), (6.5, 0)]; _rl = [0.95, 0.95, 18 * ky, 18 * ky]
    else:         # gb_cart.svg
        _ol = [(6.5, 2.4), (6.5, 255.6), (10.8, 259), (229.2, 259), (233.5, 255.6), (233.5, 16.5),
               (228.7, 11.5), (213.9, 11.5), (213.1, 10.7), (213.1, 4), (208.9, 0), (9.8, 0)]
        _rl = [0.8, 1.0, 0, 0, 1.0, 1.2, 0.3, 0.2, 0.3, 1.0, 0, 0.8]
    out = fillet(_pts(f, _ol), _rl)
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    frame = (fx0, fy0, fx1, fy1)
    # the shell: its sides in the plastic, a hair inside the drawn faces
    prism("shell", out, -T, 0.0, M.tint, bevel=0.12)
    # Slot's label slot (cart.rs gb_label_panel: 147..854 x 291..868 of the face, in px of 312 x 337)
    W, H = 312, 337
    lx0, ly0, lx1, ly1 = 46, 98, 266, 293
    lab_mm = (fx0 + lx0 / W * (fx1 - fx0), fy1 - ly1 / H * (fy1 - fy0), fx0 + lx1 / W * (fx1 - fx0), fy1 - ly0 / H * (fy1 - fy0))
    slot = rr(*lab_mm, 0.0001)
    shape = 'gbc' if rounded else 'gb'
    # drawn faces sit a hair proud of the shell so its bevel never shows through them; inset 0.1 mm so their
    # edge stays on the shell's flat face, and the drawing's own antialiased rim gives the silhouette
    inner = fillet(_pts(f, _ol), _rl)
    fr = _drawn('front', inner, [_rev(slot)], 0.03, _gb_tex(shape + '_front_tint.png'), frame, False, 'tint plastic face')
    bk = _drawn('back', inner, [], -T - 0.03, _gb_tex(shape + '_back_tint.png'), frame, True, 'tint plastic back')
    # what a see-through shell shows behind each face (the board and contacts, as Slot draws them):
    # turn.py renders it as its own pass, which Slot lays on only for clear plastics
    fr['board'] = _gb_tex(shape + '_board.png'); bk['board'] = _gb_tex(shape + '_board_back.png')
    # the paper itself is the real 42 x 37.3 mm label, centred in Slot's slot (42.5 x 37.9 mm): the hair of
    # recess floor round it is the shell (as on a real pak, whose recess is a touch bigger than its label)
    cx, cy = (lab_mm[0] + lab_mm[2]) / 2, (lab_mm[1] + lab_mm[3]) / 2
    LW, LH = 42.0, 37.3
    flat('label', rr(cx - LW / 2, cy - LH / 2, cx + LW / 2, cy + LH / 2, 0.0001), 0.015, m.paper)
    return dict(view_tilt=0, size_mm=(57.0, 65.5, T), label_mm=(LW, LH),
                frame_box=frame, tint=True,
                notes=('GBC-only Game Pak (rounded top, 9 mm)' if rounded else 'Game Boy Game Pak, notched corner, 7.8 mm') +
                      ', 57 x 65.5 mm: Slot\'s own drawing of the front (as upstream Slot draws it) on a shell of the '
                      'real size, with a back drawn in the same style (textures/' + shape + '_back_tint.png).')

def gb_classic(m): return _gb(m, False)
def gbc_classic(m): return _gb(m, True)

# ------------------------------------------------------------------ Game Boy Advance
# As the Game Boy paks: the front is Slot's own drawing of it (upstream Slot's cart.svg, cart_detail.svg
# and lettering_gba.png, with the open bottom edge seen from a little below; crates/slot-ui `drawn_face`
# -> textures/gba_front_tint.png by tests/cart3d_gb_textures.rs), on a shell of the real size with the
# modelled back (tri-wing screw, sticker, the stepped band and the board's open bottom edge).
def gba_classic(m):
    M = _Mats(m)
    VW, VH = 240.0, 141.0
    kx, ky = 60.0 / 240.0, 35.0 / 141.0               # 60 mm across the shoulders, 35 x 8 mm; body ~56.8
    f = _map(VW, VH, kx, ky)
    T = 8.0; zs = -T * 0.55
    # cart.svg's outline: boxed shoulder wings with a square step, ~12-unit round top corners
    _ol = [(0, 0), (0, 28.9), (6.5, 28.9), (6.5, 136.7), (11.1, 141), (228.9, 141), (233.5, 136.7),
           (233.5, 28.9), (240, 28.9), (240, 0)]
    _rl = [1.0, 0.25, 0.25, 0.5, 0, 0, 0.5, 0.25, 0.25, 1.0]
    out = fillet(_pts(f, _ol), _rl)
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    frame = (fx0, fy0, fx1, fy1)
    # the front half, plain: everything on it is the drawing
    prism('front', out, zs, 0.0, M.tint, bevel=0.12)
    # Slot's label slot (post.py panel 135..875 x 231..882 of the face, in thousandths)
    lx0, ly0, lx1, ly1 = 0.135 * VW, 0.231 * VH, 0.875 * VW, 0.882 * VH
    a0, a1 = f(lx0, ly1), f(lx1, ly0)
    slot = rr(a0[0], a0[1], a1[0], a1[1], 0.0001)
    fr = _drawn('front_face', fillet(_pts(f, _ol), _rl), [_rev(slot)], 0.03, _gb_tex('gba_front_tint.png'), frame,
                False, 'tint plastic face')
    # where the drawing is clear (its antialiased rim) the plastic itself shows, not black
    nt = fr.data.materials[0].node_tree
    tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.inputs['Color1'].default_value = (0.325, 0.31, 0.27, 1)
    nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac']); nt.links.new(tex.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    fr['board'] = _gb_tex('gba_board.png')
    # the paper: the real 43 x 22 mm label, centred in the slot
    cx, cy = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2
    LW, LH = 43.0, 22.0
    flat('label', rr(cx - LW / 2, cy - LH / 2, cx + LW / 2, cy + LH / 2, 0.0001), 0.015, m.paper)
    bx0, bx1 = f(22, 0)[0], f(218, 0)[0]; hn = 5.0; band = 7.5
    outb, rb = _notch_bottom(_ol, _rl, 5, 22, 218, hn / ky, 0.5)
    _stepped_back(M, _fillet_view(f, outb, rb), T, zs, band, 0.8, bevel=0.5)
    _connector(M, bx0 + 1.2, bx1 - 1.2, hn, zs, 32, ybot=0.0)
    _screw(M, 0.0, 22.5, -T, r=1.5, bit='tri', boss=True)
    _back_text('Nintendo', 3.4, 0.0, 29.6, -T, M.tint)
    _sticker(M, -21.0, 9.2, 21.0, 18.2, -T, lines=4)
    return dict(view_tilt=0, size_mm=(60.0, 35.0, T), label_mm=(LW, LH),
                frame_box=frame, tint=True,
                notes='GBA Game Pak 60 x 35 x 8 mm across the shoulders (body ~56.8 mm): Slot\'s own drawing of the front '
                      '(as upstream Slot draws it, with the open bottom edge seen from below) on a shell of the real size; '
                      'tri-wing screw and back sticker, 32 fingers on the board behind the open bottom of the back.')

# ------------------------------------------------------------------ NES / Famicom
def nes_classic(m):
    M = _Mats(m)
    VW, VH = 240.0, 288.0
    kx, ky = 120.0 / 240.0, 133.0 / 288.0            # 120 x 133 x 17.5 mm
    f = _map(VW, VH, kx, ky)
    T = 17.5; zc = -T / 2.0
    outline = _pts(f, [(0, 2.5), (22, 2.5), (22, 0), (218, 0), (218, 2.5), (240, 2.5), (240, 263), (236, 265), (236, 288),
                       (4, 288), (4, 265), (0, 263)])
    out = fillet(outline, [0.6, 0.2, 0.3, 0.3, 0.2, 0.6, 0.6, 0.3, 1.0, 1.0, 0.3, 0.6])
    # the slot along the bottom between the halves, the board in it, fingers on both faces
    bx0, bx1 = f(10, 0)[0], f(230, 0)[0]; hn = 9.0
    core = [p for p in out]
    prism('front', out, zc + 2.4, -0.6, M.tint, bevel=0.9)
    prism('core', out, zc - 2.4, zc + 2.4, M.tint, bevel=0.2,
          holes=[_rev([(bx0, -0.01), (bx1, -0.01), (bx1, hn), (bx0, hn)])])
    prism('back', out, -T, zc - 2.4, M.tint, bevel=0.9)
    _connector(M, bx0 + 2.0, bx1 - 2.0, hn, zc + 0.6, 36, both=True, ybot=0.3)
    # face: grip panel with its ribs on the left, label well open over the top, arrow
    lab = (97.80, 1.15, 207.80, 196.04)               # 55 x 90 mm face, right-aligned in the well
    face = _pts(f, [(0, 2.5), (22, 2.5), (22, 0), (91, 0), (91, 196), (210, 196), (210, 0), (218, 0), (218, 2.5), (240, 2.5),
                    (240, 263), (236, 265), (236, 288), (4, 288), (4, 265), (0, 263)])
    arrow = _pts(f, [(113, 205), (131, 205), (122, 218)])
    prism('face', fillet(face, 0.3), -0.65, 0.0, M.tint, bevel=0.3, holes=[_rev(arrow)])
    flat('label', _box(f, *lab, 0.4), -0.55, m.paper)
    for x in (35.5, 89.0):
        prism('groove', _box(f, x, 2.0, x + 1.6, 286.0, 0.2), -0.66, -0.62, M.hole, bevel=0.0)
    for i in range(29):
        y = 6.0 + i * 9.5
        prism('rib', _box(f, 38.5, y, 87.5, y + 2.4, 0.3), 0.0, 0.7, M.tint, bevel=0.25)
    # top spine: the end-label recess
    (tx0, _), (tx1, _) = f(30, 0), f(210, 0)
    top = Matrix(((1, 0, 0, 0), (0, 0, 1, f(0, 0)[1] + 0.01), (0, -1, 0, zc), (0, 0, 0, 1)))
    prism('spine', rr(tx0, -5.6, tx1, 5.6, 0.6), -0.2, 0.06, M.cream, bevel=0.04, mw=top)
    prism('ink', rr(tx0 + 6, -1.0, tx0 + 55, 1.2, 0.2), 0.06, 0.08, M.ink, bevel=0.0, mw=top)
    # back: big warning sticker, three GameBit screws (bottom corners and centre), mouldings
    _sticker(M, -44.0, 66.0, 44.0, 120.0, -T, lines=9)
    for x, y in ((-52.0, 24.0), (52.0, 24.0), (0.0, 46.0)):
        _screw(M, x, y, -T, r=2.3)
    _back_text('Nintendo', 7.0, 0.0, 58.0, -T, M.tint)
    _back_text('MADE IN JAPAN', 2.8, 0.0, 16.0, -T, M.tint, depth=0.25)
    for i in range(6):
        prism('bridge', rr(-30.0, 26.0 + i * 3.0, 30.0, 27.2 + i * 3.0, 0.3), -T - 0.4, -T + 0.2, M.tint, bevel=0.15)
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    return dict(view_tilt=0, size_mm=(120.0, 133.0, T), label_mm=((lab[2] - lab[0]) * kx, (lab[3] - lab[1]) * ky),
                frame_box=(fx0, fy0, fx1, fy1), tint=True,
                notes='NES Game Pak 120.6 x 133 x 17.5 mm (3-screw: GameBit screws at the bottom corners and centre of '
                      'the back), ribbed grip, label well open over the top, end label on the spine, 72 fingers.')

def famicom_classic(m):
    M = _Mats(m)
    VW, VH = 240.0, 288.0
    kx = 108.0 / 216.0; ky = 70.6 / 141.5               # 108 x 70.6 x 17 mm, standing on the NES foot
    f = _map(VW, VH, kx, ky)
    T = 17.0; zc = -T / 2.0
    outline = _pts(f, [(20.5, 146.5), (219.5, 146.5), (228, 155), (228, 270.7), (219.9, 270.7), (219.9, 288), (20.1, 288), (20.1, 270.7), (12, 270.7), (12, 155)])
    out = fillet(outline, [1.2, 1.2, 0.8, 0.4, 0.3, 0.8, 0.8, 0.3, 0.4, 0.8])
    bx0, bx1 = f(26, 0)[0], f(214, 0)[0]; hn = 7.0
    prism('front', out, zc + 2.4, -0.5, M.tint, bevel=0.9)
    prism('core', out, zc - 2.4, zc + 2.4, M.tint, bevel=0.2, holes=[_rev([(bx0, -0.01), (bx1, -0.01), (bx1, hn), (bx0, hn)])])
    prism('back', out, -T, zc - 2.4, M.tint, bevel=0.9)
    _connector(M, bx0 + 2, bx1 - 2, hn, zc + 0.6, 30, both=True, ybot=0.3)
    lab = (27.1, 160.7, 212.9, 256.9)
    prism('face', out, -0.55, 0.0, M.tint, bevel=0.3, holes=[_rev(_box(f, lab[0] - 1.6, lab[1] - 1.6, lab[2] + 1.6, lab[3] + 1.6, 0.8))])
    flat('label', _box(f, *lab, 0.6), -0.45, m.paper)
    for side in (-1, 1):                               # finger grips moulded in the sides
        for i in range(7):
            y = f(0, 168 + i * 13)[1]
            x = f(12 if side < 0 else 228, 0)[0]
            prism('grip', rr(x - 0.05, y - 0.6, x + 0.05, y + 0.6, 0.05), -T + 2.5, -2.5, M.hole, bevel=0.0)
    _back_text('Nintendo', 5.0, 0.0, f(0, 196)[1], -T, M.tint)
    _back_text('MADE IN JAPAN', 2.4, 0.0, f(0, 252)[1], -T, M.tint, depth=0.25)
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    return dict(view_tilt=0, size_mm=(108.0, 70.6, T), label_mm=((lab[2] - lab[0]) * kx, (lab[3] - lab[1]) * ky),
                frame_box=(fx0, fy0, fx1, fy1), tint=True,
                notes='Famicom cassette 108 x 70.6 x 17 mm on the NES cart\'s foot (as Slot draws it), clipped shell with no '
                      'screws, side grips, 60 fingers.')

# ------------------------------------------------------------------ SNES (US / PAL-Super Famicom)
def snes_classic(m):
    M = _Mats(m)
    VW, VH = 240.0, 157.0
    kx, ky = 135.85 / 240.0, 87.7 / 157.0              # 135.85 x 87.7 x 20 mm (ConsoleMods / caliper)
    f = _map(VW, VH, kx, ky)
    T = 20.0; zc = -T / 2.0
    outline = _pts(f, [(39, 0), (201, 0), (203, 2), (203, 6), (237, 6), (240, 9), (240, 151), (237, 154), (203, 154), (203, 157),
                       (37, 157), (37, 154), (3, 154), (0, 151), (0, 9), (3, 6), (37, 6), (37, 2)])
    out = fillet(outline, [0.6, 0.6, 0.3, 0.3, 0.8, 0.8, 0.8, 0.8, 0.3, 0.2, 0.2, 0.3, 0.8, 0.8, 0.8, 0.8, 0.3, 0.3])
    bx0, bx1 = f(30, 0)[0], f(210, 0)[0]; hn = 8.0
    prism('front', out, zc + 3.2, -0.6, M.tint, bevel=1.0)
    prism('core', out, zc - 3.2, zc + 3.2, M.tint, bevel=0.2, holes=[_rev([(bx0, -0.01), (bx1, -0.01), (bx1, hn), (bx0, hn)])])
    prism('back', out, -T, zc - 3.2, M.tint, bevel=1.0)
    _connector(M, bx0 + 2, bx1 - 2, hn, zc + 0.6, 31, both=True, ybot=0.3)
    lab = (46.275, 0.5, 192.025, 66.7)                  # 82.5 x 37 mm face (7 mm fold is past y=0)
    face = _pts(f, [(37, 2), (39, 0), (44.8, 0), (44.8, 68.9), (193.5, 68.9), (193.5, 0), (201, 0), (203, 2), (203, 6), (237, 6), (240, 9),
                    (240, 151), (237, 154), (203, 154), (203, 157), (37, 157), (37, 154), (3, 154), (0, 151), (0, 9), (3, 6), (37, 6)])
    lower = _box(f, 44.8, 93.6, 193.5, 156.0, 0.6)
    prism('face', fillet(face, 0.3), -0.7, 0.0, M.tint, bevel=0.3, holes=[_rev(lower)])
    flat('label', _box(f, *lab, 0.5), -0.48, m.paper)
    # photo (Thiago CA Leal): a raised bar runs down the middle of the finger recess, its sides angled
    prism('recessbar', _pts(f, [(97.0, 93.6), (141.3, 93.6), (146.0, 156.0), (92.3, 156.0)]), -0.7, -0.02, M.tint, bevel=0.25)
    # wing grooves sit on the face (they were buried 0.7 mm under it before and never rendered)
    gm = principled('snes groove', (0.09, 0.09, 0.10), rough=0.7)
    for x in (36.0, 202.0):
        prism('groove', _box(f, x, 6.5, x + 1.6, 153.5, 0.2), -0.03, 0.03, gm, bevel=0.0)
    for y in (30.2, 55.4, 80.3, 105.2, 130.4):
        for x0 in (1.0, 204.0):
            prism('groove', _box(f, x0, y, x0 + 35.0, y + 1.5, 0.2), -0.03, 0.03, gm, bevel=0.0)
    for x in (20.6, 216.5):                            # the two GameBit screws, front bottom corners
        cx, cy = f(x, 142.5)
        # a dark ring round a polished head sitting just under the face, with the GameBit socket and pin
        prism('screwwell', _circle(cx, cy, 2.3), -0.75, 0.05, M.hole, bevel=0.1, holes=[_rev(_circle(cx, cy, 1.75))])
        prism('screw', _circle(cx, cy, 1.7), -0.8, 0.12, M.steel, bevel=0.25)
        prism('slot', _circle(cx, cy, 0.95), 0.10, 0.135, M.hole, bevel=0.0, holes=[_rev(_circle(cx, cy, 0.45))])
    # back: sticker, Nintendo, MADE IN JAPAN; the top's label fold carries on over the edge
    _sticker(M, -30.0, 30.0, 30.0, 56.0, -T, lines=6)
    _back_text('Nintendo', 5.6, 0.0, 66.0, -T, M.tint)
    _back_text('MADE IN JAPAN', 2.4, 0.0, 20.0, -T, M.tint, depth=0.25)
    for i in range(5):
        prism('bridge', rr(-56.0, 60.0 + i * 2.6, -40.0, 61.0 + i * 2.6, 0.3), -T - 0.3, -T + 0.2, M.tint, bevel=0.12)
        prism('bridge', rr(40.0, 60.0 + i * 2.6, 56.0, 61.0 + i * 2.6, 0.3), -T - 0.3, -T + 0.2, M.tint, bevel=0.12)
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    return dict(view_tilt=0, size_mm=(135.85, 87.7, T), label_mm=((lab[2] - lab[0]) * kx, (lab[3] - lab[1]) * ky),
                frame_box=(fx0, fy0, fx1, fy1), tint=True,
                notes='US SNES Game Pak 135.85 x 87.7 x 20 mm: grooved wings, GameBit screws in the front bottom corners, '
                      'label well open over the top, finger recess, 62 fingers.')

def snes_pal_classic(m):
    M = _Mats(m)
    VW, VH = 240.0, 157.0
    kx, ky = 130.0 / 220.0, 86.0 / 157.0               # 130 x 86 x 20 mm
    f = _map(VW, VH, kx, ky)
    T = 20.0; zc = -T / 2.0
    outline = _pts(f, [(45.2, 0), (194.9, 0), (194.9, 2), (224, 2), (230, 8), (230, 151), (224, 157), (16, 157), (10, 151), (10, 8), (16, 2), (45.2, 2)])
    out = fillet(outline, [0.4, 0.4, 0.4, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 0.4])
    bx0, bx1 = f(49, 0)[0], f(191, 0)[0]; hn = 8.0
    prism('front', out, zc + 3.2, -0.6, M.tint, bevel=1.4)
    prism('core', out, zc - 3.2, zc + 3.2, M.tint, bevel=0.2, holes=[_rev([(bx0, -0.01), (bx1, -0.01), (bx1, hn), (bx0, hn)])])
    prism('back', out, -T, zc - 3.2, M.tint, bevel=1.4)
    _connector(M, bx0 + 2, bx1 - 2, hn, zc + 0.6, 31, both=True, ybot=0.3)
    lab = (32.15, 10.5, 208.15, 76.22)                 # 104 x 36 mm, top lip kept
    # SFC photo (refs/sfc-angelique.jpg): below the label the middle 86 mm of the face is a shallow recess running
    # down to the bottom edge, with one 55 x 4.5 mm pill-shaped grip slot across it ~54 mm from the top
    prism('face', out, -0.7, 0.0, M.tint, bevel=0.12, holes=[_rev(_box(f, lab[0] - 1.8, lab[1] - 1.8, lab[2] + 1.8, lab[3] + 1.8, 1.2)),
                                                             _rev(_box(f, 47.3, 80.6, 192.7, 154.8, 1.5))])
    flat('label', _box(f, *lab, 1.0), -0.48, m.paper)
    pill = _box(f, 73.5, 95.0, 166.5, 103.2, 2.2)
    pin = _box(f, 74.9, 96.5, 165.1, 101.7, 1.4)
    prism('pillrim', pill, -0.75, -0.05, M.tint, bevel=0.15, holes=[_rev(pin)])
    prism('pillfloor', pin, -0.8, -0.62, M.hole, bevel=0.05)
    _sticker(M, -28.0, 28.0, 28.0, 52.0, -T, lines=6)
    _back_text('Nintendo', 5.4, 0.0, 62.0, -T, M.tint)
    _back_text('MADE IN JAPAN', 2.4, 0.0, 18.0, -T, M.tint, depth=0.25)
    for x in (30.0, 210.0):                            # the two GameBit screws, front bottom corners
        cx, cy = f(x, 144.0)
        prism('screwwell', _circle(cx, cy, 2.3), -0.75, 0.05, M.hole, bevel=0.1, holes=[_rev(_circle(cx, cy, 1.75))])
        prism('screw', _circle(cx, cy, 1.7), -0.8, 0.12, M.steel, bevel=0.25)
        prism('slot', _circle(cx, cy, 0.95), 0.10, 0.135, M.hole, bevel=0.0, holes=[_rev(_circle(cx, cy, 0.45))])
    (fx0, fy0), (fx1, fy1) = f(0, VH), f(VW, 0)
    return dict(view_tilt=0, size_mm=(130.0, 86.0, T), label_mm=((lab[2] - lab[0]) * kx, (lab[3] - lab[1]) * ky),
                frame_box=(fx0, fy0, fx1, fy1), tint=True,
                notes='PAL / Super Famicom cassette: rounder, label well across the top, a shallow 86 mm recess below with one 55 x 4.5 mm pill grip slot, '
                      'GameBit screws in the front bottom corners, 62 fingers.')

# ------------------------------------------------------------------ PlayStation disc
def ps1_disc(m):
    M = _Mats(m)
    R = 60.0; T = 1.2
    black = principled('ps1 data side', (0.008, 0.008, 0.01), rough=0.08, coat=0.6)
    clear = principled('hub clear', (0.55, 0.57, 0.60), rough=0.15)
    ring = principled('hub ring', (0.30, 0.31, 0.33), rough=0.3)
    hole = _circle(0, 0, 7.5)
    # the black data side (the back), the disc body, the clear hub, and the printed face
    prism('disc', _circle(0, 0, R), -T, -0.05, black, bevel=0.25, holes=[_rev(hole)])
    prism('hub', _circle(0, 0, 17.0), -T - 0.02, 0.02, clear, bevel=0.1, holes=[_rev(hole)])
    prism('stack', _circle(0, 0, 11.5), -T - 0.08, 0.08, ring, bevel=0.06, holes=[_rev(_circle(0, 0, 10.6))])
    # the print: a ring from the hub to the rim (art laid over the whole square of the disc)
    pts = _circle(0, 0, 59.3)
    lab = flat('label', pts, 0.0, m.paper)
    # punch the hub out of the label: a holed curve, done by a second spline
    sp = lab.data.splines.new('POLY'); inner = _circle(0, 0, 17.6); sp.points.add(len(inner) - 1)
    for i, p in enumerate(inner[::-1]):
        sp.points[i].co = (p[0], p[1], 0, 1)
    sp.use_cyclic_u = True
    return dict(view_tilt=0, size_mm=(120.0, 120.0, T), label_mm=(118.6, 118.6),
                frame_box=(-R, -R, R, R), tint=False,
                notes='PlayStation CD 120 x 1.2 mm: printed face from the hub to the rim, clear hub with its stacking ring, '
                      'the black data side on the back.')

CARTS.update(gb=gb_classic, gbc=gbc_classic, gba=gba_classic, nes=nes_classic, famicom=famicom_classic,
             snes=snes_classic, snes_pal=snes_pal_classic, ps1=ps1_disc)
