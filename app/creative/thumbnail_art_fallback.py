from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from app.content.categories import get_category

YOUTUBE_THUMB_SIZE = (1280, 720)

_CATEGORY_GRADIENTS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    # 8 Allowed Horror & Mystery Categories for "परछाई किसकी थी?"
    "haunted_haveli": ((10, 8, 25), (90, 15, 30)),
    "witch_ghost": ((15, 20, 30), (60, 20, 80)),
    "mysterious_village": ((15, 25, 20), (70, 45, 25)),
    "locked_room_mystery": ((25, 10, 15), (100, 30, 20)),
    "missing_person": ((10, 20, 35), (40, 60, 80)),
    "mysterious_letters": ((20, 15, 10), (110, 50, 30)),
    "shocking_twist_horror": ((5, 5, 20), (120, 20, 20)),
    "paranormal_fiction": ((10, 10, 40), (40, 90, 120)),
    # Legacy fallbacks
    "horror_mystery": ((10, 10, 30), (80, 20, 40)),
    "moral": ((10, 8, 25), (90, 15, 30)),
    "village_life": ((15, 25, 20), (70, 45, 25)),
    "suspense_thriller": ((5, 5, 20), (120, 20, 20)),
    "emotional": ((90, 50, 70), (255, 180, 140)),
    "motivational": ((20, 60, 100), (255, 140, 50)),
    "royal": ((60, 20, 20), (220, 180, 60)),
    "kids": ((40, 120, 180), (255, 220, 80)),
    "adventure": ((20, 40, 90), (60, 180, 200)),
    "mythology_inspired": ((40, 25, 90), (200, 120, 40)),
    "folk_mythology": ((60, 35, 20), (180, 140, 60)),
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


def create_story_fallback_art(category_id: str, out: Path) -> Path:
    """Atmospheric dark horror silhouette poster when AI image gen is unavailable — never geometric circles."""
    get_category(category_id)  # validate id
    colors = _CATEGORY_GRADIENTS.get(category_id, ((10, 8, 25), (70, 15, 25)))
    im = _gradient(YOUTUBE_THUMB_SIZE, colors[0], colors[1])
    draw = ImageDraw.Draw(im, "RGBA")
    w, h = YOUTUBE_THUMB_SIZE

    # Atmospheric moonlight glow in upper center/left
    for r in range(180, 20, -20):
        alpha = int(45 * (1 - r / 180))
        draw.ellipse([340 - r, 200 - r, 340 + r, 200 + r], fill=(180, 210, 255, alpha))
    # Full moon disc
    draw.ellipse([340 - 45, 200 - 45, 340 + 45, 200 + 45], fill=(230, 240, 255, 220))

    if category_id == "witch_ghost":
        # Lonely highway perspective + twisted peepal tree + ghostly white figure
        draw.polygon([(520, h), (620, 420), (660, 420), (760, h)], fill=(18, 18, 28, 220))
        draw.line([(640, h), (640, 430)], fill=(200, 190, 140, 140), width=4)
        for branch in [[(200, h), (240, 420), (150, 290), (80, 220)], [(240, 420), (350, 320), (430, 250)]]:
            draw.line(branch, fill=(6, 4, 12, 240), width=10)
        draw.polygon([(890, h), (910, 430), (940, 350), (970, 430), (990, h)], fill=(220, 225, 245, 190))
        draw.ellipse([922, 370, 932, 378], fill=(255, 30, 30, 255))
        draw.ellipse([948, 370, 958, 378], fill=(255, 30, 30, 255))
    elif category_id == "mysterious_village":
        # Rural huts + distant forest torches + eerie stepwell
        huts = [(0, h), (0, 430), (160, 370), (320, 430), (420, 430), (540, 360), (680, 430), (920, 430), (1050, 350), (1200, 430), (w, 430), (w, h)]
        draw.polygon(huts, fill=(10, 12, 10, 240))
        for tx in (760, 810, 860, 910):
            draw.ellipse([tx - 12, 430, tx + 12, 465], fill=(255, 130, 30, 210))
            draw.rectangle([tx - 3, 455, tx + 3, 520], fill=(15, 10, 8, 240))
    elif category_id == "locked_room_mystery":
        # Massive chained wooden door with glowing crack
        draw.rectangle([440, 130, 840, h], fill=(35, 18, 14, 245), outline=(15, 8, 6, 255), width=8)
        draw.line([(640, 130), (640, h)], fill=(255, 120, 40, 210), width=5)
        draw.line([(420, 260), (860, 440)], fill=(120, 120, 135, 230), width=12)
        draw.line([(420, 440), (860, 260)], fill=(120, 120, 135, 230), width=12)
        draw.ellipse([615, 330, 665, 390], fill=(20, 20, 24, 255), outline=(180, 130, 50, 255), width=6)
    elif category_id == "missing_person":
        # Flickering streetlamp + rain streaks + mysterious silhouette in mist
        draw.rectangle([280, 180, 294, h], fill=(18, 22, 30, 245))
        draw.polygon([(294, 195), (360, 220), (470, h), (180, h)], fill=(255, 220, 140, 45))
        draw.polygon([(870, h), (885, 400), (920, 340), (955, 400), (975, h)], fill=(5, 8, 16, 250))
    elif category_id == "mysterious_letters":
        # Glowing parchment letter + red wax seal + candle flame
        draw.polygon([(580, 280), (980, 250), (1020, 610), (610, 640)], fill=(210, 185, 140, 225))
        for ly in range(330, 540, 32):
            draw.line([(640, ly), (940, ly - 8)], fill=(140, 25, 25, 200), width=5)
        draw.ellipse([780, 535, 835, 590], fill=(175, 15, 20, 245))
        draw.ellipse([240, 310, 275, 370], fill=(255, 175, 40, 235))
        draw.rectangle([246, 370, 269, 620], fill=(230, 215, 190, 220))
    elif category_id == "shocking_twist_horror":
        # Shattered mirror frame + split double shadow
        draw.rectangle([470, 100, 910, 640], fill=(15, 22, 38, 230), outline=(90, 95, 115, 240), width=10)
        for pt in [(470, 100), (910, 180), (470, 390), (910, 580)]:
            draw.line([(690, 360), pt], fill=(210, 225, 255, 210), width=4)
        draw.polygon([(600, 640), (620, 390), (665, 330), (710, 390), (730, 640)], fill=(5, 5, 15, 245))
        draw.polygon([(720, 640), (745, 370), (785, 315), (825, 370), (845, 640)], fill=(120, 10, 20, 185))
    elif category_id == "paranormal_fiction":
        # Ornate pendulum clock silhouette + creeping elongated wall shadow
        draw.rectangle([820, 140, 1020, 660], fill=(18, 12, 16, 245), outline=(140, 100, 45, 220), width=6)
        draw.ellipse([865, 195, 975, 305], fill=(225, 210, 175, 220))
        draw.line([(920, 250), (890, 215)], fill=(20, 10, 10, 255), width=5)
        draw.line([(920, 250), (960, 260)], fill=(20, 10, 10, 255), width=4)
        draw.polygon([(220, h), (340, 430), (460, 280), (500, 290), (420, 450), (370, h)], fill=(4, 4, 12, 235))
    else:
        # Dark silhouette of ancient haunted mansion / haveli structure in background
        haveli_pts = [
            (0, h), (0, 380), (120, 380), (140, 310), (180, 310), (200, 380),
            (380, 380), (410, 260), (450, 220), (490, 260), (520, 380),
            (700, 380), (740, 330), (780, 330), (820, 380), (1050, 380),
            (1080, 280), (1140, 280), (1170, 380), (w, 380), (w, h)
        ]
        draw.polygon(haveli_pts, fill=(8, 7, 15, 240))

        # Glowing eerie red / amber windows in the dark mansion
        window_glows = [
            (435, 280, 465, 330), (150, 330, 170, 360), (750, 345, 770, 370), (1100, 305, 1120, 345)
        ]
        for wx0, wy0, wx1, wy1 in window_glows:
            draw.rounded_rectangle([wx0, wy0, wx1, wy1], radius=8, fill=(240, 50, 20, 210))
            draw.rectangle([wx0 + 4, wy0 + 4, wx1 - 4, wy1 - 4], fill=(255, 180, 60, 230))

        # Creepy barren tree branches silhouette
        tree_branches = [
            [(150, h), (180, 450), (120, 350), (90, 280)],
            [(180, 450), (230, 370), (270, 310)],
            [(1150, h), (1110, 430), (1160, 320), (1220, 260)],
            [(1110, 430), (1060, 350), (1020, 290)]
        ]
        for branch in tree_branches:
            draw.line(branch, fill=(5, 4, 10, 230), width=6)

        # Menacing shadowy ghost figure silhouette lurking in foreground right
        ghost_pts = [
            (850, h), (860, 420), (880, 360), (910, 320), (940, 320),
            (970, 360), (990, 420), (1000, h)
        ]
        draw.polygon(ghost_pts, fill=(2, 2, 6, 250))
        draw.ellipse([900, 350, 915, 360], fill=(255, 20, 20, 255))
        draw.ellipse([935, 350, 950, 360], fill=(255, 20, 20, 255))

    # Dense atmospheric ground fog / mist layers
    for y_fog in range(h - 180, h, 20):
        alpha_fog = int(60 * ((y_fog - (h - 180)) / 180))
        draw.rectangle([0, y_fog, w, y_fog + 20], fill=(20, 30, 50, alpha_fog))

    # Heavy dark cinematic vignette around borders
    vignette = Image.new("RGBA", YOUTUBE_THUMB_SIZE, (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    for i in range(120):
        alpha = int(180 * (1 - i / 120))
        vdraw.rectangle([i, i, w - i, h - i], outline=(0, 0, 0, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), vignette).convert("RGB")

    im = im.filter(ImageFilter.GaussianBlur(radius=0.8))
    im = ImageEnhance.Contrast(im).enhance(1.22)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, format="PNG", optimize=True)
    return out
