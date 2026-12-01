from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from app.ai.providers.cloudflare import CloudflareQuotaExceeded, CloudflareWorkersAI
from app.ai.story_generator import StoryGenerationRequest, StoryGenerator
from app.ai.story_quality_auditor import StoryQualityAuditor
from app.content.categories import CATEGORIES
from app.content.category_selector import CategorySelector
from app.creative.thumbnail_art_fallback import create_story_fallback_art
from app.images.cloudflare_image import CloudflareImageGenerator, CloudflareImageQuotaExceeded


def test_all_8_categories_have_distinct_high_quality_fallback_stories():
    mock_llm = MagicMock()
    mock_llm.complete.side_effect = RuntimeError("offline")
    gen = StoryGenerator(llm=mock_llm)
    auditor = StoryQualityAuditor(llm=mock_llm)

    titles: set[str] = set()
    first_narrs: set[str] = set()

    for cid in CATEGORIES:
        req = StoryGenerationRequest(language="hi", genre=CATEGORIES[cid].legacy_genre, category_id=cid)
        story = gen._generate_fallback_story(req, {"main_topic": f"{CATEGORIES[cid].name_hi} रहस्य"})
        assert len(story["scenes"]) == 15, f"{cid} should have 15 scenes"
        assert story["title"] not in titles, f"Duplicate title for {cid}: {story['title']}"
        titles.add(story["title"])

        s1 = story["scenes"][0]["narration"]
        assert s1 not in first_narrs, f"Duplicate opening narration for {cid}"
        first_narrs.add(s1)

        report = auditor.audit(story)
        assert report.passed is True, f"{cid} audit failed: {report.critical_issues} | {report.feedback_for_rewrite}"
        assert report.total_score >= 85, f"{cid} scored {report.total_score}/100"
        assert report.repetition_penalty == 0, f"{cid} rep_penalty={report.repetition_penalty} issues={report.repetition_report}"
        assert report.vague_penalty == 0, f"{cid} vague_penalty={report.vague_penalty}"
        assert report.critical_issues == []


def test_category_selector_avoids_recent_youtube_categories():
    mock_llm = MagicMock()
    mock_llm.complete.side_effect = RuntimeError("offline")

    recent_yt = [
        {"video_id": "v1", "title": "Shocking Twist Horror रहस्यमयी घटना | परछाई किसकी थी?", "description": "[category:shocking_twist_horror]"},
        {"video_id": "v2", "title": "Haunted Haveli रहस्यमयी घटना | परछाई किसकी थी?", "description": ""},
        {"video_id": "v3", "title": "Witch Ghost रहस्यमयी घटना | परछाई किसकी थी?", "description": ""},
        {"video_id": "v4", "title": "Missing Person रहस्यमयी घटना | परछाई किसकी थी?", "description": ""},
    ]

    with patch("app.content.category_selector.fetch_recent_youtube_uploads", return_value=recent_yt):
        selector = CategorySelector(llm=mock_llm)
        # Simulate clean DB with empty StoryProject counts while YouTube has the 4 recent categories
        with patch("app.content.category_selector.session_scope") as mock_scope:
            mock_sess = MagicMock()
            mock_sess.scalars.return_value = []
            mock_scope.return_value.__enter__.return_value = mock_sess
            sel = selector.select()

    assert sel.category_id not in {"shocking_twist_horror", "haunted_haveli", "witch_ghost", "missing_person"}
    # Ensure fallback topic has no raw English category prefix
    assert "Shocking Twist Horror" not in sel.topic_research["main_topic"]
    assert "Mysterious" not in sel.topic_research["main_topic"]


def test_cloudflare_quota_exceeded_propagates_immediately():
    provider = CloudflareWorkersAI()
    provider.settings.cloudflare_account_id = "acc"
    provider.settings.cloudflare_api_token = "tok"

    resp_429 = MagicMock()
    resp_429.status_code = 429
    resp_429.text = '{"errors":[{"message":"AiError: you have used up your daily free allocation of 10,000 neurons"}]}'

    with patch("httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.__enter__.return_value = mock_client
        mock_client.post.return_value = resp_429
        mock_client_cls.return_value = mock_client

        try:
            provider.complete("hello")
            assert False, "Expected CloudflareQuotaExceeded"
        except CloudflareQuotaExceeded:
            pass
        # Must fail immediately on the 1st call (no model loop, no tenacity retry)
        assert mock_client.post.call_count == 1


def test_cloudflare_flux_omits_seed_and_raises_on_neuron_quota(tmp_path: Path):
    gen = CloudflareImageGenerator()
    gen.settings.cloudflare_account_id = "acc"
    gen.settings.cloudflare_api_token = "tok"
    gen.settings.cloudflare_image_model = "@cf/black-forest-labs/flux-1-schnell"

    resp_429 = MagicMock()
    resp_429.status_code = 429
    resp_429.text = '{"errors":[{"message":"AiError: you have used up your daily free allocation of 10,000 neurons"}]}'

    with patch("httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.__enter__.return_value = mock_client
        mock_client.post.return_value = resp_429
        mock_client_cls.return_value = mock_client

        try:
            gen.generate("haunted street", tmp_path / "out.png", (1280, 720), seed=12345)
            assert False, "Expected CloudflareImageQuotaExceeded"
        except CloudflareImageQuotaExceeded:
            pass
        payload = mock_client.post.call_args[1]["json"]
        assert "seed" not in payload
        assert mock_client.post.call_count == 1


def test_fallback_thumbnail_art_differs_across_categories(tmp_path: Path):
    hashes: set[bytes] = set()
    for cid in CATEGORIES:
        p = tmp_path / f"{cid}.png"
        create_story_fallback_art(cid, p)
        assert p.exists()
        hashes.add(p.read_bytes())
    assert len(hashes) == len(CATEGORIES)
