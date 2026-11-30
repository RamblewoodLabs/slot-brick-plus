# Preview stills of the Game Boy family shells from many sides, for checking against photos of real carts
# (not used by Slot):
#   blender -b -P tools/cart3d/gb_preview.py -- <model-gb|model-gbc> <grey|black|clear> <samples> <outdir> [label.png]
# Writes front, back, 3/4 views both sides, the bottom edge (contacts), a close-up of the top dip and its
# lettering, and the same close-up and the whole face under a low raking light.
import bpy, sys, os, math
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'legacy')]
import carts, look, anim_common as ac
ARGS = sys.argv[sys.argv.index('--') + 1:]
name, plastic, samples, out = ARGS[0], ARGS[1], int(ARGS[2]), os.path.abspath(os.path.expanduser(ARGS[3]))
label = ARGS[4] if len(ARGS) > 4 else None
from shelf_models import MODELS
os.makedirs(out, exist_ok=True)
sc = carts.reset(); look.rig(sc)
m = carts.M(); info = carts.CARTS[MODELS[name]](m); look.upgrade(sc)
look.gb_plastic(plastic)
for o in [o for o in sc.objects if o.get('label')]:
    if label:
        mat = ac.label_material(label); img = mat.node_tree.nodes['Image Texture'].image
        ia = img.size[0] / max(1, img.size[1]); lab = ac.mesh_label(o, mat)
        xs = [v.co.x for v in lab.data.vertices]; ys = [v.co.y for v in lab.data.vertices]
        la = (max(xs) - min(xs)) / max(1e-6, max(ys) - min(ys)); uv = lab.data.uv_layers.active
        for d in uv.data:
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
pivot = bpy.data.objects.new('pivot', None); sc.collection.objects.link(pivot); pivot.location = c
bpy.context.view_layer.update()
for o in parts:
    mw = o.matrix_world.copy(); o.parent = pivot; o.matrix_world = mw
cam = bpy.data.cameras.new('cam'); cam.lens = 85; cam.clip_end = size * 400; cam.clip_start = 0.5
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 1400, 1400; sc.cycles.samples = samples
sc.render.film_transparent = False
from bpy_extras.object_utils import world_to_camera_view

def look_at(eye, tgt):
    f = (tgt - eye).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f)
    co.matrix_world = Matrix(((r.x, u.x, -f.x, eye.x), (r.y, u.y, -f.y, eye.y), (r.z, u.z, -f.z, eye.z), (0, 0, 0, 1)))

def fit(box_lo, box_hi, fill):
    corners = [Vector((x, y, z)) for x in (box_lo.x, box_hi.x) for y in (box_lo.y, box_hi.y) for z in (box_lo.z, box_hi.z)]
    tgt = (box_lo + box_hi) / 2; cam.shift_x = cam.shift_y = 0
    for _ in range(10):
        bpy.context.view_layer.update(); W = pivot.matrix_world @ Matrix.Translation(-c)
        ps = [world_to_camera_view(sc, co, W @ p) for p in corners]
        xs = [p.x for p in ps]; ys = [p.y for p in ps]
        k = max(max(xs) - min(xs), max(ys) - min(ys)) / fill
        M = co.matrix_world.copy(); M.translation = (pivot.matrix_world @ Matrix.Translation(-c)) @ tgt + (M.translation - (pivot.matrix_world @ Matrix.Translation(-c)) @ tgt) * k
        co.matrix_world = M
        if abs(k - 1) < 0.004: break
    cam.shift_x = (max(xs) + min(xs)) / 2 - 0.5; cam.shift_y = (max(ys) + min(ys)) / 2 - 0.5

def raking(on):
    for l in [o for o in sc.objects if o.type == 'LIGHT']:
        if l.name.startswith('rake'): l.hide_render = not on
        else: l.hide_render = on
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.08 if on else look.world_strength()

rk = bpy.data.lights.new('rake', 'SUN'); rk.energy = 6.0; rk.angle = math.radians(1.5)
rko = bpy.data.objects.new('rake', rk); sc.collection.objects.link(rko)
rko.rotation_euler = (-Vector((-0.97, 0.12, 0.20))).to_track_quat('-Z', 'Y').to_euler()   # from the left, 11 degrees off the face
rko.hide_render = True
fullbox = (lo, hi)
top = (Vector((lo.x, hi.y - 19.0, lo.z)), Vector((hi.x, hi.y, hi.z)))          # the top 19 mm: the dip
bot = (Vector((lo.x, lo.y, lo.z)), Vector((hi.x, lo.y + 12.0, hi.z)))
VIEWS = [  # file, yaw, pitch (deg; + tips the top toward the camera), box, fill, raking
    ('01-front.png', 0, 0, fullbox, 0.86, False),
    ('02-back.png', 180, 0, fullbox, 0.86, False),
    ('03-front-34-left.png', 24, 14, fullbox, 0.80, False),
    ('04-front-34-right.png', -28, 30, fullbox, 0.80, False),
    ('05-back-34.png', 180 + 30, 16, fullbox, 0.80, False),
    ('06-bottom-edge.png', 12, -62, bot, 0.92, False),
    ('11-back-34-left.png', 180 - 28, 18, fullbox, 0.80, False),
    ('07-logo-closeup.png', 10, 22, top, 0.96, False),
    ('08-logo-raking.png', 0, 0, top, 0.96, True),
    ('09-front-raking.png', 0, 0, fullbox, 0.86, True),
    ('10-side-right.png', -82, 6, fullbox, 0.80, False),
]
only = os.environ.get("GBP_VIEWS")
for fname, yaw, pitch, box, fill, rake in VIEWS:
    if only and fname[:2] not in only.split(','): continue
    pivot.rotation_mode = 'YXZ'; pivot.rotation_euler = (math.radians(pitch), math.radians(yaw), 0)
    raking(rake)
    look_at(c + Vector((0, 0, size * 4)), c)
    fit(*box, fill)
    sc.render.filepath = os.path.join(out, fname); bpy.ops.render.render(write_still=True)
