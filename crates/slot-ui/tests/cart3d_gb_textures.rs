//! Writes Slot's own drawing of the Game Boy and Game Boy Color pak faces for tools/cart3d, which
//! lays them on the front of the GB models (and the bare plastic under their drawn back), so a
//! turning cart shows exactly the face the shelf draws. Not part of the normal run:
//! Also each shape's board (what a clear shell shows) and every plastic of assets/gb_cases.tsv.
//!     CART3D_GB_TEX=tools/cart3d/textures cargo test -p slot-ui --test cart3d_gb_textures -- --ignored
use slot_store::scan;
use slot_ui::{board_behind, cart_face, drawn_face, gb_case_shell, shell_for, CartFace, DMG_SHELL};

fn save(face: &CartFace, path: &std::path::Path) {
    let f = std::fs::File::create(path).expect("create png");
    let mut e = png::Encoder::new(std::io::BufWriter::new(f), face.w, face.h);
    e.set_color(png::ColorType::Rgba);
    e.set_depth(png::BitDepth::Eight);
    e.write_header()
        .expect("png header")
        .write_image_data(&face.rgba)
        .expect("png data");
}

#[test]
#[ignore]
fn write_gb_textures() {
    let Ok(out) = std::env::var("CART3D_GB_TEX") else {
        return;
    };
    let out = std::path::PathBuf::from(out);
    std::fs::create_dir_all(&out).expect("out dir");
    let d = tempfile::tempdir().expect("tempdir");
    for s in ["Games/GB", "Games/GBC", "Labels", "Saves", "States", "System"] {
        std::fs::create_dir_all(d.path().join(s)).expect("dirs");
    }
    // the three plastics a Game Boy pak comes in: grey DMG, black dual-mode, clear GBC-only
    for (dir, stem, cgb) in [("GB", "grey", 0x00u8), ("GBC", "black", 0x80), ("GBC", "clear", 0xc0)] {
        let mut rom = vec![0u8; 0x150];
        rom[0x143] = cgb;
        std::fs::write(d.path().join("Games").join(dir).join(format!("{stem}.gb")), rom)
            .expect("rom");
    }
    for cart in scan(d.path()).expect("scan") {
        let shape = if cart.stem == "clear" { "gbc" } else { "gb" };
        let own = shell_for(&cart);
        // the model's neutral plastic (tinted per game by Slot) and the game's own, for previews
        save(&drawn_face(&cart, &DMG_SHELL, true), &out.join(format!("{shape}_front_tint.png")));
        save(&drawn_face(&cart, &DMG_SHELL, false), &out.join(format!("{shape}_bare_tint.png")));
        save(&drawn_face(&cart, &own, true), &out.join(format!("{shape}_front_{}.png", cart.stem)));
        save(&drawn_face(&cart, &own, false), &out.join(format!("{shape}_bare_{}.png", cart.stem)));
        save(&cart_face(&cart), &out.join(format!("check_{}_shelf.png", cart.stem)));
        if cart.stem != "black" {
            // what a clear shell shows behind it (turn frames' NN-board.png)
            save(&board_behind(&cart), &out.join(format!("{shape}_board.png")));
            // every plastic of assets/gb_cases.tsv on this shape, for previews
            for case in ["grey", "black", "clear", "red", "blue", "yellow", "gold", "silver", "crystal", "kirby-pink", "banana", "pink"] {
                let sh = gb_case_shell(case).expect("case");
                save(&drawn_face(&cart, &sh, true), &out.join(format!("{shape}_front_{case}.png")));
                save(&drawn_face(&cart, &sh, false), &out.join(format!("{shape}_bare_{case}.png")));
            }
        }
    }
}

/// The Game Boy Advance pak's face as Slot draws it (upstream Slot's `cart.svg`, its mouldings and
/// lettering, and the open bottom edge seen from a little below) for the GBA model's front, in the
/// neutral plastic Slot tints per game; and the board a see-through GBA shell shows.
///     CART3D_GB_TEX=tools/cart3d/textures cargo test -p slot-ui --test cart3d_gb_textures -- --ignored
#[test]
#[ignore]
fn write_gba_textures() {
    let Ok(out) = std::env::var("CART3D_GB_TEX") else {
        return;
    };
    let out = std::path::PathBuf::from(out);
    std::fs::create_dir_all(&out).expect("out dir");
    let d = tempfile::tempdir().expect("tempdir");
    for s in ["Games/GBA", "Labels", "Saves", "States", "System"] {
        std::fs::create_dir_all(d.path().join(s)).expect("dirs");
    }
    std::fs::write(d.path().join("Games/GBA/plain.gba"), vec![0u8; 0x200]).expect("rom");
    for cart in scan(d.path()).expect("scan") {
        save(&drawn_face(&cart, &DMG_SHELL, true), &out.join("gba_front_tint.png"));
        save(&board_behind(&cart), &out.join("gba_board.png"));
        save(&cart_face(&cart), &out.join("check_gba_shelf.png"));
    }
}
