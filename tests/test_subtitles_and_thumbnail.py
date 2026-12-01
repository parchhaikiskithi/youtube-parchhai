from pathlib import Path

from app.video.subtitle_generator import SubtitleGenerator
from app.video.thumbnail_generator import ThumbnailGenerator
from PIL import Image


def test_srt_generation(tmp_path):
    story = {
        "scenes": [
            {"scene_number": 1, "narration": "Hello world", "dialogue": []},
        ]
    }
    srt = SubtitleGenerator().build_from_story(
        story, [(1, 2.5)], tmp_path / "sub.srt", use_ass=False
    )
    text = srt.read_text(encoding="utf-8")
    assert "Hello world" in text
    assert "-->" in text


def test_thumbnail_variants(tmp_path):
    base = tmp_path / "base.png"
    Image.new("RGB", (800, 600), (100, 120, 180)).save(base)
    gen = ThumbnailGenerator()
    variants = gen.generate_variants(base, "Test Title", tmp_path / "thumbs", count=2)
    assert len(variants) == 2
    best = gen.pick_best(variants)
    assert best.exists()


def test_poster_thumbnail_overlay_preserves_right_badge_zone(tmp_path):
    base = tmp_path / "bright.png"
    Image.new("RGB", (1280, 720), (120, 140, 170)).save(base)
    out = tmp_path / "poster.jpg"
    ThumbnailGenerator().apply_story_overlay(
        base,
        "आधी रात की रुकी घड़ी!",
        out,
        suspense="ऋषिकेश का खौफ़नाक राज़",
        text_scheme="gold",
    )
    assert out.exists()
    with Image.open(out) as im:
        assert im.size == (1280, 720)
        # Ensure bright gold headline pixels appear in the lower-left lockup zone
        left_crop = im.crop((50, 380, 860, 690))
        gold_pixels = [
            px for px in left_crop.getdata()
            if px[0] > 210 and px[1] > 160 and px[2] < 130
        ]
        assert len(gold_pixels) > 200
        # Ensure bottom-right YouTube duration badge zone stays clean of headline text
        badge_crop = im.crop((1020, 610, 1270, 710))
        badge_gold = [
            px for px in badge_crop.getdata()
            if px[0] > 210 and px[1] > 160 and px[2] < 130
        ]
        assert len(badge_gold) == 0
