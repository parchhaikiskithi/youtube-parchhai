from __future__ import annotations

from pathlib import Path

try:
    import uharfbuzz as hb
    from freetype import FT_LOAD_RENDER, Face as FreetypeFace
    HAS_HARFBUZZ = True
except ImportError:
    hb = None
    FT_LOAD_RENDER = None
    FreetypeFace = None
    HAS_HARFBUZZ = False

from PIL import Image, ImageDraw, ImageFilter, ImageFont

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_BUNDLED_FONT = _PROJECT_ROOT / "assets" / "fonts" / "NotoSansDevanagari-Bold.ttf"


def devanagari_font_path() -> str:
    return _font_path()


def _font_path() -> str:
    candidates = [
        str(_BUNDLED_FONT),
        "/System/Library/Fonts/Supplemental/NotoSansDevanagari-Bold.ttf",
        "/System/Library/Fonts/KohinoorDevanagari-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return path
    raise FileNotFoundError("No Devanagari bold font found")


def _load_hb_face(font_path: str) -> hb.Face:
    with open(font_path, "rb") as f:
        return hb.Face(f.read())


def _shape_buffer(text: str, font_path: str, size_px: int) -> tuple[hb.Buffer, hb.Font]:
    face = _load_hb_face(font_path)
    font = hb.Font(face)
    # 26.6 fixed-point: match FreeType pixel metrics at size_px
    font.scale = (size_px * 64, size_px * 64)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return buf, font


def shaped_text_width(text: str, font_path: str, size_px: int) -> float:
    if not HAS_HARFBUZZ:
        try:
            pil_font = ImageFont.truetype(font_path, size_px)
            bbox = pil_font.getbbox(text)
            return float(bbox[2] - bbox[0])
        except Exception:
            return float(len(text) * size_px * 0.6)
    buf, _font = _shape_buffer(text, font_path, size_px)
    return sum(pos.x_advance for pos in buf.glyph_positions) / 64.0


def draw_devanagari(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    size_px: int,
    fill: tuple[int, int, int],
    *,
    font_path: str | None = None,
) -> None:
    """Render Hindi with HarfBuzz shaping (fixes शिव vs शवि matra bugs) or PIL fallback."""
    font_path = font_path or _font_path()
    if not HAS_HARFBUZZ:
        try:
            pil_font = ImageFont.truetype(font_path, size_px)
        except Exception:
            pil_font = ImageFont.load_default()
        draw.text(xy, text, font=pil_font, fill=fill)
        return

    x_start, y_baseline = xy

    buf, _hb_font = _shape_buffer(text, font_path, size_px)

    ft = FreetypeFace(font_path)
    ft.set_pixel_sizes(0, size_px)

    pen_x = x_start
    pen_y = y_baseline

    def render_glyph(gid: int, x_off: float, y_off: float) -> None:
        nonlocal pen_x
        ft.load_glyph(gid, FT_LOAD_RENDER)
        bitmap = ft.glyph.bitmap
        if not bitmap.width or not bitmap.rows:
            return
        img = Image.frombytes("L", (bitmap.width, bitmap.rows), bytes(bitmap.buffer))
        color_img = Image.new("RGBA", (bitmap.width, bitmap.rows), fill + (0,))
        color_img.putalpha(img)
        draw._image.paste(
            color_img,
            (int(pen_x + x_off + ft.glyph.bitmap_left), int(pen_y - y_off - ft.glyph.bitmap_top)),
            color_img,
        )

    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        x_off = pos.x_offset / 64.0
        y_off = pos.y_offset / 64.0
        x_advance = pos.x_advance / 64.0
        gid = info.codepoint
        render_glyph(gid, x_off, y_off)
        pen_x += x_advance


def draw_devanagari_outlined(
    img: Image.Image,
    xy: tuple[int, int],
    text: str,
    size_px: int,
    fill: tuple[int, int, int],
    *,
    font_path: str | None = None,
    stroke_px: int | None = None,
    stroke_color: tuple[int, int, int] = (8, 8, 12),
    gradient_bottom: tuple[int, int, int] | None = None,
) -> None:
    """Poster-grade soft shadow + smooth dark contour + optional vertical gradient fill."""
    font_path = font_path or _font_path()
    mask_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    mask_draw = ImageDraw.Draw(mask_layer)
    draw_devanagari(mask_draw, xy, text, size_px, (255, 255, 255), font_path=font_path)
    alpha = mask_layer.split()[3]
    bbox = alpha.getbbox()
    if not bbox:
        return

    # 1. Soft atmospheric drop shadow
    shadow_alpha = Image.new("L", img.size, 0)
    shadow_alpha.paste(alpha, (4, 7))
    shadow_alpha = shadow_alpha.filter(ImageFilter.GaussianBlur(radius=max(4, size_px // 14)))
    shadow_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow_layer.putalpha(shadow_alpha.point(lambda p: int(p * 0.88)))
    img.alpha_composite(shadow_layer)

    # 2. Smooth dark contour outline around glyphs
    stroke = stroke_px if stroke_px is not None else max(3, size_px // 20)
    if stroke > 0:
        outline_alpha = alpha.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
        outline_alpha = outline_alpha.filter(ImageFilter.GaussianBlur(radius=0.6))
        outline_layer = Image.new("RGBA", img.size, stroke_color + (0,))
        outline_layer.putalpha(outline_alpha)
        img.alpha_composite(outline_layer)

    # 3. Solid or vertical-gradient foreground fill
    fill_layer = Image.new("RGBA", img.size, fill + (0,))
    if gradient_bottom is not None:
        _, top_y, _, bot_y = bbox
        grad_h = max(bot_y - top_y, 1)
        strip = Image.new("RGBA", (1, grad_h))
        strip_px = [
            (
                int(fill[0] + (gradient_bottom[0] - fill[0]) * (row / max(grad_h - 1, 1))),
                int(fill[1] + (gradient_bottom[1] - fill[1]) * (row / max(grad_h - 1, 1))),
                int(fill[2] + (gradient_bottom[2] - fill[2]) * (row / max(grad_h - 1, 1))),
                255,
            )
            for row in range(grad_h)
        ]
        strip.putdata(strip_px)
        grad_box = strip.resize((img.size[0], grad_h), Image.Resampling.BILINEAR)
        fill_layer.paste(grad_box, (0, top_y))
    fill_layer.putalpha(alpha)
    img.alpha_composite(fill_layer)
