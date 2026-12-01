from __future__ import annotations

import logging
import random
from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Any

from app.ai.providers import LLMRouter
from app.ai.story_seed_engine import StoryHistoryRegistry, StorySeed, pick_unique_seed
from app.content.categories import CATEGORIES, get_category
from app.content.category_config import load_category_config
from app.database import Repository, session_scope
from sqlalchemy import desc, select
from app.database.models import StoryProject, VideoPerformanceSnapshot
from app.youtube.recent_uploads import fetch_recent_youtube_uploads, infer_category_from_video

logger = logging.getLogger(__name__)


@dataclass
class CategorySelection:
    category_id: str
    category_name_hi: str
    legacy_genre: str
    format_mode: str
    target_duration_sec: int
    is_short: bool
    min_scenes: int
    max_scenes: int
    visual_style: str
    selection_reason: str
    topic_research: dict[str, Any]


_FALLBACK_TOPICS_BY_CATEGORY: dict[str, list[dict[str, str]]] = {
    "haunted_haveli": [
        {
            "main_topic": "हवेली का बंद कमरा: परछाई किसकी थी?",
            "audience_hook": "रात के ठीक बारह बजे, पुरानी वीरान हवेली की ऊपरी खिड़की से लाल रोशनी फूट पड़ी...",
            "conflict_and_stakes": "तीस साल से सील कमरे में राघव के परिवार के विश्वासघात और कत्ल का सच दफ़न है।",
            "planned_twist": "आईने में दिखने वाली परछाई राघव के चाचा कैलाश के तीस साल पुराने गुनाह की गवाही दे रही थी।",
        },
        {
            "main_topic": "भानगढ़ की पुरानी कोठी का रहस्य: तहखाने से आती आवाज़ें",
            "audience_hook": "हवेली के सूखे कुएँ के नीचे से आधी रात को किसी के घुँघरुओं और जंजीरों की आवाज़ आने लगी...",
            "conflict_and_stakes": "हवेली खरीदने आए विक्रम के पास सुबह तक वहां रुकने के अलावा कोई रास्ता नहीं था।",
            "planned_twist": "कोठी का पुराना चौकीदार ही उस बंद तहखाने के ज़िंदा कैदियों का आखिरी राज़दार था।",
        },
    ],
    "witch_ghost": [
        {
            "main_topic": "पीपल वाली सड़क की चुड़ैल: आधी रात का सफ़र",
            "audience_hook": "सुनसान हाईवे पर बारिश के बीच एक सफ़ेद साड़ी वाली औरत ने अचानक कार का शीशा खटखटाया...",
            "conflict_and_stakes": "लिफ्ट देने के बाद आर्यन की कार का इंजन बंद हो गया और सड़क दोनों तरफ से गायब हो गई।",
            "planned_twist": "वह औरत कोई भूत नहीं बल्कि बीस साल पहले उसी सड़क पर मारी गई गवाह की आत्मा थी जो कातिल को बेनकाब करना चाहती थी।",
        },
    ],
    "mysterious_village": [
        {
            "main_topic": "कालागढ़ गाँव का शाप: सूरज ढलते ही सन्नाटा",
            "audience_hook": "शाम के ठीक छह बजते ही पूरे गाँव के दरवाज़े अंदर से बंद हो गए और सड़कों पर एक भी इंसान नहीं बचा...",
            "conflict_and_stakes": "डॉक्यूमेंट्री बनाने आए कबीर और मीरा को रात में गाँव के वर्जित जंगल से रहस्यमयी मशालें दिखती हैं।",
            "planned_twist": "गाँव वाले किसी प्रेत से नहीं, बल्कि एक ऐसे भूमिगत सच से डरते थे जो उनके पूरे पूर्वजों के अपराध से जुड़ा था।",
        },
    ],
    "locked_room_mystery": [
        {
            "main_topic": "कमरा नंबर 13 का ताला: अंदर से चीख किसकी थी?",
            "audience_hook": "अंदर से कुंडी लगे कमरे में आधी रात को चीख गूँजी, लेकिन दरवाज़ा तोड़ने पर अंदर कोई नहीं था...",
            "conflict_and_stakes": "दीवार पर लाल स्याही से लिखा संदेश अगली सुबह की तारीख और सिद्धार्थ का नाम बता रहा था।",
            "planned_twist": "अलमारी के पीछे बना गुप्त सुरंग का रास्ता सीधे पुराने मालिक के गुप्त तहखाने में खुलता था।",
        },
    ],
    "missing_person": [
        {
            "main_topic": "लापता ट्रेन यात्री: 12 साल बाद लौटा अनजान चेहरा",
            "audience_hook": "बारह साल पहले चलती ट्रेन से गायब हुआ भाई आधी रात को ठीक उसी बरसाती कोट में दरवाज़े पर खड़ा था...",
            "conflict_and_stakes": "उसकी आवाज़ और चेहरा बिल्कुल वैसा ही था, लेकिन आईने में उसकी परछाई और यादें किसी और की थीं।",
            "planned_twist": "लौटने वाला शख्स असली भाई नहीं, बल्कि उस रात हुए ट्रेन हादसे के असली गुनहगार का हमशक्ल और राज़दार था।",
        },
    ],
    "mysterious_letters": [
        {
            "main_topic": "मुर्दा पते से आई चिट्ठी: लाल स्याही की चेतावनी",
            "audience_hook": "तीन साल पहले गुजर चुके दादाजी की लिखावट में डाकिए ने एक पीला लिफाफा दरवाज़े के नीचे सरकाया...",
            "conflict_and_stakes": "चिट्ठी में ठीक अगले दिन होने वाली दुर्घटना का समय और स्थान लिखा था।",
            "planned_twist": "चिट्ठियाँ कोई भूत नहीं भेज रहा था, बल्कि घर के पुराने डाकघर के क्लर्क ने दादाजी की आखिरी वसीयत बचाने के लिए यह जाल बुना था।",
        },
    ],
    "shocking_twist_horror": [
        {
            "main_topic": "कांच के पीछे का सच: भरोसा किस पर करें?",
            "audience_hook": "रात के दो बजे रोहन को अपने ही घर के सीसीटीवी कैमरे में खुद के पीछे खड़ा एक साया दिखाई दिया...",
            "conflict_and_stakes": "जिस दोस्त ने उसे घर से भागने की सलाह दी, उसी के बैग से ताले की नकली चाबियाँ मिलीं।",
            "planned_twist": "रोहन जिसे भूत समझकर भाग रहा था, वह दरअसल उसके अपने दिमागी सदमे और दोस्त की साज़िश का मिला-जुला सच था।",
        },
    ],
    "paranormal_fiction": [
        {
            "main_topic": "दीवार पर रेंगती परछाई: आधी रात की रुकी घड़ी",
            "audience_hook": "कमरे में कोई दूसरा इंसान नहीं था, फिर भी दीवार पर दो परछाइयाँ अलग-अलग दिशा में चल रही थीं...",
            "conflict_and_stakes": "पुराने एंटीक मार्केट से लाई गई पेंडुलम घड़ी जैसे ही तीन बजाती, कमरे की चीज़ें हवा में उठने लगतीं।",
            "planned_twist": "उस घड़ी के भीतर छिपा धातु का ताबीज़ उस कमरे में हुई पुरानी अनसुलझी मौत के समय पर अटका हुआ था।",
        },
    ],
}


class CategorySelector:
    def __init__(self, llm: LLMRouter | None = None) -> None:
        self.llm = llm or LLMRouter()
        self.config = load_category_config()
        self._yt_uploads_cache: list[dict[str, str]] | None = None

    def _recent_youtube_uploads(self) -> list[dict[str, str]]:
        if self._yt_uploads_cache is None:
            self._yt_uploads_cache = fetch_recent_youtube_uploads(100)
        return self._yt_uploads_cache

    def _recent_category_history(self, enabled: list[str], limit: int = 12) -> tuple[Counter[str], list[str]]:
        """Returns (counts, ordered_recent_categories_newest_first) combining local DB + YouTube uploads."""
        counts: Counter[str] = Counter()
        ordered: list[str] = []
        with session_scope() as session:
            rows = list(
                session.scalars(select(StoryProject).order_by(desc(StoryProject.created_at)).limit(limit))
            )
            for row in rows:
                sj = row.story_json or {}
                cid = sj.get("content_category_id") or row.genre
                if cid in CATEGORIES:
                    counts[cid] += 1
                    ordered.append(cid)

        for vid in self._recent_youtube_uploads():
            cid = infer_category_from_video(vid, enabled)
            if cid:
                counts[cid] += 1
                ordered.append(cid)
        return counts, ordered

    def _recent_category_counts(self, limit: int = 12) -> Counter[str]:
        counts, _ = self._recent_category_history(list(CATEGORIES.keys()), limit=limit)
        return counts

    def _performance_by_genre(self) -> dict[str, float]:
        """Lightweight: average views per category when analytics snapshots exist."""
        scores: dict[str, list[float]] = {}
        try:
            with session_scope() as session:
                stories = {
                    s.id: (s.story_json or {}).get("content_category_id", s.genre)
                    for s in session.scalars(select(StoryProject)).all()
                }
                from app.database.models import VideoAsset

                for snap in session.scalars(select(VideoPerformanceSnapshot)).all():
                    asset = session.get(VideoAsset, snap.video_asset_id)
                    if not asset or not asset.story_id:
                        continue
                    cid = stories.get(asset.story_id, "haunted_haveli")
                    views = float((snap.metrics or {}).get("views", 0))
                    scores.setdefault(cid, []).append(views)
        except Exception as exc:
            logger.debug("Performance by genre skipped: %s", exc)
        return {k: (sum(v) / len(v) if v else 0) for k, v in scores.items()}

    def _weighted_choice(self, enabled: list[str], weights: dict[str, float]) -> str:
        recent, ordered_recent = self._recent_category_history(enabled)
        perf = self._performance_by_genre()

        # Strictly avoid repeating the most recently uploaded categories so every day gets variety
        exclude_n = min(len(enabled) - 1, 4)
        recent_block: set[str] = set()
        for cid in ordered_recent:
            if cid in enabled and cid not in recent_block:
                recent_block.add(cid)
                if len(recent_block) >= exclude_n:
                    break

        pool = [c for c in enabled if c not in recent_block] or enabled

        # If DB + YouTube history both give no penalty signal or multiple fresh candidates exist,
        # prefer the least-used category and rotate deterministically by calendar day.
        min_count = min(recent.get(c, 0) for c in pool)
        least_used = [c for c in pool if recent.get(c, 0) == min_count]
        if len(least_used) > 1:
            return least_used[date.today().toordinal() % len(least_used)]

        adjusted: dict[str, float] = {}
        for cid in pool:
            base = weights.get(cid, get_category(cid).default_weight)
            penalty = 0.5 ** recent.get(cid, 0)
            boost = 1.0 + min(perf.get(cid, 0) / 10_000.0, 0.25)
            adjusted[cid] = max(base * penalty * boost, 0.01)
        ids = list(adjusted.keys())
        probs = [adjusted[i] for i in ids]
        return random.choices(ids, weights=probs, k=1)[0]

    def _resolve_format(self, format_override: str | None = None) -> tuple[str, int, int, bool, int, int]:
        from app.content.categories import format_duration_range
        from app.config import get_settings

        settings = get_settings()
        if format_override in ("short", "long", "extended"):
            mode = format_override
        else:
            mode = self.config.get("video_format_mode", "long")
            if settings.shorts_ratio > 0 and random.random() < settings.shorts_ratio:
                mode = "short"
            if mode == "auto":
                mode = random.choices(["long", "extended", "short"], weights=[0.7, 0.2, 0.1], k=1)[0]
        lo, hi, min_sc, max_sc = format_duration_range(mode)
        if mode == "short":
            return mode, random.randint(lo, hi), 1, True, min_sc, max_sc
        # Respect global min/max from settings but guard against min > max crash
        eff_lo = max(lo, settings.video_min_duration_sec if mode == "long" else lo)
        eff_hi = min(hi, settings.video_max_duration_sec if mode == "long" else hi)
        if eff_lo > eff_hi:
            # settings min/max inconsistent with format range — use format range directly
            eff_lo, eff_hi = lo, hi
        target = random.randint(eff_lo, eff_hi)
        return mode, target, 1, False, min_sc, max_sc

    def select(
        self, *, topic_hint: str | None = None, format_mode: str | None = None
    ) -> CategorySelection:
        manual = self.config.get("manual_category_id")
        enabled = [c for c in (self.config.get("enabled_categories") or []) if c in CATEGORIES]
        if not enabled:
            enabled = ["haunted_haveli"]

        weights = self.config.get("category_weights") or {}
        if manual and manual in enabled:
            category_id = manual
            reason = f"Manual category selected in dashboard config: {manual}"
        elif self.config.get("auto_category_selection", True):
            category_id = self._weighted_choice(enabled, weights)
            recent = dict(self._recent_category_counts())
            reason = (
                f"Auto-selected {category_id} using distribution weights, "
                f"recent mix {recent}, avoiding over-repeat."
            )
        else:
            category_id = enabled[0]
            reason = "Auto selection off; using first enabled category."

        category = get_category(category_id)
        fmt_mode, duration, aspect_dummy, is_short, min_sc, max_sc = self._resolve_format(format_mode)
        visual = self.config.get("visual_style_override") or category.visual_style

        topic = self._research_topic(category_id, category.legacy_genre, is_short, topic_hint)
        reason += f" Topic: {topic.get('main_topic', '')}. Intent: {topic.get('search_intent', '')}"

        with session_scope() as session:
            Repository(session).audit(
                "category_selected",
                "content",
                category_id,
                {"reason": reason, "topic": topic},
            )

        return CategorySelection(
            category_id=category_id,
            category_name_hi=category.name_hi,
            legacy_genre=category.legacy_genre,
            format_mode=fmt_mode,
            target_duration_sec=duration,
            is_short=is_short,
            min_scenes=min_sc,
            max_scenes=max_sc,
            visual_style=visual,
            selection_reason=reason,
            topic_research=topic,
        )

    def _research_topic(
        self, category_id: str, genre: str, is_short: bool, topic_hint: str | None = None
    ) -> dict[str, Any]:
        recent_topics: list[str] = []
        with session_scope() as session:
            for row in session.scalars(
                select(StoryProject).order_by(desc(StoryProject.created_at)).limit(15)
            ):
                sj = row.story_json or {}
                t = sj.get("title") or row.title
                if t:
                    recent_topics.append(str(t))

        for vid in self._recent_youtube_uploads():
            t = vid.get("title")
            if t and t not in recent_topics:
                recent_topics.append(t)

        history = StoryHistoryRegistry()
        for t in history.known_titles():
            if t and t not in recent_topics:
                recent_topics.append(t)

        seed = pick_unique_seed(category_id, external_titles=recent_topics, history=history)

        lessons: list[str] = []
        with session_scope() as session:
            for row in Repository(session).get_recent_lessons(10):
                lessons.append(f"[{row.category}] {row.lesson}")

        prompt = f"""You are the master horror & mystery story director for YouTube channel "परछाई किसकी थी?".
Category: {category_id} ({get_category(category_id).name_hi})
Genre: {genre}
Format: {"Short 30-60s" if is_short else "Long-form Hindi horror story video (10-15 min)"}

MANDATORY UNIQUE STORY SEED (DO NOT REUSE GENERIC CHARACTERS LIKE राघव/माया OR REPEAT PAST STORIES):
- Setting: {seed.setting_hi}
- Lead Character: {seed.protagonist_name} ({seed.protagonist_role_hi})
- Companion: {seed.companion_name} ({seed.companion_role_hi})
- Suspect/Antagonist: {seed.antagonist_name} ({seed.antagonist_role_hi})
- Catalyst Clue Object: {seed.catalyst_object_hi}
- Weather/Time: {seed.time_weather_hi}
- Twist Direction: {seed.twist_hook_hi}

STRICT PROHIBITION - REJECT FORBIDDEN CONCEPTS:
- NO romantic love stories without a horror/mystery plot.
- NO normal family dramas or artificial crying.
- NO motivational or moral lectures.
- NO comedy or lighthearted stories.
- NO ordinary village life without supernatural/mystery element.
- NO predictable cliché stories where everything is obvious.

CONCEPT REQUIREMENTS (FOR "परछाई किसकी थी?"):
1. Genuine Fear & Atmosphere: Psychological dread, eerie setting, atmospheric tension.
2. Cold Hook (First 30s): Terrifying or impossible event that hooks the audience immediately.
3. Suspense & Twists: Multiple clues, escalating stakes every 30-45s, mind-bending logical twist.
4. Indian Authenticity: Believable Indian characters, realistic dialogue, spine-chilling local lore.
5. Thumbnail Potential: High curiosity gap that forces viewers to click.

Channel lessons:
{chr(10).join(lessons) if lessons else "None yet"}

Avoid repeating these recent titles:
{", ".join(recent_topics[:10]) if recent_topics else "none"}

User topic hint (must follow if set): {topic_hint or "none"}

Pick ONE original, highly addictive topic for category {category_id}.
JSON only:
{{
  "main_topic": "Gripping Hindi topic title",
  "audience_hook": "Shocking 0-10 second opening incident or dialogue",
  "conflict_and_stakes": "Central dilemma and what characters stand to lose",
  "planned_twist": "Unexpected but logical plot reversal with planted clues",
  "search_intent": "Audience curiosity driver",
  "suggested_keywords": ["..."],
  "competition_note": "How this beats generic YouTube stories",
  "uniqueness_note": "Why this is original and addictive",
  "content_gap": "Fresh angle not covered by cliché channels"
}}"""
        try:
            response = self.llm.complete(
                prompt,
                system="You are an elite Indian story creator and YouTube retention specialist. Output valid JSON only. 100% original, unpredictable concepts only.",
                json_mode=True,
            )
            parsed = self.llm.parse_json(response.text)
            if history.is_duplicate(parsed.get("main_topic", ""), parsed.get("conflict_and_stakes", ""), external_titles=recent_topics):
                parsed["main_topic"] = f"{seed.setting_hi} का रहस्य: {parsed.get('main_topic', seed.catalyst_object_hi)}"
            parsed["story_seed"] = seed.to_dict()
            return parsed
        except Exception as exc:
            logger.warning("Topic research LLM failed: %s. Using category fallback topic.", exc)
            cat_hi = get_category(category_id).name_hi
            short_place = seed.setting_hi.split(" का ")[0].split(" की ")[0]
            short_obj = seed.catalyst_object_hi.split(" और ")[0]
            unique_title = topic_hint or f"{short_place} का अनसुलझा रहस्य: {short_obj}"
            if history.is_duplicate(unique_title, "", external_titles=recent_topics):
                unique_title = f"{seed.protagonist_name} और {short_place} का रहस्य: {short_obj}"
            return {
                "main_topic": unique_title,
                "audience_hook": f"{seed.time_weather_hi} में {seed.setting_hi} से अचानक {short_obj} की रहस्यमयी गूँज सुनाई दी...",
                "conflict_and_stakes": f"{seed.protagonist_name} और {seed.companion_name} के सामने {seed.antagonist_name} से जुड़ा खतरनाक सच खुलता है।",
                "planned_twist": seed.twist_hook_hi,
                "search_intent": f"{cat_hi} रहस्य और रोमांच की अनसुलझी घटना",
                "suggested_keywords": [cat_hi, short_place, "hindi horror story", "परछाई किसकी थी", "kahaniya"],
                "competition_note": "Original cinematic narrative",
                "uniqueness_note": f"Unique combinatorial seed {seed.seed_id}",
                "content_gap": "Cinematic twists",
                "story_seed": seed.to_dict(),
            }
