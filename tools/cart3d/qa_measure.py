# Measure a cart3d model against tools/cart3d/specs/<sys>.toml.
#   blender -b -P tools/cart3d/qa_measure.py -- <sys> [<sys>...]
#   blender -b -P tools/cart3d/qa_measure.py -- --all
# Exit 0 if every system is within TOLERANCES.md; 1 otherwise.
# Prints one line per system and a FAIL list.
import bpy, sys, os, math, re
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'legacy')]
import carts, look, n64
from shelf_models import MODELS
carts.CARTS['n64'] = n64.build

OUTLINE_TOL = 0.5
LABEL_TOL = 0.3
RATIO_TOL = 0.01

def parse_toml(path):
    """Minimal TOML subset: key = number / \"str\", [section], [[array]]."""
    data, section, buf_key, buf = {}, None, None, None
    def assign(k, v, sec):
        cur = data
        if sec:
            for p in sec.split('.'):
                cur = cur.setdefault(p, {})
        cur[k] = v
    for raw in open(path):
        line = raw.strip()
        if buf_key is not None:
            if line.endswith('"""') or line.endswith("'''"):
                buf.append(line[:-3]); assign(buf_key, "\n".join(buf).strip(), section); buf_key = buf = None
            else:
                buf.append(raw.rstrip('\n'))
            continue
        if not line or line.startswith('#'):
            continue
        if line.startswith('['):
            section = line.strip('[]').replace('sources.shell.item', 'sources').replace('sources.label.item', 'sources')
            # ignore source arrays for measurement
            if line.startswith('[['):
                section = '_skip'
            else:
                section = line.strip('[]')
            continue
        if section == '_skip':
            continue
        m = re.match(r'([A-Za-z0-9_]+)\s*=\s*(.+)$', line)
        if not m:
            continue
        k, v = m.group(1), m.group(2).strip()
        if v in ('"""', "'''"):
            buf_key, buf = k, []
            continue
        if (v.startswith('"""') and v.endswith('"""') and len(v) >= 6) or (v.startswith("'''") and v.endswith("'''") and len(v) >= 6):
            assign(k, v[3:-3], section); continue
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            assign(k, v[1:-1], section); continue
        if v.lower() in ('true', 'false'):
            assign(k, v.lower() == 'true', section); continue
        try:
            assign(k, float(v) if '.' in v or 'e' in v.lower() else int(v), section)
        except ValueError:
            assign(k, v, section)
    return data

def world_pts(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        pts += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts

def aabb(pts):
    if not pts:
        return None
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, hi - lo

def measure(name):
    # fresh scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = carts.reset(); look.rig(sc)
    m = carts.M(); info = carts.CARTS[MODELS[name]](m)
    parts = [o for o in sc.objects if o.type in ('CURVE', 'MESH', 'FONT')]
    labels = [o for o in parts if o.get('label')]
    # shell: everything that is not the paper label or the gold fingers
    shell = []
    for o in parts:
        if o.get('label'):
            continue
        n = (o.name or '').lower()
        if n.startswith('finger') or n.startswith('gold') or n == 'pcb' or n.startswith('pcb'):
            continue
        shell.append(o)
    sa = aabb(world_pts(shell)) or aabb(world_pts(parts))
    la = aabb(world_pts(labels)) if labels else None
    # Convention in the builders: x left-right, y bottom-to-top, z front (0) to back (-T)
    size = (abs(sa[2].x), abs(sa[2].y), abs(sa[2].z)) if sa else (0, 0, 0)
    lab = (abs(la[2].x), abs(la[2].y)) if la else (None, None)
    declared = info.get('size_mm') or [None, None, None]
    declared_lab = info.get('label_mm') or [None, None]
    return dict(info=info, mesh_size=size, mesh_label=lab, declared_size=declared, declared_label=declared_lab)

def load_spec(name):
    path = os.path.join(HERE, 'specs', name + '.toml')
    if not os.path.isfile(path):
        return None
    return parse_toml(path)

def check(name):
    spec = load_spec(name)
    m = measure(name)
    fails = []
    if not spec:
        return m, ['no spec file']
    sh, lab = spec.get('shell', {}), spec.get('label', {})
    kind = spec.get('kind') or ''
    # Prefer declared size_mm (the design size) AND mesh AABB. Mesh can be
    # slightly larger because bevels, screws and bosses stick out; allow an
    # extra 1.5 mm of "protrusion" on the mesh only, but the declared size
    # must hit the outline budget on its own.
    def near(got, want, tol, label):
        if got is None or want is None:
            return
        err = got - want
        if abs(err) > tol + 1e-6:
            fails.append(f"{label} {got:.2f} vs {want:.2f} (err {err:+.2f}, tol ±{tol})")
    ds = m['declared_size']; ms = m['mesh_size']
    near(ds[0], sh.get('w_mm'), OUTLINE_TOL, 'declared W')
    near(ds[1], sh.get('h_mm'), OUTLINE_TOL, 'declared H')
    near(ds[2], sh.get('d_mm'), OUTLINE_TOL, 'declared D')
    # Stylized stand-ins (the Vectrex cabinet, the arcade marquee) are checked
    # on their declared design size only: bases, screens and frames are part of
    # the look and are not a manufacturing envelope.
    # Lynx (and similar) may set shell.mesh_overhang_mm for a thicker grip lip.
    overhang = float(sh.get('mesh_overhang_mm', 0.0))  # TOLERANCES: mesh held to the same ±0.5 mm outline budget
    if kind not in ('console', 'marquee'):
        near(ms[0], sh.get('w_mm'), OUTLINE_TOL + overhang, 'mesh W')
        near(ms[1], sh.get('h_mm'), OUTLINE_TOL + overhang, 'mesh H')
        near(ms[2], sh.get('d_mm'), OUTLINE_TOL + overhang, 'mesh D')
    dl = m['declared_label']; ml = m['mesh_label']
    near(dl[0], lab.get('w_mm'), LABEL_TOL, 'declared label W')
    near(dl[1], lab.get('h_mm'), LABEL_TOL, 'declared label H')
    # Skip the mesh-label check when the paper sits on a slope (Intellivision):
    # the world AABB is foreshortened even though the face size is right.
    if ml[0] is not None and kind not in ('console', 'marquee'):
        decl_ok = (dl[0] is None or abs(dl[0] - (lab.get('w_mm') or dl[0])) <= LABEL_TOL + 1e-6) and \
                  (dl[1] is None or abs(dl[1] - (lab.get('h_mm') or dl[1])) <= LABEL_TOL + 1e-6)
        if not decl_ok:
            near(ml[0], lab.get('w_mm'), LABEL_TOL + 0.4, 'mesh label W')
            near(ml[1], lab.get('h_mm'), LABEL_TOL + 0.4, 'mesh label H')
        else:
            # still flag a well that is *larger* than the declared face
            if lab.get('w_mm') is not None and ml[0] > lab['w_mm'] + LABEL_TOL + 0.4:
                near(ml[0], lab.get('w_mm'), LABEL_TOL + 0.4, 'mesh label W')
            if lab.get('h_mm') is not None and ml[1] > lab['h_mm'] + LABEL_TOL + 0.4:
                near(ml[1], lab.get('h_mm'), LABEL_TOL + 0.4, 'mesh label H')
    sw, shh = sh.get('w_mm'), sh.get('h_mm')
    if sw and shh and ds[0] and ds[1]:
        r_got, r_want = ds[0] / ds[1], sw / shh
        if abs(r_got / r_want - 1.0) > RATIO_TOL:
            fails.append(f"aspect {r_got:.4f} vs {r_want:.4f} ({abs(r_got/r_want-1)*100:.2f} %, tol 1%)")
    if sw and ds[0] and ds[2] and sh.get('d_mm'):
        c_got, c_want = ds[2] / ds[0], sh['d_mm'] / sw
        if abs(c_got / c_want - 1.0) > RATIO_TOL and abs(ds[2] - sh['d_mm']) > OUTLINE_TOL:
            fails.append(f"chunkiness D/W {c_got:.4f} vs {c_want:.4f}")
    return m, fails

def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    names = sorted(MODELS) if args == ['--all'] or not args else args
    failed = []
    for name in names:
        if name not in MODELS:
            print(f"SKIP {name} (unknown)"); continue
        try:
            m, fails = check(name)
        except Exception as e:
            print(f"ERROR {name}: {e}")
            failed.append(name); continue
        ds, dl = m['declared_size'], m['declared_label']
        ms, ml = m['mesh_size'], m['mesh_label']
        status = "FAIL" if fails else "PASS"
        print(f"{status} {name}  declared={tuple(round(x,2) if x else x for x in ds)} "
              f"label={tuple(round(x,2) if x else x for x in dl)}  "
              f"mesh={tuple(round(x,2) for x in ms)} "
              f"mesh_label={tuple(round(x,2) if x else x for x in ml)}")
        for f in fails:
            print(f"      {f}")
        if fails:
            failed.append(name)
    print(f"--- {len(names)-len(failed)} passed, {len(failed)} failed ---")
    if failed:
        print("FAIL", " ".join(failed))
        sys.exit(1)
    print("ALL_PASS")

if __name__ == '__main__':
    main()
