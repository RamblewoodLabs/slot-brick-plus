# Cart3d measurement tolerances

The models are judged at the sizes Slot actually shows them, not at a workshop
caliper. An error that cannot move a pixel at those sizes is wasted work; an
error that clearly changes the silhouette or the sticker is not.

## Pixels per millimetre at each output

The shelf `shell.png` is a front-on ortho of the cart, downscaled from a 960 px
wide master to the width in `assets/carts/<sys>/` (typically 213–360 px). The
Brick shelf is 1024×768 and the SP shelf is 640×480; both place that shell (or
a modestly scaled copy of it) in the frame. Hero previews are 1400×1050
three-quarter shots with the cart filling roughly half to two-thirds of the
frame.

Using the current GB numbers as a worked example (57 mm wide, shell 312 px,
master 960 px):

| Output | How the cart is framed | px/mm | 0.3 mm | 0.5 mm | 1.0 mm |
|---|---|---:|---:|---:|---:|
| Asset master (960 px wide) | cart fills the width | 16.8 | 5.1 px | 8.4 px | 16.8 px |
| Asset shell (GB 312 px) | cart fills the width | 5.5 | 1.6 px | 2.7 px | 5.5 px |
| Brick shelf 1024×768 | cart typically ~500–700 px on its long side | ~8–11 | 2–3 px | 4–5 px | 8–11 px |
| SP shelf 640×480 | ~5/8 of the Brick cart | ~5–7 | 1.5–2 px | 2.5–3.5 px | 5–7 px |
| Hero 1400×1050 | cart ~700–1000 px on its long side | ~10–14 | 3–4 px | 5–7 px | 10–14 px |

Narrow shells are a little coarser (a 53 mm HuCard in a 213 px shell is 4.0
px/mm). Wide ones like a US SNES, once it is modelled at its real 136 mm, are
about 2.6 px/mm in a 360 px shell — the coarsest official output — but still
~8 px/mm on the Brick shelf and ~10 px/mm in a hero.

## Thresholds

| Quantity | Tolerance | Why |
|---|---|---|
| Outline (W, H, D) | **±0.5 mm** | At the coarsest official output (SP shelf, ~5 px/mm) 0.5 mm is ~2.5 px, the smallest silhouette error that is reliably visible as a “wrong shape” rather than antialias. On a hero it is 5–7 px — obvious if you look. Tighter than 0.5 mm (for example 0.2 mm) is smaller than 1 px on the SP shelf and cannot be seen there. |
| Label window (W, H, and position of each edge) | **±0.3 mm** | A sticker edge is a high-contrast rectangle the eye keys on, more than the plastic outline. 0.3 mm is ~1.5 px on the SP shelf (just visible as a slightly loose or tight well) and ~3–4 px in a hero. This is also inside typical print-label variation quoted by replacement-label makers (~0.5 mm test-fit slop). |
| Aspect ratio W/H | **< 1 %** | 1 % of a 57 mm Game Boy is 0.57 mm, just over the outline budget. A ratio error above 1 % reads as a squashed or stretched cart even when each axis is only slightly off. |
| Thickness / width (chunkiness) | **±0.5 mm on D, and D/W within 1 % of the real ratio** | A cart that is the right width but 1.3 mm too thin (the current GBC) looks visibly flat in a three-quarter hero. Thickness is the thing a front-on shell hides and a hero reveals. |
| Feature positions (screws, notches, ridge bands) | **±0.5 mm** | Same as the outline: a screw that is a millimetre off is a 5–10 px wander in a hero. |

Pass/fail for `qa_measure.py` uses these numbers. A system whose *kind* is
`console`, `marquee`, or a stylized object (Vectrex cabinet, arcade marquee)
is checked against its design size, not against a different real object (the
Vectrex *cart*, a specific cabinet revision).

## What this means for the current models

Errors already larger than these budgets, from `specs/<sys>.toml` vs the
24b53520 `info.json`:

- **GBC thickness 7.7 vs 9.0 mm (1.3 mm)** — well over budget, and the reason
  a GBC cart looks “a little off” in a three-quarter view. It also shares the
  DMG’s opaque grey, which is wrong for a typical clear/smoke GBC-only shell.
- **GB / GBC height 65.0 vs 65.5 mm (0.5 mm)** — on the outline budget line;
  fix it. Label 42.6 × 37.5 vs 42 × 37 (0.6 × 0.5 mm) — over the 0.3 mm
  label budget.
- **US SNES 120 × 78.5 vs 135.85 × 87.7 mm** — 16 mm and 9 mm small, far over
  budget. The cart looks too thick for its face; the label 72.2 × 33.1 vs
  82.5 × 37 is equally short. Same class of error on **PAL / Super Famicom**
  (110 × 78.5 vs 130 × 86; label 90.7 × 31 vs 104 × 36).
- **32X label 75.2 × 61.8 vs 75 × 43** — 19 mm too tall.
- **Atari 5200 label 70.4 × 59.1 vs 85.73 × 69.85** — well over budget;
  shell W/H/D also need a photo check.
- **GBA label 42.55 vs 43 mm** — 0.45 mm, just over the label budget.
  Shoulders should span 60 mm, body 57 mm.
- **NES label 57.6 vs 55 mm** — 2.6 mm over. Shell is close (within ~0.6 mm
  width, thickness disputed 17–20 mm).
- **Genesis 108 × 72.5 vs 109 × 70** — height 2.5 mm over budget; label ~1–2 mm.
- **Coleco 89 × 103 vs 81 × 87** — large, but sources disagree; do not reshape
  until a photo overlay confirms which figure is right.
- **PSP 65 × 64 × 4.2 vs 64 × 64 × 4** — 1 mm / 0.2 mm; fix the 1 mm width if
  the caddy is really 64, keep if a photo shows a slightly wider caddy.

N64, Intellivision, Lynx, NDS, PS1, Game Gear (shell), the 2600/7800 pair, and
the SMS card (as a thin card, not a Mega Cartridge) are already inside or at
the budget for the figures we have; some of their *labels* still lack an
independent caliper source and are flagged in the spec files.
