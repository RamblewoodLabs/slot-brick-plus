# Copy a rendered model into assets-src/carts/<sys>.blend with its sticker textures pointing at
# tools/cart3d/textures (relative), so the saved model opens from the repo:
#   blender -b <renders>/<sys>/model.blend -P tools/cart3d/save_src.py -- <repo> <sys>
import bpy, sys, os
repo, name = sys.argv[sys.argv.index('--') + 1:][:2]
for im in bpy.data.images:
    if im.filepath and not im.packed_file:
        im.filepath = '//../../tools/cart3d/textures/' + os.path.basename(im.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(repo, 'assets-src', 'carts', name + '.blend'), relative_remap=False, compress=True)
