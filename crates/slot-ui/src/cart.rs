use slot_store::gb::Class;
use slot_store::{Cart, Outline, Platform};

use crate::art;
use crate::shell::{japan_only, released_outside_japan, shell_for, Finish, Shell};
use crate::silhouette::{
    cart_depth, cart_mask, detail_mask, gb_cart_depth, gb_cart_mask, gb_detail_mask,
    nes_cart_depth, nes_cart_mask, nes_detail_mask, snes_cart_depth, snes_cart_mask,
    snes_detail_mask, Detail, GbShell, NesShell, SnesShell,
};
use crate::text;

pub const CART_W: u32 = 360;
pub const CART_H: u32 = (CART_W * SEATED_H + SEATED_W / 2) / SEATED_W;

pub const GB_CART_W: u32 = 312;

pub const GB_CART_H: u32 = (GB_CART_W * GB_SEATED_H + SEATED_W / 2) / SEATED_W;

/// About a Game Boy pak's size on the shelf, so the carousel keeps its rhythm; narrower,
/// as the NES cart is the taller shape and the row has room for ~340px.
pub const NES_CART_W: u32 = 276;

pub const NES_CART_H: u32 = (NES_CART_W * NES_SEATED_H + SEATED_W / 2) / SEATED_W;

/// A GBA cart's width: both are wide, low carts.
pub const SNES_CART_W: u32 = 360;

pub const SNES_CART_H: u32 = (SNES_CART_W * SNES_SEATED_H + SEATED_W / 2) / SEATED_W;

pub const fn label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 135 + 500) / 1000,
        (h * 231 + 500) / 1000,
        (w * 875 + 500) / 1000,
        (h * 882 + 500) / 1000,
    )
}

pub const LABEL_X: u32 = label_panel(CART_W, CART_H).0;
pub const LABEL_Y: u32 = label_panel(CART_W, CART_H).1;
pub const LABEL_W: u32 = label_panel(CART_W, CART_H).2 - LABEL_X;
pub const LABEL_H: u32 = label_panel(CART_W, CART_H).3 - LABEL_Y;

pub const fn gb_label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 147 + 500) / 1000,
        (h * 291 + 500) / 1000,
        (w * 854 + 500) / 1000,
        (h * 868 + 500) / 1000,
    )
}

pub const GB_LABEL_X: u32 = gb_label_panel(GB_CART_W, GB_CART_H).0;
pub const GB_LABEL_Y: u32 = gb_label_panel(GB_CART_W, GB_CART_H).1;
pub const GB_LABEL_W: u32 = gb_label_panel(GB_CART_W, GB_CART_H).2 - GB_LABEL_X;
pub const GB_LABEL_H: u32 = gb_label_panel(GB_CART_W, GB_CART_H).3 - GB_LABEL_Y;

/// The portrait recess right of the grip, open to the top edge (nes_cart_detail.svg:
/// 93.2..207.8 of 240, 1..193.8 of 288).
pub const fn nes_label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 388 + 500) / 1000,
        (h * 4 + 500) / 1000,
        (w * 866 + 500) / 1000,
        (h * 673 + 500) / 1000,
    )
}

pub const NES_LABEL_X: u32 = nes_label_panel(NES_CART_W, NES_CART_H).0;
pub const NES_LABEL_Y: u32 = nes_label_panel(NES_CART_W, NES_CART_H).1;
pub const NES_LABEL_W: u32 = nes_label_panel(NES_CART_W, NES_CART_H).2 - NES_LABEL_X;
pub const NES_LABEL_H: u32 = nes_label_panel(NES_CART_W, NES_CART_H).3 - NES_LABEL_Y;

/// The landscape recess across the top of the raised middle, open to the top edge
/// (snes_cart_detail.svg: 47..191.3 of 240, 0.5..66.7 of 157).
pub const fn snes_label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 196 + 500) / 1000,
        (h * 3 + 500) / 1000,
        (w * 797 + 500) / 1000,
        (h * 425 + 500) / 1000,
    )
}

pub const SNES_LABEL_X: u32 = snes_label_panel(SNES_CART_W, SNES_CART_H).0;
pub const SNES_LABEL_Y: u32 = snes_label_panel(SNES_CART_W, SNES_CART_H).1;
pub const SNES_LABEL_W: u32 = snes_label_panel(SNES_CART_W, SNES_CART_H).2 - SNES_LABEL_X;
pub const SNES_LABEL_H: u32 = snes_label_panel(SNES_CART_W, SNES_CART_H).3 - SNES_LABEL_Y;

/// The PAL / Super Famicom cart's wider, lower recess (snes_pal_cart_detail.svg's face:
/// 29.5..210.8 of 240, 10.5..72.5 of 157).
pub const fn snes_pal_label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 123 + 500) / 1000,
        (h * 67 + 500) / 1000,
        (w * 878 + 500) / 1000,
        (h * 462 + 500) / 1000,
    )
}

const SNES_PAL_LABEL: (u32, u32, u32, u32) = {
    let (x0, y0, x1, y1) = snes_pal_label_panel(SNES_CART_W, SNES_CART_H);
    (x0, y0, x1 - x0, y1 - y0)
};

/// The Famicom cart's landscape label (famicom_cart.svg's face: 27.1..212.9 of 240,
/// 160.7..256.9 of 288), shaped as cart_art.rs cuts it from pictures of the cart.
pub const fn famicom_label_panel(w: u32, h: u32) -> (u32, u32, u32, u32) {
    (
        (w * 113 + 500) / 1000,
        (h * 558 + 500) / 1000,
        (w * 887 + 500) / 1000,
        (h * 892 + 500) / 1000,
    )
}

const FAMICOM_LABEL: (u32, u32, u32, u32) = {
    let (x0, y0, x1, y1) = famicom_label_panel(NES_CART_W, NES_CART_H);
    (x0, y0, x1 - x0, y1 - y0)
};

const PAD: u32 = 10;
const MAX_LINES: usize = 3;
const MAX_PX: f32 = LABEL_H as f32 / (MAX_LINES as f32 * 1.36);
const GB_MAX_PX: f32 = (GB_LABEL_H - 2 * PAD) as f32 / MAX_LINES as f32;
const NES_MAX_PX: f32 = (NES_LABEL_H - 2 * PAD) as f32 / MAX_LINES as f32;
const FAMICOM_MAX_PX: f32 = FAMICOM_LABEL.3 as f32 / (MAX_LINES as f32 * 1.36);
const SNES_MAX_PX: f32 = SNES_LABEL_H as f32 / (MAX_LINES as f32 * 1.36);
const SNES_PAL_MAX_PX: f32 = SNES_PAL_LABEL.3 as f32 / (MAX_LINES as f32 * 1.36);
const MIN_PX: f32 = 10.0;

const RIM: u32 = (4 * CART_W + SEATED_W / 2) / SEATED_W;
const GB_RIM: u32 = (7 * GB_CART_W + SEATED_W / 2) / SEATED_W;
const NES_RIM: u32 = (7 * NES_CART_W + SEATED_W / 2) / SEATED_W;
const SNES_RIM: u32 = (4 * SNES_CART_W + SEATED_W / 2) / SEATED_W;

pub struct CartFace {
    pub rgba: Vec<u8>,
    pub w: u32,
    pub h: u32,
}

struct Spec {
    w: u32,
    h: u32,
    label: (u32, u32, u32, u32),
    mask: &'static [u8],
    depth: &'static [u8],
    detail: &'static Detail,
    max_px: f32,
    max_h: f32,
    rim: u32,
    board: Board,
}

struct Board {
    x: (f32, f32),
    top: f32,
    pins: (f32, f32),
    contacts_from: f32,
    traces_from: f32,
}

enum Shape {
    Gba,
    Gb(GbShell),
    Nes(NesShell),
    Snes(SnesShell),
}

pub fn gb_shell_of(cart: &Cart) -> Option<GbShell> {
    match cart.platform {
        Platform::Gb | Platform::Gbc => Some(match cart.shell.map(|c| c.outline) {
            Some(Outline::Notched) => GbShell::Notched,
            Some(Outline::Rounded) => GbShell::Rounded,
            _ => match crate::shell::gb_class(cart) {
                Class::ColourOnly => GbShell::Rounded,
                Class::Original | Class::DualMode => GbShell::Notched,
            },
        }),
        _ => None,
    }
}

/// A SNES cart's shape: always the North American cart. The PAL / Super Famicom shell is
/// still in the assets, but no game is drawn on it (North American carts only), whatever its
/// header, its name or an older Slot's saved shape says.
pub fn snes_shell_of(cart: &Cart) -> Option<SnesShell> {
    (cart.platform == Platform::Snes).then_some(SnesShell::Us)
}

/// The cart's label picture at w x h: filling the label, but on the Famicom cart a tall (NES)
/// label is shown whole, as filling would cut most of it away.
pub fn fitted_label(cart: &Cart, w: u32, h: u32) -> Option<Vec<u8>> {
    let path = shown_label(cart)?;
    if nes_famicom_of(cart) {
        art::label_fit(path, w, h)
    } else if cart.platform == Platform::Vectrex {
        art::vectrex_cover(path, w, h)
    } else {
        let (src, sw, sh) = art::decode(path)?;
        art::label_cover_rgba(&src, sw, sh, w, h)
    }
}

/// `fitted_label` for a label picture already in memory, `sw` by `sh` RGBA: as the cart will
/// show it once it is written.
pub fn fitted_label_rgba(
    cart: &Cart,
    src: &[u8],
    sw: u32,
    sh: u32,
    w: u32,
    h: u32,
) -> Option<Vec<u8>> {
    if nes_famicom_of(cart) {
        art::label_fit_rgba(src, sw, sh, w, h)
    } else if cart.platform == Platform::Vectrex {
        art::vectrex_cover_rgba(src, sw, sh, w, h)
    } else {
        art::label_cover_rgba(src, sw, sh, w, h)
    }
}

/// The label a cart wears: a NES game keeps one for each of its carts, so swapping the
/// shape swaps the picture; while it has only one, both carts show it.
pub fn shown_label(cart: &Cart) -> Option<&std::path::Path> {
    let (own, famicom) = (cart.label.as_deref(), cart.famicom_label.as_deref());
    if nes_famicom_of(cart) {
        famicom.or(own)
    } else {
        own.or(famicom)
    }
}

/// A NES game on the Famicom cart: as chosen in the cart menu (notched is the NES cart,
/// rounded the Famicom), else a ROM named as a Japan-only release or on a Famicom-only board.
pub fn nes_famicom_of(cart: &Cart) -> bool {
    cart.platform == Platform::Nes
        && match cart.shell.map(|c| c.outline) {
            Some(Outline::Notched) => false,
            Some(Outline::Rounded) => true,
            // A game that came out in North America wears its NES cart, even on a board
            // only Famicom carts used (a "(Japan, USA)" dump keeps its Japanese board).
            _ => {
                japan_only(&cart.stem)
                    || (!released_outside_japan(&cart.stem)
                        && slot_store::region::nes_famicom_board(&cart.rom))
            }
        }
}

/// The `assets/carts/model-*` directory a cart's shape is drawn from (see `model`).
pub fn model_dir(cart: &Cart) -> Option<&'static str> {
    Some(match cart.platform {
        Platform::Ps1 => "model-ps1",
        Platform::Gb | Platform::Gbc | Platform::Gba | Platform::Nes | Platform::Snes => {
            match shape_of(cart) {
                Shape::Gba => "model-gba",
                Shape::Gb(GbShell::Notched) => "model-gb",
                Shape::Gb(GbShell::Rounded) => "model-gbc",
                Shape::Nes(NesShell::Nes) => "model-nes",
                Shape::Nes(NesShell::Famicom) => "model-famicom",
                Shape::Snes(SnesShell::Us) => "model-snes",
                Shape::Snes(SnesShell::Pal) => "model-snes-pal",
            }
        }
        _ => return None,
    })
}

pub(crate) fn chrome_px(base: [u8; 3], y: u32, h: u32) -> [u8; 3] {
    chrome(base, y, h)
}

pub(crate) fn fleck_at(x: u32, y: u32) -> bool {
    fleck(x, y)
}

fn shape_of(cart: &Cart) -> Shape {
    match (cart.platform, gb_shell_of(cart)) {
        (Platform::Nes, _) if nes_famicom_of(cart) => Shape::Nes(NesShell::Famicom),
        (Platform::Nes, _) => Shape::Nes(NesShell::Nes),
        (Platform::Snes, _) => Shape::Snes(snes_shell_of(cart).unwrap_or(SnesShell::Us)),
        (_, None) => Shape::Gba,
        (_, Some(shell)) => Shape::Gb(shell),
    }
}

fn spec(shape: Shape) -> Spec {
    match shape {
        Shape::Gba => Spec {
            w: CART_W,
            h: CART_H,
            label: (LABEL_X, LABEL_Y, LABEL_W, LABEL_H),
            mask: cart_mask(),
            depth: cart_depth(),
            detail: detail_mask(),
            max_px: MAX_PX,
            max_h: f32::INFINITY,
            rim: RIM,
            board: Board {
                x: (0.135, 0.875),
                top: LABEL_Y as f32 / CART_H as f32,
                pins: (0.17, 0.84),
                contacts_from: 0.85,
                traces_from: 0.76,
            },
        },
        Shape::Gb(shell) => Spec {
            w: GB_CART_W,
            h: GB_CART_H,
            label: (GB_LABEL_X, GB_LABEL_Y, GB_LABEL_W, GB_LABEL_H),
            mask: gb_cart_mask(shell),
            depth: gb_cart_depth(shell),
            detail: gb_detail_mask(shell),
            max_px: GB_MAX_PX,
            max_h: (GB_LABEL_H - 2 * PAD) as f32,
            rim: GB_RIM,
            board: Board {
                x: (0.075, 0.925),
                top: 0.07,
                pins: (0.1, 0.9),
                contacts_from: 0.905,
                traces_from: 0.84,
            },
        },
        Shape::Nes(shell) => Spec {
            w: NES_CART_W,
            h: NES_CART_H,
            label: match shell {
                NesShell::Nes => (NES_LABEL_X, NES_LABEL_Y, NES_LABEL_W, NES_LABEL_H),
                NesShell::Famicom => FAMICOM_LABEL,
            },
            mask: nes_cart_mask(shell),
            depth: nes_cart_depth(shell),
            detail: nes_detail_mask(shell),
            max_px: match shell {
                NesShell::Nes => NES_MAX_PX,
                NesShell::Famicom => FAMICOM_MAX_PX,
            },
            max_h: match shell {
                NesShell::Nes => (NES_LABEL_H - 2 * PAD) as f32,
                NesShell::Famicom => f32::INFINITY,
            },
            rim: NES_RIM,
            board: Board {
                x: (0.04, 0.96),
                top: 0.04,
                pins: (0.06, 0.94),
                contacts_from: 0.93,
                traces_from: 0.86,
            },
        },
        Shape::Snes(shell) => Spec {
            w: SNES_CART_W,
            h: SNES_CART_H,
            label: match shell {
                SnesShell::Us => (SNES_LABEL_X, SNES_LABEL_Y, SNES_LABEL_W, SNES_LABEL_H),
                SnesShell::Pal => SNES_PAL_LABEL,
            },
            mask: snes_cart_mask(shell),
            depth: snes_cart_depth(shell),
            detail: snes_detail_mask(shell),
            max_px: match shell {
                SnesShell::Us => SNES_MAX_PX,
                SnesShell::Pal => SNES_PAL_MAX_PX,
            },
            max_h: f32::INFINITY,
            rim: SNES_RIM,
            board: Board {
                x: (0.17, 0.83),
                top: 0.03,
                pins: (0.2, 0.8),
                contacts_from: 0.9,
                traces_from: 0.8,
            },
        },
    }
}

pub const SEATED_W: u32 = 240;
const SEATED_H: u32 = 141;
const GB_SEATED_H: u32 = 259;
/// A NES cart's face, connector foot included, is about 5:6.
const NES_SEATED_H: u32 = 288;
/// A US SNES cart's face is about 3:2, wide and low like a GBA's.
const SNES_SEATED_H: u32 = 157;

pub fn seated_box(platform: Platform) -> (u32, u32) {
    if let Some(shell) = crate::shell_png::of(platform) {
        let sh = (SEATED_W * shell.h + shell.w / 2) / shell.w;
        if sh > NES_SEATED_H {
            // A tall cart (a Sega Card, a HuCard) is seated narrower: no taller than the NES cart.
            let sw = (NES_SEATED_H * shell.w + shell.h / 2) / shell.h;
            return (sw.max(1), NES_SEATED_H);
        }
        return (SEATED_W, sh.max(1));
    }
    match platform {
        Platform::Gba => (SEATED_W, SEATED_H),
        // A disc goes in as wide as a cart.
        Platform::Ps1 => (SEATED_W, SEATED_W),
        Platform::Gb | Platform::Gbc => (SEATED_W, GB_SEATED_H),
        Platform::Nes => (SEATED_W, NES_SEATED_H),
        Platform::Snes => (SEATED_W, SNES_SEATED_H),
        _ => (SEATED_W, SEATED_H),
    }
}

pub fn cart_box(platform: Platform) -> (u32, u32) {
    if platform == Platform::Ps1 {
        return (crate::disc::DISC_PX, crate::disc::DISC_PX);
    }
    if let Some(shell) = crate::shell_png::of(platform) {
        return (shell.w, shell.h);
    }
    let s = spec(match platform {
        Platform::Gba | Platform::Ps1 => Shape::Gba,
        Platform::Gb | Platform::Gbc => Shape::Gb(GbShell::Notched),
        Platform::Nes => Shape::Nes(NesShell::Nes),
        Platform::Snes => Shape::Snes(SnesShell::Us),
        _ => Shape::Gba,
    });
    (s.w, s.h)
}

pub fn cart_shadow() -> CartFace {
    shadow(CART_W, CART_H, cart_mask())
}

pub fn gb_cart_shadow(shell: GbShell) -> CartFace {
    shadow(GB_CART_W, GB_CART_H, gb_cart_mask(shell))
}

pub fn nes_cart_shadow(shell: NesShell) -> CartFace {
    shadow(NES_CART_W, NES_CART_H, nes_cart_mask(shell))
}

pub fn snes_cart_shadow(shell: SnesShell) -> CartFace {
    shadow(SNES_CART_W, SNES_CART_H, snes_cart_mask(shell))
}

fn shadow(w: u32, h: u32, mask: &[u8]) -> CartFace {
    let mut rgba = Vec::with_capacity((w * h * 4) as usize);
    for cover in mask {
        rgba.extend_from_slice(&[0, 0, 0, *cover]);
    }
    CartFace { rgba, w, h }
}

pub fn cart_face(cart: &Cart) -> CartFace {
    let (lw, lh) = label_size(cart);
    let art = fitted_label(cart, lw, lh);
    cart_face_with(cart, art)
}

pub fn label_size(cart: &Cart) -> (u32, u32) {
    // A disc's art is printed over all of it.
    if cart.platform == Platform::Ps1 {
        return (crate::disc::DISC_PX, crate::disc::DISC_PX);
    }
    if let Some(shell) = crate::shell_png::of(cart.platform) {
        return (shell.lw, shell.lh);
    }
    let (_, _, lw, lh) = spec(shape_of(cart)).label;
    (lw, lh)
}

pub fn cart_face_with(cart: &Cart, art: Option<Vec<u8>>) -> CartFace {
    if cart.platform == Platform::Ps1 {
        return crate::disc::disc_face(cart, art, None);
    }
    if face_from_model(cart) {
        return model_face(cart, art).unwrap_or(CartFace {
            rgba: vec![0, 0, 0, 0],
            w: 1,
            h: 1,
        });
    }
    if cart.platform.def().shell.is_some() {
        return crate::shell_png::cart_face(cart, art).unwrap_or(CartFace {
            rgba: vec![0, 0, 0, 0],
            w: 1,
            h: 1,
        });
    }
    let s = spec(shape_of(cart));
    let shell = shell_for(cart);
    let mut face = shell_face(&s, &shell);
    let label = match art {
        Some(rgba) => rgba,
        None => generated_label(&s, &label_text(cart)),
    };
    mould_detail(&s, &mut face);
    recess_label(&s, &mut face, &shell);
    paste_label(&s, &mut face, &label);
    underside(cart, &s, &mut face, &shell);
    clip_to_silhouette(&s, &mut face);
    face
}

/// Whether a cart's face (shelf, seated, label framing) is drawn from its Blender model. The Game
/// Boy, Game Boy Color and Game Boy Advance paks are not: their faces are Slot's own drawing
/// (`gb_cart.svg`, `gbc_cart.svg`, `cart.svg`, their `_detail.svg` mouldings and
/// `lettering_*.png`), as upstream Slot draws them; the GBA's with its open bottom edge seen from
/// a little below (`underside`). Their models (`assets/carts/model-gb*`) carry that same drawing
/// on the front and only give the turn its sides and back.
fn face_from_model(cart: &Cart) -> bool {
    !matches!(shape_of(cart), Shape::Gb(_) | Shape::Gba) && crate::model::of(cart).is_some()
}

/// The cart drawn from its Blender model (`model.rs`): the model's light and mouldings on the
/// colours the flat drawing would give it, cut to the same silhouette.
fn model_face(cart: &Cart, art: Option<Vec<u8>>) -> Option<CartFace> {
    let model = crate::model::of(cart)?;
    let s = spec(shape_of(cart));
    if (model.w, model.h) != (s.w, s.h) {
        return None;
    }
    let paint = shell_face(&s, &shell_for(cart));
    let plastic = crate::model::Plastic::Face(&paint.rgba);
    let art = art.unwrap_or_else(|| generated_label(&s, &label_text(cart)));
    let mut face = crate::shell_png::face_on(model, cart, Some(art), Some(&plastic))?;
    clip_to_silhouette(&s, &mut face);
    Some(face)
}

/// The cart with nothing in its label slot: the slot is clear through to whatever lies behind
/// it. Framing a label draws the picture behind this, so it is seen through the very window it
/// will be worn in. Gives the slot's place on the face as well, to line the picture up with.
pub fn cart_cutout_face(cart: &Cart) -> (CartFace, (u32, u32, u32, u32)) {
    if let Some(cut) = crate::shell_png::cutout(cart) {
        return cut;
    }
    if cart.platform != Platform::Ps1 && face_from_model(cart) {
        if let Some(model) = crate::model::of(cart) {
            let s = spec(shape_of(cart));
            let paint = shell_face(&s, &shell_for(cart));
            let plastic = crate::model::Plastic::Face(&paint.rgba);
            if let Some((mut face, slot)) = crate::shell_png::cutout_on(model, cart, Some(&plastic))
            {
                clip_to_silhouette(&s, &mut face);
                return (face, slot);
            }
        }
    }
    let s = spec(shape_of(cart));
    let shell = shell_for(cart);
    let mut face = shell_face(&s, &shell);
    mould_detail(&s, &mut face);
    recess_label(&s, &mut face, &shell);
    underside(cart, &s, &mut face, &shell);
    clip_to_silhouette(&s, &mut face);
    let (lx, ly, lw, lh) = s.label;
    for y in ly..(ly + lh).min(face.h) {
        for x in lx..(lx + lw).min(face.w) {
            face.rgba[((y * face.w + x) * 4 + 3) as usize] = 0;
        }
    }
    (face, (lx, ly, lw, lh))
}

/// Slot's own drawing of a cart's face in `shell`'s plastic, with its label slot left clear:
/// `moulded` adds the mouldings, lettering and label recess, without them it is the bare plastic.
/// tools/cart3d lays these on the Game Boy models' front and under their back
/// (`tests/cart3d_gb_textures.rs`), so the turn shows the same face the shelf does.
pub fn drawn_face(cart: &Cart, shell: &Shell, moulded: bool) -> CartFace {
    let s = spec(shape_of(cart));
    let mut face = shell_face(&s, shell);
    if moulded {
        mould_detail(&s, &mut face);
        recess_label(&s, &mut face, shell);
        underside(cart, &s, &mut face, shell);
        let (lx, ly, lw, lh) = s.label;
        for y in ly..(ly + lh).min(face.h) {
            for x in lx..(lx + lw).min(face.w) {
                face.rgba[((y * face.w + x) * 4 + 3) as usize] = 0;
            }
        }
    }
    clip_to_silhouette(&s, &mut face);
    face
}

/// What lies behind the plastic of `cart`'s shape: the board and its contacts where a see-through
/// shell shows them (`inside`), clear elsewhere. tools/cart3d lays it under the GB models' faces,
/// so their turn shows it through a clear shell (and only a clear one) as the shelf face does.
pub fn board_behind(cart: &Cart) -> CartFace {
    let s = spec(shape_of(cart));
    let mut rgba = Vec::with_capacity((s.w * s.h * 4) as usize);
    for i in 0..s.w * s.h {
        match inside(&s, i % s.w, i / s.w) {
            Some(c) => rgba.extend_from_slice(&[c[0], c[1], c[2], 255]),
            None => rgba.extend_from_slice(&[0, 0, 0, 0]),
        }
    }
    let mut face = CartFace { rgba, w: s.w, h: s.h };
    clip_to_silhouette(&s, &mut face);
    face
}

/// The GBA pak's open bottom edge, seen from a little below as it stands on the shelf: under the
/// front's lower edge, catching the light, the underside of the plastic, and in its mouth the
/// edge of the green board with its gold contacts. It is what gives the flat drawing its tilt.
/// Only the GBA: a Game Boy's board edge is at its back.
fn underside(cart: &Cart, s: &Spec, face: &mut CartFace, shell: &Shell) {
    if !matches!(shape_of(cart), Shape::Gba) {
        return;
    }
    let (w, h) = (s.w, s.h);
    // cart.svg: the arrow's tip is at 136.6 of 141; the band is the rest, to the bottom edge
    let top = ((137.0 / 141.0) * h as f32).round() as u32;
    let band = h.saturating_sub(top).max(1);
    let shade = |c: [u8; 3], k: f32| c.map(|v| (v as f32 * k).clamp(0.0, 255.0) as u8);
    let (m0, m1) = ((22.0 / 240.0 * w as f32) as u32, (218.0 / 240.0 * w as f32) as u32);
    let (p0, p1) = s.board.pins;
    let pitch = (p1 - p0) / 32.0;
    for y in top..h {
        let row = y - top;
        let t = row as f32 / band as f32;
        for x in 0..w {
            let i = ((y * w + x) * 4) as usize;
            if s.mask[(y * w + x) as usize] == 0 {
                continue;
            }
            let under = [face.rgba[i], face.rgba[i + 1], face.rgba[i + 2]];
            let fx = x as f32 / w as f32;
            let c = if row == 0 {
                // the front's lower edge, rounded over, catches the light
                lerp(under, [0xff; 3], 90, 255)
            } else if (m0..m1).contains(&x) {
                // the mouth: shadow under the lip, then the board's edge and its contacts
                let edge = x == m0 || x + 1 == m1;
                let on_pin = (p0..p1).contains(&fx) && ((fx - p0) % pitch) < pitch * 0.62;
                match row {
                    _ if edge => shade(shell.colour, 0.3),
                    1 => shade(BOARD, 0.25),
                    _ if t < 0.55 => shade(BOARD, 0.55 + 0.25 * t),
                    _ if on_pin => shade(GOLD, 0.8 + 0.2 * (1.0 - t)),
                    _ => shade(BOARD, 0.7),
                }
            } else {
                // the underside of the plastic, turned away from the light
                shade(shell.colour, 0.62 - 0.18 * t)
            };
            face.rgba[i..i + 3].copy_from_slice(&c);
        }
    }
}

fn clip_to_silhouette(s: &Spec, face: &mut CartFace) {
    for (px, cover) in face.rgba.chunks_exact_mut(4).zip(s.mask) {
        px[3] = ((px[3] as u32 * *cover as u32 + 127) / 255) as u8;
    }
}

pub fn label_colour(title: &str) -> [u8; 3] {
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for b in title.as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x0000_0100_0000_01b3);
    }
    hsv_to_rgb((h % 360) as f32, 0.52, 0.74)
}

pub fn label_text(cart: &Cart) -> String {
    clean_label(&cart.shown_name())
}

pub fn clean_label(stem: &str) -> String {
    let mut bare = String::with_capacity(stem.len());
    let mut depth = 0u32;
    for ch in stem.chars() {
        match ch {
            '(' | '[' => depth += 1,
            ')' | ']' => depth = depth.saturating_sub(1),
            _ if depth == 0 => bare.push(ch),
            _ => {}
        }
    }

    let mut out = String::with_capacity(bare.len());
    for word in bare.split_whitespace().filter(|w| *w != "-") {
        if !out.is_empty() {
            out.push(' ');
        }
        out.push_str(word);
    }
    if out.is_empty() {
        stem.to_string()
    } else {
        out
    }
}

/// The name each cart of a shelf is announced by (the title card): its `label_text`, plus the
/// tags that tell it from another cart whose bare name is the same.
///
/// `clean_label` drops every bracketed group, so "Armor Attack (1982)" and "Armor Attack (1982)
/// (Spinner Hack)" both read "Armor Attack", and scrolling past the pair looked like a duplicate.
/// A cart that is the only one of its name keeps the bare name. Of a group that shares one, the
/// tags every member has (the year) stay dropped, and each member names what only some have;
/// a member with nothing of its own (the plain one) keeps the bare name. Members that still tie
/// are told apart by their whole file name.
pub fn shelf_names(carts: &[Cart]) -> Vec<String> {
    let mut groups: std::collections::HashMap<(usize, String), Vec<usize>> = Default::default();
    let bare: Vec<String> = carts.iter().map(label_text).collect();
    for (i, c) in carts.iter().enumerate() {
        groups.entry((c.platform as usize, bare[i].to_lowercase())).or_default().push(i);
    }
    let mut names = bare.clone();
    for members in groups.values().filter(|m| m.len() > 1) {
        let tags: Vec<Vec<String>> =
            members.iter().map(|&i| label_tags(&carts[i].shown_name())).collect();
        let shared: Vec<&String> =
            tags[0].iter().filter(|t| tags.iter().all(|other| other.contains(t))).collect();
        let own: Vec<Vec<&String>> = tags
            .iter()
            .map(|t| t.iter().filter(|t| !shared.contains(t)).collect())
            .collect();
        for (m, &i) in members.iter().enumerate() {
            let tied = own.iter().enumerate().any(|(o, other)| o != m && *other == own[m]);
            names[i] = match (&own[m], tied) {
                (_, true) => carts[i].shown_name().into_owned(),
                (extra, _) if extra.is_empty() => bare[i].clone(),
                (extra, _) => {
                    let extra: Vec<&str> = extra.iter().map(|t| t.as_str()).collect();
                    format!("{} ({})", bare[i], extra.join(", "))
                }
            };
        }
    }
    names
}

pub fn label_tags(stem: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut depth = 0u32;
    let mut cur = String::new();
    for ch in stem.chars() {
        match ch {
            '(' | '[' => {
                depth += 1;
                if depth == 1 {
                    cur.clear();
                    continue;
                }
            }
            ')' | ']' => {
                depth = depth.saturating_sub(1);
                if depth == 0 {
                    let t = cur.trim();
                    if !t.is_empty() {
                        out.push(t.to_string());
                    }
                    continue;
                }
            }
            _ => {}
        }
        if depth >= 1 {
            cur.push(ch);
        }
    }
    out
}

fn shell_face(s: &Spec, shell: &Shell) -> CartFace {
    let mut rgba = Vec::with_capacity((s.w * s.h * 4) as usize);
    let edge = rim_colour(clear_body(shell.colour));
    let clear = matches!(shell.finish, Finish::Translucent | Finish::Glitter);
    let inner = if clear { Inside::of(s) } else { None };
    for (i, depth) in s.depth.iter().enumerate() {
        let (x, y) = (i as u32 % s.w, i as u32 / s.w);
        let mut a = 255;
        let c = match shell.finish {
            Finish::Solid => shell.colour,
            Finish::Sheen => chrome(shell.colour, y, s.h),
            Finish::Translucent | Finish::Glitter => {
                // what lies behind the front: the modelled inside where there is one, else the
                // flat board; the plastic's own back where nothing else is
                let (behind, cover, ribs) = match &inner {
                    Some(m) => m.at(i, shell.colour),
                    None => match inside(s, x, y) {
                        Some(c) => (c, 1.0, 0.0),
                        None => (haze(shell.colour), 0.0, 0.0),
                    },
                };
                let body = seen_through(shell.colour, behind);
                let c = lerp(edge, body, (*depth as u32).min(s.rim), s.rim);
                // Light from behind the cart comes through where no board stops it: most at
                // the thin flat front and back, less through the moulded boss and rails, and
                // hardly any where the walls are seen edge on, round the outline.
                let wall = (*depth as f32 / s.rim.max(1) as f32).clamp(0.0, 1.0);
                let wall = 0.2 + 0.8 * wall * wall * (3.0 - 2.0 * wall);
                let t = SEE * (1.0 - cover) * (1.0 - 0.55 * ribs) * wall;
                a = (255.0 * (1.0 - t)).round() as u8;
                // The plastic still scatters back most of the light that falls on it where it
                // lets the light from behind through: drawn at alpha 1 - t, its colour is that
                // light over what is left of it.
                // (as much of it as a colour can hold: past white it keeps its hue)
                let keep = (1.0 - SCATTER_LOSS * t) / (1.0 - t);
                let top = c.iter().copied().max().unwrap_or(0).max(1) as f32;
                let keep = keep.min(255.0 / top);
                let c = c.map(|v| (v as f32 * keep).round().clamp(0.0, 255.0) as u8);
                if shell.finish == Finish::Glitter && fleck(x, y) {
                    a = 255;
                    lerp(c, [0xff; 3], 100, 255)
                } else {
                    c
                }
            }
        };
        rgba.extend_from_slice(&[c[0], c[1], c[2], a]);
    }
    CartFace {
        rgba,
        w: s.w,
        h: s.h,
    }
}

/// The most of what lies behind a see-through cart that shows through it (of 1), where it is
/// thinnest: through its flat front and back, with nothing inside in the way. The rest of the
/// face's alpha is the plastic itself and what is inside it. Its colour (`Glass::behind`) is
/// laid on when the cart is drawn, so this is only how much.
const SEE: f32 = 0.78;
/// Of what lets light from behind through, how much less light the plastic scatters back.
const SCATTER_LOSS: f32 = 0.45;

/// `behind` seen through the front of a see-through cart's face: as `through`, but the face
/// lets more of the inside show (the turn's frames keep `through`'s denser look, lit by the
/// model instead).
fn seen_through(plastic: [u8; 3], behind: [u8; 3]) -> [u8; 3] {
    let pass = plastic.map(|c| (PASS + c as u32 * (255 - PASS) / 255) as u8);
    let filtered = [0, 1, 2].map(|c| (pass[c] as u32 * behind[c] as u32 / 255) as u8);
    lerp(filtered, plastic, SEE_SURFACE, 255)
}

/// How much of a see-through face's colour is its plastic's own surface (of 255).
const SEE_SURFACE: u32 = 72;

/// What is inside a Game Boy or GBA pak, modelled and rendered in Blender (tools/cart3d
/// `gb_inside.py`, `inside_post.py`) at the size of the face drawn over it: the board with its
/// chips, battery, traces and contacts, the screw boss and the rails that hold the board, and
/// the inside of the back shell, softer the deeper they lie.
struct Inside {
    /// RGB: what is there, the moulded plastic grey (recoloured as the cart's); A: how much of
    /// it is the board and its parts, which let no light through.
    rgba: Vec<u8>,
    /// How much is moulded plastic thicker than the walls: the boss, rails and rib.
    ribs: Vec<u8>,
}

const INSIDE_GB: &[u8] = include_bytes!("../assets/inside_gb.png");
const INSIDE_GB_RIBS: &[u8] = include_bytes!("../assets/inside_gb_ribs.png");
const INSIDE_GBA: &[u8] = include_bytes!("../assets/inside_gba.png");
const INSIDE_GBA_RIBS: &[u8] = include_bytes!("../assets/inside_gba_ribs.png");
/// The grey the inside of the back shell renders where it is lit as a flat face is (its RGB
/// in `inside_*.png`): the plastic's own colour there.
const INSIDE_LIT: f32 = 232.0;
/// How much brighter (in %) the board is than rendered lit from the front alone.
const INSIDE_BOARD_LIFT: u32 = 122;

impl Inside {
    fn of(s: &Spec) -> Option<&'static Inside> {
        static GB: std::sync::OnceLock<Option<Inside>> = std::sync::OnceLock::new();
        static GBA: std::sync::OnceLock<Option<Inside>> = std::sync::OnceLock::new();
        let load = |png: &[u8], ribs: &[u8], w: u32, h: u32| {
            let (rgba, rw, rh) = crate::turn::decode8(png)?;
            let (ribs, bw, bh) = crate::turn::decode8(ribs)?;
            ((rw, rh) == (w, h) && (bw, bh) == (w, h)).then(|| Inside {
                rgba,
                ribs: ribs.chunks_exact(4).map(|p| p[0]).collect(),
            })
        };
        match (s.w, s.h) {
            (GB_CART_W, GB_CART_H) => GB
                .get_or_init(|| load(INSIDE_GB, INSIDE_GB_RIBS, s.w, s.h))
                .as_ref(),
            (CART_W, CART_H) => GBA
                .get_or_init(|| load(INSIDE_GBA, INSIDE_GBA_RIBS, s.w, s.h))
                .as_ref(),
            _ => None,
        }
    }

    /// Pixel `i`: what lies behind the front there (the moulded plastic as `plastic`, lit as
    /// rendered, lifted by the light it lets in), how much of it is board, and how much thick
    /// moulding.
    fn at(&self, i: usize, plastic: [u8; 3]) -> ([u8; 3], f32, f32) {
        let p = &self.rgba[i * 4..i * 4 + 4];
        let grey = (p[0] as f32 * 0.3 + p[1] as f32 * 0.59 + p[2] as f32 * 0.11) / INSIDE_LIT;
        let lit = haze(plastic).map(|c| (c as f32 * grey).round().clamp(0.0, 255.0) as u8);
        let cover = p[3] as u32;
        // the board catches the light coming in all round it, through the walls as well
        let board = [p[0], p[1], p[2]].map(|c| (c as u32 * INSIDE_BOARD_LIFT / 100).min(255) as u8);
        (
            lerp(lit, board, cover, 255),
            cover as f32 / 255.0,
            self.ribs[i] as f32 / 255.0,
        )
    }
}

/// How much of a see-through shell's colour is its own surface; the rest is what lies behind,
/// seen through it.
const SURFACE: u32 = 105;
/// The least light a see-through plastic passes (of 255): even dark smoke shows the board.
const PASS: u32 = 77;
/// The inside of the back shell, seen through the front where no board is: the plastic again,
/// lifted by this much (of 255) by the light coming in through it all round. Lifted, not
/// whitened, so a coloured clear plastic keeps its colour, and seen through two walls, so it is
/// still deeper than an opaque shell's surface.
const HAZE: u32 = 16;

/// Where the GBA's board starts, as a share of the face's height (its spec's `board.top`).
pub(crate) const GBA_BOARD_TOP: f32 = LABEL_Y as f32 / CART_H as f32;

const BOARD: [u8; 3] = [0x2c, 0x96, 0x52];
const TRACE: [u8; 3] = [0x5a, 0xb4, 0x74];
const GOLD: [u8; 3] = [0xe6, 0xb4, 0x46];

/// `behind` seen through `plastic`: filtered by what the plastic passes (dark smoke still passes
/// some), under the plastic's own surface colour.
pub(crate) fn through(plastic: [u8; 3], behind: [u8; 3]) -> [u8; 3] {
    let pass = plastic.map(|c| (PASS + c as u32 * (255 - PASS) / 255) as u8);
    let filtered = [0, 1, 2].map(|c| (pass[c] as u32 * behind[c] as u32 / 255) as u8);
    lerp(filtered, plastic, SURFACE, 255)
}

/// The inside of a see-through shell's back, where no board is in front of it: the plastic
/// lit by the light it lets in.
pub(crate) fn haze(plastic: [u8; 3]) -> [u8; 3] {
    plastic.map(|c| (c as u32 + HAZE).min(255) as u8)
}

/// A see-through shell where nothing but its own back lies behind the front.
pub(crate) fn clear_body(plastic: [u8; 3]) -> [u8; 3] {
    through(plastic, haze(plastic))
}

/// How a see-through plastic treats the light, for `Draw::Glint`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Glass {
    /// The light that comes out of it, through its edges and top: its hue, much lighter, as
    /// light through tinted plastic is (smoke passes a pale, cool grey).
    pub light: [f32; 3],
    /// What it does to whatever lies behind it, seen through it: what of each colour it passes,
    /// so dark smoke dims it and purple turns it purple.
    pub behind: [f32; 3],
}

/// How a see-through `shell` treats the light; none for an opaque one, which lets none through.
pub fn glint_tint(shell: &Shell) -> Option<Glass> {
    if !matches!(shell.finish, Finish::Translucent | Finish::Glitter) {
        return None;
    }
    let c = shell.colour.map(|v| v as f32 / 255.0);
    let top = c.iter().cloned().fold(0.05, f32::max);
    // through clear coloured plastic the light keeps most of its strength and takes the
    // plastic's hue; dark smoke dims it more than a pale one
    let strength = 0.55 + 0.45 * top;
    Some(Glass {
        light: c.map(|v| 0.35 + 0.65 * (v / top)),
        behind: c.map(|v| (v / top).powf(0.7) * strength),
    })
}

fn inside(s: &Spec, x: u32, y: u32) -> Option<[u8; 3]> {
    let b = &s.board;
    let (fx, fy) = (x as f32 / s.w as f32, y as f32 / s.h as f32);
    if !(b.x.0..b.x.1).contains(&fx) || fy < b.top {
        return None;
    }
    let (c0, c1) = b.pins;
    let pitch = (c1 - c0) / 32.0;
    let on_contact = (c0..c1).contains(&fx) && ((fx - c0) % pitch) < pitch * 0.6;
    if on_contact && fy >= b.contacts_from {
        return Some(GOLD);
    }
    if on_contact && ((fx - c0) % pitch) < pitch * 0.2 && fy >= b.traces_from {
        Some(TRACE)
    } else {
        Some(BOARD)
    }
}

/// Polished metal: the light does not lie flat on it, it runs across in bands, bright where
/// the plastic turns to the light and dark where it turns away. That banding is what reads as
/// metal; a flat fill of the same colour only reads as yellow. The bands run into one another
/// rather than meeting at a line, or it reads as stripes instead.
fn chrome(base: [u8; 3], y: u32, h: u32) -> [u8; 3] {
    // Down the face: a lit top, a dark band under it, the broad shine across the middle, then
    // dark again towards the foot. Positive turns it to the light, negative away.
    const BANDS: [(f32, f32); 7] = [
        (0.0, 0.55),
        (0.18, -0.34),
        (0.34, 0.05),
        (0.50, 0.82),
        (0.63, 0.20),
        (0.80, -0.40),
        (1.0, 0.30),
    ];
    let t = y as f32 / h.max(1) as f32;
    let turn = BANDS
        .windows(2)
        .find(|w| t < w[1].0 || w[1].0 >= 1.0)
        .map(|w| {
            let ((t0, v0), (t1, v1)) = (w[0], w[1]);
            let k = ((t - t0) / (t1 - t0).max(f32::EPSILON)).clamp(0.0, 1.0);
            // Eased, so the bands swell into one another the way a reflection does.
            let k = k * k * (3.0 - 2.0 * k);
            v0 + (v1 - v0) * k
        })
        .unwrap_or(0.0);
    let (to, by) = match turn >= 0.0 {
        true => (HIGHLIGHT, turn),
        false => (SHADOW, -turn),
    };
    lerp(base, to, (by * 255.0) as u32, 255)
}

/// Where the light comes back off polished metal, and where it does not.
const HIGHLIGHT: [u8; 3] = [0xff, 0xf6, 0xd8];
const SHADOW: [u8; 3] = [0x4a, 0x33, 0x09];

fn fleck(x: u32, y: u32) -> bool {
    let mut h = x.wrapping_mul(0x9e37_79b9) ^ y.wrapping_mul(0x85eb_ca6b);
    h ^= h >> 15;
    h = h.wrapping_mul(0x2c1b_3c6d);
    h ^= h >> 12;
    h.is_multiple_of(100)
}

fn rim_colour(base: [u8; 3]) -> [u8; 3] {
    let mean = (base[0] as u16 + base[1] as u16 + base[2] as u16) / 3;
    base.map(|c| {
        let grey = (3 * c as u16 + mean) / 4;
        (grey + (255 - grey) * 2 / 5) as u8
    })
}

fn lerp(a: [u8; 3], b: [u8; 3], num: u32, den: u32) -> [u8; 3] {
    let mut out = [0u8; 3];
    for c in 0..3 {
        out[c] = ((a[c] as u32 * (den - num) + b[c] as u32 * num) / den) as u8;
    }
    out
}

const BEVEL: u32 = 3;

fn mould_detail(s: &Spec, face: &mut CartFace) {
    let mix = |px: &mut [u8], to: [u8; 3], a: u32| {
        for c in 0..3 {
            px[c] = ((to[c] as u32 * a + px[c] as u32 * (255 - a) + 127) / 255) as u8;
        }
    };
    let sides = s.detail.shadow.iter().zip(&s.detail.highlight);
    for (px, (shade, light)) in face.rgba.chunks_exact_mut(4).zip(sides) {
        let under = [px[0], px[1], px[2]];
        if *shade > 0 {
            mix(px, under.map(|c| (c as f32 * 0.62) as u8), *shade as u32);
        }
        if *light > 0 {
            mix(
                px,
                under.map(|c| c + ((255 - c) as f32 * 0.24) as u8),
                *light as u32,
            );
        }
    }
}

fn recess_label(s: &Spec, face: &mut CartFace, shell: &Shell) {
    let shade = |c: [u8; 3], f: f32| -> [u8; 3] {
        [
            (c[0] as f32 * f).clamp(0.0, 255.0) as u8,
            (c[1] as f32 * f).clamp(0.0, 255.0) as u8,
            (c[2] as f32 * f).clamp(0.0, 255.0) as u8,
        ]
    };
    let dark = shade(shell.colour, 0.55);
    let lit = shade(shell.colour, 1.45);

    let (lx, ly, lw, lh) = s.label;
    let (w, h) = (s.w, s.h);
    let bevel = (BEVEL * w + SEATED_W / 2) / SEATED_W;
    // A recess may run to the cart's edge (the NES label is open to the top).
    let (x0, y0) = (lx.saturating_sub(bevel), ly.saturating_sub(bevel));
    let (x1, y1) = (lx + lw + bevel, ly + lh + bevel);
    // Sheen is solid plastic: only the see-through finishes light the recess from behind.
    let clear = matches!(shell.finish, Finish::Translucent | Finish::Glitter);
    let mut put = |x: u32, y: u32, upper: bool| {
        if x >= w || y >= h {
            return;
        }
        let d = ((y * w + x) * 4) as usize;
        let c = if clear {
            let under = [face.rgba[d], face.rgba[d + 1], face.rgba[d + 2]];
            shade(under, if upper { 0.7 } else { 1.18 })
        } else if upper {
            dark
        } else {
            lit
        };
        face.rgba[d] = c[0];
        face.rgba[d + 1] = c[1];
        face.rgba[d + 2] = c[2];
        // the recess's sloped sides are plastic seen at a slant: denser than the flat face
        face.rgba[d + 3] = face.rgba[d + 3].max(225);
    };
    for y in y0..y1 {
        for x in x0..x1 {
            let inside = (lx..lx + lw).contains(&x) && (ly..ly + lh).contains(&y);
            if inside {
                continue;
            }
            let from_top = y.saturating_sub(y0);
            let from_left = x.saturating_sub(x0);
            let from_bottom = y1.saturating_sub(y + 1);
            let from_right = x1.saturating_sub(x + 1);
            let upper = from_top.min(from_left);
            let lower = from_bottom.min(from_right);
            put(x, y, upper <= lower);
        }
    }
}

fn paste_label(s: &Spec, face: &mut CartFace, label: &[u8]) {
    let (lx, ly, lw, lh) = s.label;
    for y in 0..lh {
        for x in 0..lw {
            let src = ((y * lw + x) * 4) as usize;
            let a = label[src + 3] as u32;
            if a == 0 {
                continue;
            }
            let d = (((y + ly) * s.w + x + lx) * 4) as usize;
            for c in 0..3 {
                face.rgba[d + c] =
                    ((label[src + c] as u32 * a + face.rgba[d + c] as u32 * (255 - a) + 127) / 255)
                        as u8;
            }
            // a paper label: nothing shows through it
            let under = face.rgba[d + 3] as u32;
            face.rgba[d + 3] = (a + under * (255 - a) / 255) as u8;
        }
    }
}

fn generated_label(s: &Spec, title: &str) -> Vec<u8> {
    let (_, _, lw, lh) = s.label;
    let bg = label_colour(title);
    let mut rgba = Vec::with_capacity((lw * lh * 4) as usize);
    for _ in 0..lw * lh {
        rgba.extend_from_slice(&[bg[0], bg[1], bg[2], 255]);
    }

    if let Some(font) = text::label_font() {
        let layout = text::fit_box(
            font,
            title,
            (lw - 2 * PAD) as f32,
            s.max_h,
            MAX_LINES,
            s.max_px,
            MIN_PX,
        );
        text::draw_centred(&mut rgba, lw, lh, &layout, ink(bg));
    }
    rgba
}

fn ink(bg: [u8; 3]) -> [u8; 3] {
    let luma = 0.2126 * bg[0] as f32 + 0.7152 * bg[1] as f32 + 0.0722 * bg[2] as f32;
    if luma > 140.0 {
        [0x1a, 0x18, 0x16]
    } else {
        [0xf4, 0xf1, 0xea]
    }
}

fn hsv_to_rgb(h: f32, s: f32, v: f32) -> [u8; 3] {
    let c = v * s;
    let x = c * (1.0 - ((h / 60.0) % 2.0 - 1.0).abs());
    let m = v - c;
    let (r, g, b) = match (h / 60.0) as u32 {
        0 => (c, x, 0.0),
        1 => (x, c, 0.0),
        2 => (0.0, c, x),
        3 => (0.0, x, c),
        4 => (x, 0.0, c),
        _ => (c, 0.0, x),
    };
    [
        ((r + m) * 255.0).round() as u8,
        ((g + m) * 255.0).round() as u8,
        ((b + m) * 255.0).round() as u8,
    ]
}

#[cfg(test)]
mod model_tests {
    use super::*;

    /// Each modelled cart covers the silhouette the flat drawing has, so its shadow, its seat
    /// in the slot and the shelf's spacing are unchanged.
    #[test]
    fn every_model_fills_its_drawn_silhouette() {
        for (shape, dir) in [
            (Shape::Gba, "model-gba"),
            (Shape::Gb(GbShell::Notched), "model-gb"),
            (Shape::Gb(GbShell::Rounded), "model-gbc"),
            (Shape::Nes(NesShell::Nes), "model-nes"),
            (Shape::Nes(NesShell::Famicom), "model-famicom"),
            (Shape::Snes(SnesShell::Us), "model-snes"),
            (Shape::Snes(SnesShell::Pal), "model-snes-pal"),
        ] {
            let s = spec(shape);
            let model = crate::shell_png::by_dir(dir).expect(dir);
            assert_eq!((model.w, model.h), (s.w, s.h), "{dir} size");
            let (rgba, _, _) = crate::turn::decode8(model.shell).expect(dir);
            let (mut missing, mut extra, mut inside) = (0u32, 0u32, 0u32);
            for (i, cover) in s.mask.iter().enumerate() {
                let a = rgba[i * 4 + 3];
                // the label window is clear in the shell: the label fills it
                let (x, y) = (i as u32 % s.w, i as u32 / s.w);
                let (lx, ly, lw, lh) = s.label;
                if x >= lx && x < lx + lw && y >= ly && y < ly + lh {
                    continue;
                }
                if *cover > 200 {
                    inside += 1;
                    if a < 100 {
                        missing += 1;
                    }
                } else if *cover < 50 && a > 155 {
                    extra += 1;
                }
            }
            let (miss, over) = (missing as f32 / inside as f32, extra as f32 / inside as f32);
            assert!(
                miss < 0.005 && over < 0.005,
                "{dir}: {:.2}% of the drawn cart is missing, {:.2}% beyond it",
                miss * 100.0,
                over * 100.0
            );
        }
    }
}
