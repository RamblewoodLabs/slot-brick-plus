use crate::surface::GfxError;

const VERT_PREAMBLE: &str = "#version 330 core\n#define attribute in\n#define varying out\n";

const FRAG_PREAMBLE: &str = "#version 330 core\n#define varying in\n\
                             #define texture2D texture\nout vec4 FRAG_COLOR;\n";

const VERT_PREAMBLE_ES: &str = if cfg!(feature = "rg280v") {
    "#version 100\n"
} else {
    ""
};
const FRAG_PREAMBLE_ES: &str = if cfg!(feature = "rg280v") {
    "#version 100\nprecision mediump float;\n#define FRAG_COLOR gl_FragColor\n"
} else {
    "#define FRAG_COLOR gl_FragColor\n"
};

pub fn program(vert: &str, frag: &str) -> Result<gl::types::GLuint, GfxError> {
    let (vp, fp) = match crate::gl::es() {
        true => (VERT_PREAMBLE_ES, FRAG_PREAMBLE_ES),
        false => (VERT_PREAMBLE, FRAG_PREAMBLE),
    };
    let brick = if cfg!(feature = "brick") {
        "#define SLOT_BRICK\n"
    } else {
        ""
    };
    crate::gl::program(&format!("{vp}{vert}"), &format!("{fp}{brick}{frag}"))
}

pub const RECT_VERT: &str = r#"
attribute vec2 a_pos;
uniform vec4 u_rect;
uniform vec2 u_target;
varying vec2 v_uv;
void main() {
    v_uv = a_pos;
    vec2 p = (u_rect.xy + a_pos * u_rect.zw) / u_target;
    gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0);
}
"#;

pub const SPRITE_VERT: &str = r#"
attribute vec2 a_pos;
uniform vec4 u_rect;
uniform vec2 u_target;
uniform vec2 u_turn;
varying vec2 v_uv;
void main() {
    v_uv = a_pos;
    vec2 mid = u_rect.zw * 0.5;
    vec2 local = a_pos * u_rect.zw - mid;
    vec2 turned = vec2(u_turn.x * local.x - u_turn.y * local.y,
                       u_turn.y * local.x + u_turn.x * local.y);
    vec2 p = (u_rect.xy + a_pos * u_rect.zw + (turned - local)) / u_target;
    gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0);
}
"#;

pub const GAME_FRAG: &str = r#"
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform sampler2D u_game;
uniform sampler2D u_paper;
uniform vec2 u_src;
uniform vec4 u_uv;
uniform float u_bright;
uniform float u_mode;
uniform float u_paper_size;
uniform vec4 u_rect;
uniform vec2 u_fbo;
uniform vec4 u_pic;
varying vec2 v_uv;
const vec3 offsets = vec3(3.141592654) * vec3(1.0 / 2.0, 1.0 / 2.0 - 2.0 / 3.0, 1.0 / 2.0 - 4.0 / 3.0);
const vec3 luma_coeff = vec3(0.2126, 0.7152, 0.0722);
float dot_weight(vec2 f, vec2 o, float bloom) {
    return exp(-4.0 * length(f - (o + vec2(0.5))) * bloom);
}
void main() {
    vec2 uv = u_uv.xy + v_uv * u_uv.zw;
    vec2 f = fract(uv * u_src);
    vec3 c = texture2D(u_game, uv).rgb;
    bool inside = all(greaterThanEqual(uv, u_pic.xy)) && all(lessThan(uv, u_pic.zw));
    if (!inside) {
#ifdef SLOT_BRICK
        c = vec3(0.0);
#endif
    } else if (u_mode > 4.5) {
        // Sharp bilinear: each game pixel keeps a crisp square middle, and only the screen
        // pixel or so where two meet is blended, so a picture at a scale that is not a whole
        // number (a GBA at 4.27x) has no uneven rows or columns, and no grid.
        vec2 scale = max(u_rect.zw * u_fbo / (u_uv.zw * u_src), vec2(1.0));
        vec2 texel = uv * u_src;
        vec2 tf = floor(texel);
        vec2 cd = texel - tf - 0.5;
        vec2 region = 0.5 - 0.5 / scale;
        vec2 p = tf + (cd - clamp(cd, -region, region)) * scale;
        vec2 i0 = floor(p);
        vec2 w = p - i0;
        vec3 s00 = texture2D(u_game, (i0 + vec2(0.5, 0.5)) / u_src).rgb;
        vec3 s10 = texture2D(u_game, (i0 + vec2(1.5, 0.5)) / u_src).rgb;
        vec3 s01 = texture2D(u_game, (i0 + vec2(0.5, 1.5)) / u_src).rgb;
        vec3 s11 = texture2D(u_game, (i0 + vec2(1.5, 1.5)) / u_src).rgb;
        c = mix(mix(s00, s10, w.x), mix(s01, s11, w.x), w.y);
    } else if (u_mode > 3.5) {
        c = pow(c, vec3(1.05));
        vec2 d = abs(f - 0.5);
        float x2 = max(d.x, d.y);
        x2 = x2 * x2;
        float x4 = x2 * x2;
        float w = 48.0 * (x4 - (8.0 / 3.0) * x4 * x2);
        w = w * (w + (1.0 - w) * 0.65) * 0.65;
        float luma = dot(c, luma_coeff);
        w = w * luma;
        c = mix(c, vec3(1.0), w);
        vec3 bg = texture2D(u_paper, (floor(gl_FragCoord.xy) + 0.5) / u_paper_size).rgb * c;
        c = mix(c, bg, dot(c, luma_coeff));
    } else if (u_mode > 2.5) {
        float bloom = mix(1.05, 0.95, dot(c, vec3(0.30, 0.59, 0.11)));
        float mid = dot_weight(f, vec2(0.0), bloom);
        float sum = 0.0;
        for (int j = -1; j <= 1; j++) {
            for (int i = -1; i <= 1; i++) {
                sum += dot_weight(f, vec2(float(i), float(j)), bloom);
            }
        }
        // 1.6.0: blend 15% of the plain pixel back so white no longer darkens as much.
        c = mix(c, mix(1.2 * c * mid, c * sum, 0.85), 0.85);
    } else if (u_mode > 1.5) {
        vec2 hp = 0.5 * u_uv.zw * u_src / (u_rect.zw * u_fbo);
        vec2 edge = max(step(f - hp, vec2(1e-4)), step(vec2(1.0) + 1e-4, f + hp));
        c *= 1.0 - 0.75 * max(edge.x, edge.y);
    } else if (u_mode > 0.5) {
        vec2 angle = f * 6.283185307;
        float yfactor = (16.0 + sin(angle.y)) / 17.0;
        vec3 xfactors = (4.0 + sin(angle.x + offsets)) / 5.0;
        c *= yfactor * xfactors;
    }
    FRAG_COLOR = vec4(c * u_bright, 1.0);
}
"#;

pub const SPRITE_FRAG: &str = r#"
precision mediump float;
uniform sampler2D u_tex;
uniform vec4 u_colour;
varying vec2 v_uv;
void main() {
    FRAG_COLOR = texture2D(u_tex, v_uv) * u_colour;
}
"#;

/// Light on a see-through cart, drawn over its face (`Draw::Glint`). Everything comes from the
/// face's own outline (its alpha), so it costs one quad and nine taps, and needs no extra map:
/// light through the thick edge that faces the light, a thin bright rim (the Fresnel edge),
/// the thin top let through, and a gloss streak, all moving with `u_light`, where the cart sits
/// under the light (-1 at the screen's left, 1 at its right, or how far it has turned).
pub const GLINT_FRAG: &str = r#"
precision mediump float;
uniform sampler2D u_tex;
uniform vec2 u_texel;
uniform vec3 u_tint;
uniform float u_light;
uniform float u_alpha;
varying vec2 v_uv;
// a see-through face's alpha is the plastic's, never under 0.35 inside its outline: anything
// over that is the cart, so the light finds its outline, not the board inside it
float cover(vec2 d) {
    return clamp(texture2D(u_tex, v_uv + d * u_texel).a / 0.35, 0.0, 1.0);
}
void main() {
    float raw = texture2D(u_tex, v_uv).a;
    float here = clamp(raw / 0.35, 0.0, 1.0);
    if (here < 0.02) {
        discard;
    }
    float l1 = cover(vec2(-2.0, 0.0));
    float r1 = cover(vec2(2.0, 0.0));
    float u1 = cover(vec2(0.0, -2.0));
    float d1 = cover(vec2(0.0, 2.0));
    float l2 = cover(vec2(-7.0, 0.0));
    float r2 = cover(vec2(7.0, 0.0));
    float u2 = cover(vec2(0.0, -7.0));
    float d2 = cover(vec2(0.0, 7.0));
    float rim = 1.0 - min(min(l1, r1), min(u1, d1));
    float thick = 1.0 - min(min(l2, r2), min(u2, d2));
    vec2 out_dir = vec2(l2 - r2, u2 - d2);
    float n = length(out_dir);
    out_dir = n > 0.01 ? out_dir / n : vec2(0.0);
    vec2 to_light = normalize(vec2(-0.3 - 0.7 * u_light, -1.0));
    float facing = max(dot(out_dir, to_light), 0.0);
    float edge = thick * (0.2 + 0.8 * facing);
    float top = 1.0 - smoothstep(0.0, 0.17, v_uv.y);
    float s = v_uv.x * 0.55 + v_uv.y - (0.62 + 0.4 * u_light);
    float gloss = exp(-s * s / 0.005) * 0.42 + exp(-(s - 0.17) * (s - 0.17) / 0.0007) * 0.26;
    // where the face lets what is behind it through, the plastic still glows with the light it
    // scatters (more than a see-through colour can carry on its own)
    float body = (1.0 - raw) * here * 0.42;
    float glow = edge * 0.5 + body + top * 0.15 * (0.6 + 0.4 * facing + 0.4 * (1.0 - abs(u_light)));
    vec3 c = mix(u_tint, vec3(1.0), clamp(gloss * 2.0 + rim * 0.6, 0.0, 1.0));
    float k = clamp(glow + gloss + rim * 0.22, 0.0, 0.8);
    FRAG_COLOR = vec4(c, k * here * u_alpha);
}
"#;

/// What lies behind a see-through cart, seen through it: drawn before its face `u_tex`, at the
/// same place, multiplying what is already there by `u_tint` (the colour the plastic passes)
/// inside the face's outline. The face, drawn over it, lets that through where it is see-through.
pub const FILTER_FRAG: &str = r#"
precision mediump float;
uniform sampler2D u_tex;
uniform vec3 u_tint;
uniform float u_alpha;
varying vec2 v_uv;
void main() {
    float inside = clamp(texture2D(u_tex, v_uv).a / 0.35, 0.0, 1.0) * u_alpha;
    FRAG_COLOR = vec4(mix(vec3(1.0), u_tint, inside), 1.0);
}
"#;

pub const BLIT_VERT: &str = r#"
attribute vec2 a_pos;
uniform vec4 u_uv;
varying vec2 v_uv;
void main() {
    v_uv = u_uv.xy + a_pos * u_uv.zw;
    gl_Position = vec4(a_pos * 2.0 - 1.0, 0.0, 1.0);
}
"#;

/// a_pos stays the viewport quad; u_rot is 0, 1, 2 or 3 quarter-turns clockwise.
pub const BLIT_VERT_ROT: &str = r#"
attribute vec2 a_pos;
uniform vec4 u_uv;
uniform float u_rot;
varying vec2 v_uv;
void main() {
    vec2 p = a_pos;
    if (u_rot > 2.5) {
        p = vec2(1.0 - p.y, p.x);
    } else if (u_rot > 1.5) {
        p = vec2(1.0 - p.x, 1.0 - p.y);
    } else if (u_rot > 0.5) {
        p = vec2(p.y, 1.0 - p.x);
    }
    v_uv = u_uv.xy + p * u_uv.zw;
    gl_Position = vec4(a_pos * 2.0 - 1.0, 0.0, 1.0);
}
"#;

pub const BLIT_FRAG: &str = r#"
precision mediump float;
uniform sampler2D u_tex;
uniform vec3 u_gain;
varying vec2 v_uv;
void main() {
    FRAG_COLOR = vec4(texture2D(u_tex, v_uv).rgb * u_gain, 1.0);
}
"#;

pub const BEZEL_FRAG: &str = r#"
precision mediump float;
uniform sampler2D u_tex;
uniform vec3 u_gain;
uniform float u_alpha;
varying vec2 v_uv;
void main() {
    vec4 c = texture2D(u_tex, v_uv);
    FRAG_COLOR = vec4(c.rgb * u_gain, c.a * u_alpha);
}
"#;
