//! The plastic each Game Boy / Game Boy Color game came in (assets/gb_cases.tsv), and that only a
//! see-through one shows the board and contacts, on the shelf and in the turn.
use slot_store::scan;
use slot_ui::{
    drawn_face, gb_case, gb_case_shell, gb_cases, shell_for, turn, Finish, DMG_SHELL,
    DUAL_MODE_SHELL, GB_CLEAR_SHELL,
};

fn library(roms: &[(&str, &str, Option<u8>)]) -> (tempfile::TempDir, Vec<slot_store::Cart>) {
    let d = tempfile::tempdir().expect("tempdir");
    for s in ["Games/GB", "Games/GBC", "Labels", "Saves", "States", "System"] {
        std::fs::create_dir_all(d.path().join(s)).expect("dirs");
    }
    for (dir, stem, cgb) in roms {
        // no flag: a file too short to have a header, as an unreadable ROM is
        let rom = match cgb {
            Some(f) => {
                let mut r = vec![0u8; 0x150];
                r[0x143] = *f;
                r
            }
            None => vec![0u8; 4],
        };
        let ext = if *dir == "GB" { "gb" } else { "gbc" };
        std::fs::write(d.path().join("Games").join(dir).join(format!("{stem}.{ext}")), rom)
            .expect("rom");
    }
    let carts = scan(d.path()).expect("scan");
    (d, carts)
}

fn by<'a>(carts: &'a [slot_store::Cart], stem: &str) -> &'a slot_store::Cart {
    carts.iter().find(|c| c.stem == stem).unwrap_or_else(|| panic!("{stem} not scanned"))
}

#[test]
fn every_row_names_a_plastic_and_the_kinds_have_their_defaults() {
    let rows = gb_cases();
    assert!(rows.len() >= 999, "{} rows", rows.len());
    for r in rows {
        assert!(gb_case_shell(r.case).is_some(), "{}: unknown case {}", r.stem, r.case);
        match r.basis {
            "original" => assert_eq!(r.case, "grey", "{}", r.stem),
            "dual-mode" => assert_eq!(r.case, "black", "{}", r.stem),
            "colour-only" => assert_eq!(r.case, "clear", "{}", r.stem),
            "special" => {}
            b => panic!("{}: basis {b}", r.stem),
        }
    }
}

#[test]
fn the_special_paks_wear_their_own_plastic_and_only_the_clear_ones_are_see_through() {
    let see = |stem: &str| gb_case_shell(gb_case(stem).expect(stem).case).unwrap().finish;
    assert_eq!(see("Pokemon - Crystal Version (USA, Europe) (Rev 1)"), Finish::Glitter);
    assert_eq!(see("Kirby - Tilt 'n' Tumble (USA)"), Finish::Translucent);
    for opaque in [
        "Pokemon - Gold Version (USA, Europe) (SGB Enhanced) (GB Compatible)",
        "Pokemon - Silver Version (USA, Europe) (SGB Enhanced) (GB Compatible)",
        "Pokemon - Red Version (USA, Europe) (SGB Enhanced)",
        "Pokemon - Blue Version (USA, Europe) (SGB Enhanced)",
        "Pokemon - Yellow Version - Special Pikachu Edition (USA, Europe) (CGB+SGB Enhanced)",
        "Pokemon Pinball (USA, Australia) (Rumble Version) (SGB Enhanced) (GB Compatible)",
        "Donkey Kong Land (USA, Europe) (SGB Enhanced)",
        "Legend of Zelda, The - Link's Awakening DX (USA, Europe) (Rev 2) (SGB Enhanced) (GB Compatible)",
    ] {
        assert_eq!(see(opaque), Finish::Solid, "{opaque} is opaque plastic");
    }
}

#[test]
fn a_cart_takes_its_plastic_by_name_then_header_then_kind() {
    let crystal = "Pokemon - Crystal Version (USA, Europe) (Rev 1)";
    let zelda = "Legend of Zelda, The - Link's Awakening DX (USA, Europe) (Rev 2) (SGB Enhanced) (GB Compatible)";
    let (_d, carts) = library(&[
        ("GBC", crystal, Some(0xc0)),
        ("GBC", zelda, None),
        ("GBC", "Mario Tennis (USA)", None),
        ("GBC", "Some Homebrew (GB Compatible)", None),
        ("GBC", "Other Homebrew", None),
        ("GB", "Tetris (World) (Rev 1)", None),
        ("GBC", "Unknown Dual", Some(0x80)),
    ]);
    assert_eq!(shell_for(by(&carts, crystal)).finish, Finish::Glitter);
    // no header to read: the table's kind, or the name and folder
    assert_eq!(shell_for(by(&carts, zelda)), DUAL_MODE_SHELL);
    assert_eq!(shell_for(by(&carts, "Mario Tennis (USA)")), GB_CLEAR_SHELL);
    assert_eq!(shell_for(by(&carts, "Some Homebrew (GB Compatible)")), DUAL_MODE_SHELL);
    assert_eq!(shell_for(by(&carts, "Other Homebrew")), GB_CLEAR_SHELL);
    assert_eq!(shell_for(by(&carts, "Tetris (World) (Rev 1)")), DMG_SHELL);
    assert_eq!(shell_for(by(&carts, "Unknown Dual")), DUAL_MODE_SHELL);
}

/// How much of a face is the board's green or the contacts' gold seen through `plastic`: pixels
/// whose hue has moved off the plastic's towards green or gold (light and shade keep the hue).
fn board_px(rgba: &[u8], plastic: [u8; 3]) -> usize {
    let (pr, pg, pb) = (plastic[0] as i32, plastic[1] as i32, plastic[2] as i32);
    rgba.chunks_exact(4)
        .filter(|p| p[3] > 200)
        .filter(|p| {
            let (r, g, b) = (p[0] as i32, p[1] as i32, p[2] as i32);
            (g - b) - (pg - pb) > 8 || (r - b) - (pr - pb) > 40
        })
        .count()
}

#[test]
fn only_a_see_through_pak_shows_its_board_on_the_shelf_and_in_the_turn() {
    let zelda = "Legend of Zelda, The - Link's Awakening DX (USA, Europe) (Rev 2) (SGB Enhanced) (GB Compatible)";
    let (_d, carts) = library(&[
        ("GBC", zelda, Some(0x80)),
        ("GBC", "Mario Tennis (USA)", Some(0xc0)),
        ("GBC", "Pokemon - Crystal Version (USA, Europe) (Rev 1)", Some(0xc0)),
    ]);
    for (stem, clear, dir) in [
        (zelda, false, "model-gb"),
        ("Mario Tennis (USA)", true, "model-gbc"),
        ("Pokemon - Crystal Version (USA, Europe) (Rev 1)", true, "model-gbc"),
    ] {
        let cart = by(&carts, stem);
        // the shelf face with its label slot left empty, so only plastic is counted
        let plastic = shell_for(cart).colour;
        let shelf = board_px(&drawn_face(cart, &shell_for(cart), true).rgba, plastic);
        assert_eq!(shelf > 200, clear, "{stem}: board on the shelf face {shelf} px");
        // and the turn with a plain grey label
        let png = slot_ui::shell_png::by_dir(dir).expect("shell");
        let grey = [0x80u8, 0x80, 0x80, 0xff].repeat((png.lw * png.lh) as usize);
        let faces = turn::faces(cart, Some(grey)).expect("turn");
        let most = faces.frames.iter().map(|f| board_px(&f.face.rgba, plastic)).max().unwrap_or(0);
        assert_eq!(most > 200, clear, "{stem}: board in the turn, {most} px at most");
    }
}
