use std::path::Path;

use slot_store::gb::Class;
use slot_store::{Cart, Platform, ShellFinish};

#[derive(Copy, Clone, PartialEq, Eq, Debug)]
pub enum Finish {
    Solid,
    Translucent,
    Glitter,
    /// Polished metal, as the gold NES carts were moulded. Not among FINISHES: no cart can be
    /// set to it, it only comes with the plastics that really had it.
    Sheen,
}

#[derive(Copy, Clone, PartialEq, Eq, Debug)]
pub struct Shell {
    pub colour: [u8; 3],
    pub finish: Finish,
}

pub const DEFAULT_SHELL: Shell = Shell {
    colour: [0x35, 0x35, 0x3a],
    finish: Finish::Solid,
};

const fn shell(colour: [u8; 3], finish: Finish) -> Shell {
    Shell { colour, finish }
}

const EXACT: &[(&str, Shell)] = &[
    ("AXV", shell([0xc2, 0x33, 0x2e], Finish::Translucent)),
    ("AXP", shell([0x2f, 0x5c, 0xc0], Finish::Translucent)),
    ("BPE", shell([0x24, 0x9c, 0x60], Finish::Translucent)),
    ("BPR", shell([0xd8, 0x52, 0x24], Finish::Solid)),
    ("BPG", shell([0x63, 0xb0, 0x44], Finish::Solid)),
    ("U3I", CLEAR),
    ("U32", CLEAR),
    ("U33", CLEAR),
    ("V49", shell([0xa9, 0x51, 0x3b], Finish::Solid)),
    ("KYGE", YOSHI),
    ("KYGP", YOSHI),
    ("RZW", shell([0x5f, 0x62, 0x64], Finish::Translucent)),
    ("RZWJ", shell([0xec, 0xee, 0xe8], Finish::Solid)),
];

const CLEAR: Shell = shell([0xd9, 0xdb, 0xd8], Finish::Translucent);
const YOSHI: Shell = shell([0x2f, 0x8f, 0x4e], Finish::Solid);

const FAMILY: &[(u8, Shell)] = &[(b'M', shell([0xc6, 0xc6, 0xc9], Finish::Solid))];

pub const DMG_SHELL: Shell = shell([0x9a, 0x97, 0x8f], Finish::Solid);

pub const DUAL_MODE_SHELL: Shell = shell([0x33, 0x30, 0x31], Finish::Solid);

pub const GB_CLEAR_SHELL: Shell = shell([0x7c, 0x7a, 0x8a], Finish::Translucent);

/// Every NES cart's grey.
pub const NES_SHELL: Shell = shell([0x8e, 0x8d, 0x8a], Finish::Solid);
/// The blue the unlicensed Color Dreams carts were moulded in.
pub const NES_BLUE_SHELL: Shell = shell([0x2b, 0x4f, 0xa6], Finish::Solid);
/// The silver Camerica's carts were moulded in, which shone as their gold did.
pub const NES_SILVER_SHELL: Shell = Shell {
    colour: [0xc3, 0xc7, 0xcd],
    finish: Finish::Sheen,
};
/// The black the unlicensed Tengen carts were moulded in.
pub const NES_BLACK_SHELL: Shell = shell([0x26, 0x26, 0x29], Finish::Solid);
/// The gold the two Zelda carts were moulded in: a polished metal, not a yellow plastic.
pub const NES_GOLD_SHELL: Shell = Shell {
    colour: [0xd0, 0xa4, 0x2c],
    finish: Finish::Sheen,
};

/// The SNES cart's lighter, cooler grey.
pub const SNES_SHELL: Shell = shell([0x95, 0x94, 0x9a], Finish::Solid);

/// The PAL and Super Famicom cart's lighter, warmer grey.
pub const SNES_PAL_SHELL: Shell = shell([0xab, 0xab, 0xa7], Finish::Solid);

/// The PlayStation's light grey. A PlayStation game is a disc, not a cart: this is what the
/// cart menu would show for its plastic, were there one.
pub const PS1_SHELL: Shell = shell([0xb4, 0xb3, 0xb0], Finish::Solid);

/// What each of FAMICOM_SHELLS is called, in the same order.
pub const FAMICOM_NAMES: [&str; 8] = [
    "Famicom yellow",
    "Famicom red",
    "Famicom blue",
    "Famicom green",
    "Famicom black",
    "Famicom cream",
    "Famicom orange",
    "Famicom pink",
];

/// Famicom carts came in many plastics. A Japanese release wears one of them, picked
/// steadily from its name: a colour in the spirit of the Famicom, not its real one.
pub const FAMICOM_SHELLS: [Shell; 8] = [
    shell([0xe3, 0xb9, 0x2d], Finish::Solid),
    shell([0xbf, 0x32, 0x2d], Finish::Solid),
    shell([0x2f, 0x5a, 0xab], Finish::Solid),
    shell([0x3b, 0x8c, 0x4c], Finish::Solid),
    shell([0x2b, 0x2a, 0x2e], Finish::Solid),
    shell([0xe6, 0xe2, 0xd6], Finish::Solid),
    shell([0xdc, 0x78, 0x2b], Finish::Solid),
    shell([0xe2, 0x8c, 0xa9], Finish::Solid),
];

const GB_CODES: &[(&str, Shell)] = &[
    ("AAU", shell([0xb3, 0x8b, 0x3a], Finish::Solid)),
    ("AAUJ", DUAL_MODE_SHELL),
    ("AAX", shell([0xa9, 0xaa, 0xa7], Finish::Solid)),
    ("AAXJ", DUAL_MODE_SHELL),
    ("BYT", CRYSTAL),
    ("BXT", CRYSTAL),
    ("KTN", KIRBY),
    ("KKK", KIRBY),
    ("KCE", shell([0x1f, 0x9f, 0xb6], Finish::Translucent)),
    ("VCA", shell([0xf0, 0xa9, 0x5e], Finish::Translucent)),
    ("VPHJ", shell([0xe2, 0xb4, 0x13], Finish::Solid)),
    ("BMG", DUAL_MODE_SHELL),
];

const GB_OVERSEAS_TITLES: &[(&str, Shell)] = &[
    ("POKEMON RED", shell([0xc0, 0x28, 0x2c], Finish::Solid)),
    ("POKEMON BLU", shell([0x2b, 0x3a, 0x88], Finish::Solid)),
    ("POKEMON YEL", shell([0xe9, 0xa8, 0x26], Finish::Solid)),
];

const CRYSTAL: Shell = shell([0x86, 0xb9, 0xbf], Finish::Glitter);
const KIRBY: Shell = shell([0xec, 0x94, 0xb4], Finish::Translucent);

/// The plastic a stored choice asks for.
fn finish_of(finish: ShellFinish) -> Finish {
    match finish {
        ShellFinish::Solid => Finish::Solid,
        ShellFinish::Clear => Finish::Translucent,
        ShellFinish::Glitter => Finish::Glitter,
        ShellFinish::Gold => Finish::Sheen,
    }
}

pub fn shell_for(cart: &Cart) -> Shell {
    match cart.platform {
        // NES and SNES carts came in their system's grey: the plastic follows the shape. Famicom
        // carts came in many colours, so theirs can be chosen.
        Platform::Nes if crate::cart::nes_famicom_of(cart) => match cart.shell {
            Some(choice) => shell(choice.colour, Finish::Solid),
            None => famicom_shell(&cart.stem),
        },
        Platform::Nes => match cart.shell {
            Some(choice) => shell(choice.colour, finish_of(choice.finish)),
            None => nes_plain_shell(&cart.stem),
        },
        Platform::Snes => match crate::cart::snes_shell_of(cart) {
            Some(crate::SnesShell::Pal) => SNES_PAL_SHELL,
            _ => SNES_SHELL,
        },
        Platform::Ps1 => PS1_SHELL,
        Platform::Gba | Platform::Gb | Platform::Gbc => match cart.shell {
            Some(choice) => shell(choice.colour, finish_of(choice.finish)),
            None if cart.platform == Platform::Gba => gba_shell_for(&cart.code),
            None => gb_cart_shell(cart),
        },
        // A PNG shell brings its own plastic. This colour is only a fallback.
        _ => shell([0x88, 0x88, 0x88], Finish::Solid),
    }
}

/// A NES cart's own plastic: grey, but gold for the two that really were. The NES library's
/// only gold carts are the Zeldas, so the name alone tells them apart.
pub fn nes_plain_shell(stem: &str) -> Shell {
    match stem.to_lowercase().contains("zelda") {
        true => NES_GOLD_SHELL,
        false => NES_SHELL,
    }
}

/// A Famicom plastic for a ROM named as a Japan-only release, NES grey for the rest: a
/// "(Japan, USA)" game came on the North American cart too, and that is the one it wears.
pub fn nes_shell_for(stem: &str) -> Shell {
    if !japan_only(stem) {
        return NES_SHELL;
    }
    famicom_shell(stem)
}

/// One of the Famicom plastics, picked steadily from the ROM's name.
pub fn famicom_shell(stem: &str) -> Shell {
    // FNV-1a: the same name always gets the same plastic.
    let hash = stem.bytes().fold(0x811c_9dc5u32, |h, b| {
        (h ^ b as u32).wrapping_mul(0x0100_0193)
    });
    FAMICOM_SHELLS[hash as usize % FAMICOM_SHELLS.len()]
}

/// A ROM named as a European or Japanese release and not a US one: it came on the rounder
/// PAL / Super Famicom cart. No-Intro "(Europe)", "(Japan)", GoodTools "(E)", "(J)".
pub fn snes_pal(stem: &str) -> bool {
    const PAL: &[&str] = &[
        "Japan",
        "Europe",
        "Germany",
        "France",
        "Spain",
        "Italy",
        "UK",
        "Australia",
        "Netherlands",
        "Sweden",
        "Scandinavia",
        "J",
        "E",
        "G",
        "F",
        "S",
        "I",
        "A",
    ];
    let mut pal = false;
    for region in region_tags(stem) {
        if PAL.contains(&region) {
            pal = true;
        } else if matches!(region, "USA" | "Canada" | "Brazil" | "World")
            // GoodTools codes with a US release: "(U)", "(JU)", "(UE)".
            || region.len() <= 3 && region.contains('U') && region.bytes().all(|b| b.is_ascii_uppercase())
        {
            return false;
        }
    }
    pal
}

fn region_tags(stem: &str) -> impl Iterator<Item = &str> {
    stem.split(['(', '['])
        .skip(1)
        .filter_map(|t| t.split([')', ']']).next())
        .flat_map(|tag| tag.split(',').map(str::trim))
}

/// A ROM named as a Japanese release: No-Intro "(Japan)" or "(Japan, USA)", GoodTools "(J)".
pub fn japanese(stem: &str) -> bool {
    stem.split(['(', '['])
        .skip(1)
        .filter_map(|t| t.split([')', ']']).next())
        .any(|tag| tag == "J" || tag.split(',').any(|r| r.trim() == "Japan"))
}

/// A ROM named as a release in some region besides Japan: No-Intro "(USA)", "(Japan, USA)",
/// "(World)", "(Europe)", GoodTools "(U)", "(JU)", "(E)".
pub fn released_outside_japan(stem: &str) -> bool {
    const ELSEWHERE: &[&str] = &[
        "USA",
        "World",
        "Europe",
        "Canada",
        "Brazil",
        "Korea",
        "Australia",
        "Germany",
        "France",
        "Spain",
        "Italy",
        "UK",
        "Asia",
    ];
    stem.split(['(', '['])
        .skip(1)
        .filter_map(|t| t.split([')', ']']).next())
        .any(|tag| {
            matches!(tag, "U" | "JU" | "UJ" | "E" | "W" | "UE" | "JUE")
                || tag.split(',').any(|r| ELSEWHERE.contains(&r.trim()))
        })
}

/// A ROM named as a Japanese release and nowhere else: "(Japan)", "(J)", not "(Japan, USA)".
pub fn japan_only(stem: &str) -> bool {
    japanese(stem) && !released_outside_japan(stem)
}

pub fn gba_shell_for(code: &str) -> Shell {
    lookup(code, EXACT, FAMILY)
}

/// The plastics of the North American Game Boy carts, by name, as `assets/gb_cases.tsv` calls them.
/// Only clear, crystal and the Kirby pink are see-through: the board and contacts show through those.
pub fn gb_case_shell(case: &str) -> Option<Shell> {
    Some(match case {
        "grey" => DMG_SHELL,
        "black" => DUAL_MODE_SHELL,
        "clear" => GB_CLEAR_SHELL,
        "red" => shell([0xc0, 0x28, 0x2c], Finish::Solid),
        "blue" => shell([0x2b, 0x3a, 0x88], Finish::Solid),
        "yellow" => shell([0xe9, 0xa8, 0x26], Finish::Solid),
        "gold" => shell([0xb3, 0x8b, 0x3a], Finish::Solid),
        "silver" => shell([0xa9, 0xaa, 0xa7], Finish::Solid),
        "crystal" => CRYSTAL,
        "kirby-pink" => KIRBY,
        "banana" => shell([0xf0, 0xc4, 0x32], Finish::Solid),
        "pink" => shell([0xe9, 0x8f, 0xb0], Finish::Solid),
        _ => return None,
    })
}

/// One game's row of `assets/gb_cases.tsv`: the plastic its North American cart was moulded in.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct GbCase {
    pub stem: &'static str,
    pub platform: &'static str,
    pub case: &'static str,
    /// "special" (the game had its own plastic), or the default of its kind: "original",
    /// "dual-mode", "colour-only".
    pub basis: &'static str,
    pub confidence: &'static str,
}

impl GbCase {
    pub fn class(&self) -> Class {
        match (self.platform, self.basis, self.case) {
            (_, "dual-mode", _) => Class::DualMode,
            (_, "colour-only", _) => Class::ColourOnly,
            ("GBC", "special", c) if gb_case_shell(c).is_some_and(|s| s.finish != Finish::Solid) => {
                Class::ColourOnly
            }
            ("GBC", _, _) => Class::DualMode,
            _ => Class::Original,
        }
    }
}

pub fn gb_cases() -> &'static [GbCase] {
    static CASES: std::sync::OnceLock<Vec<GbCase>> = std::sync::OnceLock::new();
    CASES.get_or_init(|| {
        include_str!("../assets/gb_cases.tsv")
            .lines()
            .filter(|l| !l.starts_with('#') && !l.starts_with("stem\t"))
            .filter_map(|l| {
                let mut f = l.split('\t');
                Some(GbCase {
                    stem: f.next()?,
                    platform: f.next()?,
                    case: f.next()?,
                    basis: f.next()?,
                    confidence: f.next()?,
                })
            })
            .collect()
    })
}

/// The row for a ROM named `stem` (as our labels are), if the table has one.
pub fn gb_case(stem: &str) -> Option<&'static GbCase> {
    gb_cases().iter().find(|c| c.stem == stem).or_else(|| {
        gb_cases()
            .iter()
            .find(|c| c.stem.eq_ignore_ascii_case(stem))
    })
}

/// A Game Boy cart's plastic: a game the table knows had its own plastic wears it; any other
/// goes by its header (the colours a few header codes had, else grey / black / clear for an
/// original, dual-mode or colour-only game), and with no header to read, by the table or its
/// name: No-Intro's "(GB Compatible)" is a dual-mode game, any other Color game colour-only.
pub fn gb_cart_shell(cart: &Cart) -> Shell {
    let row = gb_case(&cart.stem);
    if let Some(s) = row
        .filter(|r| r.basis == "special")
        .and_then(|r| gb_case_shell(r.case))
    {
        return s;
    }
    if slot_store::gb::cgb_flag(&cart.rom).is_some() {
        return gb_shell_for(&cart.rom);
    }
    flag_shell(gb_class(cart))
}

/// A Game Boy cart's kind: its header's colour flag, or with no header to read, the table's
/// kind for it, or its name and folder.
pub fn gb_class(cart: &Cart) -> Class {
    if slot_store::gb::cgb_flag(&cart.rom).is_some() {
        return slot_store::gb::class(&cart.rom);
    }
    if let Some(r) = gb_case(&cart.stem) {
        return r.class();
    }
    match cart.platform {
        Platform::Gbc if cart.stem.contains("GB Compatible") => Class::DualMode,
        Platform::Gbc => Class::ColourOnly,
        _ => Class::Original,
    }
}

fn gb_shell_for(rom: &Path) -> Shell {
    let Some(h) = slot_store::gb::header(rom) else {
        return flag_shell(slot_store::gb::class(rom));
    };
    let by_title = || {
        GB_OVERSEAS_TITLES
            .iter()
            .find(|(t, _)| !h.japan && *t == h.title)
            .map(|(_, s)| *s)
    };
    by_code(&h.code, GB_CODES)
        .or_else(by_title)
        .unwrap_or_else(|| flag_shell(h.class()))
}

fn flag_shell(class: Class) -> Shell {
    match class {
        Class::Original => DMG_SHELL,
        Class::DualMode => DUAL_MODE_SHELL,
        Class::ColourOnly => GB_CLEAR_SHELL,
    }
}

pub fn table_keys() -> Vec<&'static str> {
    EXACT.iter().map(|(k, _)| *k).collect()
}

pub fn gb_table_shells() -> Vec<Shell> {
    GB_CODES
        .iter()
        .chain(GB_OVERSEAS_TITLES)
        .map(|(_, s)| *s)
        .collect()
}

pub fn lookup_order_is_exact_then_family_then_default() -> bool {
    const A: Shell = shell([1, 1, 1], Finish::Solid);
    const B: Shell = shell([2, 2, 2], Finish::Solid);
    let exact = [("MSK", A)];
    let family = [(b'M', B)];
    lookup("MSKE", &exact, &family) == A
        && lookup("MPOE", &exact, &family) == B
        && lookup("ZZZZ", &exact, &family) == DEFAULT_SHELL
}

fn lookup(code: &str, exact: &[(&str, Shell)], family: &[(u8, Shell)]) -> Shell {
    if let Some(s) = by_code(code, exact) {
        return s;
    }
    if let Some(first) = code.as_bytes().first() {
        if let Some((_, s)) = family.iter().find(|(k, _)| k == first) {
            return *s;
        }
    }
    DEFAULT_SHELL
}

fn by_code(code: &str, table: &[(&str, Shell)]) -> Option<Shell> {
    let whole: String = code.chars().take(4).collect();
    let prefix: String = code.chars().take(3).collect();
    [whole, prefix]
        .iter()
        .find_map(|key| table.iter().find(|(k, _)| k == key).map(|(_, s)| *s))
}

pub fn shell_presets() -> Vec<(&'static str, Shell)> {
    const GBA: &[(&str, &str)] = &[
        ("Pokémon Ruby", "AXV"),
        ("Pokémon Sapphire", "AXP"),
        ("Pokémon Emerald", "BPE"),
        ("Pokémon FireRed", "BPR"),
        ("Pokémon LeafGreen", "BPG"),
        ("Boktai clear", "U3I"),
        ("Drill Dozer red", "V49"),
        ("Yoshi green", "KYGE"),
        ("WarioWare smoke", "RZW"),
        ("Made in Wario white", "RZWJ"),
    ];
    const GB: &[(&str, &str)] = &[
        ("Pokémon Gold", "AAU"),
        ("Pokémon Silver", "AAX"),
        ("Pokémon Crystal", "BYT"),
        ("Kirby pink", "KTN"),
        ("Command Master turquoise", "KCE"),
        ("Chee-Chai Alien orange", "VCA"),
        ("Pinball yellow", "VPHJ"),
    ];
    let mut out = vec![
        ("Game Boy grey", DMG_SHELL),
        ("Game Boy black", DUAL_MODE_SHELL),
        ("Game Boy Color clear", GB_CLEAR_SHELL),
        ("Advance charcoal", DEFAULT_SHELL),
        ("NES grey", NES_SHELL),
        ("Zelda gold", NES_GOLD_SHELL),
        ("Tengen black", NES_BLACK_SHELL),
        ("Color Dreams blue", NES_BLUE_SHELL),
        ("Camerica silver", NES_SILVER_SHELL),
        ("SNES grey", SNES_SHELL),
        ("Super Famicom grey", SNES_PAL_SHELL),
        ("Advance Video grey", FAMILY[0].1),
    ];
    out.extend(
        GBA.iter()
            .filter_map(|(n, k)| Some((*n, by_code(k, EXACT)?))),
    );
    out.extend(
        GB.iter()
            .filter_map(|(n, k)| Some((*n, by_code(k, GB_CODES)?))),
    );
    out.extend(
        [
            ("Pokémon Red", "POKEMON RED"),
            ("Pokémon Blue", "POKEMON BLU"),
            ("Pokémon Yellow", "POKEMON YEL"),
        ]
        .iter()
        .filter_map(|(n, t)| {
            let s = GB_OVERSEAS_TITLES.iter().find(|(k, _)| k == t)?.1;
            Some((*n, s))
        }),
    );
    out
}
