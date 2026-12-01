from __future__ import annotations

import hashlib
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from app.content.categories import get_category

YOUTUBE_THUMB_SIZE = (1280, 720)

_CATEGORY_PALETTES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
    # (sky_top, sky_horizon, accent_glow)
    "haunted_haveli": ((6, 8, 18), (22, 34, 52), (245, 115, 35)),
    "witch_ghost": ((8, 12, 24), (28, 22, 54), (170, 210, 255)),
    "mysterious_village": ((7, 14, 16), (26, 40, 34), (245, 140, 45)),
    "locked_room_mystery": ((12, 7, 10), (42, 16, 18), (255, 105, 30)),
    "missing_person": ((6, 12, 22), (18, 42, 62), (255, 200, 110)),
    "mysterious_letters": ((14, 9, 8), (48, 26, 18), (255, 165, 50)),
    "shocking_twist_horror": ((6, 6, 16), (44, 12, 22), (235, 45, 55)),
    "paranormal_fiction": ((6, 11, 22), (18, 38, 56), (255, 145, 45)),
    "horror_mystery": ((8, 8, 20), (34, 18, 34), (240, 70, 45)),
    "moral": ((10, 8, 22), (38, 18, 26), (245, 130, 50)),
    "village_life": ((9, 16, 14), (32, 36, 24), (245, 160, 60)),
    "suspense_thriller": ((5, 7, 16), (40, 14, 22), (240, 55, 55)),
    "emotional": ((18, 14, 28), (64, 38, 54), (255, 175, 120)),
    "motivational": ((10, 22, 42), (32, 54, 78), (255, 155, 65)),
    "royal": ((22, 10, 12), (62, 26, 22), (245, 195, 75)),
    "kids": ((14, 34, 58), (44, 82, 115), (255, 215, 100)),
    "adventure": ((8, 20, 38), (24, 62, 78), (110, 220, 235)),
    "mythology_inspired": ((18, 12, 38), (58, 32, 26), (255, 150, 50)),
    "folk_mythology": ((18, 14, 10), (54, 34, 22), (240, 170, 70)),
}


def _gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    im = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(h - 1, 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=color)
    return im


def _soft_glow(layer: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int) -> None:
    d = ImageDraw.Draw(layer, "RGBA")
    cx, cy = center
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=color + (alpha,))


def create_story_fallback_art(category_id: str, out: Path) -> Path:
    """Painterly atmospheric horror silhouette poster when AI image gen is unavailable."""
    get_category(category_id)
    top_col, hor_col, accent = _CATEGORY_PALETTES.get(
        category_id, ((7, 10, 20), (24, 38, 56), (245, 125, 40))
    )
    seed_int = int.from_bytes(hashlib.sha256(category_id.encode("utf-8")).digest()[:4], "big")
    rng = random.Random(seed_int)

    w, h = YOUTUBE_THUMB_SIZE
    im = _gradient(YOUTUBE_THUMB_SIZE, top_col, hor_col).convert("RGBA")

    # 1. Soft misty moon / overcast storm glow (blurred, never hard-edged circle)
    moon_x = rng.randint(240, 520)
    moon_y = rng.randint(120, 210)
    sky_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _soft_glow(sky_glow, (moon_x, moon_y), 240, (130, 170, 215), 55)
    _soft_glow(sky_glow, (moon_x, moon_y), 95, (200, 225, 250), 90)
    _soft_glow(sky_glow, (moon_x, moon_y), 32, (235, 245, 255), 150)
    # Warm doorway / lantern volumetric halo on right or left depending on category
    lamp_x = 960 if seed_int % 2 == 0 else 860
    lamp_y = rng.randint(260, 360)
    _soft_glow(sky_glow, (lamp_x, lamp_y), 220, accent, 80)
    _soft_glow(sky_glow, (lamp_x, lamp_y), 75, (255, 210, 130), 140)
    sky_glow = sky_glow.filter(ImageFilter.GaussianBlur(radius=48))
    im.alpha_composite(sky_glow)

    # 2. Distant blurred architecture / twisted trees depth silhouette
    bg_sil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_sil)
    arch_x = 180 + (seed_int % 140)
    bd.polygon(
        [
            (0, h),
            (0, 420),
            (arch_x - 80, 410),
            (arch_x, 240),
            (arch_x + 90, 200),
            (arch_x + 170, 250),
            (arch_x + 250, 415),
            (720, 445),
            (840, 210),
            (1160, 210),
            (1220, 410),
            (w, 420),
            (w, h),
        ],
        fill=(6, 7, 12, 225),
    )
    # Glowing archway / cracked doorway portal
    bd.rounded_rectangle([lamp_x - 55, 190, lamp_x + 55, h], radius=40, fill=accent + (105,))
    # Twisted tree limbs reaching across sky
    for side_x, sign in ((60, 1), (1220, -1)):
        bd.line([(side_x, h), (side_x + sign * 80, 360), (side_x + sign * 190, 180)], fill=(4, 5, 10, 235), width=22)
        bd.line([(side_x + sign * 80, 360), (side_x + sign * 240, 270)], fill=(4, 5, 10, 220), width=12)
    bg_sil = bg_sil.filter(ImageFilter.GaussianBlur(radius=9))
    im.alpha_composite(bg_sil)

    # 3. Foreground eerie cloaked silhouette + soft rim-lit eyes on right
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    fig_x = 920 + rng.randint(-40, 40)
    fd.polygon(
        [
            (fig_x - 140, h),
            (fig_x - 95, 430),
            (fig_x - 45, 325),
            (fig_x, 295),
            (fig_x + 45, 325),
            (fig_x + 95, 430),
            (fig_x + 145, h),
        ],
        fill=(4, 5, 9, 250),
    )
    fg = fg.filter(ImageFilter.GaussianBlur(radius=5))
    # Faint pinprick glowing eyes on the figure
    ed = ImageDraw.Draw(fg)
    ed.ellipse([fig_x - 20, 342, fig_x - 10, 349], fill=(235, 245, 255, 230))
    ed.ellipse([fig_x + 10, 342, fig_x + 20, 349], fill=(235, 245, 255, 230))
    im.alpha_composite(fg)

    # 4. Multi-layer volumetric drifting fog on lower third (leaves left clean for Hindi headline)
    fog = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fgd = ImageDraw.Draw(fog)
    for _ in range(14):
        fx = rng.randint(-120, w)
        fy = rng.randint(430, h + 20)
        rx = rng.randint(180, 420)
        ry = rng.randint(45, 110)
        fgd.ellipse([fx - rx, fy - ry, fx + rx, fy + ry], fill=(120, 150, 180, rng.randint(18, 42)))
    fog = fog.filter(ImageFilter.GaussianBlur(radius=42))
    im.alpha_composite(fog)

    # 5. Subtle rain streaks + film vignette + grain for photographic depth
    rain = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain)
    for _ in range(95):
        rx0 = rng.randint(0, w)
        ry0 = rng.randint(0, h)
        rlen = rng.randint(25, 65)
        rd.line([(rx0, ry0), (rx0 - 8, ry0 + rlen)], fill=(195, 215, 235, rng.randint(14, 34)), width=1)
    im.alpha_composite(rain)

    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.rectangle([0, 0, w, h], fill=(0, 0, 0, 195))
    vd.ellipse([120, 40, w - 120, h - 40], fill=(0, 0, 0, 0))
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=95))
    im = Image.alpha_composite(im, vignette).convert("RGB")

    # Light organic film grain
    grain = Image.effect_noise((w, h), 8).convert("RGB")
    im = ImageChops.blend(im, grain, alpha=0.045)
    im = ImageEnhance.Contrast(im).enhance(1.16)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, format="PNG", optimize=True)
    return out
