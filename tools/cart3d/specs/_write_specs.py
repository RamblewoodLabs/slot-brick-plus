#!/usr/bin/env python3
"""Generate tools/cart3d/specs/<sys>.toml from the research table in this file."""
import os, textwrap
HERE = os.path.dirname(os.path.abspath(__file__))

# Convention: w = left-right, h = insert-axis (bottom to top), d = front-to-back thickness, mm.
# "model" is what info.json currently records. "spec" is the adopted real size.

def src(value, name, url, note=""):
    return dict(value=value, name=name, url=url, note=note)

CM_DIM = "https://consolemods.org/wiki/Dimensions_for_Game_Cartridges"
CM_LAB = "https://consolemods.org/wiki/Cart_Labels"
MMX = "https://minimax-converter.com/tools/create-game-cartridge-label/"
WP_GB = "https://en.wikipedia.org/wiki/Game_Boy_Game_Pak"
WP_SNES = "https://en.wikipedia.org/wiki/Super_Nintendo_Entertainment_System_Game_Pak"
WP_NES = "https://en.wikipedia.org/wiki/Nintendo_Entertainment_System"
IFIX_CART = "https://www.ifixit.com/Device/Nintendo_Game_Cartridge"
ARQADE_GBA = "https://gaming.stackexchange.com/questions/261086/what-are-the-game-boy-advance-gba-game-pak-rom-cartridge-physical-dimensions"
REDDIT = "https://www.reddit.com/r/gamecollecting/comments/23stkf/q_dimensions_for_game_cartridges/"
THEGAMER = "https://www.thegamer.com/all-cartridge-consoles-size-ranked/"
STONE = "https://stoneagegamer.com/super-everdrive-sd2snes-label.html"
SEGA_GG = "https://web.archive.org/web/20160817054627/http://sega.jp/fb/segahard/gg/cartridge.html"
DS_SPEC = "https://en.wikipedia.org/wiki/Nintendo_DS"
ATARIAGE_LYNX = "https://forums.atariage.com/topic/240309-what-are-the-measurements-of-the-cartridges-for-the-lynx/"

SYSTEMS = {}

def add(key, **kw):
    SYSTEMS[key] = kw

add("model-gb",
    name="Game Boy",
    kind="cart",
    model=dict(w=57.0, h=65.0, d=7.7, label_w=42.61, label_h=37.52),
    spec=dict(w=57.0, h=65.5, d=7.8, label_w=42.0, label_h=37.0, label_r=1.5),
    shell_sources=[
        src("57 x 65.5 x 7.5", "Wikipedia Game Boy Game Pak", WP_GB, "Original: 65.5 mm high x 57 mm wide x 7.5 mm thick"),
        src("57 x 65 x 7.8", "ConsoleMods Dimensions (Black Majic)", CM_DIM, "Listed 65 H x 57 W x 7.8 D"),
        src("57 x 65.5 x 9", "iFixit Nintendo Game Cartridge", IFIX_CART, "Gives 9 mm for original carts; likely conflated with GBC thickness"),
        src("56 x 65 x 8", "Wikipedia ROM cartridge (Pokemon Silver photo caption)", "https://en.wikipedia.org/wiki/ROM_cartridge", "2.2 x 2.56 x 0.32 in"),
        src("57 x 65.5 x 7.5", "TheGamer cartridge size ranking", THEGAMER),
    ],
    label_sources=[
        src("42 x 37, r=1.5", "ConsoleMods Cart Labels", CM_LAB),
        src("42 x 37, r=1.5", "Minimax label maker (from ConsoleMods)", MMX),
    ],
    features=textwrap.dedent("""\
        top = "notched upper-right lockout corner (original Game Boy power-switch tab)"
        plastic = "opaque grey (special colors exist: gold Zelda, etc.)"
        screw = {count=1, type="3.8 mm GameBit", face="back", finish="polished nickel/steel"}
        contacts = {pins=32, location="bottom edge, flush, single-sided"}
        ridges = "five horizontal grip ridges each side of the top, following the notch"
        back = "full-width stepped-down band ~9 mm, shallow ~0.9 mm ledge, screw on a round boss above it"
    """),
    disagree="Thickness is the open question: 7.5 (Wikipedia, TheGamer), 7.8 (ConsoleMods caliper), 8 (ROM-cartridge caption), 9 (iFixit, almost certainly a GBC figure reused). Adopt 7.8 mm (caliper). Height 65 vs 65.5: adopt 65.5. Width is 57 mm in every source except one 56 mm photo caption.",
    notes="Class A/B (notched) Game Pak. Dual-mode GBC-enhanced games use this notched opaque shell, not the clear GBC-only shell.",
)

add("model-gbc",
    name="Game Boy Color",
    kind="cart",
    model=dict(w=57.0, h=65.0, d=7.7, label_w=42.61, label_h=37.52),
    spec=dict(w=57.0, h=65.5, d=9.0, label_w=42.0, label_h=37.0, label_r=1.5),
    shell_sources=[
        src("57 x 65.5 x 9", "Wikipedia Game Boy Game Pak", WP_GB, "Color: 65.5 x 57 x 9 mm; no lockout notch"),
        src("57 x 65.5 x 9", "ConsoleMods Dimensions (Reddit gsx115)", CM_DIM, "Transparent/colored shell; no ridge in the upper corner"),
        src("57 x 65.5 x 9", "TheGamer cartridge size ranking", THEGAMER),
    ],
    label_sources=[
        src("42 x 37, r=1.5", "ConsoleMods Cart Labels", CM_LAB, "Same label as Game Boy"),
        src("42 x 37, r=1.5", "Minimax label maker", MMX),
    ],
    features=textwrap.dedent("""\
        top = "fully rounded top; NO original-Game-Boy lockout notch (physically blocks the DMG power switch)"
        plastic = "typically translucent (smoke, clear, or colored clear). Dual-mode Class B carts are opaque black and use the notched DMG shell, not this one."
        screw = {count=1, type="3.8 mm GameBit", face="back", finish="polished nickel/steel"}
        contacts = {pins=32, location="bottom edge, flush, single-sided"}
        ridges = "five horizontal grip ridges each side, running into the rounded top"
        back = "same stepped lower band and screw-boss layout as the DMG cart"
        lettering = "moulded GAME BOY COLOR on the front under the top arch, no Nintendo oval"
    """),
    disagree="Sources agree on 57 x 65.5 x 9 and the missing notch. The current model shares the DMG's 7.7 mm thickness (1.3 mm too thin) and 65.0 mm height, and the hero previews use the same opaque grey tint plastic as the DMG, so a GBC cart reads as a slightly rounded grey DMG.",
    notes="This is the GBC-only (Class C) clear/colored shell. Primary visual fix: thickness 9 mm, rounded top already present, default preview plastic should look smoky/translucent, label 42 x 37 mm.",
)

add("model-gba",
    name="Game Boy Advance",
    kind="cart",
    model=dict(w=57.5, h=35.0, d=8.0, label_w=42.55, label_h=21.99),
    spec=dict(w=57.0, h=35.0, d=8.0, shoulder_w=60.0, label_w=43.0, label_h=22.0, label_r=1.0),
    shell_sources=[
        src("57 x 35 x 8 ±0.5, shoulders jut 2–2.5 mm", "Arqade / tape measurement with diagram (2016)", ARQADE_GBA, "Body ~57 mm; top finger-grip jut 2–2.5 mm each side, so overall width ~61–62 mm or ~60 mm depending how the shoulders are measured"),
        src("60 x 35 x 9", "ConsoleMods Dimensions (gsx115)", CM_DIM, "Likely overall width including shoulders"),
        src("57 x 35 x 7.5 (Advance); also 57–60 x 35 x 6–9", "Wikipedia Game Boy Game Pak", WP_GB, "Bottom keeps 57 mm to fit the slot; top is wider to block older Game Boys"),
        src("~57 x 35 x 8", "TheGamer (listed 35 x 60 x 9, axes swapped)", THEGAMER),
    ],
    label_sources=[
        src("43 x 22, r=1, confirmed", "ConsoleMods Cart Labels", CM_LAB),
        src("43 x 22, r=1, confirmed", "Minimax label maker", MMX),
    ],
    features=textwrap.dedent("""\
        shoulders = "wider top 'wings' so the cart cannot fully insert into a DMG/GBC"
        grip = "crescent finger scoop on the top edge"
        screw = {count=1, type="Y0 / tri-wing (tri-point)", face="back", finish="polished"}
        contacts = {pins=32, location="bottom edge, flush"}
        plastic = "opaque grey; special colors exist"
        lettering = "moulded GAME BOY ADVANCE in the crescent"
    """),
    disagree="Overall width 57 vs 60 vs 61: adopt body 57 mm at the contacts and 60 mm across the shoulders (ConsoleMods / Wikipedia). Thickness 7.5–9: adopt 8 mm (Arqade ±0.5, midpoint). Current model 57.5 x 35 x 8, label 42.55 x 21.99 (0.45 mm narrow, 0.01 mm short).",
    notes="Tri-wing on the back, not GameBit.",
)

add("model-nes",
    name="NES",
    kind="cart",
    model=dict(w=120.6, h=133.0, d=17.5, label_w=57.59, label_h=88.97),
    spec=dict(w=120.0, h=133.0, d=17.5, label_w=55.0, label_h=90.0, label_fold=7.0, label_r=1.0),
    shell_sources=[
        src("120 x 133 x 20", "Wikipedia / iFixit (5.25 x 4.75 x 0.75 in)", WP_NES, "iFixit and NES article: 13.3 cm tall, 12 cm wide, 2 cm thick"),
        src("120 x 134 x 17", "ConsoleMods Dimensions (Black Majic)", CM_DIM),
    ],
    label_sources=[
        src("55 x 97, 7 mm top fold, r=1", "ConsoleMods Cart Labels", CM_LAB, "Face above the fold is 55 x 90"),
        src("same; Minimax", MMX, MMX),
    ],
    features=textwrap.dedent("""\
        plastic = "standard opaque grey (gold Zelda exceptions)"
        screws = {count="3 (post-1987) or 5 (early, slotted)", type="3.8 mm GameBit (later) or slotted (early 5-screw)", face="back"}
        contacts = {pins=72, location="bottom, recessed in a mouth"}
        ribs = "raised ridges on the front lower half"
    """),
    disagree="Thickness 17 (ConsoleMods) vs 20 (Wikipedia/iFixit 0.75 in). 0.75 in is 19.05 mm. Adopt 17.5 as a mid value close to the current model and the caliper figure, and record 19–20 as the inch conversion used by secondary sources. Height 133 vs 134: adopt 133 (5.25 in = 133.35). Current width 120.6 is 0.6 mm over.",
    notes="US/PAL Game Pak. Label height in the model is the visible face, not including the 7 mm fold over the top.",
)

add("model-famicom",
    name="Famicom",
    kind="cart",
    model=dict(w=108.0, h=70.6, d=17.0, label_w=92.9, label_h=48.0),
    spec=dict(w=108.0, h=70.6, d=17.0, label_w=92.9, label_h=48.0),
    shell_sources=[
        src("108 x 71 x 17", "ConsoleMods Dimensions", CM_DIM, "Listed 108 H? or W, 71 the other; 17 thick. Matches our landscape 108 x 70.6 x 17 closely"),
        src("135 x 76 (5.3 x 3 in)", "Wikipedia NES article (2010 archive)", "https://en.wikipedia.org/wiki/Nintendo_Entertainment_System", "Famicom carts '3 in (7.6 cm) in length, 5.3 in (13.5 cm) in width' — much larger; possibly a misremembered measurement or including a box/dust cover. Not used."),
    ],
    label_sources=[
        src("no confirmed published face size found", "—", "", "Current model 92.9 x 48 kept as working figure until a caliper source is found"),
    ],
    features=textwrap.dedent("""\
        plastic = "colored; many official colors"
        contacts = {pins=60, location="bottom mouth"}
        shape = "landscape, shorter than the NES Game Pak, no NES-style wings"
    """),
    disagree="Wikipedia's 135 x 76 mm conflicts hard with ConsoleMods 108 x 71 and with the model (and with how a Famicom cart looks next to a NES cart). Adopt ConsoleMods + the existing model. Flag Wikipedia as unverified / likely wrong.",
    notes="Could not independently caliper. Visual scale vs NES in period photos supports the smaller ConsoleMods figure.",
)

add("model-snes",
    name="Super Nintendo (US)",
    kind="cart",
    model=dict(w=120.0, h=78.5, d=20.0, label_w=72.15, label_h=33.1),
    spec=dict(w=135.85, h=87.7, d=20.0, label_w=82.5, label_h=37.0, label_fold=7.0, label_r=3.0),
    shell_sources=[
        src("135.85 x 87.7 x 19.7", "ConsoleMods Dimensions (Black Majic, caliper)", CM_DIM, "Width includes the grooved wings"),
        src("136 x 88 x 20 (5.35 x 3.45 x 0.78 in)", "Wikipedia Super NES Game Pak", WP_SNES, "NTSC"),
    ],
    label_sources=[
        src("82.5 x 44, 7 mm top fold, r=3, confirmed", "ConsoleMods Cart Labels / Minimax", MMX, "Visible face is 82.5 x 37"),
        src("83.236 x 44.018, fold 6.35, r=3.175", "Stone Age Gamer SD2SNES NA template", STONE, "Aftermarket template, ~0.7 mm wider"),
    ],
    features=textwrap.dedent("""\
        screws = {count=2, type="3.8 mm GameBit", face="front", position="bottom left and right corners, beside the finger recess", finish="polished"}
        contacts = {pins=62, location="bottom, recessed mouth, double-sided"}
        ridges = "horizontal grip grooves on the side wings; finger recess below the label"
        plastic = "opaque grey"
        back = "no screws; printed IMPORTANT sticker, moulded Nintendo / MADE IN JAPAN"
    """),
    disagree="Shell sources agree within 0.3 mm (135.85–136 W, 87.7–88 H, 19.7–20 D). The current model is 120 x 78.5 x 20 — uniformly ~12% too small in W and H, so the cart looks too thick for its face and the label (72.15 x 33.1) is similarly short of 82.5 x 37. Adopt 135.85 x 87.7 x 20 and a face label 82.5 x 37.",
    notes="US Game Pak only. Screws are on the FRONT (see iFixit and Evan-Amos). PAL/SFC is model-snes-pal.",
)

add("model-snes-pal",
    name="Super Famicom / PAL SNES",
    kind="cart",
    model=dict(w=110.0, h=78.5, d=20.0, label_w=90.65, label_h=31.0),
    spec=dict(w=130.0, h=86.0, d=20.0, label_w=104.0, label_h=36.0, label_r=3.8),
    shell_sources=[
        src("130 x 86 x 20 (5 x 3.39 x 0.79 in)", "Wikipedia Super NES Game Pak", WP_SNES, "PAL/JP"),
    ],
    label_sources=[
        src("104 x 36, r=3.8 (3.8w x 4h)", "ConsoleMods Cart Labels / Minimax", MMX),
        src("104.394 mm wide, r=3.175", "Stone Age Gamer JP/EU template", STONE),
    ],
    features=textwrap.dedent("""\
        screws = {count=2, type="3.8 mm GameBit", face="front", position="bottom corners", finish="polished"}
        shape = "rounder, no US-style grooved wings; label well across the top; grip lines and finger recess below"
        contacts = {pins=62, location="bottom mouth, double-sided"}
        plastic = "opaque grey (colored specials exist in Japan)"
    """),
    disagree="No ConsoleMods caliper row was quoted for PAL. Wikipedia 130 x 86 x 20 is the adopted shell. Current model 110 x 78.5 x 20 is ~15% small in W and ~9% in H; label 90.65 x 31 vs 104 x 36. Same class of error as the US cart.",
    notes="Same front-screw layout as the US cart.",
)

add("n64",
    name="Nintendo 64",
    kind="cart",
    model=dict(w=116.0, h=76.6, d=18.5, label_w=54.5, label_h=62.5),
    spec=dict(w=116.0, h=76.6, d=18.5, label_w=54.5, label_h=62.5, label_r_top=4.0, label_r_bot=3.0),
    shell_sources=[
        src("116 x 76.6 x 18.5", "ConsoleMods Dimensions (gsx115)", CM_DIM),
    ],
    label_sources=[
        src("54.5 x 62.5, r 4 top / 3 bottom, arched top", "ConsoleMods Cart Labels", CM_LAB),
        src("same", "Minimax", MMX),
    ],
    features=textwrap.dedent("""\
        screws = {count=2, type="3.8 mm GameBit", face="back", position="deep wells"}
        contacts = {pins=25, location="bottom mouth"}
        shape = "arched top, vertical grip lines, lower corner scoops"
        plastic = "opaque grey (colored specials exist: gold, smoke, etc.)"
    """),
    disagree="No material disagreement. The model was built from these ConsoleMods figures.",
    notes="Best-sourced shell in the set.",
)

add("md",
    name="Sega Genesis / Mega Drive (Western)",
    kind="cart",
    model=dict(w=108.0, h=72.5, d=17.0, label_w=75.2, label_h=61.8),
    spec=dict(w=109.0, h=70.0, d=17.0, label_w=74.0, label_h=60.0, label_fold=7.0, label_r=2.0),
    shell_sources=[
        src("109 x 70 x 17 (footprint widens 95 → 108, 67 tall in one note)", "ConsoleMods Dimensions (NagaTen)", CM_DIM, "PAL and US Genesis share the mold; JP is a smaller 93 x 67 x 17 rectangle"),
    ],
    label_sources=[
        src("74 x 67, 7 mm fold, r=2, confirmed", "ConsoleMods / Minimax", MMX, "Face 74 x 60"),
    ],
    features=textwrap.dedent("""\
        plastic = "opaque black (EA and some third parties used different taller/wider shells)"
        contacts = {location="bottom mouth"}
        shape = "sides rounded, top flat; no JP lockout indentation"
    """),
    disagree="NagaTen describes both 109 x 70 and a 108-wide rounded footprint 67 tall. Current model 108 x 72.5 x 17 is 2.5 mm taller than 70 and 1 mm narrower than 109. Label face 75.2 x 61.8 vs 74 x 60 (about 1–2 mm). Adopt 109 x 70 x 17 and label face 74 x 60. EA/Acclaim shells are out of scope.",
    notes="Western (US/PAL) shell only, not the Japanese Mega Drive cart.",
)

add("s32x",
    name="Sega 32X",
    kind="cart",
    model=dict(w=108.0, h=72.5, d=17.0, label_w=75.2, label_h=61.8),
    spec=dict(w=109.0, h=70.0, d=17.0, label_w=75.0, label_h=43.0, label_r_top=3.0, label_r_bot=6.0),
    shell_sources=[
        src("same mold family as the Western Genesis cart", "ConsoleMods / visual comparison", CM_DIM, "32X carts sit in the 32X adapter; the shell is a Genesis-sized cart with a different label well"),
    ],
    label_sources=[
        src("75 x 43, corners 3 / 6, confirmed", "ConsoleMods / Minimax", MMX),
    ],
    features=textwrap.dedent("""\
        plastic = "opaque black"
        label = "shorter, wider-radius well than a Genesis cart"
    """),
    disagree="Shell adopted as the Western Genesis size (109 x 70 x 17). The current model reuses the Genesis label 75.2 x 61.8, which is 19 mm taller than the confirmed 32X label 75 x 43 — a clear miss.",
    notes="Fix the label well first; shell size tracks md.",
)

add("sms",
    name="Sega Master System (Western card)",
    kind="cart",
    model=dict(w=54.0, h=85.5, d=2.0, label_w=48.0, label_h=52.4),
    spec=dict(w=54.0, h=85.5, d=2.0, label_w=48.0, label_h=52.4),
    shell_sources=[
        src("thin credit-card style 'Sega Card' / Western My Card equivalent ~54 x 85 x 2", "current model; no caliper table found for the thin card", "", "Japanese/European Mega Cartridge cases are much larger; Minimax 80.5 x 77 is a label for that boxed cartridge, not this card"),
    ],
    label_sources=[
        src("80.5 x 77 front / 80.5 x 25 back (hand, boxed cartridge)", "Minimax", MMX, "Does not apply to the thin card Slot models"),
        src("48 x 52.4", "current model, unverified by an outside caliper source", ""),
    ],
    features=textwrap.dedent("""\
        shape = "thin card, gold contacts along one short edge"
        plastic = "typically black or dark, label occupies most of the face"
    """),
    disagree="Slot models the Western thin card, not the Japanese Sega Mega Cartridge. Outside caliper figures for the thin card were not found; keep 54 x 85.5 x 2 and flag label size as unverified.",
    notes="Do not 'fix' this to 80.5 x 77 — that is a different SKU.",
)

add("gg",
    name="Game Gear",
    kind="cart",
    model=dict(w=66.0, h=68.0, d=10.0, label_w=58.0, label_h=44.5),
    spec=dict(w=66.0, h=68.0, d=10.0, label_w=58.0, label_h=44.5),
    shell_sources=[
        src("66 x 68 x 10", "ConsoleMods Dimensions (gsx115)", CM_DIM),
        src("about 7 cm square, 8 mm thick", "Sega Hardware Encyclopedia (Game Gear cartridge page, archived)", SEGA_GG, "Official Sega copy: 約7cm四方、厚さ8mm — rounded marketing figures"),
    ],
    label_sources=[
        src("no published size (Minimax explicitly skips Game Gear)", MMX, MMX),
        src("58 x 44.5", "current model, unverified", ""),
    ],
    features=textwrap.dedent("""\
        plastic = "opaque black (colored specials exist)"
        shape = "nearly square, slightly taller than wide"
    """),
    disagree="Official 8 mm vs ConsoleMods 10 mm thickness. Adopt the caliper 10 mm (and the current model). 7 cm square is a rounded official figure consistent with 66–68 mm.",
    notes="Label size needs a caliper confirmation.",
)

add("model-ps1",
    name="PlayStation",
    kind="disc",
    model=dict(w=120.0, h=120.0, d=1.2, label_w=118.6, label_h=118.6),
    spec=dict(w=120.0, h=120.0, d=1.2, label_w=118.0, label_h=118.0, hub=15.0),
    shell_sources=[
        src("120 mm diameter, 1.2 mm thick, 15 mm center hole", "IEC 60908 / Red Book Compact Disc", "https://en.wikipedia.org/wiki/Compact_disc", "PS1 uses standard CD-ROM"),
    ],
    label_sources=[
        src("printable face is the disc minus the hub and stacking ring; model 118.6 is a close working figure", "", ""),
    ],
    features=textwrap.dedent("""\
        kind = "compact disc, not a cartridge"
        plastic = "clear polycarbonate with printed art and a silver/gold reflective layer"
    """),
    disagree="None on the shell. Label 118.6 vs a 118 working face is within 0.6 mm and under the ratio budget.",
    notes="Standard CD.",
)

add("psp",
    name="PlayStation Portable (UMD)",
    kind="umd",
    model=dict(w=65.0, h=64.0, d=4.2, label_w=58.0, label_h=58.0),
    spec=dict(w=64.0, h=64.0, d=4.0, label_w=58.0, label_h=58.0),
    shell_sources=[
        src("64 mm diameter disc in a ~64 x 4 mm caddy; common listings 65 x 64 x 4", "UMD (Universal Media Disc) references / current model", "https://en.wikipedia.org/wiki/Universal_Media_Disc", "The optical disc itself is 64 mm; the caddy is a slightly larger rectangle with a rounded disc window"),
    ],
    label_sources=[
        src("58 x 58 working face (disc art in the window)", "current model", ""),
    ],
    features=textwrap.dedent("""\
        window = "circular disc window on the back / underside, aluminium-looking disc visible"
        shape = "rectangular caddy with a large rounded disc, ~4 mm thick"
    """),
    disagree="Model 65 x 64 x 4.2 vs a 64 mm disc in a 4 mm caddy. Adopt 64 x 64 x 4 for the disc/caddy body; 1 mm / 0.2 mm residuals to confirm against a photo overlay.",
    notes="The important visual is the back disc window, already present.",
)

add("nds",
    name="Nintendo DS",
    kind="cart",
    model=dict(w=35.0, h=33.0, d=3.8, label_w=32.6, label_h=28.2),
    spec=dict(w=35.0, h=33.0, d=3.8, label_w=32.6, label_h=28.2),
    shell_sources=[
        src("33.0 x 35.0 x 3.8", "Nintendo DS media specifications (widely cited, e.g. Wikipedia / console repair guides)", DS_SPEC, "Cards are 33.0 mm × 35.0 mm × 3.8 mm. Our W=35, H=33 matches: the 35 mm side is left-right as inserted."),
    ],
    label_sources=[
        src("no published standard (Minimax skips DS)", MMX, MMX),
        src("32.6 x 28.2", "current model, unverified", ""),
    ],
    features=textwrap.dedent("""\
        plastic = "typically dark grey / black, printed face, no external screws (ultrasonic weld)"
        contacts = {location="short edge, gold, recessed slightly"}
    """),
    disagree="None on the shell. Label unverified.",
    notes="Shell matches the official figure exactly.",
)

add("a2600",
    name="Atari 2600",
    kind="cart",
    model=dict(w=82.0, h=98.0, d=20.0, label_w=69.85, label_h=85.73),
    spec=dict(w=82.0, h=98.0, d=20.0, label_w=69.85, label_h=85.73, label_r=2.0),
    shell_sources=[
        src("82 x 98 x 20", "ConsoleMods Dimensions (Black Majic)", CM_DIM, "Width 82, height 98, thickness 20"),
        src("87 x 81 x 19 (with 7800 and ColecoVision)", "Reddit r/gamecollecting gsx115 / humanman42 (2014)", REDDIT, "Conflicts with ConsoleMods and with the well-known tall 2600 shape; possibly axis-swapped or a different measurement convention"),
    ],
    label_sources=[
        src("69.85 x 85.73 front, 69.85 x 14.29 end, r=2", "AtariAge label spec via Minimax", MMX),
    ],
    features=textwrap.dedent("""\
        plastic = "black (later brown/grey variants, plus many third-party colors)"
        screw = {count=1, type="3.8 mm GameBit-like / line-head on many later carts, or a single screw under the label on some revisions", face="front under the label or back, varies by year"}
        contacts = {location="bottom edge"}
        end_label = "narrow end sticker 69.85 x 14.29"
    """),
    disagree="82 x 98 x 20 (ConsoleMods, and the current model) vs 87 x 81 x 19 (2014 Reddit, also applied to 7800/Coleco as a group). The 2600 cart is visibly taller than it is wide; 98 H x 82 W is the one that matches that. Adopt ConsoleMods. Label matches AtariAge exactly.",
    notes="End label is part of a complete 2600, not currently a separate model feature to qa.",
)

add("a7800",
    name="Atari 7800",
    kind="cart",
    model=dict(w=82.0, h=98.0, d=20.0, label_w=69.85, label_h=85.73),
    spec=dict(w=82.0, h=98.0, d=20.0, label_w=69.85, label_h=85.73, label_r=2.0),
    shell_sources=[
        src("same shell family as the 2600 (required for 2600 compatibility)", "general hardware history", "https://mathpirate.net/log/2009/09/26/electric-curiosities-the-lost-art-of-cartridge-design/", "7800 carts use a size and shape identical to the 2600"),
        src("81 x 87 x 19", "ConsoleMods Dimensions (gsx115)", CM_DIM, "Inconsistent with the same wiki's 2600 row of 82 x 98 x 20"),
        src("87 x 81 x 19", "Reddit 2014", REDDIT),
    ],
    label_sources=[
        src("69.85 x 85.73 front, same as 2600", "AtariAge / Minimax", MMX),
    ],
    features=textwrap.dedent("""\
        plastic = "typically black, silver-bordered labels"
        shape = "same envelope as the 2600"
    """),
    disagree="Because 7800 must fit the same slot family and is described as the same size as the 2600, adopt 82 x 98 x 20 and the AtariAge label, and treat the 81 x 87 wiki row as a likely mix-up with ColecoVision/7800 group measurements.",
    notes="Model already matches this adoption.",
)

add("a5200",
    name="Atari 5200",
    kind="cart",
    model=dict(w=112.0, h=103.0, d=22.0, label_w=70.4, label_h=59.1),
    spec=dict(w=104.0, h=112.0, d=20.0, label_w=85.73, label_h=69.85, label_r=2.0),
    shell_sources=[
        src("104 W x 112 H x 20", "ConsoleMods Dimensions (gsx115)", CM_DIM, "Listed height 112, width 104, thickness 20"),
        src("112 x 104 x 20", "Reddit 2014 (same author family)", REDDIT, "Axes may be swapped in one of the two tables"),
    ],
    label_sources=[
        src("85.73 x 69.85, r=2 (landscape)", "AtariAge / Minimax", MMX),
    ],
    features=textwrap.dedent("""\
        plastic = "black, typically silver labels"
        shape = "largest Atari cart; described as '2600-tall, SNES-ish-wide'"
    """),
    disagree="Current model 112 x 103 x 22 with a 70.4 x 59.1 label is well short of the AtariAge label 85.73 x 69.85 (about 15 x 11 mm). Shell: adopt 104 x 112 x 20 or 112 x 104 x 20 after a photo overlay decides which axis is which. The label is landscape and large, so the wider face should be the left-right of the label. Likely the model has W/H close but the label well is too small, and thickness is 2 mm high.",
    notes="Priority fix: label well. Confirm W/H against an Evan-Amos or similar photo in the visual pass.",
)

add("a800",
    name="Atari 8-bit (5.25-inch disk, as modelled)",
    kind="disk",
    model=dict(w=133.35, h=133.35, d=1.6, label_w=110.0, label_h=36.0),
    spec=dict(w=133.35, h=133.35, d=1.6, label_w=110.0, label_h=36.0),
    shell_sources=[
        src("133.35 mm (5.25 in) square, ~1.6 mm jacket", "5.25-inch floppy disk standard", "https://en.wikipedia.org/wiki/Floppy_disk", "Slot models the disk, not the 8-bit cartridge"),
        src("77 x 68 x 21 (the Atari 8-bit cartridge, not modelled)", "Reddit 2014 / ConsoleMods-style tables", REDDIT, "Recorded so this is not 'fixed' into a cart by mistake"),
    ],
    label_sources=[
        src("110 x 36 working jacket label", "current model, typical 5.25 in disk label is a wide rectangle", ""),
    ],
    features=textwrap.dedent("""\
        kind = "5.25-inch floppy jacket, not a ROM cartridge"
    """),
    disagree="A real Atari 8-bit *cartridge* is ~77 x 68 x 21. Slot's a800 shell is the floppy, which is a deliberate product choice. QA the disk.",
    notes="Unverified jacket-label size; 5.25 in envelope is standard.",
)

add("coleco",
    name="ColecoVision",
    kind="cart",
    model=dict(w=89.0, h=103.0, d=18.0, label_w=81.8, label_h=86.4),
    spec=dict(w=81.0, h=87.0, d=19.0, label_w=81.8, label_h=86.4),
    shell_sources=[
        src("81 x 87 x 19", "ConsoleMods Dimensions (gsx115)", CM_DIM),
        src("87 x 81 x 19, grouped with 2600/7800", "Reddit 2014", REDDIT, "Coleco used a 2600-like shell with bevels and back overlay slots so it would not seat in an Atari"),
    ],
    label_sources=[
        src("no AtariAge-style published size found; current 81.8 x 86.4 is nearly the whole face", "", ""),
    ],
    features=textwrap.dedent("""\
        plastic = "black"
        shape = "2600-like, but beveled / ridged at the top and a reversed label so it reads when inserted; controller-overlay slots on the back"
    """),
    disagree="Current model 89 x 103 x 18 is close to our 2600 (82 x 98 x 20) and ~16 mm taller than ConsoleMods 87. If Coleco is a slightly taller 2600-like shell, 89 x 103 may be right; if it is the 87 x 81 Reddit group, the model is too tall. Adopt ConsoleMods 81 x 87 x 19 as the target and confirm with a photo overlay before a large reshape.",
    notes="Visual pass must decide this one. Label size unverified.",
)

add("intv",
    name="Intellivision",
    kind="cart",
    model=dict(w=68.0, h=88.0, d=16.0, label_w=60.0, label_h=14.0),
    spec=dict(w=68.0, h=88.0, d=16.0, label_w=60.0, label_h=14.0),
    shell_sources=[
        src("68 x 88 x 16", "ConsoleMods Dimensions (Black Majic)", CM_DIM),
        src("68 x 88 x 16 (updated); earlier 20 mm thick", "Reddit 2014 / later update", REDDIT, "One comment had 20 mm; a later update gives 16 mm, matching ConsoleMods"),
    ],
    label_sources=[
        src("title on the sloped end, ~60 x 14 in the model", "visual / current model", "", "Intellivision typically has a text-only end label, not a large face label"),
    ],
    features=textwrap.dedent("""\
        shape = "pointed / sloped label end, body narrower than a 2600"
        plastic = "typically black, sometimes brown"
        contacts = {location="the opposite end from the slope; the mouth must not sit on the label end"}
    """),
    disagree="Thickness 16 vs an early 20 mm report; adopt 16. Shell matches the model exactly.",
    notes="Already corrected so the connector is not on the label end.",
)

add("lynx",
    name="Atari Lynx",
    kind="cart",
    model=dict(w=58.0, h=61.0, d=2.4, label_w=55.0, label_h=50.5),
    spec=dict(w=58.0, h=61.0, d=2.4, label_w=55.0, label_h=50.5),
    shell_sources=[
        src("58 x 61 x 2.4 / 16", "ConsoleMods Dimensions (karri, AtariAge)", CM_DIM, "2.4 mm is the card; 16 mm may be a holder or a mis-entry. AtariAge thread is the cited confirmation."),
        src("AtariAge thread on Lynx cart measurements", ATARIAGE_LYNX, ATARIAGE_LYNX),
    ],
    label_sources=[
        src("no published size (Minimax skips Lynx)", MMX, MMX),
        src("55 x 50.5", "current model, unverified", ""),
    ],
    features=textwrap.dedent("""\
        shape = "very flat card, curved lip at the top to pull it out; contacts under the label edge"
        plastic = "typically black / dark"
    """),
    disagree="Adopt 58 x 61 x 2.4 (the card). 16 mm in the wiki is noted but not used.",
    notes="Label unverified. Shell matches.",
)

add("pce",
    name="PC Engine / TurboGrafx-16 (HuCard)",
    kind="card",
    model=dict(w=53.0, h=84.0, d=2.0, label_w=47.2, label_h=61.8),
    spec=dict(w=53.0, h=84.0, d=2.0, label_w=47.2, label_h=61.8),
    shell_sources=[
        src("thin HuCard ~53 x 84 x 2", "current model; commonly cited credit-card-like HuCard", "https://en.wikipedia.org/wiki/HuCard", "No official mm table was found in this pass; the modelled size matches the well-known thin card"),
    ],
    label_sources=[
        src("47.2 x 61.8", "current model, unverified", ""),
    ],
    features=textwrap.dedent("""\
        shape = "thin card, contacts on a short edge"
        plastic = "typically white / light (TurboGrafx US is often black or dark)"
    """),
    disagree="No independent caliper source in this pass. Keep 53 x 84 x 2 and flag for photo overlay.",
    notes="US TurboGrafx HuCards are the same envelope, often darker plastic.",
)

add("vectrex",
    name="Vectrex (console, as modelled)",
    kind="console",
    model=dict(w=240.0, h=360.0, d=160.0, label_w=190.0, label_h=214.0),
    spec=dict(w=240.0, h=360.0, d=160.0, label_w=190.0, label_h=214.0),
    shell_sources=[
        src("Slot models the Vectrex console, not the game cart", "product choice", "", "A real Vectrex cartridge is listed on ConsoleMods as 74.5 W? x 71.5 x 22.8 (GCE/MB Vectrex row, 71.5 x 74.5 x 22.8). Do not QA the console against the cart figure."),
    ],
    label_sources=[
        src("190 x 214 screen/bezel art area in the model", "current model", ""),
    ],
    features=textwrap.dedent("""\
        kind = "vector monitor cabinet as the Slot 'shell'"
    """),
    disagree="The cart (71.5 x 74.5 x 22.8, ConsoleMods) is a different object. QA the console dimensions as a stylized model; they are design figures, not a single official caliper set (real Vectrex cabinets vary slightly by revision).",
    notes="Could not independently verify 240 x 360 x 160 against a particular cabinet revision.",
)

add("arcade",
    name="Arcade (marquee)",
    kind="marquee",
    model=dict(w=260.0, h=80.0, d=14.0, label_w=251.6, label_h=71.6),
    spec=dict(w=260.0, h=80.0, d=14.0, label_w=251.6, label_h=71.6),
    shell_sources=[
        src("stylized slot-cabinet marquee, not a single historical cabinet", "Slot design", "", "Real arcade marquees vary widely; there is no one mm standard"),
    ],
    label_sources=[
        src("251.6 x 71.6, almost the full face", "current model", ""),
    ],
    features=textwrap.dedent("""\
        kind = "lit marquee, not a ROM cartridge"
    """),
    disagree="Not applicable. Treat as a design size and keep it stable.",
    notes="No real-world caliper target.",
)

def toml_escape(s):
    return s.replace("\\", "\\\\").replace('"""', '\\"""')

def write_one(key, d):
    sp, md = d["spec"], d["model"]
    def mm(row, k):
        return row.get(k)
    lines = []
    lines.append(f"# Spec for {d['name']} ({key}). All sizes in millimetres.")
    lines.append(f"# w = left-right, h = bottom-to-top (insert axis), d = front-to-back thickness.")
    lines.append(f'system = "{key}"')
    lines.append(f'name = "{d["name"]}"')
    lines.append(f'kind = "{d["kind"]}"')
    lines.append("")
    lines.append("[shell]")
    lines.append(f"w_mm = {sp['w']}")
    lines.append(f"h_mm = {sp['h']}")
    lines.append(f"d_mm = {sp['d']}")
    if "shoulder_w" in sp:
        lines.append(f"shoulder_w_mm = {sp['shoulder_w']}")
    lines.append("")
    lines.append("[label]")
    lines.append(f"w_mm = {sp['label_w']}")
    lines.append(f"h_mm = {sp['label_h']}")
    for k, tk in [("label_r", "corner_r_mm"), ("label_r_top", "corner_r_top_mm"),
                  ("label_r_bot", "corner_r_bot_mm"), ("label_fold", "fold_mm")]:
        if k in sp:
            lines.append(f"{tk} = {sp[k]}")
    lines.append("")
    lines.append("[model_now]")
    lines.append("# Values from the 24b53520 cart3d renders (info.json), before this QA pass.")
    lines.append(f"w_mm = {md['w']}")
    lines.append(f"h_mm = {md['h']}")
    lines.append(f"d_mm = {md['d']}")
    lines.append(f"label_w_mm = {md['label_w']}")
    lines.append(f"label_h_mm = {md['label_h']}")
    dw, dh, dd = md['w']-sp['w'], md['h']-sp['h'], md['d']-sp['d']
    dlw, dlh = md['label_w']-sp['label_w'], md['label_h']-sp['label_h']
    lines.append(f"# delta vs spec: shell {dw:+.2f} {dh:+.2f} {dd:+.2f}, label {dlw:+.2f} {dlh:+.2f}")
    lines.append("")
    lines.append("[features]")
    feat = d["features"].rstrip()
    # features is already toml-ish text
    for line in feat.splitlines():
        lines.append(line)
    lines.append("")
    lines.append("[sources.shell]")
    for i, s in enumerate(d["shell_sources"], 1):
        lines.append(f"[[sources.shell.item]]")
        lines.append(f'value = "{s["value"]}"')
        lines.append(f'name = "{s["name"]}"')
        lines.append(f'url = "{s["url"]}"')
        if s.get("note"):
            lines.append(f'note = """{toml_escape(s["note"])}"""')
    lines.append("")
    lines.append("[sources.label]")
    for s in d["label_sources"]:
        lines.append("[[sources.label.item]]")
        lines.append(f'value = "{s["value"]}"')
        lines.append(f'name = "{s["name"]}"')
        lines.append(f'url = "{s["url"]}"')
        if s.get("note"):
            lines.append(f'note = """{toml_escape(s["note"])}"""')
    lines.append("")
    lines.append("disagreements = \"\"\"")
    lines.append(d["disagree"].rstrip())
    lines.append("\"\"\"")
    lines.append("")
    lines.append(f'notes = """{toml_escape(d["notes"]).rstrip()}"""')
    lines.append("")
    path = os.path.join(HERE, key + ".toml")
    open(path, "w").write("\n".join(lines) + "\n")
    print("wrote", path)

for k, d in SYSTEMS.items():
    write_one(k, d)

# index
idx = ["# Cart dimension specs", "", "One file per Slot cart dir. Units are millimetres.", "",
       "See TOLERANCES.md for the pass/fail thresholds.", "",
       "| system | name | spec W x H x D | model (24b53520) |",
       "|---|---|---|---|"]
for k, d in SYSTEMS.items():
    sp, md = d["spec"], d["model"]
    idx.append(f"| `{k}` | {d['name']} | {sp['w']:g} x {sp['h']:g} x {sp['d']:g} | {md['w']:g} x {md['h']:g} x {md['d']:g} |")
open(os.path.join(HERE, "README.md"), "w").write("\n".join(idx) + "\n")
print("index", len(SYSTEMS))
