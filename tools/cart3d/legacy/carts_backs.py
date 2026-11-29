# v3 audit: the back, top and bottom of the 17 rendered systems' models. Their fronts were
# photo-matched (carts.py); their backs were plain slabs. Each gets what the real cart has on
# its back and bottom (screws, sticker, moulded maker's text, grip ribs, the connector's mouth
# with its gold fingers), laid on the model's own outer faces, found from its geometry.
# Exec'd after carts_classic.py, so its helpers (_Mats, _screw, _sticker, _back_text, etext) are here.

def _bounds():
    dg = bpy.context.evaluated_depsgraph_get(); lo = [1e9] * 3; hi = [-1e9] * 3; big = None; bigv = -1
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        vs = [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        if not vs:
            continue
        a = [min(v[i] for v in vs) for i in range(3)]; b = [max(v[i] for v in vs) for i in range(3)]
        vol = (b[0] - a[0]) * (b[1] - a[1]) * (b[2] - a[2])
        if vol > bigv and o.data.materials:
            bigv = vol; big = o
        lo = [min(lo[i], a[i]) for i in range(3)]; hi = [max(hi[i], b[i]) for i in range(3)]
    return lo, hi, (big.data.materials[0] if big else None)

def _xz(name, pts, y0, y1, mat, bevel=0.0):
    """A prism on the bottom (or top) face: pts in (x, z), extruded along y from y0 to y1."""
    mw = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    return prism(name, pts, y0, y1, mat, bevel=bevel, mw=mw)

def _mouth(M, xc, w, y0, zc, d, pins, rows=1):
    """The connector's opening in the bottom face, its board's gold fingers seen inside."""
    _xz('mouth', rr(xc - w / 2, zc - d / 2, xc + w / 2, zc + d / 2, min(0.6, d / 3)), y0 - 0.06, y0 + 0.4, M.hole)
    _xz('pcb', rr(xc - w / 2 + 0.6, zc - 0.6, xc + w / 2 - 0.6, zc + 0.6, 0.1), y0 - 0.09, y0 + 0.3, M.pcb)
    pitch = (w - 2.4) / pins
    for side in ((-1, 1) if rows == 2 else (1,)):
        for i in range(pins):
            x = xc - w / 2 + 1.2 + (i + 0.5) * pitch
            z = zc + side * 0.62
            _xz('pin', rr(x - pitch * 0.3, z - 0.08, x + pitch * 0.3, z + 0.08, 0.02), y0 - 0.11, y0 + 0.2, M.gold)

def _moulded_lines(mat, x0, x1, y, n, zb, gap=1.6, h=0.45):
    """Rows of small moulded text on the back, read at shelf size as fine raised lines."""
    for i in range(n):
        frac = (1.0, 0.86, 0.94, 0.7, 0.9, 0.62)[i % 6]
        xm = (x0 + x1) / 2; hw = (x1 - x0) / 2 * frac
        prism('mould', rr(xm - hw, y - i * gap, xm + hw, y - i * gap + h, 0.15), zb - 0.18, zb + 0.1, mat, bevel=0.06)

def _ribs(mat, x0, x1, y0, n, zb, pitch=1.6, h=0.6):
    for i in range(n):
        y = y0 - i * pitch
        prism('rib', rr(x0, y, x1, y + h, 0.25), zb - 0.45, zb + 0.1, mat, bevel=0.15)

# per model: what its back and bottom carry (positions as fractions of the model's width / height)
BACKS = {
    'genesis': dict(text=[('SEGA', 0.11, 0.80)], lines=(0.62, 6, 0.30), sticker=(-0.16, 0.14, 0.16, 0.30),
                    ribs=None, screws=[], mouth=(0.64, 0.42, 32, 2)),
    'mastersystem_card': dict(text=[('SEGA', 0.10, 0.82)], lines=(0.70, 8, 0.55), sticker=None, ribs=None, screws=[], mouth=None),
    'gamegear': dict(text=[('SEGA', 0.08, 0.66)], lines=(0.50, 5, 0.50), sticker=(-0.22, 0.12, 0.22, 0.32),
                     ribs=(0.94, 4), screws=[], mouth=(0.70, 0.40, 23, 2)),
    'arcade': dict(text=[], lines=None, sticker=(-0.08, 0.30, 0.08, 0.70), ribs=None,
                   screws=[(-0.45, 0.2), (0.45, 0.2), (-0.45, 0.8), (0.45, 0.8)], mouth=None),
    # (tg16: the HuCard's turn shows its label on the back, export_anim.py, so its back stays clear)
    'atari2600': dict(text=[('ATARI', 0.07, 0.62)], lines=(0.52, 5, 0.40), sticker=None, ribs=(0.95, 6),
                      screws=[(-0.30, 0.10), (0.30, 0.10)], mouth=(0.55, 0.35, 12, 2)),
    # (no mouth: its board edge is at the far end from the label, which the shelf looks at)
    'intellivision': dict(text=[('MATTEL ELECTRONICS', 0.06, 0.70)], lines=(0.58, 5, 0.45), sticker=(-0.2, 0.18, 0.2, 0.36),
                          ribs=None, screws=[], mouth=None),
    'atarilynx': dict(text=[('ATARI', 0.10, 0.70)], lines=(0.55, 4, 0.45), sticker=None, ribs=(0.93, 3), screws=[], mouth=None),
    'atari7800': dict(text=[('ATARI', 0.07, 0.62)], lines=(0.52, 5, 0.40), sticker=(-0.22, 0.18, 0.22, 0.34),
                      ribs=(0.95, 6), screws=[(-0.30, 0.10), (0.30, 0.10)], mouth=(0.55, 0.35, 16, 2)),
    'colecovision': dict(text=[('COLECO', 0.08, 0.72)], lines=(0.60, 5, 0.45), sticker=(-0.24, 0.20, 0.24, 0.40),
                         ribs=None, screws=[(-0.32, 0.10), (0.32, 0.10)], mouth=(0.60, 0.40, 15, 2)),
    'atari5200': dict(text=[('ATARI', 0.07, 0.66)], lines=(0.55, 6, 0.42), sticker=(-0.2, 0.18, 0.2, 0.32),
                      ribs=(0.95, 6), screws=[(-0.34, 0.08), (0.34, 0.08)], mouth=(0.55, 0.38, 18, 2)),
    'sega32x': dict(text=[('SEGA', 0.10, 0.80)], lines=(0.66, 6, 0.30), sticker=(-0.16, 0.14, 0.16, 0.30),
                    ribs=None, screws=[], mouth=(0.64, 0.40, 32, 2)),
    'n64': dict(text=[('Nintendo', 0.09, 0.88)], lines=(0.80, 4, 0.55), sticker=(-0.36, 0.22, 0.36, 0.74),
                ribs=None, screws=[(-0.40, 0.10), (0.40, 0.10)], mouth=(0.62, 0.30, 25, 2)),
    # the Vectrex's back: the CRT housing's vent slots, the carrying-handle recess at the top, the
    # rating plate and the mains cord
    'vectrex_console': dict(text=[('VECTREX', 0.035, 0.30)], lines=None, sticker=(-0.12, 0.14, 0.12, 0.24), ribs=None,
                            screws=[(-0.40, 0.06), (0.40, 0.06), (-0.40, 0.94), (0.40, 0.94)], mouth=None,
                            vents=(0.48, 0.86, 9), handle=True, cord=True),
    # a UMD's back: the read window over the disc's data side, the UMD mark
    # (photo: Takobou, CC BY-SA 3.0) the whole 60 mm disc shows through a clear back, with the
    # metal hub and an open read slot running from the hub out to one side; a triangle at the top
    'psp': dict(text=[], lines=None, sticker=None, ribs=None, screws=[], mouth=None, umd=True),
    # a 5.25" disk's back: the jacket's three glued flaps
    'atari800': dict(text=[], lines=None, sticker=None, ribs=None, screws=[], mouth=None, seams=True),
    'nds': dict(text=[('NINTENDO DS', 0.07, 0.62)], lines=(0.50, 3, 0.5), sticker=None, ribs=None, screws=[], mouth=None),
}

def _dress(name, info):
    spec = BACKS.get(name)
    if not spec:
        return
    M = _Mats(M_PAL)
    lo, hi, body = _bounds()
    mat = body or M.tint
    x0, y0, zb = lo; x1, y1, zf = hi
    w, h, T = x1 - x0, y1 - y0, zf - zb
    X = lambda u: (x0 + x1) / 2 + u * w
    Y = lambda v: y0 + v * h
    for s, size, v in spec['text']:
        _back_text(s, min(size * h, w * 0.8 / (len(s) * 0.62)), X(0), Y(v), zb, mat, depth=0.35)
    if spec['lines']:
        v, n, span = spec['lines']
        _moulded_lines(mat, X(-span / 2), X(span / 2), Y(v), n, zb, gap=max(1.2, h * 0.018))
    if spec['sticker']:
        u0, v0, u1, v1 = spec['sticker']
        _sticker(M, X(u0), Y(v0), X(u1), Y(v1), zb, lines=5)
    if spec['ribs']:
        v, n = spec['ribs']
        _ribs(mat, X(-0.34), X(0.34), Y(v), n, zb, pitch=max(1.4, h * 0.02))
    for u, v in spec['screws']:
        _screw(M, X(u), Y(v), zb, r=max(1.6, min(w, h) * 0.022), bit='phillips' if name not in ('n64',) else 'gamebit')
    if spec['mouth']:
        fw, fd, pins, rows = spec['mouth']
        _mouth(M, (x0 + x1) / 2, w * fw, y0, (zb + zf) / 2, T * fd, pins, rows)
    if spec.get('vents'):
        v0, v1, n = spec['vents']
        for i in range(n):
            y = Y(v0) + (Y(v1) - Y(v0)) * i / max(n - 1, 1)
            for u0, u1 in ((-0.38, -0.06), (0.06, 0.38)):
                prism('vent', rr(X(u0), y - h * 0.008, X(u1), y + h * 0.008, h * 0.006), zb - 0.05, zb + 3.0, M.hole, bevel=0.2)
    if spec.get('handle'):
        _xz('handle', rr(X(-0.22), zb + T * 0.25, X(0.22), zb + T * 0.62, T * 0.08), y1 - 0.06, y1 + 0.5, M.hole)
    if spec.get('cord'):
        cx, cy = X(0.30), Y(0.10)
        prism('grommet', rr(cx - 6, cy - 6, cx + 6, cy + 6, 5.9), zb - 4.0, zb + 0.5, mat, bevel=1.5)
        prism('cord', rr(cx - 2.6, cy - 30, cx + 2.6, cy + 2.6, 2.55), zb - 6.5, zb - 1.3, M.hole, bevel=1.2)
    if spec.get('window'):
        u, v, hw, hh = spec['window']
        # the disc's data side seen through the window: satin aluminium
        # in a dark rim, so it reads as a disc and not a grey patch
        dm = principled('umd data side', (0.52, 0.52, 0.57), rough=0.14, metal=1.0, coat=0.6)
        r = w * hw * 0.9
        prism('readrim', rr(X(u - hw) - 0.8, Y(v - hh) - 0.8, X(u + hw) + 0.8, Y(v + hh) + 0.8, r + 0.8), zb - 0.14, zb + 0.6,
              M.hole, bevel=0.2, holes=[_rev(rr(X(u - hw), Y(v - hh), X(u + hw), Y(v + hh), r))])
        prism('readwin', rr(X(u - hw), Y(v - hh), X(u + hw), Y(v + hh), r), zb - 0.07, zb + 0.6, dm, bevel=0.05)
    if spec.get('umd'):
        cx, cy = (x0 + x1) / 2, y1 - w / 2 + 0.5
        circ = lambda r, n=96: [(cx + math.cos(2 * math.pi * k / n) * r, cy + math.sin(2 * math.pi * k / n) * r) for k in range(n)]
        dm = principled('umd data side', (0.60, 0.60, 0.66), rough=0.10, metal=1.0, coat=0.8)
        hubm = principled('umd hub', (0.70, 0.70, 0.72), rough=0.25, metal=1.0)
        prism('discrim', circ(30.3), zb - 0.14, zb + 0.6, M.hole, bevel=0.1, holes=[_rev(circ(29.6))])
        prism('discdata', circ(29.6), zb - 0.06, zb + 0.6, dm, bevel=0.05)
        prism('hubring', circ(10.5, 64), zb - 0.12, zb + 0.6, M.hole, bevel=0.05, holes=[_rev(circ(9.6, 64))])
        prism('hub', circ(9.6, 64), zb - 0.10, zb + 0.6, hubm, bevel=0.05)
        # open read slot from the hub to the edge; seen from the back it runs to the viewer's left
        # (the back is mirrored in the model's x, so it goes to +x)
        sx0, sx1 = cx + 11.0, x1 - 0.8
        prism('readslot', rr(sx0, cy - 4.2, sx1, cy + 4.2, 0.4), zb - 0.16, zb + 0.6, M.hole, bevel=0.05,
              holes=[_rev(rr(sx0 + 0.7, cy - 3.5, sx1, cy + 3.5, 0.3))])
        prism('readdisc', rr(sx0 + 0.7, cy - 3.5, sx1, cy + 3.5, 0.3), zb - 0.09, zb + 0.6,
              principled('umd bare disc', (0.42, 0.42, 0.47), rough=0.12, metal=1.0), bevel=0.0)
        tri = [(cx - 2.4, y1 - 1.6), (cx + 2.4, y1 - 1.6), (cx, y1 - 3.6)]
        prism('tri', tri, zb - 0.08, zb + 0.2, M.hole, bevel=0.0)
        for u in (-0.40, 0.40):
            hole = [(X(u) + math.cos(2 * math.pi * k / 24) * 1.1, y0 + 3.2 + math.sin(2 * math.pi * k / 24) * 1.1) for k in range(24)]
            prism('pin hole', hole, zb - 0.1, zb + 0.8, M.hole, bevel=0.0)
    if spec.get('seams'):
        for (a0, b0, a1, b1) in ((0.0, 0.0, 0.13, 1.0), (0.87, 0.0, 1.0, 1.0), (0.13, 0.0, 0.87, 0.12)):
            prism('flap', rr(x0 + a0 * w + 0.3, y0 + b0 * h + 0.3, x0 + a1 * w - 0.3, y0 + b1 * h - 0.3, 0.4), zb - 0.12, zb + 0.02, mat, bevel=0.06)
    info['notes'] = info.get('notes', '') + ' Back/bottom (v3): ' + ', '.join(
        k for k in ('text', 'lines', 'sticker', 'ribs', 'screws', 'mouth', 'vents', 'handle', 'cord', 'window', 'seams', 'umd') if spec.get(k)) + '.'

def _with_back(name, fn):
    def made(m):
        global M_PAL
        M_PAL = m
        info = fn(m)
        _dress(name, info)
        return info
    return made

for _n in list(BACKS):
    if _n in CARTS:
        CARTS[_n] = _with_back(_n, CARTS[_n])
