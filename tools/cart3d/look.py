# The cart3d look, shared by every system: studio light rig, and finishes upgraded on the
# legacy models (polished screw steel, a fine moulding grain on the plastic).
import bpy, math
from mathutils import Vector

# degrees the shelf looks down on each shelf face; 0 keeps a face square-on (thin cards, the
# disc, the marquee, the floppy, and the model-* dirs, which are framed to cart.rs's boxes)
TILT = {'n64': 12, 'md': 12, 's32x': 12, 'a2600': 10, 'a7800': 10, 'a5200': 10, 'coleco': 10,
        'gg': 8, 'nds': 6, 'vectrex': 8, 'lynx': 6,
        'intv': -40}  # Intellivision: its only label is on the 45-degree sloped end; turn that end to the camera

def rig(sc, strength=1.0):
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    w = sc.world; nt = w.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BACKGROUND', 'OUTPUT_WORLD'): nt.nodes.remove(n)
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.4; ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.025, 1)
    ramp.color_ramp.elements[1].position = 0.8; ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.35 * strength
    def sun(name, frm, e, angle):
        l = bpy.data.lights.new(name, 'SUN'); l.energy = e * strength; l.angle = math.radians(angle)
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o.rotation_euler = (-Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
    sun('key', (-0.55, 0.62, 0.78), 2.7, 12)     # upper-left front, as every Slot cart is lit
    sun('fill', (0.75, 0.15, 0.6), 0.55, 50)
    sun('top', (0.05, 1.0, -0.25), 1.6, 8)      # grazes the top from behind: a bright top edge
    sun('back', (0.3, 0.35, -0.85), 1.1, 30)    # lights the back for the turn's far side
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    return bg

def world_strength():
    return 0.35

def upgrade(sc):
    """Finishes on the legacy models: their 'screw steel' becomes bright polished plating."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        if m.name.startswith('screw steel'):
            b.inputs['Base Color'].default_value = (0.90, 0.90, 0.92, 1)
            b.inputs['Roughness'].default_value = 0.12
            b.inputs['Metallic'].default_value = 1.0
        elif m.name.startswith('gold contacts'):
            b.inputs['Roughness'].default_value = 0.18


def gb_plastic(plastic):
    """Hero / preview only: the Game Boy models carry Slot's drawn faces in a tintable grey
    (textures/<gb|gbc>_<front|back>_tint.png); this swaps in the same drawing in one plastic
    ('grey' DMG, 'black' dual-mode, 'clear' GBC-only, or a game's own, as assets/gb_cases.tsv
    names them; the colours of crates/slot-ui shell.rs)
    and colours the sides to match."""
    side = {'grey': (0x9a, 0x97, 0x8f), 'black': (0x33, 0x30, 0x31), 'clear': (0x7c, 0x7a, 0x8a),
            # the special plastics of assets/gb_cases.tsv (shell.rs gb_case_shell)
            'red': (0xc0, 0x28, 0x2c), 'blue': (0x2b, 0x3a, 0x88), 'yellow': (0xe9, 0xa8, 0x26),
            'gold': (0xb3, 0x8b, 0x3a), 'silver': (0xa9, 0xaa, 0xa7), 'crystal': (0x86, 0xb9, 0xbf),
            'kirby-pink': (0xec, 0x94, 0xb4), 'banana': (0xf0, 0xc4, 0x32), 'pink': (0xe9, 0x8f, 0xb0)}[plastic]
    lin = lambda c: (c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4
    for m in bpy.data.materials:
        if not (m.use_nodes and m.name.startswith('tint plastic')):
            continue
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        tex = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None)
        if tex is not None and tex.image is not None and '_tint.png' in tex.image.filepath:
            tex.image = bpy.data.images.load(tex.image.filepath.replace('_tint.png', '_%s.png' % plastic))
        else:
            b.inputs['Base Color'].default_value = (*[lin(c) for c in side], 1)
        b.inputs['Roughness'].default_value = 0.42 if plastic == 'grey' else 0.34


def gbc_smoke(sc, tone='light'):
    """Hero / preview only: typical GBC-only shells are smoky translucent plastic, not DMG grey.

    Asset shelf renders keep the opaque 'tint plastic' so Slot can still tint per game.
    """
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        if not (m.name.startswith('tint') or 'tint plastic' in m.name):
            continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b:
            continue
        # Light smoky-clear ABS, like the common clear GBC-only shells (Evan-Amos
        # Nintendo-Game-Boy-Color-Cartridge.jpg): the green PCB and gold fingers
        # read through the front. Dark "smoke black" is a valid variant, but the
        # iconic look — and the one that was reading as "a little off" — is this.
        # 'dark': the darker smoke of shell.rs GB_CLEAR_SHELL (#7c7a8a), the common NA GBC-only pak
        b.inputs['Base Color'].default_value = (0.20, 0.19, 0.25, 1) if tone == 'dark' else (0.55, 0.60, 0.63, 1)
        if 'Transmission Weight' in b.inputs:
            b.inputs['Transmission Weight'].default_value = 0.85
        elif 'Transmission' in b.inputs:
            b.inputs['Transmission'].default_value = 0.85
        if 'IOR' in b.inputs:
            b.inputs['IOR'].default_value = 1.49
        if 'Roughness' in b.inputs:
            b.inputs['Roughness'].default_value = 0.12
        if 'Coat Weight' in b.inputs:
            b.inputs['Coat Weight'].default_value = 0.55
        if 'Coat Roughness' in b.inputs:
            b.inputs['Coat Roughness'].default_value = 0.06
        if 'Alpha' in b.inputs:
            b.inputs['Alpha'].default_value = 0.55
        if hasattr(m, 'blend_method'):
            m.blend_method = 'HASHED'
