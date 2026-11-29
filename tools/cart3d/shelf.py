# Shelf passes for one system, in the cart3d look.
#   blender -b -P tools/cart3d/shelf.py -- <sys> <samples> <outdir>
# Writes shell.png (label hidden), lit_blank.png (blank label lit), mask_raw.png, tint_raw.png
# (tinted model dirs), model.blend and info.json. post.py turns them into assets/carts/<sys>/.
import bpy, sys, os, json, math
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'legacy')]
import carts, look, n64
carts.CARTS['n64'] = n64.build
ARGS = sys.argv[sys.argv.index('--') + 1:]
name, out = ARGS[0], os.path.abspath(os.path.expanduser(ARGS[2]))
from shelf_models import MODELS
os.makedirs(out, exist_ok=True)
sc = carts.reset(); look.rig(sc)
m = carts.M(); info = carts.CARTS[MODELS[name]](m)
look.upgrade(sc)
tilt = 0 if info.get('frame_box') else look.TILT.get(name, 0)
labels = [o for o in sc.objects if o.get('label')]
parts = [o for o in sc.objects if o.type in ('CURVE', 'MESH', 'FONT')]

def world_pts(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        pts += [ev.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
    return pts

if info.get('frame_box'):
    carts.frame_box(sc, info['frame_box'])
else:
    pts = world_pts(parts)
    c = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    pivot = bpy.data.objects.new('pivot', None); sc.collection.objects.link(pivot); pivot.location = c
    bpy.context.view_layer.update()
    for o in parts:
        mw = o.matrix_world.copy(); o.parent = pivot; o.matrix_world = mw
    pivot.rotation_euler.x = math.radians(tilt)       # + tips the top toward the camera: seen from above
    bpy.context.view_layer.update()
    pts = world_pts(parts)
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts); y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    w, h = x1 - x0, y1 - y0; pad = 0.025 * w
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = w + 2 * pad
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    co.location = ((x0 + x1) / 2, (y0 + y1) / 2, 800); cam.clip_end = 3000
    sc.render.resolution_x = 960; sc.render.resolution_y = int(round(960 * (h + 2 * pad) / (w + 2 * pad)))
    sc.render.resolution_percentage = 100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'model.blend'))
def render(f):
    sc.render.filepath = os.path.join(out, f); bpy.ops.render.render(write_still=True)
for o in labels: o.hide_render = True
render('shell.png')
for o in labels: o.hide_render = False
render('lit_blank.png')
ho = carts.holdout(); em = carts.emission('mask')
tinted = {o.name for o in parts if any(mt and mt.name.startswith('tint plastic') for mt in o.data.materials)}
for o in parts:
    o.data.materials.clear(); o.data.materials.append(em if o.get('label') else ho)
for l in [o for o in sc.objects if o.type == 'LIGHT']: l.hide_render = True
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
sc.cycles.samples = 16; sc.cycles.use_denoising = False
render('mask_raw.png')
if info.get('tint'):
    for o in parts:
        o.data.materials.clear(); o.data.materials.append(em if o.name in tinted else ho)
    render('tint_raw.png')
info.update(name=name, model=MODELS[name], tilt=tilt, render_px=(sc.render.resolution_x, sc.render.resolution_y))
json.dump(info, open(os.path.join(out, 'info.json'), 'w'), indent=1)
