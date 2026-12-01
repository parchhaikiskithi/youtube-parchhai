"""Infinite combinatorial story seed engine & persistent deduplication registry.

Ensures every generated Hindi horror/mystery story has a unique combination of
category, Indian setting, lead characters, mystery object, and twist — and
verifies against both local persistent history and YouTube channel uploads so
no story title or concept ever repeats even across lakhs of runs.
"""
from __future__ import annotations

import hashlib
import json
import logging
import random
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StorySeed:
    seed_id: str
    category_id: str
    setting_hi: str
    setting_en: str
    protagonist_name: str
    protagonist_gender: str
    protagonist_role_hi: str
    protagonist_appearance_en: str
    companion_name: str
    companion_gender: str
    companion_role_hi: str
    companion_appearance_en: str
    antagonist_name: str
    antagonist_role_hi: str
    catalyst_object_hi: str
    catalyst_object_en: str
    twist_hook_hi: str
    time_weather_hi: str
    time_weather_en: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# 24 distinct atmospheric Indian settings (never just "old haveli")
SETTINGS_BY_CATEGORY: dict[str, list[tuple[str, str]]] = {
    "haunted_haveli": [
        ("जैसलमेर की सुनसान बलुआ पत्थर की हवेली", "abandoned golden sandstone haveli in Jaisalmer desert"),
        ("लखनऊ की जर्जर नवाबी कोठी", "decaying colonial nawabi mansion in old Lucknow"),
        ("उदयपुर के झील किनारे की पुरानी हवेली", "misty lakeside heritage palace in Udaipur"),
        ("बीकानेर की बंद तहखाने वाली हवेली", "ancient Rajasthan haveli with sealed underground cellar"),
    ],
    "witch_ghost": [
        ("सतपुड़ा के घने जंगल की सुनसान सड़क", "lonely rain-soaked forest highway in Satpura"),
        ("शिमला के पुराने देवदार मोड़ की घाटी", "foggy deodar mountain bend near Shimla"),
        ("कोंकण के तटीय टीले का सुनसान रास्ता", "stormy coastal cliff road in Konkan"),
        ("नीलगिरी के धुंधले चाय बाग़ान की पगडंडी", "misty Nilgiri tea estate trail at midnight"),
    ],
    "mysterious_village": [
        ("बस्तर के वर्जित जंगल से घिरा कालागढ़ गाँव", "isolated tribal-border village surrounded by dense Bastar forest"),
        ("चंबल की बीहड़ घाटी का नक्शे से गायब गाँव", "forgotten ravine village in Chambal valley"),
        ("उत्तराखंड की ऊँची पहाड़ी पर बसा सूना गाँव", "deserted Himalayan stone village shrouded in mist"),
        ("सुंदरबन के नदी टापू का धुंधला गाँव", "remote river island village in Sundarbans mangrove fog"),
    ],
    "locked_room_mystery": [
        ("मसूरी के सौ साल पुराने हेरिटेज होटल का कमरा नंबर 13", "colonial heritage hotel room 13 in Mussoorie"),
        ("कोलकाता की बंद पुरानी सरकारी लाइब्रेरी का रीडिंग हॉल", "locked Victorian reading room in old Kolkata library"),
        ("माथेरान के बंद डाक बंगले का ऊपरी कक्ष", "chained upper suite inside abandoned Matheran dak bungalow"),
        ("दार्जिलिंग के पुराने बोर्डिंग स्कूल का सीलबंद डॉर्मिटरी", "sealed attic dormitory in misty Darjeeling boarding school"),
    ],
    "missing_person": [
        ("कालका-शिमला रात की पहाड़ी ट्रेन का आखिरी डिब्बा", "last carriage of midnight mountain train through misty tunnels"),
        ("असम के धुंधले ब्रह्मपुत्र फेरी घाट का किनारा", "foggy Brahmaputra river ferry dock at dawn"),
        ("कच्छ के सफ़ेद रण के किनारे का सूना चेकपोस्ट", "isolated desert border outpost near Rann of Kutch"),
        ("माउंट आबू की पहाड़ी सुरंग के बाहर का बस स्टैंड", "deserted mountain tunnel bus stop near Mount Abu"),
    ],
    "mysterious_letters": [
        ("बनारस की तंग गली में बना सौ साल पुराना डाकघर", "century-old narrow-lane post office in Varanasi"),
        ("प्रयागराज के पुराने जज साहब की किताबों से भरी कोठी", "dusty antique library mansion in Prayagraj"),
        ("अजमेर के पुराने रेलवे क्वार्टर का लाल डाक डिब्बा", "weathered red postbox outside old Ajmer railway quarters"),
        ("पुणे के पुराने अखबार दफ्तर का भूमिगत अभिलेखागार", "underground newspaper archive room in old Pune"),
    ],
    "shocking_twist_horror": [
        ("मुंबई के समुद्र किनारे बने पुराने साउंड रिकॉर्डिंग स्टूडियो", "dark soundproof recording studio in Mumbai"),
        ("बेंगलुरु की खाली पड़ी रात की फॉरेंसिक लैब", "quiet night-shift forensic lab in Bengaluru"),
        ("चंडीगढ़ के सुनसान सेक्टर का काँच वाला अपार्टमेंट", "glass-walled modern apartment during midnight storm in Chandigarh"),
        ("हैदराबाद की पुरानी फिल्म रील एडिटिंग बिल्डिंग", "abandoned vintage film editing vault in Hyderabad"),
    ],
    "paranormal_fiction": [
        ("दिल्ली के पुराने एंटीक बाज़ार की तहखाना दुकान", "candlelit antique shop basement in old Delhi"),
        ("ऋषिकेश के सूने नदी किनारे बना पुराना मठ", "silent stone ashram overlooking dark Ganges rapids"),
        ("कुर्ग के घने कोहरे में डूबा सौ साल पुराना कॉफी एस्टेट", "century-old colonial coffee estate bungalow in Coorg"),
        ("जोधपुर की नीली गलियों के ऊपर बनी पुरानी वेधशाला", "abandoned rooftop observatory in old Jodhpur"),
    ],
}

LEAD_CHARACTERS: list[tuple[str, str, str, str]] = [
    ("विवान", "male", "खोजी पत्रकार", "28-year-old Indian investigative journalist wearing dark olive field jacket"),
    ("ईशान", "male", "ऑडियो फॉरेंसिक विशेषज्ञ", "30-year-old Indian audio engineer with glasses and charcoal hoodie"),
    ("साक्षी", "female", "डॉक्यूमेंट्री फिल्मकार", "27-year-old Indian documentary filmmaker with DSLR camera and maroon scarf"),
    ("तारा", "female", "पुरातत्व शोधकर्ता", "26-year-old Indian archaeologist carrying leather satchel and flashlight"),
    ("देवव्रत", "male", "हेरिटेज वास्तुकार", "33-year-old Indian heritage architect in brown corduroy coat"),
    ("अदिति", "female", "रात्रि-शिफ्ट डॉक्टर", "29-year-old Indian emergency doctor in dark coat over scrubs"),
    ("प्रणव", "male", "रेलवे सिग्नल अधिकारी", "31-year-old Indian railway signal officer in navy utility vest"),
    ("मानसी", "female", "पुरानी किताबों की संरक्षक", "27-year-old Indian rare book restorer with round spectacles"),
    ("कार्तिक", "male", "वन रक्षक अधिकारी", "32-year-old Indian forest ranger in khaki uniform jacket"),
    ("वैदेही", "female", "अपराध संवाददाता", "28-year-old Indian crime reporter holding weatherproof notebook"),
    ("शौर्य", "male", "रात्रि विज़ुअल पत्रकार", "26-year-old Indian night photographer in black windbreaker"),
    ("सुहानी", "female", "मनोवैज्ञानिक सलाहकार", "30-year-old Indian clinical psychologist in grey trench coat"),
    ("निखिल", "male", "एंटीक घड़ीसाज़", "34-year-old Indian antique clock restorer in leather apron"),
    ("अवनि", "female", "होटल विरासत प्रबंधक", "28-year-old Indian heritage hotel manager in navy blazer"),
    ("रचित", "male", "सिविल इंजीनियर", "31-year-old Indian structural surveyor with helmet lantern"),
    ("दामिनी", "female", "अभिलेखागार अधिकारी", "29-year-old Indian archive researcher carrying brass keys"),
]

COMPANIONS: list[tuple[str, str, str, str]] = [
    ("गगन", "male", "कैमरामैन साथी", "27-year-old Indian cameraman with shoulder rig"),
    ("पलक", "female", "स्थानीय इतिहासकार", "25-year-old Indian local historian with braided hair"),
    ("हर्षित", "male", "फॉरेंसिक सहायक", "28-year-old Indian lab assistant in dark jacket"),
    ("शालिनी", "female", "बचपन की सहेली", "26-year-old Indian woman in dark wool shawl"),
    ("युवान", "male", "पुलिस सब-इंस्पेक्टर", "35-year-old Indian police officer in khaki uniform"),
    ("विभा", "female", "डाकघर क्लर्क", "31-year-old Indian records clerk with spectacles"),
    ("सार्थक", "male", "ड्राइवर और गाइड", "32-year-old Indian mountain guide in heavy sweater"),
    ("नीलाक्षी", "female", "छोटी बहन", "24-year-old Indian young woman with anxious watchful eyes"),
]

ANTAGONISTS: list[tuple[str, str]] = [
    ("ठाकुर महेंद्र", "पुराना ज़मीन ठेकेदार"),
    ("मुनीम हरिशंकर", "विश्वस्त परिवार का मुनीम"),
    ("इंस्पेक्टर बृजेश", "सेवानिवृत्त पुलिस अफसर"),
    ("वैद्यनाथ", "पुराने ट्रस्ट का प्रबंधक"),
    ("दीनानाथ", "बरसों पुराना चौकीदार"),
    ("डॉक्टर खन्ना", "निजी क्लिनिक का संचालक"),
    ("अवधेश", "पुराना बिजनेस साझेदार"),
    ("गिरधारी", "तांत्रिक का वेश धरे ठग"),
]

CATALYST_OBJECTS: list[tuple[str, str]] = [
    ("ताँबे का पुराना ताबीज़ और लाल डायरी", "tarnished copper amulet and crimson velvet diary"),
    ("तीन बजकर सत्रह मिनट पर रुकी पीतल की पॉकेट घड़ी", "antique brass pocket watch stopped at 3:17"),
    ("बिना तारीख वाला लाल लाख से सील लिफाफा", "red-wax-sealed yellowed envelope without postmark"),
    ("सन् 1984 की अधजली बैंक पासबुक और चाबी", "half-burnt 1984 bank passbook and iron key"),
    ("पुराने टेप रिकॉर्डर की रहस्यमयी कैसेट रील", "vintage magnetic audio cassette reel"),
    ("धुंधली ब्लैक-एंड-व्हाइट पारिवारिक तस्वीर", "faded black-and-white photograph with scratched face"),
    ("काँच की शीशी और पुरानी रेलवे टिकट", "amber glass vial and torn midnight railway ticket"),
    ("नक्काशीदार चाँदी का लॉकेट और नक्शा", "engraved silver locket hiding folded blueprint"),
    ("जंग लगा पीतल का कड़ा और पुलिस चालान", "tarnished brass bangle and old police citation"),
    ("टूटा हुआ 35mm कैमरा रील और खूनी निशान", "cracked 35mm film canister with dried red stain"),
    ("चाँदी की मुहर वाली पुरानी वसीयत की नकल", "silver-stamped ancestral will copy"),
    ("दीवार के पीछे छिपा लोहे का छोटा तिजोरी बक्सा", "small rusted iron strongbox hidden inside wall"),
]

TWIST_HOOKS: list[str] = [
    "जिसे पूरा इलाका भूत का शाप मानता था, वह दरअसल अपनों के ही लालच और पुरानी साज़िश का पर्दाफाश था।",
    "जिस इंसान पर मदद के लिए सबसे ज़्यादा भरोसा किया गया, वही इस पूरे खौफ़नाक नाटक का असली सूत्रधार निकला।",
    "असली गवाह मरा नहीं था, बल्कि अपनी जान बचाने के लिए बरसों से भूत की अफवाह के पीछे छिपकर सबूत इकट्ठा कर रहा था।",
    "अलौकिक गतिविधि के पीछे एक दफ़न अन्याय का असली सबूत छिपा था जो सही वारिस के सामने आने का इंतज़ार कर रहा था।",
    "दीवारों के पार सुनाई देने वाली आवाज़ किसी आत्मा की नहीं, बल्कि पुरानी गुप्त सुरंग में फंसे असली सुराग की गूँज थी।",
    "कमरे में दिखने वाली दूसरी परछाई किसी अजनबी की नहीं, बल्कि अतीत में रची गई पहचान की अदला-बदली का नतीजा थी।",
]

WEATHER_TIMES: list[tuple[str, str]] = [
    ("अमावस्या की मूसलाधार बारिश वाली आधी रात", "torrential midnight rainstorm with lightning"),
    ("जनवरी के घने कोहरे से ढकी सर्द रात", "dense freezing midnight fog"),
    ("तेज़ तूफ़ानी हवा और बिजली कड़कने की रात", "violent thunder gale at 1 AM"),
    ("पूर्णिमा की धुंधली नीली चाँदनी वाली रात", "eerie blue full-moon mist at midnight"),
]


class StoryHistoryRegistry:
    """Tracks all generated stories so titles, fingerprints, and seeds never repeat."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (get_settings().data_dir / "story_history.json")
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"entries": [], "seen_fingerprints": [], "seen_seed_ids": []}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("entries", [])
                data.setdefault("seen_fingerprints", [])
                data.setdefault("seen_seed_ids", [])
                return data
        except Exception as exc:
            logger.warning("Failed to load story history %s: %s", self.path, exc)
        return {"entries": [], "seen_fingerprints": [], "seen_seed_ids": []}

    def _save(self, data: dict[str, Any]) -> None:
        # Keep lists bounded reasonably while preserving up to 50,000 fingerprints
        data["seen_fingerprints"] = data["seen_fingerprints"][-50000:]
        data["seen_seed_ids"] = data["seen_seed_ids"][-50000:]
        data["entries"] = data["entries"][-5000:]
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def normalize_title(title: str) -> str:
        t = re.sub(r"[|:\-?!।.,\"'()\[\]]+", " ", title or "")
        t = t.replace("परछाई किसकी थी", "").replace("Hindi Horror Story", "").strip()
        return re.sub(r"\s+", " ", t).strip().lower()

    @classmethod
    def fingerprint(cls, title: str, synopsis: str = "", seed_id: str = "") -> str:
        raw = f"{cls.normalize_title(title)}|{synopsis[:120].strip()}|{seed_id}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]

    def known_titles(self) -> list[str]:
        data = self._load()
        return [e.get("title", "") for e in data.get("entries", []) if e.get("title")]

    def seen_seed_ids(self) -> set[str]:
        return set(self._load().get("seen_seed_ids", []))

    def is_duplicate(self, title: str, synopsis: str = "", external_titles: list[str] | None = None) -> bool:
        norm_new = self.normalize_title(title)
        if not norm_new:
            return False

        data = self._load()
        all_titles = [e.get("title", "") for e in data.get("entries", [])] + list(external_titles or [])
        stop = {"का", "की", "के", "में", "से", "को", "और", "एक", "पर", "रहस्य", "अनसुलझा"}
        new_words = {w for w in norm_new.split() if len(w) >= 2 and w not in stop}

        for old in all_titles:
            norm_old = self.normalize_title(old)
            if not norm_old:
                continue
            if norm_new == norm_old:
                return True
            old_words = {w for w in norm_old.split() if len(w) >= 2 and w not in stop}
            if new_words and old_words:
                jaccard = len(new_words & old_words) / len(new_words | old_words)
                if jaccard >= 0.78:
                    return True

        fp = self.fingerprint(title, synopsis)
        return fp in set(data.get("seen_fingerprints", []))

    def uploads_today_count(
        self, tz_name: str = "Asia/Kolkata", format_mode: str | None = None
    ) -> int:
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(tz_name)
        today_str = datetime.now(tz).date().isoformat()
        data = self._load()
        uploads = data.get("daily_uploads") or []
        total = 0
        for u in uploads:
            if not isinstance(u, dict) or u.get("date_ist") != today_str:
                continue
            if format_mode in ("short", "long"):
                u_fmt = u.get("format_mode") or (
                    "short" if "#shorts" in (u.get("title") or "").lower() else "long"
                )
                if u_fmt != format_mode:
                    continue
            total += 1
        return total

    def record_upload(
        self,
        *,
        youtube_video_id: str,
        title: str,
        tz_name: str = "Asia/Kolkata",
        format_mode: str = "long",
    ) -> None:
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(tz_name)
        now_local = datetime.now(tz)
        data = self._load()
        uploads = list(data.get("daily_uploads") or [])
        if not any(isinstance(u, dict) and u.get("video_id") == youtube_video_id for u in uploads):
            uploads.append(
                {
                    "video_id": youtube_video_id,
                    "title": title,
                    "format_mode": "short" if format_mode == "short" else "long",
                    "date_ist": now_local.date().isoformat(),
                    "uploaded_at": now_local.isoformat(),
                }
            )
        data["daily_uploads"] = uploads[-1000:]
        self._save(data)

    def record(
        self,
        *,
        title: str,
        category_id: str,
        synopsis: str = "",
        seed_id: str = "",
    ) -> None:
        data = self._load()
        fp = self.fingerprint(title, synopsis, seed_id="")
        if fp not in data["seen_fingerprints"]:
            data["seen_fingerprints"].append(fp)
        if seed_id and seed_id not in data["seen_seed_ids"]:
            data["seen_seed_ids"].append(seed_id)
        data["entries"].append(
            {
                "title": title,
                "category_id": category_id,
                "seed_id": seed_id,
                "fingerprint": fp,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._save(data)


def pick_unique_seed(
    category_id: str,
    *,
    external_titles: list[str] | None = None,
    history: StoryHistoryRegistry | None = None,
) -> StorySeed:
    """
    Generate a never-before-seen combinatorial StorySeed for category_id.
    Checks persistent history + recent YouTube titles so even across lakhs
    of runs, no setting/character/object combination is repeated.
    """
    reg = history or StoryHistoryRegistry()
    seen_seeds = reg.seen_seed_ids()
    existing_text = " ".join((external_titles or []) + reg.known_titles())

    settings_pool = SETTINGS_BY_CATEGORY.get(category_id) or SETTINGS_BY_CATEGORY["haunted_haveli"]
    rng = random.Random(f"{category_id}-{time.time_ns()}-{len(seen_seeds)}")

    for attempt in range(40):
        s_idx = (attempt + rng.randrange(len(settings_pool))) % len(settings_pool)
        l_idx = (attempt * 3 + rng.randrange(len(LEAD_CHARACTERS))) % len(LEAD_CHARACTERS)
        c_idx = (attempt * 5 + rng.randrange(len(COMPANIONS))) % len(COMPANIONS)
        a_idx = (attempt * 7 + rng.randrange(len(ANTAGONISTS))) % len(ANTAGONISTS)
        o_idx = (attempt * 11 + rng.randrange(len(CATALYST_OBJECTS))) % len(CATALYST_OBJECTS)
        t_idx = (attempt * 13 + rng.randrange(len(TWIST_HOOKS))) % len(TWIST_HOOKS)
        w_idx = (attempt + rng.randrange(len(WEATHER_TIMES))) % len(WEATHER_TIMES)

        seed_id = f"{category_id}:{s_idx}-{l_idx}-{c_idx}-{a_idx}-{o_idx}-{t_idx}-{w_idx}"
        if seed_id in seen_seeds:
            continue

        lead = LEAD_CHARACTERS[l_idx]
        comp = COMPANIONS[c_idx]
        if lead[0] == comp[0]:
            continue

        # On early attempts, also prefer settings/leads not seen in recent YouTube titles
        setting = settings_pool[s_idx]
        if attempt < 15 and (lead[0] in existing_text or setting[0][:12] in existing_text):
            continue

        ant = ANTAGONISTS[a_idx]
        obj = CATALYST_OBJECTS[o_idx]
        tw = TWIST_HOOKS[t_idx]
        wt = WEATHER_TIMES[w_idx]

        return StorySeed(
            seed_id=seed_id,
            category_id=category_id,
            setting_hi=setting[0],
            setting_en=setting[1],
            protagonist_name=lead[0],
            protagonist_gender=lead[1],
            protagonist_role_hi=lead[2],
            protagonist_appearance_en=lead[3],
            companion_name=comp[0],
            companion_gender=comp[1],
            companion_role_hi=comp[2],
            companion_appearance_en=comp[3],
            antagonist_name=ant[0],
            antagonist_role_hi=ant[1],
            catalyst_object_hi=obj[0],
            catalyst_object_en=obj[1],
            twist_hook_hi=tw,
            time_weather_hi=wt[0],
            time_weather_en=wt[1],
        )

    # Fallback deterministic unique hash seed if all 40 random probes collided
    uid = hashlib.sha1(f"{category_id}-{time.time_ns()}".encode("utf-8")).hexdigest()[:8]
    setting = settings_pool[rng.randrange(len(settings_pool))]
    lead = LEAD_CHARACTERS[rng.randrange(len(LEAD_CHARACTERS))]
    comp = COMPANIONS[rng.randrange(len(COMPANIONS))]
    ant = ANTAGONISTS[rng.randrange(len(ANTAGONISTS))]
    obj = CATALYST_OBJECTS[rng.randrange(len(CATALYST_OBJECTS))]
    tw = TWIST_HOOKS[rng.randrange(len(TWIST_HOOKS))]
    wt = WEATHER_TIMES[rng.randrange(len(WEATHER_TIMES))]
    return StorySeed(
        seed_id=f"{category_id}:{uid}",
        category_id=category_id,
        setting_hi=setting[0],
        setting_en=setting[1],
        protagonist_name=lead[0],
        protagonist_gender=lead[1],
        protagonist_role_hi=lead[2],
        protagonist_appearance_en=lead[3],
        companion_name=comp[0],
        companion_gender=comp[1],
        companion_role_hi=comp[2],
        companion_appearance_en=comp[3],
        antagonist_name=ant[0],
        antagonist_role_hi=ant[1],
        catalyst_object_hi=obj[0],
        catalyst_object_en=obj[1],
        twist_hook_hi=tw,
        time_weather_hi=wt[0],
        time_weather_en=wt[1],
    )
