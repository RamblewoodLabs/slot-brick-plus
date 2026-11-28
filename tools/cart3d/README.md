# cart3d: full 3D cart models in bpy

`n64_cart.py` builds the Nintendo 64 Game Pak from measurements (ConsoleMods: shell
116 x 76.6 x 18.5 mm; label 54.5 x 62.5 mm, corners 4 mm top / 3 mm bottom, top edge on a
325 mm diameter arc). It has the arched top with rounded shoulders, the label well, vertical
grip lines framing the label, scoops at the lower front corners, the connector mouth with its
board and gold fingers, and on the back the screws and back sticker. It renders Slot's shelf
passes (seen 12 degrees from above), a 3/4 hero shot and, given label paths, turn poses for
previews.

    blender -b -P tools/cart3d/n64_cart.py -- /tmp/n64 160 [label.png ...]
    python3 tools/cart3d/n64_post.py /tmp/n64 assets/carts/n64 360

The second step writes `shell.png`, `mask.png`, `shade.png` and `meta.toml` in the format
in docs/cart-shells.md. The saved model is `assets-src/carts/n64_cart.blend`, with a blank
white label. Label art is never committed; turn previews load it at run time.
