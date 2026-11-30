# Platform-only orientation frames. Labels are a UV/coverage/light map, never baked game art.
# tools/cart3d/turn.py: the insert turn's frames in the cart3d look (from legacy/export_anim.py).
#   SLOT_REPO=<repo> CART3D_ANIM=<dir> blender -b -P tools/cart3d/turn.py -- <sys> [samples]
import bpy,sys,os,math,json
from mathutils import Matrix,Vector,Quaternion
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[HERE,os.path.join(HERE,'legacy')]
import carts,anim_common as ac,look,n64
from carts import reset,M,CARTS,holdout,emission
CARTS['n64']=n64.build
name=sys.argv[sys.argv.index('--')+1]; root=os.path.expanduser('~/Projects/slot-cart-renders')
models={'md':'genesis','sms':'mastersystem_card','gg':'gamegear','arcade':'arcade','pce':'tg16','a2600':'atari2600','intv':'intellivision','lynx':'atarilynx','a7800':'atari7800','coleco':'colecovision','a5200':'atari5200','a800':'atari800','vectrex':'vectrex_console','s32x':'sega32x','n64':'n64','nds':'nds','psp':'psp',
        # v3: the first six systems' models, one dir per cart shape (export_model.py)
        'model-gb':'gb','model-gbc':'gbc','model-gba':'gba','model-nes':'nes','model-famicom':'famicom',
        'model-snes':'snes','model-snes-pal':'snes_pal','model-ps1':'ps1'}
sc=reset(); look.rig(sc); sc.cycles.samples=24; m=M(); info=CARTS[models[name]](m); look.upgrade(sc)
TILT=0 if info.get('frame_box') else look.TILT.get(name,0)
# HuCard is 2 mm thick; a second label on the back (UVs flipped in V) reads upright
# after the 180° pitch, without showing the gold contacts. Not physical, but the
# seated face would otherwise be a blank grey card.
if name == 'pce':
    from carts import flat, rr
    flat('label', rr(-23.6, 3.2, 23.6, 84.0 - 19.0, 1.5), -2.02, m.paper)
labels = []
for o in list(sc.objects):
    if not o.get('label'):
        continue
    # Back label is at z < -1; flip V so a pitch of 180 leaves it upright, unmirrored.
    back = o.location.z < -1.0
    lab = ac.mesh_label(o, m.paper, turned=False)
    # The UMD's disc label sits below z = -1 too, but it faces the front, through the window.
    if back and name not in ('psp', 'arcade', 'intv'):
        uv = lab.data.uv_layers.active
        for v in uv.data:
            v.uv = (v.uv.x, 1 - v.uv.y)
    labels.append(lab)
# labels become meshes; ac.mesh_label has UVs in the printed art's orientation
parts=[o for o in sc.objects if o.type in ('CURVE','MESH','FONT')]
verts=ac.world_verts(parts); centre=Vector([(min(v[i] for v in verts)+max(v[i] for v in verts))/2 for i in range(3)])
pivot=bpy.data.objects.new('cart',None); sc.collection.objects.link(pivot)
for o in parts: o.parent=pivot; o.matrix_world=Matrix.Translation(-centre)@o.matrix_world
# UMD: the disc (its printed label, the hub and the hub's UMD mark) turns on its own axis
# inside the still shell, seen through the front window; once it is spinning the shell turns
# over end to end, so the curved end leads into the slot, then round side to side so the
# front faces out again, and the disc slows to a stop upright as it goes in.
disc=None
if name == 'psp':
    bpy.context.view_layer.update(); lab=labels[0]
    lv=ac.world_verts([lab]); dcen=Vector(((min(v.x for v in lv)+max(v.x for v in lv))/2,(min(v.y for v in lv)+max(v.y for v in lv))/2,0))
    def near(o):
        vs=ac.world_verts([o]); c=Vector(((min(v.x for v in vs)+max(v.x for v in vs))/2,(min(v.y for v in vs)+max(v.y for v in vs))/2,0))
        return (c-dcen).length<12
    dparts=[o for o in parts if o in labels or o.name.startswith('hub') or (o.name.startswith('txt') and near(o))]
    print('UMD disc parts', [o.name for o in dparts])
    disc=bpy.data.objects.new('disc',None); sc.collection.objects.link(disc); disc.parent=pivot
    disc.location=(dcen.x,dcen.y,0); bpy.context.view_layer.update()
    for o in dparts:
        mw=o.matrix_world.copy(); o.parent=disc; o.matrix_world=mw
    bpy.context.view_layer.update()
NF=80 if name == 'psp' else int(os.environ.get('SLOT_TURN_FRAMES','18'))
q0=Matrix.Rotation(math.radians(TILT),4,'X').to_quaternion()   # cart3d: + = seen from above, as shelf.py
flip=name in ('pce','intv','psp')
# Intellivision: 180° in its plane plus a 20° tip, connector down, front still to the viewer
# (its contacts are hidden in the cart's end, so they do not point at the camera).
# HuCard: 180° end-over-end (around X), not in its plane. An in-plane spin leaves the gold
# pins facing the camera at the bottom — looking like they point out of the slot. Pitching
# it over puts the contact edge into the slot, pins facing away, back to the viewer.
if name == 'intv':
    q1 = Matrix.Rotation(math.radians(20), 4, 'X').to_quaternion() @ Matrix.Rotation(math.pi, 4, 'Z').to_quaternion()
elif name == 'pce':
    q1 = Matrix.Rotation(math.pi, 4, 'X').to_quaternion()
else:
    q1 = Quaternion()
# Fit to approved shelf width and image centre, never exceed its 331px height.
_meta=os.path.expanduser(os.environ['SLOT_REPO']+f'/assets/carts/{name}/meta.toml')
if not os.path.exists(_meta):
  _meta=os.path.expanduser(f'~/sbp-pr25/assets/carts/{name}/meta.toml')
meta=open(_meta).read()
import re
shelltxt=next(l for l in meta.splitlines() if l.startswith('# Shell is ')); cw,ch=map(int,re.search(r'(\d+)x(\d+)',shelltxt).groups())
x=[(q0@v).x for v in [v-centre for v in verts]]; scale=cw/1.05/(max(x)-min(x))
if info.get('frame_box'):
  # drawn to the box: the model's frame (its SVG viewBox) is exactly the shelf face's width
  fb=info['frame_box']; scale=cw/(fb[2]-fb[0])
  # the shelf face is the render scaled to Slot's box; where that box's shape differs from the
  # model's (the NES cart is drawn 5:6, the real one is wider), stretch the turn the same way
  yfix=(ch/cw)/((fb[3]-fb[1])/(fb[2]-fb[0]))
else:
  yfix=1.0
pivot.rotation_mode='QUATERNION'; pivot.scale=(scale,)*3
finalpts=[q1@(v-centre) for v in verts]
endfit=min(1.0,cw/1.05/(max(v.x for v in finalpts)-min(v.x for v in finalpts))/scale,ch/1.05/(max(v.y for v in finalpts)-min(v.y for v in finalpts))/scale)
cam=bpy.data.cameras.new('camera'); cam.type='ORTHO'; cam.ortho_scale=384;cam.clip_end=2000
ob=bpy.data.objects.new('camera',cam);sc.collection.objects.link(ob);sc.camera=ob;ob.location=(0,0,800)
sc.render.resolution_x=sc.render.resolution_y=384;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=True;sc.render.filter_size=0.01 if False else sc.render.filter_size
out=os.path.expanduser(os.environ['CART3D_ANIM'])+f'/{name}';os.makedirs(out,exist_ok=True)
orig={o:list(o.data.materials) for o in parts}
uvmat=bpy.data.materials.new('UV');uvmat.use_nodes=True; nt=uvmat.node_tree;nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');t=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');comb=nt.nodes.new('ShaderNodeCombineXYZ')
nt.links.new(t.outputs['UV'],sep.inputs[0]);nt.links.new(sep.outputs['X'],comb.inputs['X']);nt.links.new(sep.outputs['Y'],comb.inputs['Y']);nt.links.new(comb.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],o.inputs[0]);ho=holdout();tintmat=emission('tint white')
_boardmats={}
def boardmat(png):
 # emits the board texture where it has cover, held out (transparent) elsewhere
 if png in _boardmats:return _boardmats[png]
 bm=bpy.data.materials.new('board');bm.use_nodes=True;t_=bm.node_tree;t_.nodes.clear()
 o_=t_.nodes.new('ShaderNodeOutputMaterial');e_=t_.nodes.new('ShaderNodeEmission');h_=t_.nodes.new('ShaderNodeHoldout');m_=t_.nodes.new('ShaderNodeMixShader')
 tx=t_.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(png,check_existing=True);tx.interpolation='Cubic';tx.extension='EXTEND'
 t_.links.new(tx.outputs['Color'],e_.inputs['Color']);t_.links.new(tx.outputs['Alpha'],m_.inputs['Fac'])
 t_.links.new(h_.outputs[0],m_.inputs[1]);t_.links.new(e_.outputs[0],m_.inputs[2]);t_.links.new(m_.outputs[0],o_.inputs[0])
 _boardmats[png]=bm;return bm
for i in range(NF):
 u=i/(NF-1); smooth=u*u*(3-2*u)
 if name == 'psp':
  # end over end (curved end comes down), then round side to side (the front, label and
  # all, faces out again, curved end still down): together a half turn in the plane.
  ss=lambda a,b:(lambda t:t*t*(3-2*t))(min(1.0,max(0.0,(i-a)/(b-a))))
  # Both turns finish by frame 54; frames 54-79 hold the pose still (the disc stops by 70),
  # so the slide down into the slot starts from a settled cart with nothing left turning.
  f1=ss(12,32); f2=ss(34,54)
  pivot.rotation_quaternion=Matrix.Rotation(math.pi*f2,4,'Y').to_quaternion()@Matrix.Rotation(math.pi*f1,4,'X').to_quaternion()@q0
  pivot.location.y=14*math.sin(math.pi*f1)+14*math.sin(math.pi*f2)
  # 3.5 turns in the shell: with the shell's own half turn the art stops upright on screen
  disc.rotation_euler.z=-7*math.pi*ss(0,70)
 elif name == 'pce':
  pivot.rotation_quaternion=q0.slerp(q1,smooth)
 elif name == 'model-ps1':
  # once round on the upright axis while spinning twice in its own plane: ends upright, face out
  pivot.rotation_quaternion=Matrix.Rotation(2*math.pi*smooth,4,'Y').to_quaternion()@Matrix.Rotation(-4*math.pi*smooth,4,'Z').to_quaternion()
 elif name == 'vectrex':
  # the console turns once round in the first 48 frames and then stands still while its
  # screen comes on (the light-up is laid onto the label map by vectrex_light.py)
  t=min(1.0,i/47.0); sm=t*t*(3-2*t)
  pivot.rotation_quaternion=Matrix.Rotation(2*math.pi*sm,4,'Y').to_quaternion()@q0
 else:
  pivot.rotation_quaternion=Matrix.Rotation(2*math.pi*smooth,4,'Y').to_quaternion()@q0.slerp(q1,smooth)
  if name in ('md','n64'):
   # tip the top toward the camera mid-turn (none at either end) so its depth, bevels and grips read
   pivot.rotation_quaternion=Matrix.Rotation(math.radians(-16)*math.sin(math.pi*smooth),4,'X').to_quaternion()@pivot.rotation_quaternion
 if name == 'vectrex':
  pivot.location.y=18*math.sin(math.pi*min(1.0,i/47.0))
 elif name != 'psp':
  pivot.location.y=18*math.sin(math.pi*u)
 k_=scale*(1+(endfit-1)*smooth); pivot.scale=(k_,k_*yfix,k_)
 # swap the printed art's orientation while the back is showing, so the label finishes readable
 for lab in labels:
  uv=lab.data.uv_layers.active
  if flip and name not in ('pce','psp') and i==NF//2:
   for v in uv.data: v.uv=(1-v.uv.x,1-v.uv.y)
 for ob in parts:
  ob.data.materials.clear()
  for mat in orig[ob]:ob.data.materials.append(mat)
 sc.view_settings.view_transform='Standard';sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=look.world_strength()
 sc.cycles.use_denoising=True;sc.cycles.samples=int(os.environ.get('CART3D_TURN_SAMPLES','48'))
 sc.render.filepath=f'{out}/{i:02}-lit.png';bpy.ops.render.render(write_still=True)
 for lab in labels:lab.data.materials.clear();lab.data.materials.append(ho)
 sc.render.filepath=f'{out}/{i:02}-shell.png';bpy.ops.render.render(write_still=True)
 for ob in parts:ob.data.materials.clear();ob.data.materials.append(uvmat if ob in labels else ho)
 sc.view_settings.view_transform='Raw';sc.cycles.use_denoising=False;sc.cycles.samples=16
 sc.render.image_settings.color_depth='16';sc.render.filepath=f'{out}/{i:02}-uv.png';bpy.ops.render.render(write_still=True);sc.render.image_settings.color_depth='8'
 boards=[ob for ob in parts if ob.get('board')]
 if boards:
  # what a see-through shell shows behind its faces (the board and its contacts), colour + cover;
  # Slot lays it on only for clear plastics, so opaque ones stay solid front and back
  for ob in parts:
   ob.data.materials.clear()
   ob.data.materials.append(boardmat(ob['board']) if ob in boards else ho)
  sc.view_settings.view_transform='Standard'
  sc.render.filepath=f'{out}/{i:02}-board.png';bpy.ops.render.render(write_still=True)
  sc.view_settings.view_transform='Raw'
 if info.get('tint'):
  # where the tinted plastic shows (recoloured per game at run time): white, the rest held out
  for ob in parts:ob.data.materials.clear();ob.data.materials.append(tintmat if any(mm and mm.name.startswith('tint plastic') for mm in orig[ob]) else ho)
  sc.render.filepath=f'{out}/{i:02}-tint.png';bpy.ops.render.render(write_still=True)
json.dump({'cw':cw,'ch':ch,'frames':NF,'canvas':384,'texture':384,'turn_seconds':NF/30},open(f'{out}/info.json','w'))
