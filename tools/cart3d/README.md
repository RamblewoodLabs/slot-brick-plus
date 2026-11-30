# cart3d: every cart shell from one Blender pipeline

Every shelf face and insert turn in `assets/carts/` is rendered here, in one look: studio light
rig, polished nickel screws, printed back stickers with generic wording (`textures/`, made by
`make_textures.py`), and a slight look down on deep carts (`look.py`).

    CART3D_PY=<python with Pillow, numpy, pypng> tools/cart3d/run.sh n64 md model-snes ...

For each system: `shelf.py` (Blender: shelf passes, `model.blend`), `post.py` (`shell.png`,
`mask.png`, `shade.png`, `meta.toml`, and `tint.png` for the `model-*` dirs), `turn.py`
(Blender: 64 turn frames) and `pack_turn.py` (`insert/`); `vectrex_light.py` for the Vectrex.
Renders go to `~/Shared-Space/cart3d/` unless `CART3D_RENDERS` / `CART3D_ANIM` say otherwise.

Models: `n64.py` is the N64 Game Pak (ConsoleMods measurements: 116 x 76.6 x 18.5 mm, label
54.5 x 62.5 mm; arched top, label well, grip lines, corner scoops, connector with 25 gold
fingers; back with two GameBit screws, the printed back label and the dust-cover notches). The
others are `legacy/carts.py`, `carts_classic.py` and `carts_backs.py` (fronts, then backs:
screws, stickers, moulded text, connector mouths).

Contact ends are modelled to be reachable: the PCB's gold fingers run flush to the bottom edge with
no plastic below them. The Game Boy family's back has a full-width stepped-down lower band (a
shallow ledge, 0.8-0.9 mm) with the cartridge edge window cut into the outline, as on a real cart;
the NES, Famicom and SNES slots are tall and wide enough for the board. SNES (US, PAL, Super
Famicom) GameBit screws sit on the FRONT bottom corners; the NES, GB, GBC, GBA and N64 screws are on
the back (checked against ConsoleMods and iFixit teardowns).

`gb_inside.py` (Blender) models what a see-through Game Boy / GBA pak shows inside, at the real size
behind the face Slot draws: the board with its traces, chips, battery and contacts, the screw boss,
the rails and the inside of the back shell; `inside_post.py` blurs it by depth and packs it into
`crates/slot-ui/assets/inside_<gb|gba>.png` (+ `_ribs.png`), which `cart.rs` lays behind the plastic:

    blender -b -P tools/cart3d/gb_inside.py -- gb <renders>/inside/gb 96
    $CART3D_PY tools/cart3d/inside_post.py <renders>/inside/gb crates/slot-ui/assets/inside_gb

`hero.py` renders 3/4 beauty shots (front and back) for previews. `save_src.py` copies a
rendered model to `assets-src/carts/<sys>.blend`, textures pointing back here.

Label art is never committed or saved in a .blend: the shelf and turn carry only the label's
map, light and cover; each game's own art is laid on at run time.

## Dimension specs and QA

Real-world measurements for every system live in `specs/<sys>.toml` (sources and
disagreements included). `specs/TOLERANCES.md` explains why the pass bar is
±0.5 mm on the outline, ±0.3 mm on the label, and under 1 % on aspect ratio.

    CART3D_PY=... blender -b -P tools/cart3d/qa_measure.py -- --all
    blender -b -P tools/cart3d/qa_measure.py -- model-gbc model-snes
