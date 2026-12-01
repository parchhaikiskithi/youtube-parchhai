from __future__ import annotations

import logging
import re
from typing import Any

from app.content.categories import CATEGORIES

logger = logging.getLogger(__name__)


def fetch_recent_youtube_uploads(max_results: int = 12) -> list[dict[str, str]]:
    """
    Fetch recent uploaded video titles/descriptions from the connected YouTube channel.
    Non-fatal: returns [] immediately if OAuth is unavailable, offline, or in tests.
    """
    try:
        from googleapiclient.discovery import build
        from app.youtube.oauth import YouTubeOAuth

        oauth = YouTubeOAuth()
        if not oauth._token_path().exists():
            return []
        creds = oauth.load_credentials()
        if not creds or creds.expired:
            return []

        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        ch = yt.channels().list(part="contentDetails", mine=True).execute()
        items = ch.get("items") or []
        if not items:
            return []
        uploads_id = items[0].get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if not uploads_id:
            return []

        results: list[dict[str, str]] = []
        page_token: str | None = None
        while len(results) < max_results:
            batch_size = min(50, max_results - len(results))
            pl = yt.playlistItems().list(
                part="snippet",
                playlistId=uploads_id,
                maxResults=max(1, batch_size),
                pageToken=page_token,
            ).execute()

            for it in pl.get("items") or []:
                sn = it.get("snippet") or {}
                vid = (sn.get("resourceId") or {}).get("videoId") or ""
                title = (sn.get("title") or "").strip()
                desc = (sn.get("description") or "").strip()
                if title:
                    results.append(
                        {
                            "video_id": vid,
                            "title": title,
                            "description": desc,
                            "published_at": sn.get("publishedAt") or "",
                        }
                    )
            page_token = pl.get("nextPageToken")
            if not page_token:
                break
        return results
    except Exception as exc:
        logger.debug("Skipping YouTube recent uploads lookup: %s", exc)
        return []


def infer_category_from_video(video: dict[str, Any], enabled_categories: list[str] | None = None) -> str | None:
    """Infer the content category_id from an uploaded video's title/description."""
    text = f"{video.get('title', '')}\n{video.get('description', '')}"
    lower = text.lower()
    allowed = set(enabled_categories or CATEGORIES.keys())

    # 1. Explicit machine-readable tag in description (e.g. #cat_witch_ghost or [category:witch_ghost])
    m = re.search(r"(?:\[category:|#cat_)([a-z0-9_]+)", lower)
    if m and m.group(1) in allowed:
        return m.group(1)

    # 2. Match English/Hindi category names or IDs in title/description
    for cid in allowed:
        cat = CATEGORIES.get(cid)
        if not cat:
            continue
        if cat.name_hi in text:
            return cid
        en_norm = cat.name_en.lower().replace("&", "").replace("stories", "").replace("mystery", "").strip()
        if cid.replace("_", " ") in lower or (len(en_norm) >= 6 and en_norm in lower):
            return cid

    # 3. Keyword heuristics for legacy titles
    keyword_map = {
        "haunted_haveli": ("हवेली", "haveli"),
        "witch_ghost": ("चुड़ैल", "witch", "आत्मा"),
        "mysterious_village": ("गाँव", "village"),
        "locked_room_mystery": ("बंद कमर", "कमरा नंबर", "locked room"),
        "missing_person": ("गायब", "लापता", "missing"),
        "mysterious_letters": ("चिट्ठी", "खत", "पत्र", "letter"),
        "shocking_twist_horror": ("चौंकाने वाला", "shocking twist"),
        "paranormal_fiction": ("अलौकिक", "paranormal", "परछाई"),
    }
    title_lower = (video.get("title") or "").lower()
    for cid, kws in keyword_map.items():
        if cid in allowed and any(kw in title_lower for kw in kws):
            return cid

    return None


def _parse_iso_duration_sec(raw: str | None) -> float:
    """Parse ISO-8601 duration like PT55S or PT9M38S into seconds."""
    if not raw:
        return 0.0
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$", str(raw).strip())
    if not m:
        return 0.0
    hours = float(m.group(1) or 0)
    mins = float(m.group(2) or 0)
    secs = float(m.group(3) or 0)
    return hours * 3600.0 + mins * 60.0 + secs


def count_youtube_uploads_today(
    tz_name: str = "Asia/Kolkata", format_mode: str | None = None
) -> int:
    """
    Count how many videos (all or filtered by 'short' / 'long') have already been uploaded
    OR scheduled for today's date in the given timezone on the connected YouTube channel.
    Non-fatal: returns 0 if OAuth is unavailable, offline, or in tests.
    """
    try:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        from googleapiclient.discovery import build
        from app.youtube.oauth import YouTubeOAuth

        oauth = YouTubeOAuth()
        if not oauth._token_path().exists():
            return 0
        creds = oauth.load_credentials()
        if not creds or creds.expired:
            return 0

        tz = ZoneInfo(tz_name)
        today = datetime.now(tz).date()

        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        ch = yt.channels().list(part="contentDetails", mine=True).execute()
        items = ch.get("items") or []
        if not items:
            return 0
        uploads_id = items[0].get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if not uploads_id:
            return 0

        pl = yt.playlistItems().list(
            part="snippet",
            playlistId=uploads_id,
            maxResults=15,
        ).execute()
        video_ids = [
            (it.get("snippet") or {}).get("resourceId", {}).get("videoId")
            for it in (pl.get("items") or [])
        ]
        video_ids = [vid for vid in video_ids if vid]
        if not video_ids:
            return 0

        vids_resp = yt.videos().list(part="snippet,status,contentDetails", id=",".join(video_ids)).execute()
        count = 0
        for v in vids_resp.get("items") or []:
            sn = v.get("snippet") or {}
            st = v.get("status") or {}
            cd = v.get("contentDetails") or {}
            if st.get("uploadStatus") in ("deleted", "rejected"):
                continue
            matched_today = False
            for raw_ts in (sn.get("publishedAt"), st.get("publishAt")):
                if not raw_ts:
                    continue
                try:
                    dt = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
                    if dt.astimezone(tz).date() == today:
                        matched_today = True
                        break
                except Exception:
                    continue
            if not matched_today:
                continue
            if format_mode in ("short", "long"):
                dur_sec = _parse_iso_duration_sec(cd.get("duration"))
                title_desc = f"{sn.get('title') or ''} {sn.get('description') or ''}".lower()
                is_short_vid = "#shorts" in title_desc or (0.0 < dur_sec <= 62.0)
                v_fmt = "short" if is_short_vid else "long"
                if v_fmt != format_mode:
                    continue
            count += 1
        return count
    except Exception as exc:
        logger.debug("Skipping YouTube daily upload count check: %s", exc)
        return 0
