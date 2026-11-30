# Beauty shots of one system's model in the cart3d look, for previews (not used by Slot):
#   blender -b -P tools/cart3d/hero.py -- <sys> <samples> <outdir> [label.png]
# hero-front.png (3/4 from the front, with the label if given) and hero-back.png (3/4 from behind).
import bpy, sys, os, math
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'legacy')]
import carts, look, n64, anim_common as ac
carts.CARTS['n64'] = n64.build
ARGS = sys.argv[sys.argv.index('--') + 1:]
name, out = ARGS[0], os.path.abspath(os.path.expanduser(ARGS[2])); label = ARGS[3] if len(ARGS) > 3 else None
from shelf_models import MODELS
os.makedirs(out, exist_ok=True)
sc = carts.reset(); look.rig(sc)
m = carts.M(); info = carts.CARTS[MODELS[name]](m); look.upgrade(sc)
if name == 'model-gbc':
    look.gb_plastic('clear')   # the GBC-only pak: Slot's drawing of the clear shell
    if os.environ.get('CART3D_SMOKE'):
        look.gbc_smoke(sc, os.environ['CART3D_SMOKE'])   # real see-through plastic, for comparing
for o in [o for o in sc.objects if o.get('label')]:
    if label:
        mat = ac.label_material(label); img = mat.node_tree.nodes['Image Texture'].image
        ia = img.size[0] / max(1, img.size[1])
        lab = ac.mesh_label(o, mat)
        xs = [v.co.x for v in lab.data.vertices]; ys = [v.co.y for v in lab.data.vertices]
        la = (max(xs) - min(xs)) / max(1e-6, max(ys) - min(ys))
        uv = lab.data.uv_layers.active
        for d in uv.data:   # cover-fit, middle kept, as Slot fits labels
            u, v = d.uv
            if ia > la: u = 0.5 + (u - 0.5) * la / ia
            else: v = 0.5 + (v - 0.5) * ia / la
            d.uv = (u, v)
parts = [o for o in sc.objects if o.type in ('CURVE', 'MESH', 'FONT')]
dg = bpy.context.evaluated_depsgraph_get(); pts = []
for o in parts:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); pts += [ev.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo + hi) / 2; size = max(hi - lo)
pivot = bpy.data.objects.new('pivot', None); sc.collection.objects.link(pivot); pivot.location = (c.x, lo.y, c.z)
bpy.context.view_layer.update()
for o in parts:
    mw = o.matrix_world.copy(); o.parent = pivot; o.matrix_world = mw
bpy.ops.mesh.primitive_plane_add(size=size * 40, location=(c.x, lo.y - 0.02, c.z), rotation=(math.radians(-90), 0, 0))
bpy.context.active_object.is_shadow_catcher = True
cam = bpy.data.cameras.new('hero'); cam.lens = 85; cam.clip_end = size * 200
co = bpy.data.objects.new('hero', cam); sc.collection.objects.link(co); sc.camera = co
tgt = Vector((c.x, (lo.y + hi.y) / 2, c.z)); eye = tgt + Vector((-0.36, 0.30, 0.88)).normalized() * size * 3.4
f = (tgt - eye).normalized(); rgt = f.cross(Vector((0, 1, 0))).normalized(); up = rgt.cross(f)
co.matrix_world = Matrix(((rgt.x, up.x, -f.x, eye.x), (rgt.y, up.y, -f.y, eye.y), (rgt.z, up.z, -f.z, eye.z), (0, 0, 0, 1)))
sc.render.resolution_x, sc.render.resolution_y = 1400, 1050; sc.cycles.samples = int(ARGS[1])
from bpy_extras.object_utils import world_to_camera_view
corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
AR = sc.render.resolution_y / sc.render.resolution_x
def fit(fill=0.78):
    """Dolly in or out until the turned box fills `fill` of the frame, then centre it with lens shift."""
    cam.shift_x = cam.shift_y = 0
    for _ in range(8):
        bpy.context.view_layer.update()
        R = Matrix.Translation(pivot.location) @ pivot.rotation_euler.to_matrix().to_4x4() @ Matrix.Translation(-pivot.location)
        ps = [world_to_camera_view(sc, co, R @ p) for p in corners]
        xs = [p.x for p in ps]; ys = [p.y for p in ps]
        k = max(max(xs) - min(xs), max(ys) - min(ys)) / fill
        M = co.matrix_world.copy(); M.translation = tgt + (M.translation - tgt) * k; co.matrix_world = M
        if abs(k - 1) < 0.005: break
    cam.shift_x = (max(xs) + min(xs)) / 2 - 0.5
    cam.shift_y = ((max(ys) + min(ys)) / 2 - 0.5) * AR
VIEWS = [('hero-front.png', 18, 0), ('hero-back.png', 180 + 28, 0)]
if os.environ.get('CART3D_BOTTOM'):      # QA views of the connector end: the bottom edge, tipped toward the camera
    VIEWS = [('hero-bottom-back.png', 180 + 28, -float(os.environ['CART3D_BOTTOM'])), ('hero-bottom-front.png', 18, -float(os.environ['CART3D_BOTTOM']))]
for fname, yaw, pitch in VIEWS:
    pivot.rotation_mode = 'YXZ'      # spin about the cart's own vertical first, then tip it toward or away from the camera
    pivot.rotation_euler = (math.radians(pitch), math.radians(yaw), 0); bpy.context.view_layer.update()
    fit()
    sc.render.filepath = os.path.join(out, fname); bpy.ops.render.render(write_still=True)
