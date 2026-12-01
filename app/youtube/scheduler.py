from __future__ import annotations

import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.config import get_settings

logger = logging.getLogger(__name__)


class PublishScheduler:
    """Next YouTube publish slot at configured local time (12:00 PM IST Short / 9:00 PM IST Long)."""

    def _slot(self, day_offset: int = 0, format_mode: str | None = None) -> datetime:
        settings = get_settings()
        tz = ZoneInfo(settings.timezone)
        now = datetime.now(tz)
        hour = settings.short_publish_hour if format_mode == "short" else settings.publish_hour
        minute = settings.short_publish_minute if format_mode == "short" else settings.publish_minute
        target = now.replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0,
        ) + timedelta(days=day_offset)
        return target

    def next_publish_time(self, format_mode: str | None = None) -> datetime:
        """Next publish slot in channel timezone (today if upcoming, else tomorrow)."""
        tz = ZoneInfo(get_settings().timezone)
        now = datetime.now(tz)
        target = self._slot(0, format_mode=format_mode)
        if target <= now:
            target = self._slot(1, format_mode=format_mode)
        return target.astimezone(ZoneInfo("UTC"))

    def next_slot_when_quota_exhausted(self, format_mode: str | None = None) -> datetime:
        """Earliest slot when today's upload quota is already used (always tomorrow if full)."""
        from app.youtube.upload_queue import can_upload_today

        settings = get_settings()
        full = (
            not can_upload_today(format_mode=format_mode)
            if format_mode in ("short", "long")
            else not can_upload_today()
        )

        tz = ZoneInfo(settings.timezone)
        now = datetime.now(tz)
        today_slot = self._slot(0, format_mode=format_mode)

        if full or today_slot <= now:
            return self._slot(1, format_mode=format_mode).astimezone(ZoneInfo("UTC"))
        return today_slot.astimezone(ZoneInfo("UTC"))
