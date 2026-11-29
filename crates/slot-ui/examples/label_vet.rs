//! Label QA for a release (test tooling; not on any card). Reads jobs from stdin, one per line:
//!
//!     dir  stem  label_in  raw_dir  scale  out_label  out_face  mode
//!
//! (tab-separated, `-` for none). `mode` is `check` (measure `label_in` as the shelf would show
//! it), `fit` (run the cart-art engine over `raw_dir/<media type>.png`, plus `label_in` as a
//! label scan when given, write `out_label`, then measure that) or `texture` (refit `label_in`
//! alone, as a label scan, to the window). The face PNG is the cart exactly as the shelf draws
//! it from that file. One TSV row per job goes to stdout.
use std::io::BufRead;
use std::path::{Path, PathBuf};

use slot_cartart::{Image, Kind, Source};
use slot_store::{Cart, Platform};

fn kind_of(name: &str, dir: &str) -> Option<(Kind, u8)> {
    Some(match name {
        "support-texture" => (Kind::Texture, 0),
        "support-2D" => (Kind::Photo, 0),
        "box-2D" => (Kind::Box, 0),
        "wheel-hd" => (Kind::Logo, 0),
        "wheel" => (Kind::Logo, 1),
        // An ES-DE "marquee" is the game's logo on transparency, except for arcade sets.
        "marquee" if dir != "ARCADE" => (Kind::Logo, 2),
        "marquee" => (Kind::Marquee, 0),
        "screenmarquee" => (Kind::Marquee, 1),
        _ => return None,
    })
}

fn read_png(path: &Path) -> Option<Image> {
    slot_cartart::decode_png(&std::fs::read(path).ok()?)
}

fn luma(px: &[u8]) -> f32 {
    0.299 * px[0] as f32 + 0.587 * px[1] as f32 + 0.114 * px[2] as f32
}

/// What the shelf will show, w x h RGBA, measured.
struct Metrics {
    std: f32,
    top: f32,
    bottom: f32,
    left: f32,
    right: f32,
    edge: [f32; 4],
    sharp: f32,
    dominant: f32,
}

fn measure(rgba: &[u8], w: u32, h: u32) -> Metrics {
    let (w, h) = (w as usize, h as usize);
    let l: Vec<f32> = rgba.chunks_exact(4).map(luma).collect();
    let n = l.len() as f32;
    let mean = l.iter().sum::<f32>() / n;
    let std = (l.iter().map(|v| (v - mean).powi(2)).sum::<f32>() / n).sqrt();
    let row_std = |y: usize| {
        let r = &l[y * w..(y + 1) * w];
        let m = r.iter().sum::<f32>() / w as f32;
        (r.iter().map(|v| (v - m).powi(2)).sum::<f32>() / w as f32).sqrt()
    };
    let col_std = |x: usize| {
        let c: Vec<f32> = (0..h).map(|y| l[y * w + x]).collect();
        let m = c.iter().sum::<f32>() / h as f32;
        (c.iter().map(|v| (v - m).powi(2)).sum::<f32>() / h as f32).sqrt()
    };
    const FLAT: f32 = 3.0;
    let band = |len: usize, f: &dyn Fn(usize) -> f32, rev: bool| {
        let mut k = 0;
        while k < len {
            let i = if rev { len - 1 - k } else { k };
            if f(i) >= FLAT {
                break;
            }
            k += 1;
        }
        k as f32 / len as f32
    };
    let top = band(h, &row_std, false);
    let bottom = band(h, &row_std, true);
    let left = band(w, &col_std, false);
    let right = band(w, &col_std, true);
    // Gradient energy in the outermost 2 px of each side against the whole picture's.
    let grad = |x: usize, y: usize| {
        let c = l[y * w + x];
        let gx = if x + 1 < w { (l[y * w + x + 1] - c).abs() } else { 0.0 };
        let gy = if y + 1 < h { (l[(y + 1) * w + x] - c).abs() } else { 0.0 };
        gx + gy
    };
    let mut all = 0.0f32;
    for y in 0..h {
        for x in 0..w {
            all += grad(x, y);
        }
    }
    let all = (all / n).max(0.5);
    let side = |pts: Vec<(usize, usize)>| {
        let k = pts.len().max(1) as f32;
        pts.into_iter().map(|(x, y)| grad(x, y)).sum::<f32>() / k / all
    };
    let b = 2.min(h.min(w));
    let edge = [
        side((0..b).flat_map(|y| (0..w).map(move |x| (x, y))).collect()),
        side((h - b..h.saturating_sub(1)).flat_map(|y| (0..w).map(move |x| (x, y))).collect()),
        side((0..h).flat_map(|y| (0..b).map(move |x| (x, y))).collect()),
        side((0..h).flat_map(|y| (w - b..w.saturating_sub(1)).map(move |x| (x, y))).collect()),
    ];
    let mut lap = 0.0f32;
    let mut k = 0.0f32;
    for y in 1..h.saturating_sub(1) {
        for x in 1..w.saturating_sub(1) {
            let c = l[y * w + x];
            let v = 4.0 * c - l[y * w + x - 1] - l[y * w + x + 1] - l[(y - 1) * w + x] - l[(y + 1) * w + x];
            lap += v.abs();
            k += 1.0;
        }
    }
    // The share of the picture within a small distance of its most common colour.
    let mut hist = std::collections::HashMap::<u32, u32>::new();
    for px in rgba.chunks_exact(4) {
        let key = ((px[0] as u32 >> 4) << 8) | ((px[1] as u32 >> 4) << 4) | (px[2] as u32 >> 4);
        *hist.entry(key).or_default() += 1;
    }
    let dominant = hist.values().copied().max().unwrap_or(0) as f32 / n;
    Metrics { std, top, bottom, left, right, edge, sharp: lap / k.max(1.0), dominant }
}

fn save(path: &Path, rgba: &[u8], w: u32, h: u32) {
    if let Some(dir) = path.parent() {
        let _ = std::fs::create_dir_all(dir);
    }
    let img = Image::from_rgba(w, h, rgba.to_vec()).expect("size");
    std::fs::write(path, slot_cartart::image::encode_png_rgba(&img)).expect("write");
}

fn opt(s: &str) -> Option<PathBuf> {
    (s != "-" && !s.is_empty()).then(|| PathBuf::from(s))
}

fn main() {
    println!("dir\tstem\tmode\tstatus\tlw\tlh\tsrc_w\tsrc_h\tcrop_pct\tfit\thow\tstd\tflat_t\tflat_b\tflat_l\tflat_r\tedge_t\tedge_b\tedge_l\tedge_r\tsharp\tdominant\tout_label");
    for line in std::io::stdin().lock().lines().map_while(Result::ok) {
        let f: Vec<&str> = line.split('\t').collect();
        if f.len() < 8 || f[0].starts_with('#') {
            continue;
        }
        let (dir, stem, mode) = (f[0], f[1], f[7]);
        let Some(platform) = Platform::ALL.into_iter().find(|p| p.dir_name() == dir) else {
            println!("{dir}\t{stem}\t{mode}\tbad-system");
            continue;
        };
        let scale: u32 = f[4].parse().unwrap_or(1);
        let (label_in, raw_dir, out_label, out_face) = (opt(f[2]), opt(f[3]), opt(f[5]), opt(f[6]));
        let mut cart = Cart {
            platform,
            stem: stem.to_string(),
            rom: PathBuf::from(format!("/nonexistent/{stem}")),
            label: None,
            famicom_label: None,
            title: stem.to_string(),
            code: String::new(),
            shell: None,
        };
        let (lw, lh) = slot_ui::label_size(&cart);
        let famicom = slot_ui::nes_famicom_of(&cart);
        let mut how = String::from("-");
        let mut fit_name = String::from("-");
        let label: Option<(Image, PathBuf)> = match mode {
            "check" => label_in.as_ref().and_then(|p| Some((read_png(p)?, p.clone()))),
            "fit" | "texture" => {
                let mut sources: Vec<(u8, Source)> = Vec::new();
                if let Some(p) = &label_in {
                    if let Some(img) = read_png(p) {
                        sources.push((0, Source { kind: Kind::Texture, img }));
                    }
                }
                if mode == "fit" {
                    if let Some(raw) = &raw_dir {
                        let mut files: Vec<(Kind, u8, PathBuf)> = std::fs::read_dir(raw)
                            .into_iter()
                            .flatten()
                            .flatten()
                            .filter_map(|e| {
                                let p = e.path();
                                let name = p.file_stem()?.to_string_lossy().to_string();
                                let (k, pref) = kind_of(&name, dir)?;
                                Some((k, pref, p))
                            })
                            .collect();
                        files.sort_by_key(|x| x.1);
                        for (kind, pref, path) in files {
                            if sources.iter().any(|(_, s)| s.kind == kind) {
                                continue;
                            }
                            if let Some(img) = read_png(&path) {
                                sources.push((pref, Source { kind, img }));
                            }
                        }
                    }
                }
                let sources: Vec<Source> = sources.into_iter().map(|(_, s)| s).collect();
                match slot_cartart::fit(dir, lw, lh, scale, &sources) {
                    Some(fitted) => {
                        how = fitted.how.clone();
                        fit_name = fitted.tier.name().to_string();
                        let out = out_label.clone().expect("fit needs out_label");
                        if let Some(d) = out.parent() {
                            let _ = std::fs::create_dir_all(d);
                        }
                        std::fs::write(&out, fitted.png()).expect("write label");
                        Some((fitted.img, out))
                    }
                    None => None,
                }
            }
            _ => None,
        };
        let Some((img, path)) = label else {
            if let Some(face) = &out_face {
                let plate = slot_ui::cart_face_with(&cart, None);
                save(face, &plate.rgba, plate.w, plate.h);
            }
            println!("{dir}\t{stem}\t{mode}\tnone\t{lw}\t{lh}\t0\t0\t0\t{fit_name}\t{how}\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\t0\t-");
            continue;
        };
        if famicom {
            cart.famicom_label = Some(path.clone());
        } else {
            cart.label = Some(path.clone());
        }
        // The part of the picture the shelf's fit cuts away (Famicom shows a turned one whole).
        let (from, to) = (img.w as f32 / img.h as f32, lw as f32 / lh as f32);
        let ratio = (from / to).max(to / from);
        let crop = if famicom && ratio >= 1.6 { 0.0 } else { (1.0 - 1.0 / ratio) * 100.0 };
        let shown = slot_ui::fitted_label_rgba(&cart, &img.px, img.w, img.h, lw, lh);
        let m = shown.as_ref().map(|s| measure(s, lw, lh));
        if let Some(face) = &out_face {
            let f = slot_ui::cart_face_with(&cart, shown.clone());
            save(face, &f.rgba, f.w, f.h);
        }
        let m = m.unwrap_or(Metrics { std: 0.0, top: 0.0, bottom: 0.0, left: 0.0, right: 0.0, edge: [0.0; 4], sharp: 0.0, dominant: 1.0 });
        println!(
            "{dir}\t{stem}\t{mode}\tok\t{lw}\t{lh}\t{}\t{}\t{crop:.2}\t{fit_name}\t{how}\t{:.1}\t{:.3}\t{:.3}\t{:.3}\t{:.3}\t{:.2}\t{:.2}\t{:.2}\t{:.2}\t{:.2}\t{:.3}\t{}",
            img.w, img.h, m.std, m.top, m.bottom, m.left, m.right, m.edge[0], m.edge[1], m.edge[2], m.edge[3], m.sharp, m.dominant, path.display()
        );
    }
}
