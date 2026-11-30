//! A PlayStation game on the shelf is a disc: its own disc art when the player has some, or a
//! printed disc of Slot's own with the game's name on it. It goes into a disc slot, spinning.
use slot_store::Cart;

use crate::cart::{label_colour, label_text, CartFace};
use crate::text;

/// A disc's width and height on the shelf, at full size.
pub const DISC_PX: u32 = 300;
/// How far out each part of a disc reaches, as a share of its radius (a CD's 120 mm across:
/// the 15 mm hole, the clear hub to 33 mm, the mirror band to 46 mm, then the print).
const HOLE: f32 = 0.125;
const HUB: f32 = 0.29;
const MIRROR: f32 = 0.38;
const RIM: f32 = 0.985;
/// Where a scanned disc's print starts: just inside the mirror band, clear of the hub's edge,
/// which scans show dark.
const PRINT_FROM: f32 = 0.345;

const SILVER: [u8; 3] = [0xc9, 0xca, 0xce];
const HUB_GREY: [u8; 3] = [0xe2, 0xe4, 0xe8];
const HUB_ALPHA: f32 = 0.55;
/// The title's box: across the print above the hub.
const TITLE_BOX: (f32, f32, f32, f32) = (0.18, 0.12, 0.64, 0.22);
const TITLE_LINES: usize = 2;
const TITLE_PX: f32 = 28.0;
const TITLE_MIN_PX: f32 = 12.0;
/// "DISC 2": under the hub.
const NUMBER_BOX: (f32, f32, f32, f32) = (0.3, 0.7, 0.4, 0.1);
const NUMBER_PX: f32 = 18.0;
/// The tag a disc number sits on over a disc's own art.
const TAG: [u8; 3] = [0x1a, 0x18, 0x16];
const TAG_ALPHA: f32 = 0.75;

/// The disc's face: `art` (DISC_PX square, RGBA) printed on it when given, else a disc in the
/// game's own colour with its name across the top, and which disc it is under the hub for a
/// game of several (`number`, from 1).
pub fn disc_face(cart: &Cart, art: Option<Vec<u8>>, number: Option<usize>) -> CartFace {
    let mut face = disc_print(cart, art, number);
    // lit as the modelled disc is, its clear hub and stacking ring laid on (model.rs)
    crate::model::light_disc(&mut face);
    face
}

/// The disc's print alone, flat and unlit: what its turn lays onto the modelled disc.
pub(crate) fn disc_print(cart: &Cart, art: Option<Vec<u8>>, number: Option<usize>) -> CartFace {
    let n = DISC_PX;
    let title = label_text(cart);
    let print = label_colour(&title);
    let mut rgba = vec![0u8; (n * n * 4) as usize];
    let r = n as f32 / 2.0;
    // Slot's own disc at `d` (a share of the radius): the clear hub, the mirror band, the print.
    let own = |d: f32| -> ([f32; 3], f32) {
        let (c, a) = match d {
            _ if d < HUB => (HUB_GREY, HUB_ALPHA),
            _ if d < MIRROR => (shade(SILVER, 1.0 - 0.25 * (d - HUB) / (MIRROR - HUB)), 1.0),
            _ if d > RIM => (shade(print, 0.7), 1.0),
            _ => (print, 1.0),
        };
        (c.map(|v| v as f32), a)
    };
    for y in 0..n {
        for x in 0..n {
            let o = ((y * n + x) * 4) as usize;
            // The disc's outer edge and its hole are cut by how much of the pixel each covers,
            // worked out from the distance to the centre: a smooth round edge, never a stair.
            let dc = ((x as f32 + 0.5 - r).powi(2) + (y as f32 + 0.5 - r).powi(2)).sqrt();
            let edge = (r - dc + 0.5).clamp(0.0, 1.0) * (dc - HOLE * r + 0.5).clamp(0.0, 1.0);
            if edge <= 0.0 {
                continue;
            }
            // Colour from 4 x 4 samples where a ring between bands crosses the pixel, so those
            // are smooth too; one sample elsewhere.
            let near_ring = [HUB, MIRROR, RIM, PRINT_FROM].iter().any(|b| (dc - b * r).abs() < 1.0);
            let k = if near_ring { 4 } else { 1 };
            let (mut sum, mut cover) = ([0.0f32; 3], 0.0f32);
            for sy in 0..k {
                for sx in 0..k {
                    let (px, py) = (
                        x as f32 + (sx as f32 + 0.5) / k as f32,
                        y as f32 + (sy as f32 + 0.5) / k as f32,
                    );
                    let d = ((px - r).powi(2) + (py - r).powi(2)).sqrt() / r;
                    let (colour, alpha) = match &art {
                        // A scan is the print from PRINT_FROM out. Inside it, where a scan shows
                        // the clear hub photographed dark and off centre, the disc is Slot's own
                        // hub and mirror band, so the hole is round and the hub clean.
                        Some(art) if d >= PRINT_FROM => {
                            let a = art_at(art, n, px - 0.5, py - 0.5);
                            ([a[0], a[1], a[2]], a[3] / 255.0)
                        }
                        // under a scan the hub is solid, lit as the turning disc's is
                        Some(_) => (own(d).0, 1.0),
                        None => own(d),
                    };
                    for c in 0..3 {
                        sum[c] += colour[c] * alpha;
                    }
                    cover += alpha;
                }
            }
            if cover > 0.0 {
                for c in 0..3 {
                    rgba[o + c] = (sum[c] / cover).round().clamp(0.0, 255.0) as u8;
                }
                rgba[o + 3] = (cover / (k * k) as f32 * edge * 255.0).round().clamp(0.0, 255.0) as u8;
            }
        }
    }
    match (&art, number) {
        (None, number) => {
            print_title(&mut rgba, n, &title, print, TITLE_BOX, TITLE_LINES, TITLE_PX);
            if let Some(number) = number {
                print_title(&mut rgba, n, &format!("DISC {number}"), print, NUMBER_BOX, 1, NUMBER_PX);
            }
        }
        // A scan prints its own number, but which scan is which disc is not known: a tag says.
        (Some(_), Some(number)) => {
            tag(&mut rgba, n, NUMBER_BOX);
            print_title(&mut rgba, n, &format!("DISC {number}"), TAG, NUMBER_BOX, 1, NUMBER_PX);
        }
        (Some(_), None) => {}
    }
    CartFace { rgba, w: n, h: n }
}

/// The disc's outline, black: what a disc on the shelf's edge, drawn see-through, is drawn on.
pub fn disc_shadow() -> CartFace {
    let n = DISC_PX;
    let r = n as f32 / 2.0;
    let mut rgba = Vec::with_capacity((n * n * 4) as usize);
    for y in 0..n {
        for x in 0..n {
            let d = ((x as f32 + 0.5 - r).powi(2) + (y as f32 + 0.5 - r).powi(2)).sqrt();
            let cover = (r - d + 0.5).clamp(0.0, 1.0) * (d - HOLE * r + 0.5).clamp(0.0, 1.0);
            rgba.extend_from_slice(&[0, 0, 0, (cover * 255.0).round() as u8]);
        }
    }
    CartFace { rgba, w: n, h: n }
}

fn print_title(
    rgba: &mut [u8],
    n: u32,
    title: &str,
    print: [u8; 3],
    (bx, by, bw, bh): (f32, f32, f32, f32),
    lines: usize,
    px: f32,
) {
    let Some(font) = text::label_font() else {
        return;
    };
    let (x0, y0) = ((bx * n as f32) as u32, (by * n as f32) as u32);
    let (w, h) = ((bw * n as f32) as u32, (bh * n as f32) as u32);
    let layout = text::fit_box(font, title, w as f32, h as f32, lines, px, TITLE_MIN_PX);
    let mut block = vec![0u8; (w * h * 4) as usize];
    text::draw_centred(&mut block, w, h, &layout, ink(print));
    for y in 0..h {
        for x in 0..w {
            let s = ((y * w + x) * 4) as usize;
            let a = block[s + 3] as u32;
            if a == 0 {
                continue;
            }
            let d = (((y0 + y) * n + x0 + x) * 4) as usize;
            for c in 0..3 {
                rgba[d + c] = ((block[s + c] as u32 * a + rgba[d + c] as u32 * (255 - a)) / 255) as u8;
            }
        }
    }
}

/// A dark, rounded tag across `(bx, by, bw, bh)`, for words printed over a disc's own art.
fn tag(rgba: &mut [u8], n: u32, (bx, by, bw, bh): (f32, f32, f32, f32)) {
    let (x0, y0) = (bx * n as f32, by * n as f32);
    let (w, h) = (bw * n as f32, bh * n as f32);
    let r = h / 2.0;
    for y in y0 as u32..(y0 + h).ceil() as u32 {
        for x in x0 as u32..(x0 + w).ceil() as u32 {
            let (px, py) = (x as f32 + 0.5, y as f32 + 0.5);
            let cx = px.clamp(x0 + r, x0 + w - r);
            let cover = (r - (px - cx).hypot(py - (y0 + r)) + 0.5).clamp(0.0, 1.0) * TAG_ALPHA;
            let o = ((y * n + x) * 4) as usize;
            if cover <= 0.0 || rgba[o + 3] == 0 {
                continue;
            }
            for c in 0..3 {
                rgba[o + c] = (rgba[o + c] as f32 * (1.0 - cover) + TAG[c] as f32 * cover) as u8;
            }
        }
    }
}

/// A scan's colour at (x, y) in its pixels, bilinear, as f32 RGBA.
fn art_at(art: &[u8], n: u32, x: f32, y: f32) -> [f32; 4] {
    let max = (n - 1) as f32;
    let (x, y) = (x.clamp(0.0, max), y.clamp(0.0, max));
    let (x0, y0) = (x.floor() as u32, y.floor() as u32);
    let (x1, y1) = ((x0 + 1).min(n - 1), (y0 + 1).min(n - 1));
    let (fx, fy) = (x - x0 as f32, y - y0 as f32);
    let at = |x: u32, y: u32, c: usize| art.get(((y * n + x) * 4) as usize + c).copied().unwrap_or(0) as f32;
    [0, 1, 2, 3].map(|c| {
        let top = at(x0, y0, c) * (1.0 - fx) + at(x1, y0, c) * fx;
        let bot = at(x0, y1, c) * (1.0 - fx) + at(x1, y1, c) * fx;
        top * (1.0 - fy) + bot * fy
    })
}

fn shade(c: [u8; 3], k: f32) -> [u8; 3] {
    c.map(|v| (v as f32 * k).round().clamp(0.0, 255.0) as u8)
}

fn ink(bg: [u8; 3]) -> [u8; 3] {
    let luma = 0.2126 * bg[0] as f32 + 0.7152 * bg[1] as f32 + 0.0722 * bg[2] as f32;
    if luma > 140.0 {
        [0x1a, 0x18, 0x16]
    } else {
        [0xf4, 0xf1, 0xea]
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn placeholder() -> Cart {
        Cart {
            platform: slot_store::Platform::Ps1,
            stem: "Disc Test".into(),
            rom: Default::default(),
            label: None,
            famicom_label: None,
            title: String::new(),
            code: String::new(),
            shell: None,
        }
    }

    fn alpha(face: &CartFace, x: u32, y: u32) -> u8 {
        face.rgba[((y * face.w + x) * 4 + 3) as usize]
    }

    #[test]
    fn a_disc_is_round_with_a_hole_in_the_middle() {
        let face = disc_face(&placeholder(), None, Some(2));
        let c = DISC_PX / 2;
        assert_eq!(alpha(&face, 0, 0), 0, "a corner is not clear");
        assert_eq!(alpha(&face, c, c), 0, "the hole is not clear");
        assert_eq!(alpha(&face, c, DISC_PX - 10), 255, "the print is not solid");
        assert!(alpha(&face, c, c + (0.2 * c as f32) as u32) < 255, "the hub is not see-through");
    }
}
