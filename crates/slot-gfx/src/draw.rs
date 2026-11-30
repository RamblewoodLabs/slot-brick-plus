use crate::quad::Quad;
use crate::shaders::{FILTER_FRAG, GLINT_FRAG, SPRITE_FRAG, SPRITE_VERT};
use crate::surface::{GfxError, OUT_H, OUT_W};

#[derive(Copy, Clone, PartialEq, Eq, Debug)]
pub struct TexId(usize);

#[cfg(feature = "test-support")]
impl TexId {
    pub const fn from_raw(id: usize) -> Self {
        TexId(id)
    }
}

#[derive(Copy, Clone, PartialEq, Debug)]
pub enum Draw {
    Rect {
        x: f32,
        y: f32,
        w: f32,
        h: f32,
        colour: [f32; 4],
    },
    Tex {
        x: f32,
        y: f32,
        w: f32,
        h: f32,
        tex: TexId,
        alpha: f32,
    },
    Turned {
        x: f32,
        y: f32,
        w: f32,
        h: f32,
        tex: TexId,
        alpha: f32,
        turn: f32,
    },
    Game,
    /// Part of the game picture (`src`, in canvas shares) drawn into a box with its own screen
    /// effect (`ScreenEffect::mode`): a shader's preview on the pause menu.
    Peek {
        x: f32,
        y: f32,
        w: f32,
        h: f32,
        src: [f32; 4],
        effect: crate::ScreenEffect,
    },
    Shot {
        tex: TexId,
    },
    /// Light on a see-through cart, over its face `tex` drawn at the same place: light through
    /// its edges and thin top in `tint` (the colour the plastic passes), a bright rim and a
    /// gloss streak. `light` is where the cart sits under the light, -1 (left) to 1 (right):
    /// as it moves the light moves over it.
    Glint {
        x: f32,
        y: f32,
        w: f32,
        h: f32,
        tex: TexId,
        alpha: f32,
        tint: [f32; 3],
        light: f32,
        /// Drawn before the face instead: what lies behind the cart, filtered by `tint` (the
        /// colour the plastic passes) where the face will let it show through.
        behind: bool,
    },
}

pub struct Sprites {
    prog: gl::types::GLuint,
    white: gl::types::GLuint,
    textures: Vec<gl::types::GLuint>,
    sizes: Vec<(u32, u32)>,
    glint: Glint,
    u_rect: gl::types::GLint,
    u_colour: gl::types::GLint,
    u_turn: gl::types::GLint,
}

struct Glint {
    prog: gl::types::GLuint,
    filter: gl::types::GLuint,
    f_rect: gl::types::GLint,
    f_tint: gl::types::GLint,
    f_alpha: gl::types::GLint,
    u_rect: gl::types::GLint,
    u_turn: gl::types::GLint,
    u_texel: gl::types::GLint,
    u_tint: gl::types::GLint,
    u_light: gl::types::GLint,
    u_alpha: gl::types::GLint,
}

impl Glint {
    fn new() -> Result<Self, GfxError> {
        let prog = crate::shaders::program(SPRITE_VERT, GLINT_FRAG)?;
        let at = |name: &str| crate::gl::uniform_location(prog, name);
        unsafe {
            gl::UseProgram(prog);
            gl::Uniform1i(at("u_tex"), 0);
            gl::Uniform2f(at("u_target"), OUT_W as f32, OUT_H as f32);
        }
        let filter = crate::shaders::program(SPRITE_VERT, FILTER_FRAG)?;
        let fat = |name: &str| crate::gl::uniform_location(filter, name);
        unsafe {
            gl::UseProgram(filter);
            gl::Uniform1i(fat("u_tex"), 0);
            gl::Uniform2f(fat("u_target"), OUT_W as f32, OUT_H as f32);
            gl::Uniform2f(fat("u_turn"), 1.0, 0.0);
        }
        Ok(Glint {
            prog,
            filter,
            f_rect: fat("u_rect"),
            f_tint: fat("u_tint"),
            f_alpha: fat("u_alpha"),
            u_rect: at("u_rect"),
            u_turn: at("u_turn"),
            u_texel: at("u_texel"),
            u_tint: at("u_tint"),
            u_light: at("u_light"),
            u_alpha: at("u_alpha"),
        })
    }
}

impl Sprites {
    pub fn new() -> Result<Self, GfxError> {
        let prog = crate::shaders::program(SPRITE_VERT, SPRITE_FRAG)?;
        let white = crate::gl::texture(
            1,
            1,
            gl::NEAREST,
            gl::CLAMP_TO_EDGE,
            gl::RGBA,
            Some(&[255u8; 4]),
        );
        let (u_rect, u_colour, u_turn);
        unsafe {
            gl::UseProgram(prog);
            gl::Uniform1i(crate::gl::uniform_location(prog, "u_tex"), 0);
            gl::Uniform2f(
                crate::gl::uniform_location(prog, "u_target"),
                OUT_W as f32,
                OUT_H as f32,
            );
            u_rect = crate::gl::uniform_location(prog, "u_rect");
            u_colour = crate::gl::uniform_location(prog, "u_colour");
            u_turn = crate::gl::uniform_location(prog, "u_turn");
        }
        let glint = Glint::new()?;
        Ok(Sprites {
            prog,
            white,
            textures: Vec::new(),
            sizes: Vec::new(),
            glint,
            u_rect,
            u_colour,
            u_turn,
        })
    }

    pub fn create_texture(&mut self, w: u32, h: u32, rgba: &[u8]) -> TexId {
        self.push(w, h, rgba, gl::LINEAR)
    }

    pub fn create_texture_nearest(&mut self, w: u32, h: u32, rgba: &[u8]) -> TexId {
        self.push(w, h, rgba, gl::NEAREST)
    }

    fn push(&mut self, w: u32, h: u32, rgba: &[u8], filter: gl::types::GLenum) -> TexId {
        let tex = crate::gl::texture(w, h, filter, gl::CLAMP_TO_EDGE, gl::RGBA, Some(rgba));
        self.textures.push(tex);
        self.sizes.push((w, h));
        TexId(self.textures.len() - 1)
    }

    pub fn update_texture(&mut self, id: TexId, w: u32, h: u32, rgba: &[u8]) {
        let Some(tex) = self.textures.get(id.0) else {
            return;
        };
        if rgba.len() < (w * h * 4) as usize {
            return;
        }
        if let Some(size) = self.sizes.get_mut(id.0) {
            *size = (w, h);
        }
        unsafe {
            gl::BindTexture(gl::TEXTURE_2D, *tex);
            gl::PixelStorei(gl::UNPACK_ALIGNMENT, 1);
            gl::TexImage2D(
                gl::TEXTURE_2D,
                0,
                crate::gl::internal_format(gl::RGBA),
                w as i32,
                h as i32,
                0,
                gl::RGBA,
                gl::UNSIGNED_BYTE,
                rgba.as_ptr() as *const std::ffi::c_void,
            );
        }
    }

    pub fn source(&self, id: TexId) -> Option<gl::types::GLuint> {
        self.textures.get(id.0).copied()
    }

    pub fn draw(&self, items: &[Draw], quad: &Quad) {
        unsafe {
            gl::Enable(gl::BLEND);
            gl::BlendFunc(gl::SRC_ALPHA, gl::ONE_MINUS_SRC_ALPHA);
            gl::UseProgram(self.prog);
            gl::ActiveTexture(gl::TEXTURE0);
        }
        for item in items {
            let (x, y, w, h, tex, colour, turn) = match *item {
                Draw::Rect { x, y, w, h, colour } => (x, y, w, h, self.white, colour, 0.0),
                Draw::Tex {
                    x,
                    y,
                    w,
                    h,
                    tex,
                    alpha,
                } => match self.textures.get(tex.0) {
                    Some(t) => (x, y, w, h, *t, [1.0, 1.0, 1.0, alpha], 0.0),
                    None => continue,
                },
                Draw::Turned {
                    x,
                    y,
                    w,
                    h,
                    tex,
                    alpha,
                    turn,
                } => match self.textures.get(tex.0) {
                    Some(t) => (x, y, w, h, *t, [1.0, 1.0, 1.0, alpha], turn),
                    None => continue,
                },
                Draw::Glint {
                    x,
                    y,
                    w,
                    h,
                    tex,
                    alpha,
                    tint,
                    light,
                    behind,
                } => {
                    if let (true, Some(t)) = (behind, self.textures.get(tex.0)) {
                        let g = &self.glint;
                        unsafe {
                            gl::UseProgram(g.filter);
                            gl::BindTexture(gl::TEXTURE_2D, *t);
                            gl::Uniform4f(g.f_rect, x, y, w, h);
                            gl::Uniform3f(g.f_tint, tint[0], tint[1], tint[2]);
                            gl::Uniform1f(g.f_alpha, alpha);
                            gl::BlendFunc(gl::ZERO, gl::SRC_COLOR);
                        }
                        quad.draw();
                        unsafe {
                            gl::BlendFunc(gl::SRC_ALPHA, gl::ONE_MINUS_SRC_ALPHA);
                            gl::UseProgram(self.prog);
                        }
                    } else if let (false, Some(t), Some((tw, th))) =
                        (behind, self.textures.get(tex.0), self.sizes.get(tex.0))
                    {
                        let g = &self.glint;
                        unsafe {
                            gl::UseProgram(g.prog);
                            gl::BindTexture(gl::TEXTURE_2D, *t);
                            gl::Uniform4f(g.u_rect, x, y, w, h);
                            gl::Uniform2f(g.u_turn, 1.0, 0.0);
                            gl::Uniform2f(g.u_texel, 1.0 / *tw as f32, 1.0 / *th as f32);
                            gl::Uniform3f(g.u_tint, tint[0], tint[1], tint[2]);
                            gl::Uniform1f(g.u_light, light);
                            gl::Uniform1f(g.u_alpha, alpha);
                        }
                        quad.draw();
                        unsafe { gl::UseProgram(self.prog) };
                    }
                    continue;
                }
                Draw::Game | Draw::Peek { .. } | Draw::Shot { .. } => continue,
            };
            let (cos, sin) = if turn == 0.0 {
                (1.0, 0.0)
            } else {
                (turn.cos(), turn.sin())
            };
            unsafe {
                gl::BindTexture(gl::TEXTURE_2D, tex);
                gl::Uniform4f(self.u_rect, x, y, w, h);
                gl::Uniform2f(self.u_turn, cos, sin);
                gl::Uniform4f(self.u_colour, colour[0], colour[1], colour[2], colour[3]);
            }
            quad.draw();
        }
        unsafe { gl::Disable(gl::BLEND) };
    }
}

impl Drop for Sprites {
    fn drop(&mut self) {
        unsafe {
            gl::DeleteTextures(self.textures.len() as i32, self.textures.as_ptr());
            gl::DeleteTextures(1, &self.white);
            gl::DeleteProgram(self.prog);
            gl::DeleteProgram(self.glint.prog);
            gl::DeleteProgram(self.glint.filter);
        }
    }
}
