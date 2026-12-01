from __future__ import annotations

import argparse
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.ai.story_seed_engine import StoryHistoryRegistry
from app.automation.pipeline import ContentPipeline
from app.main import cmd_generate
from app.youtube.upload_dispatch import dispatch_youtube_upload
from app.youtube.upload_queue import can_upload_today
from app.youtube.uploader import YouTubeUploader


def test_can_upload_today_blocks_when_youtube_already_has_upload(tmp_path: Path):
    empty_hist = StoryHistoryRegistry(path=tmp_path / "hist.json")
    with patch("app.ai.story_seed_engine.StoryHistoryRegistry", return_value=empty_hist):
        with patch("app.youtube.recent_uploads.count_youtube_uploads_today", return_value=1):
            with patch("app.youtube.upload_queue.session_scope") as mock_scope:
                mock_sess = MagicMock()
                mock_scope.return_value.__enter__.return_value = mock_sess
                with patch("app.youtube.upload_queue.Repository") as mock_repo_cls:
                    mock_repo_cls.return_value.uploads_today_count.return_value = 0
                    assert can_upload_today() is False


def test_can_upload_today_blocks_when_story_history_has_upload_today(tmp_path: Path):
    hist = StoryHistoryRegistry(path=tmp_path / "hist.json")
    hist.record_upload(youtube_video_id="vid_today_1", title="आज की कहानी")
    with patch("app.ai.story_seed_engine.StoryHistoryRegistry", return_value=hist):
        with patch("app.youtube.recent_uploads.count_youtube_uploads_today", return_value=0):
            with patch("app.youtube.upload_queue.session_scope") as mock_scope:
                mock_sess = MagicMock()
                mock_scope.return_value.__enter__.return_value = mock_sess
                with patch("app.youtube.upload_queue.Repository") as mock_repo_cls:
                    mock_repo_cls.return_value.uploads_today_count.return_value = 0
                    assert can_upload_today() is False


def test_pipeline_skips_when_daily_upload_limit_reached():
    with patch("app.youtube.upload_queue.can_upload_today", return_value=False):
        pipeline = ContentPipeline()
        pipeline.story_gen = MagicMock()
        res = pipeline.run(upload=True, idempotency_key="manual-test-run")
        assert res["status"] == "skipped"
        assert res["upload_status"] == "skipped_daily_limit"
        pipeline.story_gen.generate.assert_not_called()


def test_cmd_generate_exits_cleanly_when_daily_limit_skipped():
    args = argparse.Namespace(upload=True, idempotency_key="k1", category=None, topic=None)
    with patch("app.automation.pipeline.ContentPipeline") as mock_pipe_cls:
        mock_pipe_cls.return_value.run.return_value = {
            "status": "skipped",
            "upload_status": "skipped_daily_limit",
            "steps": ["skipped_daily_limit"],
        }
        cmd_generate(args)  # Must not sys.exit(1)


def test_uploader_blocks_second_upload_same_day(tmp_path: Path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"123")
    uploader = YouTubeUploader()
    with patch("app.youtube.upload_queue.can_upload_today", return_value=False):
        with pytest.raises(RuntimeError, match="Maximum daily uploads reached"):
            uploader.upload_video(1, video, {"title": "Test"}, force=False)


def test_dispatch_queues_for_tomorrow_when_daily_limit_reached(tmp_path: Path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"123")
    with patch("app.youtube.upload_dispatch.can_upload_today", return_value=False):
        with patch("app.youtube.upload_dispatch.enqueue") as mock_enq:
            mock_enq.return_value = {"id": "q1", "publish_at": "2026-12-02T15:30:00+00:00"}
            res = dispatch_youtube_upload(
                video_asset_id=1,
                video_path=video,
                thumbnail_path=None,
                metadata={"title": "Test"},
            )
            assert res["status"] == "queued"
            assert res["reason"] == "daily_quota"


def test_short_and_long_quotas_are_tracked_independently(tmp_path: Path):
    hist = StoryHistoryRegistry(path=tmp_path / "hist.json")
    hist.record_upload(youtube_video_id="short_1", title="भूतिया लिफ्ट #Shorts", format_mode="short")
    with patch("app.ai.story_seed_engine.StoryHistoryRegistry", return_value=hist):
        with patch("app.youtube.recent_uploads.count_youtube_uploads_today", return_value=0):
            with patch("app.youtube.upload_queue.session_scope") as mock_scope:
                mock_sess = MagicMock()
                mock_scope.return_value.__enter__.return_value = mock_sess
                with patch("app.youtube.upload_queue.Repository") as mock_repo_cls:
                    mock_repo_cls.return_value.uploads_today_count.return_value = 0
                    assert can_upload_today(format_mode="short") is False
                    assert can_upload_today(format_mode="long") is True


def test_publish_scheduler_uses_12pm_for_shorts_and_9pm_for_long():
    from zoneinfo import ZoneInfo
    from app.youtube.scheduler import PublishScheduler

    sched = PublishScheduler()
    short_slot = sched._slot(0, format_mode="short").astimezone(ZoneInfo("Asia/Kolkata"))
    long_slot = sched._slot(0, format_mode="long").astimezone(ZoneInfo("Asia/Kolkata"))
    assert (short_slot.hour, short_slot.minute) == (12, 0)
    assert (long_slot.hour, long_slot.minute) == (21, 0)
