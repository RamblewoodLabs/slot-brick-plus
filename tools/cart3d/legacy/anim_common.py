import bpy
from carts import principled
def label_material(path):
    m = principled('label art', (1, 1, 1), rough=0.4, coat=0.35)
    nt = m.node_tree; bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path); tex.extension = 'EXTEND'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    return m
def mesh_label(ob, mat, turned=False):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name='UV'); uv.active = True; uv.active_render = True
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        u, v = (co.x - x0) / (x1 - x0), (co.y - y0) / (y1 - y0)
        uv.data[loop.index].uv = (1 - u, 1 - v) if turned else (u, v)
    me.materials.clear(); me.materials.append(mat)
    new = bpy.data.objects.new('label_mesh', me); new.matrix_world = ob.matrix_world.copy()
    bpy.context.scene.collection.objects.link(new); bpy.data.objects.remove(ob)
    return new
def world_verts(parts):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in parts:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        out += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return out
