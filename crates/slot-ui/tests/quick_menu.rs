use slot_store::{parse_stamp, FF_SPEEDS};
use slot_ui::{
    date_time_text, quick_caret_face, quick_label_face, quick_value_face, ClockPicker, QuickRow,
    QuickValue, UndoFace, MENU_PAD,
};

fn inked(f: &UndoFace, x: u32, y: u32) -> bool {
    f.rgba[((y * f.w + x) * 4 + 3) as usize] > 128
}

fn ink_columns(f: &UndoFace) -> (u32, u32) {
    let cols: Vec<u32> = (0..f.w)
        .filter(|&x| (0..f.h).any(|y| inked(f, x, y)))
        .collect();
    (
        *cols.first().expect("an empty face"),
        *cols.last().expect("an empty face"),
    )
}

#[test]
fn the_type_sits_exactly_menu_pad_in_from_both_sides_of_its_face() {
    for f in [
        quick_label_face(QuickRow::FastForwardSound),
        quick_label_face(QuickRow::Rumble),
        quick_value_face("Off", false),
        quick_value_face(QuickValue::Speed6.text(), true),
        quick_value_face("SEP 15 16:35", true),
    ] {
        let (first, last) = ink_columns(&f);
        let right = f.w - 1 - MENU_PAD;
        assert!(
            (MENU_PAD..MENU_PAD + 4).contains(&first),
            "ink starts at {first} of {}",
            f.w
        );
        assert!(
            (right - 4..=right).contains(&last),
            "ink ends at {last} of {}",
            f.w
        );
    }
}

#[test]
fn a_long_label_is_set_as_large_as_a_short_one() {
    let tall = |f: &UndoFace| {
        (0..f.h)
            .filter(|&y| (0..f.w).any(|x| inked(f, x, y)))
            .count()
    };
    let long = tall(&quick_label_face(QuickRow::FastForwardSound));
    let short = tall(&quick_label_face(QuickRow::Rumble));
    assert!(long + 1 >= short, "{long} rows of ink against {short}");
}

#[test]
fn the_fast_forward_row_offers_the_four_ceilings_the_card_can_hold() {
    assert_eq!(FF_SPEEDS, [2, 3, 4, 6]);
    assert_eq!(
        FF_SPEEDS.map(QuickValue::speed),
        [
            Some(QuickValue::Speed2),
            Some(QuickValue::Speed3),
            Some(QuickValue::Speed4),
            Some(QuickValue::Speed6),
        ]
    );
    for other in [1, 5, 7, 9, 16, 28, 255] {
        assert_eq!(
            QuickValue::speed(other),
            None,
            "{other}x is not a value the row has"
        );
    }
}

#[test]
fn the_rows_run_in_the_order_the_user_chose() {
    #[cfg(not(feature = "brick"))]
    assert_eq!(
        QuickRow::MAIN.map(QuickRow::label),
        ["Emulation", "Gameplay", "Library", "System"]
    );
    #[cfg(not(feature = "brick"))]
    assert_eq!(
        QuickRow::SYSTEM.map(QuickRow::label),
        [
            "Date & Time",
            "Font",
            "Rumble",
            "System Sounds",
            "Low Battery Shutdown",
            "Reset Settings",
            "About"
        ]
    );
    #[cfg(all(feature = "brick", not(feature = "rg35xxsp")))]
    assert_eq!(
        QuickRow::MAIN.map(QuickRow::label),
        ["Emulation", "Gameplay", "Library", "Online", "Apps", "System"]
    );
    #[cfg(feature = "rg35xxsp")]
    assert_eq!(
        QuickRow::MAIN.map(QuickRow::label),
        ["Emulation", "Gameplay", "Library", "Online", "System"]
    );
    #[cfg(all(feature = "brick", not(feature = "rg35xxsp")))]
    assert_eq!(
        QuickRow::SYSTEM.map(QuickRow::label),
        [
            "LEDs",
            "Clock",
            "Font",
            "Rumble",
            "System Sounds",
            "Low Battery Shutdown",
            "Check for Updates",
            "Reset Settings",
            "About"
        ]
    );
    #[cfg(feature = "rg35xxsp")]
    assert_eq!(
        QuickRow::SYSTEM.map(QuickRow::label),
        [
            "Clock",
            "Font",
            "Rumble",
            "System Sounds",
            "Low Battery Shutdown",
            "Reset Settings",
            "About"
        ]
    );
    #[cfg(all(feature = "brick", not(feature = "rg35xxsp")))]
    assert_eq!(
        QuickRow::ONLINE.map(QuickRow::label),
        ["Wi-Fi", "Cart Art", "RetroAchievements", "Encore Mode", "Update"]
    );
    #[cfg(feature = "rg35xxsp")]
    assert_eq!(
        QuickRow::ONLINE.map(QuickRow::label),
        ["Wi-Fi", "Cart Art", "RetroAchievements", "Encore Mode"]
    );
    #[cfg(feature = "brick")]
    assert_eq!(
        QuickRow::CLOCK.map(QuickRow::label),
        ["Date & Time", "Auto Clock"]
    );
    // Every system has a page: the first five, then the rest in the shelves' order, then the
    // aspect every system starts from. (N64, DS and PSP are left out on the RG280V.)
    let mut screen = vec![
        "Game Boy / GBC",
        "Game Boy Advance",
        "NES",
        "SNES",
        "PlayStation",
        "Genesis / Mega Drive",
        "Master System",
        "Game Gear",
        "Arcade",
        "TurboGrafx-16",
        "Atari 2600",
        "Intellivision",
        "Atari Lynx",
        "Atari 7800",
        "Game & Watch",
        "ColecoVision",
        "Atari 5200",
        "Atari 800",
        "Vectrex",
        "Sega 32X",
    ];
    if !cfg!(feature = "rg280v") {
        screen.extend(["Nintendo 64", "Nintendo DS", "PSP"]);
    }
    screen.push("Aspect");
    assert_eq!(QuickRow::SCREEN.map(QuickRow::label).to_vec(), screen);
    // Each of them opens a page of Shader, Overlay and Aspect, and B comes back to it.
    for o in QuickRow::OTHERS {
        assert_eq!(o.screen.child(), Some(o.page[0]), "{:?}", o.platform);
        assert_eq!(o.screen.screen_of(), Some(o.platform));
        assert_eq!(o.page.map(QuickRow::label), ["Shader", "Overlay", "Aspect"]);
        assert_eq!(o.page[0].shader_of(), Some(o.platform));
        assert_eq!(o.page[1].overlay_of(), Some(o.platform));
        assert_eq!(o.page[2].aspect_of(), Some(o.platform));
        for row in o.page {
            assert_eq!(row.page(), &o.page[..], "{row:?}");
            assert_eq!(row.parent(), Some(o.screen), "{row:?}");
        }
        assert!(o.screen.opens(), "{:?}", o.platform);
        assert_eq!(o.screen.page(), &QuickRow::SCREEN[..]);
    }
    // Every system Slot can launch is reachable from Emulation, one way or another.
    let covered: Vec<slot_store::Platform> = [
        slot_store::Platform::Gba,
        slot_store::Platform::Gb,
        slot_store::Platform::Gbc,
        slot_store::Platform::Nes,
        slot_store::Platform::Snes,
        slot_store::Platform::Ps1,
    ]
    .into_iter()
    .chain(QuickRow::OTHERS.iter().map(|o| o.platform))
    .collect();
    for platform in slot_store::Platform::ALL {
        assert!(covered.contains(&platform), "{platform:?} has no Emulation page");
    }
    assert_eq!(
        QuickRow::SCREEN_GB.map(QuickRow::label),
        [
            "Shader",
            "Color Correction",
            "GB Palettes",
            "GB Overlay",
            "GBC Overlay",
            "Aspect"
        ]
    );
    assert_eq!(
        QuickRow::SCREEN_GBA.map(QuickRow::label),
        ["Shader", "Color Correction", "Overlay", "Aspect"]
    );
    assert_eq!(
        QuickRow::SCREEN_NES.map(QuickRow::label),
        ["Shader", "Overlay", "Aspect"]
    );
    assert_eq!(
        QuickRow::SCREEN_SNES.map(QuickRow::label),
        ["Shader", "Overlay", "Aspect"]
    );
    assert_eq!(
        QuickRow::SCREEN_PS1.map(QuickRow::label),
        ["Shader", "Dithering", "Overlay", "Aspect"]
    );
    // Each Overlay row picks the overlay for its own system.
    use slot_store::Platform;
    let systems: Vec<_> = QuickRow::ALL
        .into_iter()
        .filter_map(QuickRow::overlay_of)
        .collect();
    assert_eq!(
        systems,
        [
            Platform::Gb,
            Platform::Gbc,
            Platform::Gba,
            Platform::Nes,
            Platform::Snes,
            Platform::Ps1,
            Platform::Md,
            Platform::Sms,
            Platform::Gg,
            Platform::Arcade,
            Platform::Pce,
            Platform::A2600,
            Platform::Intv,
            Platform::Lynx,
            Platform::A7800,
            Platform::Gw,
            Platform::Coleco,
            Platform::A5200,
            Platform::A800,
            Platform::Vectrex,
            Platform::S32x,
            Platform::N64,
            Platform::Nds,
            Platform::Psp
        ]
    );
    assert_eq!(
        QuickRow::GAME.map(QuickRow::label),
        [
            "Fast Forward",
            "Fast Forward Sound",
            "Rewind",
            "Turbo Buttons",
            "Swap A/B",
            "Saving"
        ]
    );
    assert_eq!(
        QuickRow::SAVING.map(QuickRow::label),
        ["Auto Save", "Save on Eject"]
    );
    // A row with a page under it says A OPEN, not CHANGE.
    for row in QuickRow::ALL {
        if row.child().is_some() {
            assert!(row.opens(), "{row:?} has a page but does not open");
        }
    }
    let mut pages = vec![
        &QuickRow::MAIN[..],
        &QuickRow::SYSTEM[..],
        &QuickRow::LIBRARY[..],
        &QuickRow::SYSTEMS[..],
        &QuickRow::SOUNDS[..],
        &QuickRow::ABOUT[..],
        &QuickRow::SCREEN[..],
        &QuickRow::SCREEN_GB[..],
        &QuickRow::SCREEN_GBA[..],
        &QuickRow::SCREEN_NES[..],
        &QuickRow::SCREEN_SNES[..],
        &QuickRow::SCREEN_PS1[..],
        &QuickRow::GAME[..],
        &QuickRow::SAVING[..],
    ];
    #[cfg(feature = "brick")]
    pages.extend([&QuickRow::ONLINE[..], &QuickRow::CLOCK[..]]);
    #[cfg(all(feature = "brick", not(feature = "rg35xxsp")))]
    pages.push(&QuickRow::APPS[..]);
    for page in pages {
        for &row in page {
            assert_eq!(row.page(), page, "{row:?}");
        }
    }
}

#[test]
fn the_values_read_as_the_menu_prints_them() {
    assert_eq!(
        QuickValue::ALL.map(QuickValue::text),
        [
            "2×",
            "3×",
            "4×",
            "6×",
            "On",
            "Off",
            "LCD3x",
            "Grid",
            "Dot",
            "Simpletex",
            "Sharp",
            "Stock",
            "Low",
            "Medium",
            "High",
            "White",
            "Blue",
            "Green",
            "Amber",
            "Red",
            "Purple",
            "Steady",
            "Breathe",
            "Unavailable",
            "1 min",
            "5 min",
            "10 min",
            "3%",
            "5%",
            "10%",
            "A–Z",
            "Last Played",
            "Most Played",
            "All Games",
            "Favorites",
            "Minutes",
            "Hours",
            "Sure?",
            "Done",
            "Native",
            "4:3",
            "Full",
            "Integer",
            "Default"
        ]
    );
    assert_eq!(
        slot_store::AUTOSAVE_MINS.map(QuickValue::minutes),
        [
            Some(QuickValue::Off),
            Some(QuickValue::Min1),
            Some(QuickValue::Min5),
            Some(QuickValue::Min10)
        ]
    );
    assert_eq!(
        slot_store::BATTERY_SHUTDOWNS.map(QuickValue::percent),
        [
            Some(QuickValue::Off),
            Some(QuickValue::Percent3),
            Some(QuickValue::Percent5),
            Some(QuickValue::Percent10)
        ]
    );
    assert_eq!(QuickValue::flag(true), QuickValue::On);
    assert_eq!(QuickValue::flag(false), QuickValue::Off);
}

#[test]
fn the_date_and_time_read_as_a_month_a_day_and_the_carousels_24_hour_clock() {
    let at = |stamp: &str| date_time_text(parse_stamp(stamp).expect("a stamp"));
    assert_eq!(at("2026-09-15_16-35-00"), "SEP 15 16:35");
    assert_eq!(at("2027-01-05_04-07-59"), "JAN 5 04:07");
}

#[test]
fn a_picker_for_a_set_clock_starts_at_the_local_time_and_its_offset() {
    let utc = parse_stamp("2026-09-15_21-35-42").expect("a stamp");
    let p = ClockPicker::local(utc, -300);
    assert_eq!(p.offset_min(), -300);
    assert_eq!(
        p.secs(),
        utc - 42,
        "the picker does not show the minute it was opened in"
    );
    assert!(p.text().starts_with("2026-09-15 16:35"), "{}", p.text());
}

#[test]
fn a_value_is_grey_until_its_row_is_in_hand() {
    let inkiest = |lit| {
        let f = quick_value_face("4×", lit);
        f.rgba
            .chunks(4)
            .max_by_key(|p| p[3])
            .map(|p| [p[0], p[1], p[2]])
            .expect("an empty face")
    };
    assert_eq!(inkiest(true), [0xf6, 0xf4, 0xef]);
    assert_eq!(inkiest(false), [0x9a, 0x9a, 0xa4]);
}

#[test]
fn the_arrows_are_faces_the_height_of_a_value() {
    for right in [false, true] {
        let caret = quick_caret_face(right);
        assert!(
            caret.w > 0 && caret.rgba.chunks(4).any(|p| p[3] > 0),
            "an empty arrow"
        );
        assert_eq!(caret.h, quick_value_face("On", true).h);
    }
}

#[test]
fn a_value_gets_the_room_beside_its_label_and_less_of_it_beside_the_carets() {
    use slot_ui::{quick_caret_face, quick_label_face, quick_value_room};
    let label = quick_label_face(QuickRow::GbaOverlay).w;
    let carets = (quick_caret_face(false).w, quick_caret_face(true).w);
    let (dim, lit) = (
        quick_value_room(label, None),
        quick_value_room(label, Some(carets)),
    );
    assert!(lit > 200 && dim > lit, "dim {dim}, lit {lit}");
    // A longer label leaves less room.
    assert!(quick_value_room(quick_label_face(QuickRow::GbcOverlay).w, None) < dim);
}

#[test]
fn each_row_sits_in_all_at_its_own_index() {
    // Arrays built from QuickRow::ALL are read by QuickRow::index: the two orders must agree.
    for (i, row) in QuickRow::ALL.into_iter().enumerate() {
        assert_eq!(row.index(), i, "{row:?}");
    }
}
