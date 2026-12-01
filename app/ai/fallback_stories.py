"""Distinct, high-quality 15-scene Hindi fallback stories — one dedicated story per category."""
from __future__ import annotations

from typing import Any

from app.ai.story_seed_engine import StoryHistoryRegistry, StorySeed, pick_unique_seed
from app.content.categories import LEGACY_ALIASES, get_category


def _make_story(
    *,
    category_id: str,
    title: str,
    synopsis: str,
    characters: list[dict[str, Any]],
    character_references: list[dict[str, Any]],
    scenes: list[dict[str, Any]],
    ending: str,
    conclusion_moral: str,
    thumbnail: dict[str, str],
) -> dict[str, Any]:
    return {
        "title": title,
        "synopsis": synopsis,
        "category": category_id,
        "scenes": scenes,
        "characters": characters,
        "character_references": character_references,
        "moral": conclusion_moral,
        "conclusion_moral": conclusion_moral,
        "hook_opening": (scenes[0].get("narration") or "")[:200] if scenes else "",
        "ending": ending,
        "call_to_action": (
            "अगर आपको 'परछाई किसकी थी?' की यह खौफ़नाक कहानी पसंद आई, तो वीडियो को लाइक करें "
            "और ऐसी ही रोंगटे खड़े कर देने वाली रहस्यमयी कहानियों के लिए चैनल को सब्सक्राइब करें।"
        ),
        "thumbnail": thumbnail,
        "story_project_id": 1,
    }


def _witch_ghost_story() -> dict[str, Any]:
    chars = [
        {
            "name": "आर्यन",
            "gender": "male",
            "age_group": "29 years old",
            "description": "Young Indian highway ambulance driver in dark denim jacket and worn flannel shirt",
            "voice_id_hint": "hi_IN-pratham-medium",
        },
        {
            "name": "इंस्पेक्टर वर्मा",
            "gender": "male",
            "age_group": "46 years old",
            "description": "Seasoned Indian police inspector in khaki uniform with serious weathered face",
            "voice_id_hint": "hi_IN-pratham-medium",
        },
        {
            "name": "कामिनी",
            "gender": "female",
            "age_group": "26 years old",
            "description": "Pale mysterious woman in mud-stained white cotton saree carrying an old brass bangle",
            "voice_id_hint": "hi_IN-priyamvada-medium",
        },
    ]
    refs = [
        {
            "name": "आर्यन",
            "gender": "male",
            "age_group": "29 years old",
            "physical_appearance": "Lean Indian man, short beard, tired alert eyes, dark denim jacket",
            "signature_attire": "Dark denim jacket over grey shirt, silver wrist band",
            "personality": "Compassionate, observant, calm under night pressure",
        },
        {
            "name": "इंस्पेक्टर वर्मा",
            "gender": "male",
            "age_group": "46 years old",
            "physical_appearance": "Broad-shouldered Indian officer, salt-and-pepper mustache, sharp gaze",
            "signature_attire": "Khaki police uniform with leather belt and brass whistle",
            "personality": "Skeptical at first, methodical, haunted by old unsolved highway files",
        },
        {
            "name": "कामिनी",
            "gender": "female",
            "age_group": "26 years old",
            "physical_appearance": "Translucent pale complexion, drenched black hair, hollow sorrowful eyes",
            "signature_attire": "Mud-stained white cotton saree, antique tarnished brass bangle",
            "personality": "Eerie, sorrowful, relentless in seeking justice",
        },
    ]
    beats = [
        ("opening_hook", "horror", ["आर्यन", "कामिनी"], "Dark foggy Indian state highway at midnight, single car headlights illuminating a lone woman in white saree beside an ancient peepal tree, heavy rain",
         "आधी रात को घने कोहरे से ढकी पीपल वाली सड़क पर आर्यन की जीप की हेडलाइट्स अचानक एक सफ़ेद साड़ी पहनी औरत पर पड़ीं। मूसलाधार बारिश के बावजूद उस औरत के कपड़े बिल्कुल सूखे थे और वह बिना पलक झपकाए गाड़ी के बोनट के ठीक सामने खड़ी थी। आर्यन ने जोर से ब्रेक दबाया तो टायर कीचड़ में फिसल गए और जीप का इंजन एक तेज़ झटके के साथ बंद हो गया।",
         [("आर्यन", "गाड़ी से सिर बाहर निकालकर घबराहट में", "अरे बहनजी, इतनी रात को इस सुनसान जंगल के बीच सड़क पर क्यों खड़ी हैं?"), ("कामिनी", "बर्फीली फुसफुसाती आवाज़ में", "मेरी गाड़ी आगे मोड़ पर पलट गई है... कृपा करके मुझे पुराने चेकपोस्ट तक छोड़ दो।")], "car tires screeching, rainstorm, owl hoot"),
        ("character_intro", "suspense", ["आर्यन", "कामिनी"], "Inside dark car cabin, dashboard green glow lighting Aryan's nervous face and rearview mirror showing pale passenger in backseat",
         "आर्यन ने इंसानियत के नाते पिछला दरवाज़ा खोल दिया, लेकिन जैसे ही कामिनी अंदर बैठी, पूरी केबिन का तापमान बर्फ जैसा ठंडा हो गया। विंडशील्ड के भीतर धुंध जमने लगी और हीटर चलाने पर भी कार में गीली मिट्टी तथा सूखे फूलों की अजीब महक फैल गई। आर्यन ने रियरव्यू मिरर में देखा तो पिछली सीट पर बैठी कामिनी के हाथों में एक पुराना जंग लगा कड़ा चमक रहा था।",
         [("आर्यन", "शीशे में देखते हुए सतर्क स्वर में", "आसपास तो कोई दूसरी गाड़ी पलटी हुई नहीं दिख रही, आप किस शहर से आ रही हैं?"), ("कामिनी", "खिड़की से बाहर अंधेरे पेड़ देखते हुए", "बीस साल से इसी पीपल के मोड़ पर अटक गई हूँ... कोई भी गाड़ी रुकती ही नहीं थी।")], "engine humming softly, eerie chime, wiper blade squeak"),
        ("first_strange_incident", "horror", ["आर्यन", "कामिनी"], "Car dashboard clock spinning backwards, GPS screen glitching with red static on lonely dark forest road",
         "अगले मोड़ पर पहुँचते ही डैशबोर्ड की डिजिटल घड़ी रात के साढ़े बारह पर अटक कर उल्टी चलने लगी और मोबाइल का नेटवर्क पूरी तरह गायब हो गया। सड़क के किनारे लगे मील के पत्थर पर किसी ने ताज़ा कोयले से 'चेतावनी: आगे मत जाओ' लिख रखा था। तभी आर्यन की नज़र बैकसीट के फ़र्श पर पड़ी, जहाँ कामिनी के कदमों की छाप किसी सफ़ेद राख जैसी धूल छोड़ रही थी।",
         [("आर्यन", "हड़बड़ाकर स्टीयरिंग थामते हुए", "यह मील का पत्थर तो हम दस मिनट पहले पीछे छोड़ आए थे, सड़क फिर वहीं कैसे आ गई!"), ("कामिनी", "सीट के पीछे से धीरे झुकते हुए", "जब तक मेरे कातिल का सबूत इस पेड़ के नीचे दफ़न है, यह रास्ता यहीं घूमता रहेगा।")], "radio static burst, eerie wind whistle"),
        ("suspense_development", "horror", ["आर्यन", "कामिनी"], "Aryan stopping jeep under giant ancient peepal tree with hanging red cloth charms and old rusted milestone",
         "जीप अचानक एक विशाल बूढ़े पीपल के पेड़ के नीचे आकर अपने आप बंद हो गई, जिसकी टहनियों पर दर्जनों पुरानी लाल चुनरियाँ और ताबीज़ लटके हुए थे। पीछे मुड़कर देखने पर आर्यन के होश उड़ गए क्योंकि पिछली सीट पूरी तरह खाली थी, केवल सीट पर वह भारी कड़ा पड़ा हुआ था। तभी हवा में किसी औरत की धीमी सिसकियाँ पेड़ की जड़ों के पास से सुनाई देने लगीं।",
         [("आर्यन", "कड़ा हाथ में उठाते हुए कांपते स्वर में", "सीट से वह एक पल में कहाँ गायब हो गई, और इस गहने के अंदर यह कौन सा नाम खुदा है!"), ("कामिनी", "पेड़ के तने की आड़ से गूंजती आवाज़", "मेरा नाम पढ़ो आर्यन... और उस पत्थर के नीचे दबे लोहे के बक्से को बाहर निकालो।")], "leaves rustling violently, distant weeping echo"),
        ("suspense_development", "suspense", ["आर्यन"], "Aryan digging beside ancient peepal roots with flashlight beam revealing rusted tin box in wet earth",
         "आर्यन ने जीप की डिग्गी से लोहे का पाना निकाला और टॉर्च दाँतों में दबाकर पीपल की मुख्य जड़ के पास की नरम मिट्टी खोदनी शुरू की। करीब दो फुट नीचे उसे पॉलिथीन में लिपटा एक जंग लगा टिन का डिब्बा मिला, जिस पर वर्षों पुरानी मोहर लगी हुई थी। डिब्बा खोलते ही भीतर से नब्बे के दशक का एक पीला पड़ा पुलिस चालान, एक सोने की अंगूठी और धुंधली ब्लैक-एंड-व्हाइट तस्वीर निकली।",
         [("आर्यन", "तस्वीर को टॉर्च की रोशनी में देखते हुए", "इस फोटो में तो वही औरत है... और उसके बगल में खड़ा सिपाही तो आज के पुलिस थाने का बड़ा अफसर लगता है!"), ("कामिनी", "हवा में गूंजती स्पष्ट फुसफुसाहट", "अब तुम सच लेकर चौकी जाओ, वरना अगली अमावस्या तक एक और मुसाफ़िर इस मोड़ पर मारा जाएगा।")], "metal scraping earth, tin box creaking open"),
        ("suspense_development", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Small rural police outpost at late night, flickering fluorescent tube, Aryan placing muddy tin box on wooden desk before Inspector Verma",
         "रात के तीन बजे आर्यन किसी तरह कीचड़ से सनी जीप लेकर दस किलोमीटर दूर बसे हाइवे पुलिस चौकी पहुँचा। ड्यूटी पर मौजूद इंस्पेक्टर वर्मा ने मेज़ पर रखा कीचड़ लगा टिन का बक्सा और पुराना धातु का कंगन देखा तो उनके हाथ में पकड़ा चाय का कप फर्श पर गिरकर चकनाचूर हो गया। इंस्पेक्टर ने कांपती उँगलियों से पुराना रजिस्टर पलटा जिसमें बाईस साल पुरानी एक गुमशुदगी की अधूरी रिपोर्ट चिपकी हुई थी।",
         [("इंस्पेक्टर वर्मा", "चौंककर मेज़ से खड़े होते हुए", "तुम्हें यह पुराना कंगन और पुलिस चालान पीपल वाले मोड़ से कहाँ मिला?"), ("आर्यन", "तस्वीर आगे बढ़ाते हुए गंभीरता से", "मुझे उस औरत की रूह ने खुद वहाँ भेजा है इंस्पेक्टर साहब, जिसका नाम इसके भीतर लिखा है।")], "ceramic cup shattering, chair scraping floor"),
        ("major_revelation", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Close-up of yellowed 2004 police register logbook next to black-and-white photograph and tarnished brass bangle under desk lamp",
         "रजिस्टर के पन्ने पलटते ही एक चौंकाने वाला तथ्य सामने आया कि बाईस साल पहले इसी चौकी में तैनात रहे पूर्व ठेकेदार महेंद्र राठौर ने कामिनी की पुश्तैनी ज़मीन हड़पने के लिए उसकी कार का ब्रेक फेल करवाया था। हादसे के बाद महेंद्र ने सबूत मिटाने के लिए कामिनी के जेवर और अपनी गाड़ी का नंबर प्लेट उसी पीपल की जड़ में गाड़ दिया था। उस वक्त का युवा सिपाही रहा वर्मा आज तक गवाहों के डर से इस फाइल को बंद रखे हुए था।",
         [("इंस्पेक्टर वर्मा", "गहरी साँस लेकर सच कबूलते हुए", "उस रात मैं महेंद्र राठौर के दबाव में चुप रह गया था, पर मेरे पास आज भी उसके कबूलनामे की असली टेप रखी है।"), ("आर्यन", "रिकॉर्डर की तरफ इशारा करते हुए", "तो देर किस बात की है साहब, सच सामने लाने का यही आखिरी मौका है।")], "old pages flipping, ceiling fan creaking"),
        ("suspense_development", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Police jeep speeding back down dark misty highway with flashing amber beacons toward lonely peepal tree",
         "भोर से ठीक पहले इंस्पेक्टर वर्मा ने अपने दो सिपाहियों और आर्यन को साथ लेकर महेंद्र राठौर के फार्महाउस और पीपल मोड़ की घेराबंदी शुरू की। रास्ते में अचानक घना कोहरा फिर से जीप के आगे आकर रुक गया और हेडलाइट की रोशनी में एक भारी काली एसयूवी पीपल के पेड़ के पास खड़ी दिखी। महेंद्र राठौर खुद उस खुदे हुए गड्ढे को देखने और बक्सा गायब देख सबूत मिटाने के लिए आधी रात को वहाँ लौट आया था।",
         [("इंस्पेक्टर वर्मा", "जीप रोककर लाउडस्पीकर ऑन करते हुए", "महेंद्र राठौर, अपने हाथ ऊपर उठाओ! तुम्हारे बाईस साल पुराने गुनाह का बक्सा पुलिस के कब्जे में है!"), ("आर्यन", "पेड़ की तरफ उंगली दिखाते हुए", "देखिए सर... पेड़ के ठीक पीछे सफ़ेद साड़ी में कोई खड़ा है, रास्ता उसी ने रोका है।")], "jeep siren, gravel crunching, thunder roll"),
        ("suspense_development", "horror", ["आर्यन", "इंस्पेक्टर वर्मा", "कामिनी"], "Terrified older wealthy man Mahendra falling to his knees near peepal tree as eerie pale apparition stands beside headlights",
         "जैसे ही महेंद्र ने भागने के लिए अपनी कार स्टार्ट की, पीपल की मोटी जड़ के ठीक ऊपर कामिनी की सफ़ेद परछाई हवा में तैरती हुई सामने आ गई। कार के सारे शीशे एक साथ धमाके से चटक गए और अंदर का हॉर्न लगातार चीखने लगा। डर के मारे महेंद्र का संतुलन बिगड़ गया और वह कीचड़ में घुटनों के बल गिरकर चीखते हुए अपने सारे अपराध चिल्ला-चिल्लाकर कबूल करने लगा।",
         [("कामिनी", "गंभीर गूंजती आवाज़ में", "तुमने मेरी जान लेकर सोचा था कि समय सब कुछ मिटा देगा, पर इस पेड़ की जड़ों ने हर राज़ संभाल रखा था।"), ("इंस्पेक्टर वर्मा", "हथकड़ी निकालते हुए आगे बढ़ते हैं", "अरेस्ट करो इसे! बाईस साल पहले का कत्ल अब कानून की अदालत में साबित होगा।")], "glass shattering, eerie resonant echo, handcuffs clicking"),
        ("suspense_development", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Police officers escorting arrested suspect into jeep while Aryan looks back at quiet peepal tree under pre-dawn blue sky",
         "सिपाहियों ने महेंद्र को गिरफ्तार करके पुलिस जीप में बिठा लिया और फॉरेंसिक टीम ने गड्ढे से मिले दस्तावेज़ तथा महेंद्र की पुरानी नंबर प्लेट को सील कर दिया। जैसे ही सरकारी कागज़ों पर महेंद्र के दस्तखत और कबूलनामे की वीडियो रिकॉर्डिंग सुरक्षित हुई, पीपल के पेड़ों के बीच बहती बर्फीली हवा एकदम शांत हो गई। आसमान से घना कोहरा छंटने लगा और पूर्व दिशा में हल्की सुनहरी रोशनी दिखाई देने लगी।",
         [("इंस्पेक्टर वर्मा", "आर्यन के कंधे पर हाथ रखते हुए", "आज तुम्हारी हिम्मत की वजह से एक बाईस साल पुरानी फाइल को आखिरकार इंसाफ़ मिल पाया।"), ("आर्यन", "हाथ में बचे कड़े को देखते हुए", "लगता है इंसाफ़ का इंतज़ार ही उस आत्मा को इस मोड़ पर रोके हुए था।")], "police radio chatter, morning breeze"),
        ("climax", "horror", ["आर्यन", "कामिनी"], "Aryan gently placing tarnished brass bangle at the base of peepal tree while pale silhouette slowly fades into warm golden light",
         "आर्यन जीप से उतरकर दोबारा पीपल के पेड़ के नीचे गया और उसने कामिनी का वह पीतल का कड़ा सम्मान के साथ पेड़ के चबूतरे पर रख दिया। उसी क्षण हवा में खड़ी कामिनी की धुंधली आकृति ने सिर झुकाकर आर्यन की तरफ देखा और उसके चेहरे पर पहली बार खौफ़ के बजाय एक गहरी शांति उभर आई। सूरज की पहली किरण पड़ते ही वह परछाई सुनहरे प्रकाश की लकीरों में घुलकर हमेशा के लिए विलीन हो गई।",
         [("कामिनी", "शांत मधुर फुसफुसाहट में", "अब मुझे मुक्ति मिल गई है... आगे का रास्ता पूरी तरह सुरक्षित है।"), ("आर्यन", "हाथ जोड़कर सिर झुकाते हुए", "ईश्वर आपकी आत्मा को शांति दे, अब इस सड़क पर कोई बेगुनाह नहीं भटकेगा।")], "soft wind chimes, warm harmonic swell"),
        ("shocking_twist", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Inspector Verma showing Aryan the back of the 2004 photograph where an old family signature matches Aryan's own surname",
         "चौकी लौटते वक्त इंस्पेक्टर वर्मा ने चाय की दुकान के पास रुककर उस पुरानी तस्वीर के पीछे लिखा धुंधला पता आर्यन को दिखाया। तस्वीर के पीछे कामिनी के पिता का नाम और गाँव देखकर आर्यन स्तब्ध रह गया क्योंकि वह उसी के दिवंगत मामा के परिवार की भूली हुई रिश्तेदार थी, जिनके बारे में घर में कभी बात नहीं होती थी। इसी खून के रिश्ते ने अनजाने में कामिनी की रूह को आर्यन की जीप तक खींचा था।",
         [("आर्यन", "तस्वीर को करीब से देखते हुए हैरानी में", "यह तो मेरी माँ के मायके का पुराना पता है... यानी कामिनी बुआ को बचपन में ही घर से लापता मान लिया गया था!"), ("इंस्पेक्टर वर्मा", "गंभीर स्वर में सिर हिलाते हुए", "शायद इसी वजह से वह पीपल की परछाई किसी और गाड़ी के सामने नहीं, सिर्फ तुम्हारे सामने रुकी।")], "dramatic low chord, paper rustling"),
        ("meaningful_ending", "suspense", ["आर्यन", "इंस्पेक्टर वर्मा"], "Police station courtyard in bright morning sunlight, case file stamped solved, Aryan driving clean highway jeep away",
         "सुबह के आठ बजे तक अदालत में मजिस्ट्रेट के सामने महेंद्र राठौर के खिलाफ पुख्ता सबूत पेश कर दिए गए और उसे न्यायिक हिरासत में भेज दिया गया। आर्यन ने अपने गाँव जाकर माँ को बाईस साल बाद कामिनी बुआ का सच बताया तो पूरे परिवार की आँखें नम हो गईं और उनके नाम की शांति पूजा करवाई गई। पीपल वाले मोड़ पर लगा पुराना खौफ़ हमेशा के लिए समाप्त हो चुका था।",
         [("इंस्पेक्टर वर्मा", "थाने के गेट से विदा करते हुए", "आर्यन, तुमने सिर्फ एक केस नहीं सुलझाया बल्कि एक भूली हुई रूह को उसका हक दिलाया है।"), ("आर्यन", "जीप की चाबी घुमाते हुए", "सच्चाई चाहे जितने बरस मिट्टी में दबी रहे सर, एक दिन रोशनी में ज़रूर आती है।")], "morning birds, gentle guitar chord"),
        ("meaningful_ending", "suspense", ["आर्यन"], "Sunlight filtering cleanly through the giant peepal tree over clear Indian highway, zero fog, peaceful road ahead",
         "अगले महीने जब आर्यन दोबारा रात के वक्त उसी पीपल वाली सड़क से गुजरा, तो वहाँ न कोई धुंध थी और न ही कोई भयावह सन्नाटा। सड़क के किनारे नया स्ट्रीट लैंप लगा दिया गया था और गुजरने वाली गाड़ियाँ बिना किसी डर के अपने रास्ते बढ़ रही थीं। मील के पत्थर पर कोयले की चेतावनी की जगह अब सफ़ेद पेंट चमक रहा था।",
         [("आर्यन", "मुस्कुराते हुए खुली खिड़की से देखते हुए", "आज इस हवा में कोई डर नहीं है... लगता है हर अधूरा सफर पूरा हो गया।")], "steady car engine, hopeful ambient music"),
        ("meaningful_ending", "suspense", ["आर्यन"], "Wide sunset view of open Indian highway stretching to horizon with warm golden clouds",
         "उस रात की घटना ने पूरे इलाके को सिखा दिया कि किसी मासूम के साथ किया गया अन्याय समय की धूल में कभी दफ़न नहीं होता। पीपल वाली सड़क की चुड़ैल कोई शैतान नहीं, बल्कि इंसाफ़ की पुकार थी जिसने सही इंसान को चुनकर अपने कातिल को सलाखों के पीछे पहुँचाया। इसके बाद उस हाईवे पर फिर कभी कोई रहस्यमयी हादसा नहीं हुआ।",
         [("आर्यन", "शांत आवाज़ में डायरी बंद करते हुए", "कभी-कभी जिसे दुनिया भूत समझकर डरती है, वह बस एक अनसुना सच होता है।")], "warm cinematic outro swell"),
    ]
    return _make_story(
        category_id="witch_ghost",
        title="पीपल वाली सड़क की चुड़ैल: आधी रात का सफ़र",
        synopsis="सुनसान हाईवे पर आधी रात को मिली एक सफ़ेद साड़ी वाली रहस्यमयी औरत आर्यन को बाईस साल पुराने दफ़न कत्ल और चौंकाने वाले पारिवारिक सच तक ले जाती है।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", photorealistic 35mm Indian horror cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "कामिनी" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(beats)
        ],
        ending="पीपल के पेड़ के नीचे कड़ा रखते ही कामिनी की रूह को मुक्ति मिल गई और बाईस साल पुराने कातिल महेंद्र राठौर को अदालत ने सलाखों के पीछे भेज दिया।",
        conclusion_moral="इंसाफ़ की आवाज़ को मिट्टी के नीचे कितने भी साल दबाया जाए, सच्चाई सही वक़्त पर खुद अपना गवाह ढूंढ ही लेती है।",
        thumbnail={
            "headline": "आधी रात की चुड़ैल!",
            "visual_concept": "Terrified Indian driver inside car staring at pale woman in white saree standing under foggy peepal tree in headlight beams",
            "image_prompt": "Cinematic horror movie poster, shocked young Indian driver behind steering wheel, eerie pale silhouette of woman in white saree in misty car headlights under ancient peepal tree, cold blue and crimson lighting, 8k",
        },
    )


def _mysterious_village_story() -> dict[str, Any]:
    chars = [
        {"name": "कबीर", "gender": "male", "age_group": "28 years old", "description": "Indian travel journalist in rugged khaki vest with backpack", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "मीरा", "gender": "female", "age_group": "26 years old", "description": "Indian photojournalist in dark sweater carrying DSLR camera", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "मुखिया हरदेव", "gender": "male", "age_group": "58 years old", "description": "Stern village elder in white kurta dhoti and wool shawl", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "कबीर", "gender": "male", "age_group": "28 years old", "physical_appearance": "Sharp eyes, light stubble, rugged khaki jacket", "signature_attire": "Khaki field vest, leather satchel", "personality": "Curious, fearless reporter"},
        {"name": "मीरा", "gender": "female", "age_group": "26 years old", "physical_appearance": "Expressive dark eyes, braided hair, dark woolen sweater", "signature_attire": "Charcoal sweater, camera strap", "personality": "Sharp visual observer, cautious"},
        {"name": "मुखिया हरदेव", "gender": "male", "age_group": "58 years old", "physical_appearance": "Grey mustache, sunken stern eyes, traditional rural turban", "signature_attire": "White kurta dhoti, grey shawl", "personality": "Secretive, fiercely protective of village pact"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["कबीर", "मीरा"], "Deserted Indian village street at dusk, wooden shutters slamming shut simultaneously as sunset light fades, eerie mist",
         "सूरज के डूबते ही ठीक छह बजे कालागढ़ गाँव की हर दुकान और घर के लकड़ी के किवाड़ एक साथ धड़ाम से बंद हो गए। दो मिनट के भीतर पूरी चौपाल वीरान हो गई और हर खिड़की से जलते हुए दीये बुझा दिए गए। रिपोर्टिंग के लिए पहुँचे कबीर और मीरा बीच सड़क पर खड़े थे, तभी गाँव की सीमा पर बने पत्थर के खंभे से तीन बार लोहे का भारी घंटा अपने आप बज उठा।",
         [("मीरा", "कैमरा घुमाते हुए घबराहट में", "कबीर, शाम के छह बजे ही पूरे गाँव में कर्फ्यू जैसा सन्नाटा क्यों पसर गया?"), ("कबीर", "नक्शा देखते हुए हैरानी से", "यह गाँव सरकारी डिजिटल नक्शे से भी गायब है मीरा, यहाँ जरूर कोई बड़ा राज़ छुपा है।")], "wooden shutters banging, distant iron bell"),
        ("character_intro", "suspense", ["कबीर", "मीरा", "मुखिया हरदेव"], "Old stone courtyard lit by single oil lantern, stern village elder Hardev warning Kabir and Meera at wooden threshold",
         "तभी एक पुराने पत्थर के मकान का दरवाज़ा हल्का सा खुला और हाथ में लालटेन लिए मुखिया हरदेव ने दोनों को तुरंत भीतर खींच लिया। उन्होंने भारी लकड़ी की सांकल अंदर से चढ़ाई और खिड़की के पल्ले पर मोटा काला पर्दा डाल दिया। हरदेव के चेहरे पर पसीने की बूँदें थीं और उनकी नज़र बार-बार आँगन में बनी सूखी बावड़ी की तरफ जा रही थी।",
         [("मुखिया हरदेव", "दबी गंभीर आवाज़ में चेतावनी देते हुए", "अगर जान प्यारी है तो सुबह के छह बजे से पहले आँगन से बाहर कदम मत रखना।"), ("कबीर", "नोटबुक निकालते हुए सवाल पूछते हैं", "मुखिया जी, हर पूर्णिमा की रात गाँव के लोग किस चीज़ से डरकर घर बंद करते हैं?")], "heavy door latch sliding, tense silence"),
        ("first_strange_incident", "horror", ["कबीर", "मीरा"], "Nighttime view through cracked wooden window showing lines of glowing orange torches moving silently into forbidden forest",
         "रात के ग्यारह बजे कबीर ने खिड़की की पतली दरार से बाहर झाँका तो उसे जंगल की पगडंडी पर दर्जनों जलती मशालों की कतारें चुपचाप आगे बढ़ती दिखाई दीं। हैरानी की बात यह थी कि मशाल थामे लोगों के चलने से धूल बिल्कुल नहीं उड़ रही थी और न ही किसी के बोलने की आवाज़ आ रही थी। मीरा ने ज़ूम लेंस से क्लोजअप छवि खींची तो कैमरे की स्क्रीन पर दिखा कि उन चेहरों पर पीले रंग के मिट्टी के मुखौटे बंधे हुए थे।",
         [("मीरा", "कैमरे की स्क्रीन दिखाते हुए धीमे से", "कबीर, यह तो गाँव के ही लोग लग रहे हैं... फिर मुखिया ने हमें बाहर जाने से क्यों रोका?"), ("कबीर", "बैग कंधे पर टांगते हुए निश्चय से", "मुखिया सो चुके हैं, हमें अभी चुपचाप इन मशालों के पीछे जंगल तक चलना होगा।")], "distant rhythmic footsteps, crackling fire"),
        ("suspense_development", "suspense", ["कबीर", "मीरा"], "Forbidden dense forest clearing with ancient stone stepwell glowing dimly with amber lanterns, stacked wooden crates",
         "पीछे-पीछे चलते हुए दोनों गाँव से दो किलोमीटर अंदर वर्जित जंगल के उस प्राचीन खंडहर तक जा पहुँचे, जहाँ एक विशाल सीढ़ीदार बावड़ी बनी थी। बावड़ी के नीचे की सीढ़ियों पर दर्जनों पुरानी लकड़ी की पेटियाँ और ताँबे के घड़े रखे हुए थे, जिन्हें कुछ लोग रस्सियों से ऊपर खींच रहे थे। मीरा ने झाड़ियों के पीछे से वीडियो रिकॉर्डिंग शुरू की तभी उसका पैर सूखी टहनी पर पड़ गया।",
         [("मीरा", "साँस रोकते हुए कबीर का हाथ थामकर", "नीचे देखो, वह कोई भूत-प्रेत की पूजा नहीं कर रहे... वो तो बावड़ी के तहखाने से कुछ निकाल रहे हैं!"), ("कबीर", "चट्टान के पीछे झुकते हुए", "चुप रहो, वह सामने मुखिया हरदेव ही हैं जो पेटियों पर मुहर लगा रहे हैं।")], "twig snapping, rope pulley creaking"),
        ("suspense_development", "horror", ["कबीर", "मुखिया हरदेव"], "Two masked villagers grabbing Kabir near dark forest stepwell under flickering torchlight",
         "टहनी टूटने की आवाज़ सुनते ही मशाल लिए दो नकाबपोश तेज़ी से झाड़ियों की तरफ दौड़े और उन्होंने कबीर को पकड़कर बावड़ी के चबूतरे पर धकेल दिया। मुखिया हरदेव ने गुस्से से मीरा के हाथ से कैमरा छीन लिया और उसका मेमोरी कार्ड निकालने की कोशिश की। तभी हवा का एक तेज़ झोंका आया और बावड़ी के सबसे निचले अंधेरे कुंड से किसी लोहे के भारी फाटक के खुलने की गूँज उठी।",
         [("मुखिया हरदेव", "क्रोध और घबराहट में चिल्लाते हुए", "मैंने तुम दोनों को घर में रहने को कहा था! अब तुमने गाँव का सबसे बड़ा प्रतिबंध तोड़ दिया है।"), ("कबीर", "धूल झाड़ते हुए निडरता से", "आप लोग भूत की अफवाह फैलाकर इस जंगल की बावड़ी में कौन सा अवैध खज़ाना छुपा रहे हैं?")], "struggle sounds, deep hollow metallic groan"),
        ("suspense_development", "suspense", ["कबीर", "मीरा", "मुखिया हरदेव"], "Ancient underground stone chamber beneath stepwell filled with rusted mining tools, cracked wooden beams, sealed iron vault door",
         "कबीर की बात सुनकर मुखिया हरदेव का चेहरा सफ़ेद पड़ गया और उन्होंने लालटेन नीचे झुकाकर बावड़ी के अंदर मौजूद एक लोहे के बंद द्वार की तरफ इशारा किया। हरदेव ने बताया कि पचास साल पहले उनके पूर्वजों ने सोने के लालच में यहाँ अवैध खदान खोदी थी, जिसमें ज़हरीली गैस रिसाव से बाहर से आए चालीस मज़दूर अंदर ही दफ़न हो गए थे। हर पूर्णिमा को तापमान बदलने से कुंड से जहरीला धुआँ और पुराने पाइपों से चीखने जैसी आवाज़ें निकलती हैं।",
         [("मुखिया हरदेव", "कांपती आवाज़ में हकीकत बताते हुए", "हम किसी खज़ाने की पूजा नहीं करते, हम हर महीने इस सील दरवाज़े पर चूने और मिट्टी का लेप लगाते हैं ताकि जहरीली गैस गाँव में न फैले।"), ("मीरा", "आश्चर्य से चारों ओर देखते हुए", "तो नक्शे से गाँव को गायब करवाने और छह बजे दरवाज़े बंद करने का कारण यह ज़हरीला रिसाव था?")], "dripping water, eerie gas hiss through rocks"),
        ("major_revelation", "horror", ["कबीर", "मीरा", "मुखिया हरदेव"], "Cracked brass warning plaque from 1974 reading danger toxic shaft beside torn cloth and rusted miner helmet",
         "मीरा ने बावड़ी की दीवार पर लगी पीतल की पुरानी पट्टिका पर धूल साफ़ की, जिस पर सन् उन्नीस सौ चौहत्तर की तारीख और खदान मालिक का नाम खुदा हुआ था। अचानक कबीर को याद आया कि सरकारी अभिलेखागार में उसने इसी तारीख को चालीस लापता मज़दूरों की फाइल देखी थी, जिन्हें रिकॉर्ड में बाढ़ में बहा हुआ दिखा दिया गया था। तभी एक ग्रामीण ने दौड़कर सूचना दी कि खदान के पूर्वी वेंट से सफेद जहरीली भाप बाहर निकल रही है।",
         [("कबीर", "पट्टिका की तस्वीर लेते हुए", "पचास साल से उन मज़दूरों के परिवार आज भी न्याय का इंतज़ार कर रहे हैं मुखिया जी, इसे छुपाया नहीं जा सकता!"), ("मुखिया हरदेव", "पूर्व दिशा की ओर देखते हुए घबराकर", "सावधान हो जाओ! आज हवा का रुख गाँव की तरफ है, अगर वेंट बंद नहीं हुआ तो पूरा इलाका बेहोश हो जाएगा।")], "hissing steam, urgent shouting"),
        ("suspense_development", "suspense", ["कबीर", "मीरा", "मुखिया हरदेव"], "Villagers and Kabir rushing with wet cloth masks and sandbags to seal stone vent shaft in dark misty woods",
         "खतरा सिर पर देखकर कबीर और मीरा ने अपने कपड़ों को गीला करके नाक पर बाँधा और ग्रामीणों के साथ रेत की बोरियाँ उठाकर पूर्वी हिस्से के खुले वेंट को बंद करने में जुट गए। धुएँ के बीच बावड़ी के भीतर से किसी के खांसने और दीवार पीटने जैसी गूँज सुनाई दे रही थी, जिसने सबके रोंगटे खड़े कर दिए। मीरा ने अपने बैकअप फोन से जिला प्रशासन और आपदा प्रबंधन टीम को लोकेशन भेजकर तुरंत मदद मँगवा ली।",
         [("मीरा", "फ़ोन की स्क्रीन दिखाते हुए हाँफते हुए", "नेटवर्क टीले के ऊपर से पकड़ लिया है कबीर! भूवैज्ञानिक और बचाव दल आधे घंटे में पहुँच रहे हैं।"), ("कबीर", "आखिरी बोरी वेंट पर रखते हुए", "शाबाश मीरा, अब न तो कोई जहरीली गैस फैलेगी और न ही पचास साल पुराना सच दफ़न रहेगा।")], "heavy sandbags thudding, coughing, wind howling"),
        ("climax", "horror", ["कबीर", "मीरा", "मुखिया हरदेव"], "Emergency floodlights illuminating ancient stepwell as rescue engineers open sealed rusted mine gate with respirators",
         "कुछ ही देर में पहाड़ी रास्ते से सरकारी एम्बुलेंस, पुलिस और खदान सुरक्षा विशेषज्ञों के सर्चलाइट्स ने पूरे जंगल को दिन जैसा रोशन कर दिया। सुरक्षा मास्क पहनकर जब विशेषज्ञों ने पचास साल पुराना वह लोहे का फाटक कटर से काटा, तो अंदर दीवारों पर मज़दूरों द्वारा आखिरी वक्त में पत्थर से खोदे गए नाम और संदेश साफ़ दिखाई दे रहे थे। गाँव के बुजुर्ग अपनी आँखें नीची करके खड़े थे क्योंकि आधी सदी पुराना अपराध आज दुनिया के सामने आ चुका था।",
         [("मुखिया हरदेव", "सिर झुकाकर अफसरों के सामने", "हमारे बाप-दादाओं ने लालच में जो पाप किया, उसका बोझ हम पचास साल से भूत का नाम देकर ढो रहे थे।"), ("कबीर", "माइक ऑन करते हुए रिपोर्ट दर्ज करते हैं", "यह किसी चुड़ैल का शाप नहीं, बल्कि इंसान के लालच से उपजा एक भयानक इतिहास था।")], "metal angle grinder sparks, floodlight hum"),
        ("shocking_twist", "suspense", ["कबीर", "मीरा"], "Meera examining rusted silver locket retrieved from underground shaft showing photo of young village elder",
         "सुबह के वक्त बचाव टीम ने खदान के अंदर से एक पुराना चाँदी का लॉकेट बाहर निकाला, जिसके अंदर एक युवा लड़की की तस्वीर और पीछे 'सन् उन्नीस सौ चौहत्तर' लिखा था। लॉकेट देखकर मुखिया हरदेव की पत्नी फूट-फूटकर रोने लगीं क्योंकि वह लॉकेट उनके लापता छोटे भाई का था, जिसे खुद मुखिया के पिता ने मज़दूरों के साथ अंदर बंद कर दिया था। जिसे पूरा गाँव भूतिया साया मानकर डरता था, वह दरअसल अपनों की ही दफ़न की हुई चीख थी।",
         [("मीरा", "लॉकेट हाथ में थामे स्तब्ध स्वर में", "मुखिया जी, पचास साल से इस गाँव की हर शाम सन्नाटे में इसलिए डूबती थी क्योंकि अपराध अपनों के ही बीच था।"), ("कबीर", "गहरी संवेदना से देखते हुए", "अब इन सबकी आत्मा को तभी चैन मिलेगा जब इनके नाम का स्मारक इसी चौपाल पर बनेगा।")], "soft mournful flute, weeping in background"),
        ("suspense_development", "suspense", ["कबीर", "मीरा"], "Government surveyors putting yellow hazard tape and concrete sealing cap over old toxic well in morning light",
         "दो दिनों के भीतर भूवैज्ञानिक टीम ने जहरीली गैस के रिसाव को आधुनिक पाइपलाइन से सुरक्षित तरीके से निष्क्रिय कर दिया और खदान के मुहाने को कंक्रीट से पक्का बंद कर दिया। प्रशासन ने उस गाँव को दोबारा आधिकारिक नक्शे पर दर्ज किया और पचास साल पहले मारे गए सभी चालीस मज़दूरों के वंशजों को मुआवज़ा व सम्मान देने की घोषणा की।",
         [("कबीर", "नक्शे पर गाँव का नाम चिह्नित करते हुए", "आखिरकार कालागढ़ अब भारत के नक्शे से गायब नहीं रहेगा मीरा।"), ("मीरा", "कैमरा बैग में रखते हुए मुस्कुराती हैं", "और अब यहाँ के लोगों को शाम छह बजे अपने दरवाज़े बंद करने की ज़रूरत भी नहीं पड़ेगी।")], "concrete mixer hum, bright morning birds"),
        ("meaningful_ending", "suspense", ["कबीर", "मीरा", "मुखिया हरदेव"], "Evening at village square with warm streetlamps turned on, villagers gathering peacefully with glowing diyas at 7 PM",
         "एक महीने बाद जब कबीर और मीरा दोबारा कालागढ़ पहुँचे तो शाम के सात बजे भी गाँव की गलियाँ जगमगा रही थीं और चौपाल पर बच्चे हँसते हुए खेल रहे थे। पुरानी बावड़ी के पास अब एक स्वच्छ पत्थर का स्मारक खड़ा था, जिस पर उन चालीस मेहनतकश लोगों के नाम सुनहरे अक्षरों में खुदे हुए थे।",
         [("मुखिया हरदेव", "आँगन में दीया जलाते हुए सुकून से", "पचास साल बाद आज पहली बार इस गाँव ने बिना डर के रात का उजाला देखा है।"), ("कबीर", "स्मारक को प्रणाम करते हुए", "जब अंधविश्वास का पर्दा उठता है, तभी असली अंधेरा खत्म होता है।")], "evening temple bells, calm village chatter"),
        ("meaningful_ending", "suspense", ["कबीर", "मीरा"], "Kabir and Meera driving away on paved rural road looking back at illuminated peaceful village",
         "कालागढ़ की यह डॉक्यूमेंट्री जब प्रकाशित हुई तो लाखों लोगों ने उस भूले हुए गाँव के सच को देखा और सराहा। हर बार की तरह उस शाम भी हवा चल रही थी, लेकिन उसमें किसी खतरे या जहर की नहीं बल्कि आज़ादी और सुकून की खुशबू थी।",
         [("मीरा", "खिड़की से पीछे गाँव देखते हुए", "कभी-कभी सबसे भयानक कहानियों के पीछे भी इंसानी गलती का ही सच छुपा होता है।"), ("कबीर", "गाड़ी आगे बढ़ाते हुए", "चलो मीरा, अब किसी और अनसुलझे रहस्य की तलाश में आगे बढ़ते हैं।")], "car driving smoothly, warm outro music"),
        ("meaningful_ending", "suspense", ["कबीर"], "Close-up of printed newspaper headline and monument plaque under golden morning rays",
         "कालागढ़ गाँव की कहानी आज भी याद दिलाती है कि डर हमेशा अंधेरे से नहीं, बल्कि छुपाए गए सच से पैदा होता है। जब तक कोई हिम्मत करके बंद दरवाज़ों के पीछे झाँकता नहीं, तब तक पुरानी अफवाहें पीढ़ियों को डराती रहती हैं।",
         [("कबीर", "कैमरे की ओर देखते हुए शांत स्वर में", "कालागढ़ का शाप खत्म हो चुका है... क्योंकि सच आखिरकार बाहर आ गया।")], "deep resonant closing note"),
        ("meaningful_ending", "suspense", ["कबीर"], "Wide serene aerial view of Indian village surrounded by sunlit green forest",
         "सूरज ढलने के बाद भी अब कालागढ़ की चौपाल पर सन्नाटा नहीं उतरता, बल्कि जीवन अपनी सामान्य रफ़्तार से चलता है। जो जंगल कभी वर्जित और शापित माना जाता था, अब वहाँ नए पेड़ और सुरक्षा की रोशनी जगमगा रही है।",
         [("कबीर", "आखिरी नोट लिखते हुए", "परछाइयाँ तभी तक डराती हैं जब तक उन पर सच की रोशनी न पड़े।")], "peaceful ambient outro"),
    ]
    return _make_story(
        category_id="mysterious_village",
        title="कालागढ़ गाँव का शाप: सूरज ढलते ही सन्नाटा",
        synopsis="शाम छह बजे के बाद नक्शे से गायब एक गाँव में हर घर के दरवाज़े क्यों बंद हो जाते हैं? कबीर और मीरा जंगल की बावड़ी में दफ़न पचास साल पुराने राज़ का पर्दाफाश करते हैं।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", atmospheric Indian mystery cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "मीरा" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="गाँव के बाहर खदान से होने वाले ज़हरीले गैस रिसाव को सील कर दिया गया और पचास साल पहले मारे गए मज़दूरों को सम्मान मिलने के साथ ही गाँव का खौफ़ हमेशा के लिए मिट गया।",
        conclusion_moral="डर अक्सर अनदेखे रहस्य और छुपाए गए इतिहास से जन्म लेता है; सच का सामना होते ही बड़े से बड़ा अंधविश्वास टूट जाता है।",
        thumbnail={
            "headline": "गाँव का खौफ़नाक राज़!",
            "visual_concept": "Shocked journalist holding lantern in deserted Indian village at dusk with glowing torches in forbidden forest background",
            "image_prompt": "Cinematic thriller poster, terrified Indian man holding brass lantern in deserted misty Indian village street, glowing orange torches entering dark forest behind him, moody teal and amber lighting, 8k",
        },
    )


def _locked_room_mystery_story() -> dict[str, Any]:
    chars = [
        {"name": "सिद्धार्थ", "gender": "male", "age_group": "32 years old", "description": "Indian forensic detective in dark coat holding brass magnifying glass", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "तन्वी", "gender": "female", "age_group": "27 years old", "description": "Hotel heritage manager in navy blazer with pale anxious expression", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "दीवान जी", "gender": "male", "age_group": "60 years old", "description": "Old caretaker with white beard carrying heavy keyring", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "सिद्धार्थ", "gender": "male", "age_group": "32 years old", "physical_appearance": "Sharp analytical eyes, charcoal trench coat, crisp shirt", "signature_attire": "Charcoal coat, leather notebook", "personality": "Razor-sharp logical forensic mind"},
        {"name": "तन्वी", "gender": "female", "age_group": "27 years old", "physical_appearance": "Tie-back dark hair, anxious watchful eyes, navy blazer", "signature_attire": "Navy formal blazer, silver watch", "personality": "Responsible, terrified of hotel reputation collapse"},
        {"name": "दीवान जी", "gender": "male", "age_group": "60 years old", "physical_appearance": "Bent posture, spectacles, trembling hands, grey kurta", "signature_attire": "Grey kurta, iron ring of vintage keys", "personality": "Superstitious, hiding old architectural secret"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["सिद्धार्थ", "तन्वी"], "Old heritage hotel corridor outside room number 13, heavy oak door bolted from inside, panicked manager knocking",
         "रात के ठीक पौने एक बजे हेरिटेज होटल के कमरा नंबर तेरह के अंदर से काँच टूटने और किसी के गला घोंटने जैसी भयानक चीख गूँज उठी। दरवाज़ा अंदर से लोहे की भारी सिटकनी से बंद था और एकमात्र खिड़की पर बाहर से मोटी लोहे की जाली लगी हुई थी। जब तन्वी ने मास्टर चाबी से ताला खुलवा कर दरवाज़ा तुड़वाया, तो कमरा पूरी तरह खाली था और पलंग के सामने की दीवार पर लाल स्याही से एक नाम खुदा हुआ था।",
         [("तन्वी", "कांपते हुए मोबाइल फ्लैशलाइट दिखाकर", "सिद्धार्थ, कमरा अंदर से बंद था, फिर वह मेहमान हवा में कैसे गायब हो गया?"), ("सिद्धार्थ", "फर्श के टूटे काँच की जाँच करते हुए", "कोई इंसान दीवारों के आर-पार नहीं जा सकता तन्वी, इस कमरे में निकलने का कोई दूसरा रास्ता जरूर है।")], "door battering thud, shattering glass echo"),
        ("character_intro", "suspense", ["सिद्धार्थ", "तन्वी", "दीवान जी"], "Inside vintage wood-paneled hotel room 13 with antique wardrobe, Persian rug, and red writing on plaster wall",
         "डिटेक्टिव सिद्धार्थ ने कमरे के चारों कोनों को ध्यान से नापना शुरू किया जबकि पुराने केयरटेकर दीवान जी दरवाज़े के बाहर खड़े माला जप रहे थे। मेज़ पर मेहमान की आधी पी हुई कॉफी का कप अभी भी हल्का गुनगुना था और उसका ब्रीफकेस खुला पड़ा था, जिसमें से एक पुराने बैंक लॉकर की चाबी गायब थी। दीवार पर लाल रंग से लिखा था कि 'जो तेरह नंबर में सोएगा, वह सुबह नहीं देखेगा'।",
         [("दीवान जी", "हाथ जोड़कर पीछे हटते हुए", "साहब, यह कमरा चालीस साल से शापित है, यहाँ रात बारह के बाद कोई बाहर नहीं निकल पाता।"), ("सिद्धार्थ", "दीवार की लिखावट सूंघते हुए", "यह खून नहीं है दीवान जी, यह लाल वार्निश पेंट है जो अभी गीला भी नहीं सूखा है।")], "floorboards creaking, faint ticking clock"),
        ("first_strange_incident", "horror", ["सिद्धार्थ", "तन्वी"], "Close-up of heavy antique wooden wardrobe inside locked room with faint cold draft blowing dust motes",
         "जैसे ही सिद्धार्थ ने खिड़की के पास रखी मोमबत्ती बुझाई, उसने देखा कि लौ बुझने के ठीक पहले ठंडी हवा का एक झोंका दरवाज़े से नहीं बल्कि कोने में रखी भारी सागौन की अलमारी के निचले हिस्से से आ रहा था। उसने अलमारी के अंदर लटके कोट हटाकर लकड़ी की पिछली दीवार पर उँगलियों से दस्तक दी, तो अंदर से ठोस पत्थर के बजाय खोखली गूँज सुनाई दी। उसी क्षण ऊपर के वेंटिलेशन से किसी के तेज़ साँस लेने की धीमी आवाज़ नीचे तैरती आई।",
         [("तन्वी", "चौंककर अलमारी की तरफ देखते हुए", "इस अलमारी के पीछे तो सिर्फ पत्थर की मोटी दीवार होनी चाहिए, यह खोखली आवाज़ कैसी है?"), ("सिद्धार्थ", "अलमारी के नीचे झुकी हुई कील खींचते हुए", "यह अलमारी दीवार में जड़ी हुई है तन्वी... पर इसके तले में स्प्रिंग वाला गुप्त कब्ज़ा लगा है।")], "hollow wood knocking, faint breath whisper"),
        ("suspense_development", "suspense", ["सिद्धार्थ", "तन्वी"], "Secret narrow brick shaft behind open wardrobe back panel descending steeply into darkness",
         "अलमारी के निचले खांचे में लगी पीतल की खूंटी दबाते ही पिछला तख्ता एक झटके के साथ अंदर की ओर घूम गया और पीछे ईंटों से बनी एक संकरी गुप्त सुरंग दिखाई दी। सुरंग की सीढ़ियों पर ताज़ा कीचड़ और किसी भारी चीज़ को घसीटे जाने के समानांतर निशान नीचे की ओर जा रहे थे। सिद्धार्थ ने जेब से टॉर्च निकाली और तन्वी को पुलिस को सूचना देने के लिए कहकर खुद सीढ़ियों से नीचे उतरने लगा।",
         [("सिद्धार्थ", "सुरंग के मुहाने पर झुकते हुए", "मेहमान का वजन ज़्यादा था, घसीटने के निशान ताज़ा हैं, वह अभी ज़्यादा दूर नहीं गया होगा!"), ("तन्वी", "सीढ़ियों की तरफ देखते हुए", "सिद्धार्थ, अकेले मत जाओ, नीचे की हवा बहुत ठंडी और भारी है।")], "stone steps echoing, metal latch click"),
        ("suspense_development", "horror", ["सिद्धार्थ"], "Dark damp stone basement beneath hotel with rusted iron pipes, old hotel luggage, and flickering bulb",
         "नीचे उतरने पर सुरंग होटल के उस पुराने बॉयलर बेसमेंट में खुली, जिसे बीस साल पहले छत धंसने के कारण बंद घोषित कर दिया गया था। एक कोने में बेहोश पड़ा मेहमान रस्सियों से बंधा मिला, जिसके मुँह पर कपड़ा ठूँसा हुआ था और सिर पर हल्की चोट लगी थी। सिद्धार्थ ने तुरंत रस्सियाँ खोलकर उसकी नब्ज़ जाँची तो वह ज़िंदा था, लेकिन तभी पीछे से बेसमेंट का मुख्य लोहे का दरवाज़ा ज़ोरदार धमाके से बंद हो गया।",
         [("सिद्धार्थ", "दरवाज़े की तरफ लपकते हुए", "तुम यहीं लेटे रहो, ऊपर से किसी ने हमारी हर हरकत देख ली है और हमें यहीं बंद कर दिया है!")], "heavy iron door slamming, distant footsteps running"),
        ("suspense_development", "suspense", ["सिद्धार्थ", "दीवान जी"], "Silhouette of old caretaker Diwan Ji holding hotel master blueprint in upper boiler balcony",
         "ऊपर की लोहे की जाली वाली बालकनी पर हाथ में नक्शा और टॉर्च लिए दीवान जी खड़े मुस्कुरा रहे थे, जबकि उनके बगल में होटल के असली मालिक का पुराना साझेदार खड़ा था। दीवान जी ने बताया कि इस इमारत के गुप्त गलियारे चालीस साल पहले तस्करी का माल छुपाने के लिए बनाए गए थे और आज का मेहमान उस बंद बैंक लॉकर का असली वारिस था जिसे मालिक हड़पना चाहता था। उन्होंने कमरे से गायब करने का नाटक इसलिए रचा ताकि पुलिस इसे भूत का किस्सा मानकर फाइल बंद कर दे।",
         [("दीवान जी", "ऊपर से ठंडी आवाज़ में", "चालीस साल से हर किसी को यही यकीन था कि तेरह नंबर कमरा शापित है, आज आप भी इसी अंधेरे में दफ़न हो जाएंगे।"), ("सिद्धार्थ", "नीचे पड़े लोहे के पाइप को उठाते हुए", "हर गुप्त सुरंग की हवा बाहर निकलने के लिए एक और निकास रखती है दीवान जी!")], "metallic echo, villainous calm voice"),
        ("major_revelation", "suspense", ["सिद्धार्थ", "तन्वी"], "Tanvi entering boiler room from exterior garden service hatch with two local policemen",
         "इससे पहले कि दीवान जी बॉयलर का भाप वाल्व खोल पाते, बेसमेंट के पिछले बगीचे वाली सर्विस खिड़की को तोड़कर तन्वी दो सशस्त्र सिपाहियों के साथ अंदर दाखिल हो गई। सिद्धार्थ ने तन्वी को पहले ही होटल के पुराने नक्शे में मौजूद सर्विस डक्ट के बारे में संदेश भेज दिया था, जिससे पुलिस ठीक समय पर अंदर पहुँच गई। दोनों हमलावरों ने भागने की कोशिश की लेकिन सिपाहियों ने बालकनी पर ही उन्हें दबोच लिया।",
         [("तन्वी", "राहत भरी साँस लेते हुए आगे बढ़कर", "सिद्धार्थ, तुम ठीक हो न? तुम्हारे मैसेज ने ठीक वक़्त पर हमें बगीचे वाला रास्ता दिखा दिया।"), ("सिद्धार्थ", "दीवान जी की चाबियाँ ज़ब्त करते हुए", "इंसान जब लालच में अंधा होता है तो सबसे पहले किसी भूत या शाप की कहानी ही गढ़ता है।")], "door crashing open, police whistle"),
        ("suspense_development", "suspense", ["सिद्धार्थ", "दीवान जी"], "Police inspecting hidden vault behind wardrobe revealing stolen antique watches, keys, and forged deeds",
         "सुबह होने से पहले पुलिस ने सुरंग के बीच बनी एक छोटी दीवार को तोड़ा, जहाँ से पिछले दस सालों में उस सीलबंद कक्ष से गायब हुए अन्य यात्रियों के चोरी किए गए दस्तावेज़, पुरानी घड़ियाँ और वह बैंक लॉकर की चाबी बरामद हो गई। होटल के साझेदार ने कबूल किया कि हर बार वे उन्हीं अमीर मेहमानों को तेरहवें नंबर का कक्ष देते थे जिनके पास पुराने ज़मीनी कागज़ात होते थे।",
         [("दीवान जी", "हथकड़ी पहने सिर झुकाते हुए", "हमने सोचा था कि भूत का डर दिखाकर कोई इस कक्ष की अलमारी को हाथ भी नहीं लगाएगा।"), ("सिद्धार्थ", "सबूत की थैली सील करते हुए", "एक खुफिया जांचकर्ता कभी बंद दरवाज़े से नहीं, बल्कि उसके पीछे छुपी बनावट से सच ढूंढता है।")], "camera shutter flashes, handcuffs locking"),
        ("climax", "suspense", ["सिद्धार्थ", "तन्वी"], "Morning sunlight streaming into room 13 as carpenters dismantle the hidden wardrobe door mechanism",
         "अगली सुबह तन्वी ने बढ़ई बुलवाकर उस रहस्यमयी कक्ष की अलमारी और गुप्त सुरंग को हमेशा के लिए ईंट-सीमेंट से बंद करवा दिया। मेहमान को अस्पताल में प्राथमिक इलाज के बाद होश आ गया और उसने अपने परिवार की धरोहर सुरक्षित लौटाने के लिए सिद्धार्थ का आभार जताया। होटल के कर्मचारियों के बीच फैला चालीस साल पुराना डर एक ही रात में खत्म हो गया।",
         [("तन्वी", "मेज़ से वार्निश का डिब्बा हटाते हुए", "आज के बाद इस होटल में कोई भी इस कक्ष से डरकर नहीं भागेगा।"), ("सिद्धार्थ", "मुस्कुराते हुए डायरी बंद करते हुए", "रहस्य चाहे जितना असंभव दिखे, उसके पीछे कोई न कोई भौतिक सुराग ज़रूर छूटता है।")], "hammering wood, bright morning birds"),
        ("shocking_twist", "suspense", ["सिद्धार्थ", "तन्वी"], "Siddharth pointing at old 1986 architectural blueprint showing Room 13 was originally designed as a bank vault anteroom",
         "जाँच समेटते समय सिद्धार्थ ने जब होटल के पुराने नक्शे को रोशनी के सामने रखा, तो एक आखिरी हैरान करने वाला सच सामने आया। सन् उन्नीस सौ छियासी में यह कमरा कोई गेस्ट रूम नहीं, बल्कि इस कोठी के असली मालिक का गुप्त तिजोरी कक्ष था और दीवान जी खुद उस पुराने मालिक के असली मुनीम के बेटे थे। तन्वी के परिवार ने जब कोठी खरीदकर होटल बनाया तो दीवान जी ने सिर्फ उस लॉकर को वापस पाने के लिए नौकरी की थी।",
         [("तन्वी", "नक्शा देखकर स्तब्ध होते हुए", "यानी दीवान जी पंद्रह साल से इसी एक चाबी के लिए हमारे होटल में वफ़ादारी का नाटक कर रहे थे!"), ("सिद्धार्थ", "नक्शा मोड़ते हुए गंभीरता से", "जी हाँ, अतीत का लालच कभी शांत नहीं होता, बस सही मौके का इंतज़ार करता है।")], "paper unfolding, dramatic chime"),
        ("meaningful_ending", "suspense", ["सिद्धार्थ", "तन्वी"], "Hotel lobby filled with cheerful daylight guests, Room 13 brass nameplate cleanly polished on oak door",
         "एक हफ्ते बाद होटल फिर से सैलानियों से गुलज़ार था और कमरा नंबर तेरह को पूरी तरह नया रूप देकर खोला गया, जहाँ अब न कोई गुप्त सुरंग थी और न ही कोई भयावह साया। स्थानीय अखबारों में डिटेक्टिव सिद्धार्थ की सूझबूझ की खूब चर्चा हुई।",
         [("तन्वी", "काउंटर पर फूल रखते हुए मुस्कुराकर", "आपकी वजह से मेरे पिता की मेहनत और यह होटल बर्बाद होने से बच गया सिद्धार्थ।"), ("सिद्धार्थ", "चश्मा ठीक करते हुए", "हर अंधेरे के पीछे एक तर्क होता है तन्वी, बस डर को अपनी आँखों पर पर्दा न डालने दें।")], "lobby piano softly playing"),
        ("meaningful_ending", "suspense", ["सिद्धार्थ"], "Siddharth walking out of heritage hotel gate into crisp golden morning air with trench coat",
         "बाहर निकलते हुए सिद्धार्थ ने एक आखिरी बार पहली मंज़िल की उस बड़ी खिड़की को देखा जहाँ अब सूरज की रोशनी बिना किसी जाली के चमक रही थी। बंद कमरे का वह असंभव रहस्य पूरी तरह सुलझ चुका था।",
         [("सिद्धार्थ", "अपने आप से बुदबुदाते हुए", "दीवारें बोलती नहीं हैं, पर उन पर छूटे निशान हर गुनाह की गवाही दे देते हैं।")], "soft footsteps on gravel, warm swell"),
        ("meaningful_ending", "suspense", ["सिद्धार्थ"], "Close-up of closed case file stamped SOLVED beside brass magnifying glass on wooden desk",
         "मेज़ पर रखी केस फाइल पर 'सुलझा हुआ' की मुहर लग चुकी थी और दीवान जी समेत दोनों साज़िशकर्ताओं को अदालत से सज़ा मिल गई। जो कमरा कभी मौत के डर का प्रतीक था, वह अब सुरक्षित पनाहगाह बन गया।",
         [("सिद्धार्थ", "फाइल दराज में रखते हुए", "बंद कमरे का राज़ अक्सर बाहर से नहीं, अंदर छुपी चालाकी से खुलता है।")], "drawer closing, steady theme"),
        ("meaningful_ending", "suspense", ["सिद्धार्थ", "तन्वी"], "Warm evening lantern outside hotel porch with peaceful garden and clear night sky",
         "उस रात जब दोबारा घड़ी ने बारह बजाए, तो कमरा नंबर तेरह से कोई चीख नहीं आई बल्कि शांत हवा में पर्दे लहराते रहे। डर पर तर्क की जीत ने एक पूरे परिवार की शांति लौटा दी थी।",
         [("तन्वी", "दीवार की घड़ी देखते हुए शांत मन से", "आज रात बारह बजने पर भी मन में कोई खौफ़ नहीं है।")], "gentle night crickets, calm music"),
        ("meaningful_ending", "suspense", ["सिद्धार्थ"], "Wide dusk skyline of old Indian town with warm golden windows",
         "इस घटना ने साबित कर दिया कि भूत-प्रेत के नाम पर रची गई हर कहानी के पीछे कई बार इंसानी साज़िश का गहरा जाल बिछा होता है। परछाई किसकी थी का यह मामला हमेशा याद रखा जाएगा।",
         [("सिद्धार्थ", "शांत स्वर में निष्कर्ष देते हुए", "असंभव दिखने वाला हर ताला अपनी चाबी अपने ही कमरे में रखता है।")], "cinematic outro music"),
    ]
    return _make_story(
        category_id="locked_room_mystery",
        title="कमरा नंबर 13 का ताला: अंदर से चीख किसकी थी?",
        synopsis="अंदर से बंद होटल के कमरा नंबर तेरह से आधी रात को चीख आने के बाद मेहमान हवा में गायब हो जाता है। डिटेक्टिव सिद्धार्थ दीवारों के पीछे छुपी असंभव सुरंग का पर्दाफाश करता है।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", noir Indian detective mystery cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "तन्वी" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="अलमारी के पीछे बनी चालीस साल पुरानी गुप्त सुरंग और बैंक लॉकर की चोरी का पर्दाफाश हो गया; दीवान जी समेत दोनों अपराधियों को गिरफ्तार कर कमरा नंबर तेरह का खौफ़ खत्म कर दिया गया।",
        conclusion_moral="असंभव दिखने वाले हर रहस्य के पीछे कोई न कोई मानवीय योजना छुपी होती है; डर के बजाय तर्क ही सच्चाई तक पहुँचाता है।",
        thumbnail={
            "headline": "बंद कमरे में कौन था?",
            "visual_concept": "Shocked forensic detective peering into secret dark passage behind antique wardrobe with red warning on wall",
            "image_prompt": "Cinematic mystery thriller poster, intense Indian detective holding flashlight examining chained heavy wooden door with ominous red warning scratches, dark corridor mist, high contrast chiaroscuro, 8k",
        },
    )


def _missing_person_story() -> dict[str, Any]:
    chars = [
        {"name": "अर्जुन", "gender": "male", "age_group": "30 years old", "description": "Indian software engineer in dark sweater with anxious intense eyes", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "नंदिनी", "gender": "female", "age_group": "28 years old", "description": "Arjun's sister wearing mustard shawl with tearful watchful eyes", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "अमित", "gender": "male", "age_group": "34 years old", "description": "Mysterious bearded man in damp trench coat resembling lost brother", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "अर्जुन", "gender": "male", "age_group": "30 years old", "physical_appearance": "Clean-shaven Indian man, glasses, tense brow", "signature_attire": "Charcoal wool sweater, wristwatch", "personality": "Protective, sharp memory for childhood details"},
        {"name": "नंदिनी", "gender": "female", "age_group": "28 years old", "physical_appearance": "Long dark hair, expressive emotional eyes", "signature_attire": "Mustard shawl over cream kurta", "personality": "Hopeful yet deeply suspicious"},
        {"name": "अमित", "gender": "male", "age_group": "34 years old", "physical_appearance": "Pale face, scar near eyebrow, wet black raincoat", "signature_attire": "Black raincoat, tarnished silver ticket stub", "personality": "Quiet, evasive, hiding grave secret"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["अर्जुन", "नंदिनी", "अमित"], "Rain-lashed Indian house porch at midnight, front door opening to reveal a drenched man matching a 12-year-old missing poster",
         "बारह साल पहले शिमला जाने वाली रात की ट्रेन से लापता हुए बड़े भाई अमित की तस्वीर आज भी घर की दीवार पर टंगी थी। बाहर तेज़ तूफ़ान के बीच ठीक बारह बजे किसी ने दरवाज़े पर ठीक वही तीन-दो की थाप दी जो बचपन में अमित का गुप्त संकेत हुआ करता था। अर्जुन ने कांपते हाथों से कुंडी खोली तो सामने ठीक वही बरसाती कोट पहने, माथे पर वही चोट का निशान लिए अमित खड़ा मुस्कुरा रहा था।",
         [("नंदिनी", "दीवार की तस्वीर और दरवाज़े को बारी-बारी देखकर", "भैया... बारह साल तक आप कहाँ थे, माँ ने आपके इंतज़ार में आँखें पथरा लीं!"), ("अमित", "भीगी आवाज़ में धीरे से", "मैं वापस आ गया हूँ नंदिनी, पर अंदर चलो... मुझे बहुत ठंड लग रही है।")], "heavy rain, thunderclap, door creak"),
        ("character_intro", "suspense", ["अर्जुन", "नंदिनी", "अमित"], "Warm dimly lit living room, drenched stranger drying hands by fireplace while Arjun quietly observes small scar",
         "माँ की तबियत ठीक न होने से वे ऊपर के कमरे में सो रही थीं, इसलिए अर्जुन ने मेहमान को बैठक में गर्म चाय लाकर दी। नंदिनी खुशी के आँसुओं से भाई के बचपन के किस्से याद कर रही थी, लेकिन अर्जुन की निगाहें अमित की उँगलियों पर टिकी थीं। उसके असली भाई अमित के बाएँ अंगूठे पर क्रिकेट की गेंद से बना एक गहरा निशान था, जो इस आदमी के हाथ पर बिल्कुल नदारद था।",
         [("अर्जुन", "कप मेज़ पर रखते हुए शांत स्वर में", "उस रात कालका मेल के जिस डिब्बे से तुम गायब हुए थे, उसका नंबर तुम्हें अभी भी याद होगा न?"), ("अमित", "चाय का घूँट रोकते हुए झिझककर", "इतने सालों बाद भला डिब्बे का नंबर किसे याद रहता है अर्जुन, बस इतना याद है कि कोहरा बहुत घना था।")], "teacup clink, rain tapping window"),
        ("first_strange_incident", "horror", ["अर्जुन", "अमित"], "Midnight mirror in hallway showing Amit staring coldly without blinking while checking Arjun's study desk",
         "रात के दो बजे प्यास लगने पर अर्जुन नीचे पानी लेने उतरा तो उसने हॉल के बड़े आईने में देखा कि अमित सो नहीं रहा था, बल्कि स्टडी रूम की अलमारी से पुराने कागज़ात टटोल रहा था। जैसे ही अर्जुन ने सीढ़ी पर कदम रखा, पैर की हल्की चरमराहट सुनकर अमित बिजली की फुर्ती से सोफे पर जाकर लेट गया और सोने का नाटक करने लगा। मेज़ पर रखे पिताजी के पुराने बैंक बांड का लिफाफा खुला पड़ा हुआ था।",
         [("अर्जुन", "मन ही मन संदेह करते हुए फुसफुसाकर", "बारह साल बाद लौटा इंसान सबसे पहले पुरानी दराज और कागज़ क्यों ढूंढ रहा है?"), ("नंदिनी", "ऊपर से आवाज़ लगाते हुए", "अर्जुन, नीचे किससे बात कर रहे हो? सब ठीक तो है न?")], "creaking stair, paper rustling"),
        ("suspense_development", "suspense", ["अर्जुन", "नंदिनी"], "Arjun showing Nandini damp black raincoat pocket containing a torn 2014 railway receipt and unfamiliar hospital card",
         "अगली सुबह जब अमित नहाने गया, तो अर्जुन ने बाहर सूखने टँगे उसके काले बरसाती कोट की जेब की तलाशी ली। जेब के अंदर से सन् दो हज़ार चौदह के एक पुराने पहाड़ी अस्पताल की रसीद और रेलवे पुलिस के एक बर्खास्त सिपाही का विजिटिंग कार्ड निकला। कार्ड के पीछे पेंसिल से अर्जुन के घर का पूरा नक्शा और 'लॉकर कोड पूछना है' लिखा हुआ था।",
         [("नंदिनी", "रसीद देखकर स्तब्ध होते हुए", "हे भगवान! अगर यह असली अमित भैया नहीं है, तो मेरे असली भाई के साथ उस ट्रेन में क्या हुआ था?"), ("अर्जुन", "कार्ड की तस्वीर खींचते हुए दृढ़ता से", "हमें चुप रहना होगा नंदिनी, आज शाम तक इस नकली भाई के मुँह से ही असली सच उगलवाना है।")], "cloth rustling, shower water running"),
        ("suspense_development", "suspense", ["अर्जुन", "अमित"], "Arjun casually showing childhood family photo album to Amit at dining table, testing him with wrong sibling detail",
         "नाश्ते की मेज़ पर अर्जुन ने जानबूझकर बचपन का पुराना एल्बम खोला और मसूरी की एक तस्वीर दिखाते हुए पूछा कि उस दिन कुत्ते के काटने पर उन्हें किस अस्पताल ले जाया गया था। नकली अमित ने बिना सोचे-समझे पास के शहर का नाम ले लिया, जबकि असली अमित उस ट्रिप पर घर से बाहर गया ही नहीं था। उसके झूठ बोलते ही नंदिनी के हाथों का चम्मच थाली पर ज़ोर से बज उठा।",
         [("अर्जुन", "एल्बम बंद करते हुए सख्त निगाह से", "मसूरी वाली ट्रिप पर तो अमित साथ गया ही नहीं था... तुम कौन हो और मेरे भाई का वेश क्यों धरे हो?"), ("अमित", "चेहरे की मुस्कान गायब होते हुए", "बहुत होशियार बनते हो न! तो फिर यह भी सुन लो कि तुम्हारा असली भाई बारह साल पहले उस ट्रेन से कभी नीचे उतरा ही नहीं।")], "album slamming shut, spoon clatter"),
        ("suspense_development", "horror", ["अर्जुन", "नंदिनी", "अमित"], "Amit pulling out small revolver backing away toward front door while rainstorm batters outside windows",
         "असलीयत खुलते ही उस शख्स का शांत चेहरा एकदम खौफ़नाक हो गया और उसने कोट से एक छोटा देसी तमंचा निकालकर अर्जुन की तरफ तान दिया। उसने चिल्लाकर कहा कि वह उस रात कालका मेल में टीटी और एक गिरोह के साथ टिकट चेकिंग के बहाने यात्रियों के बैग लूटने आया था, जहाँ असली अमित ने उन्हें पकड़ लिया था। हाथापाई में अमित चलती ट्रेन से गहरी खाई में गिर गया और यह शख्स उसका ब्रीफकेस व पहचान पत्र लेकर बच निकला।",
         [("नंदिनी", "आँसुओं और गुस्से में चीखते हुए", "तुमने मेरे बेगुनाह भाई की जान ली और बारह साल बाद हमारे ही घर लूटने चले आए!"), ("अमित", "दरवाज़े की तरफ बढ़ते हुए", "उस ब्रीफकेस में एक करोड़ के बांड की रसीद थी जिसे बिना वारिस के बैंक नहीं दे रहा था... आज मुझे वो दस्तखत चाहिए!")], "thunder boom, revolver hammer click"),
        ("major_revelation", "suspense", ["अर्जुन", "नंदिनी"], "Arjun glancing at smart watch emergency SOS while distracting intruder with fake bank passbook",
         "जान पर खतरा देख अर्जुन ने दिमाग से काम लिया और अलमारी से एक पुरानी खाली पासबुक निकालकर मेज़ पर रख दी, जबकि उसकी घड़ी का साइलेंट एसओएस बटन पहले ही नज़दीकी थाने में कॉल जोड़ चुका था। उसने नकली अमित को बातों में उलझाया कि असली बांड तभी मिलेंगे जब वह दिखाएगा कि उस रात की खाई में अमित का शरीर कहाँ गिरा था। लालच में आकर वह शख्स अर्जुन को अपनी गाड़ी तक ले जाने के लिए तैयार हो गया।",
         [("अर्जुन", "शांत दिखने की कोशिश करते हुए", "बांड लॉकर में हैं, लेकिन पहले तुम्हें हमारे सामने पुलिस रिपोर्ट वाली लोकेशन बतानी होगी वरना माँ कभी माफ़ नहीं करेंगी।"), ("अमित", "घड़ी देखते हुए हड़बड़ी में", "मेरे पास ज़्यादा वक़्त नहीं है, जल्दी कागज़ समेटो वरना तुम दोनों को भी यही दफ़न कर दूँगा!")], "watch beep, heavy breathing"),
        ("suspense_development", "suspense", ["अर्जुन", "अमित"], "Local police patrol intercepting intruder at misty iron gate outside house with flashing red-blue lights",
         "जैसे ही वह शख्स अर्जुन को धक्का देकर घर के लोहे के फाटक से बाहर निकला, सामने मुख्य सड़क पर खड़ी दो पुलिस वैन की सायरन और तेज सर्चलाइट्स ने उसे चारों तरफ से घेर लिया। नंदिनी ने पीछे से आकर मुख्य गेट का स्विच बंद कर दिया जिससे भागने की सारी उम्मीदें खत्म हो गईं। पुलिस ने तुरंत उसे ज़मीन पर गिराकर हथियार छीन लिया और हथकड़ी पहना दी।",
         [("अर्जुन", "दरोगा को जेब की रसीद सौंपते हुए", "इंस्पेक्टर साहब, इसी आदमी ने बारह साल पहले कालका मेल में मेरे भाई पर हमला किया था और आज पहचान चुराकर आया है।"), ("अमित", "ज़मीन पर गिरते हुए चिल्लाकर", "वह उस खाई में मरा नहीं था! जब मैंने नीचे झाँका तो पहाड़ी गांव वाले उसे उठाकर ले जा रहे थे!")], "police siren, handcuffs clicking, gate clang"),
        ("climax", "horror", ["अर्जुन", "नंदिनी"], "Arjun and Nandini shocked hearing intruder's confession about mountain villagers rescuing real brother",
         "हथकड़ी लगने के बाद घबराहट में उस अपराधी के मुँह से जो शब्द निकले, उन्होंने अर्जुन और नंदिनी की सांसें रोक दीं। उसने बताया कि खाई में गिरने के बाद भी अमित की साँसें चल रही थीं और पास के पहाड़ी मठ के लोग उसे इलाज के लिए अपने आश्रम ले गए थे, लेकिन सिर की गहरी चोट के कारण वह अपनी याददाश्त खो बैठा था। इस आदमी को लगा कि बारह साल में कोई उसे ढूंढ नहीं पाएगा।",
         [("नंदिनी", "अविश्वास और उम्मीद के आँसुओं में", "क्या मेरे भैया अभी भी ज़िंदा हैं? पुलिस से पूछो वह कौन सा पहाड़ी गाँव था!"), ("अर्जुन", "रसीद पर छपे अस्पताल का नाम पढ़ते हुए", "इसी पहाड़ी अस्पताल की रसीद इसके कोट में थी नंदिनी... शायद भैया आज भी वहीं आसपास हैं!")], "rain fading, emotional violin swell"),
        ("shocking_twist", "suspense", ["अर्जुन", "नंदिनी"], "Arjun arriving at misty Himalayan hillside clinic where a gentle bearded gardener recognizes the childhood whistle tune",
         "दो दिन बाद पुलिस और रेलवे अधिकारियों की मदद से अर्जुन और नंदिनी उस दुर्गम पहाड़ी कस्बे के पुराने चैरिटेबल आश्रम पहुँचे। आश्रम के बगीचे में पौधों को पानी दे रहा एक शांत व्यक्ति जब मुड़ा, तो उसके बाएँ अंगूठे पर क्रिकेट की गेंद का वही पुराना निशान साफ चमक रहा था। नंदिनी ने जैसे ही बचपन की वह तीन-दो वाली सीटी बजाई, वह व्यक्ति चौंककर दोनों को एकटक देखने लगा।",
         [("नंदिनी", "रोते हुए आगे दौड़कर", "भैया... हम आपको बारह साल से ढूंढ रहे थे, घर चलिए भैया!"), ("अर्जुन", "आँसू पोंछते हुए गले लगकर", "आज नकली परछाई जेल में है और हमारा असली अमित वापस मिल गया।")], "gentle mountain wind, soft piano chord"),
        ("suspense_development", "suspense", ["अर्जुन", "नंदिनी", "अमित"], "Reunited family sitting beside doctor examining old head injury scan in bright mountain clinic",
         "डॉक्टर ने बताया कि ट्रेन से गिरने पर दिमाग की नस दबने से उनकी पुरानी यादें धुंधली हो गई थीं, जिन्हें परिवार के बीच रहते हुए धीरे-धीरे वापस लाया जा सकता है। आश्रम के प्रमुख ने बताया कि इस शख्स के पास कोई कागज़ न होने की वजह से बारह साल तक वे उनके परिवार को तलाश ही नहीं पाए थे।",
         [("अर्जुन", "भाई का हाथ थामते हुए", "अब दुनिया की कोई ताकत आपको हमसे दोबारा दूर नहीं कर सकती भैया।"), ("नंदिनी", "चाय का प्याला बढ़ाते हुए", "माँ को जब पता चलेगा कि उनका बेटा सही-सलामत लौट आया है, तो उनकी सारी बीमारी दूर हो जाएगी।")], "calm hospital chimes, warm voices"),
        ("meaningful_ending", "suspense", ["अर्जुन", "नंदिनी"], "Sunny Indian home courtyard as mother hugs lost son after 12 years under bright marigold flowers",
         "एक हफ्ते बाद जब अर्जुन अपने असली बड़े भाई को लेकर घर के आँगन में दाखिल हुआ, तो पूरा मोहल्ला इकट्ठा हो गया। बारह साल पुरानी तस्वीर दीवार से उतारकर आँगन में नई पारिवारिक तस्वीर सजाई गई।",
         [("नंदिनी", "माँ के आँसू पोंछते हुए", "आज बारह साल बाद हमारे घर का अधूरा अंधेरा हमेशा के लिए खत्म हो गया।"), ("अर्जुन", "दरवाज़े पर खड़ा होकर", "कभी-कभी झूठ बहुत बड़ा धोखा लेकर आता है, पर सच हमेशा सही इंसान को घर वापस ले आता है।")], "festive bells, gentle family laughter"),
        ("meaningful_ending", "suspense", ["अर्जुन"], "Police courtroom document showing conviction of imposter for railway assault and identity theft",
         "उधर अदालत में रेलवे पुलिस ने बारह साल पुराने हमले और पहचान चोरी के मामले में उस ढोंगी अपराधी को लंबी सज़ा सुनाई। जो बरसों से एक लापता यात्री के नाम पर साज़िश रच रहा था, उसे अपने ही गुनाहों का फल मिल गया।",
         [("अर्जुन", "फैसले की कॉपी फाइल में रखते हुए", "झूठ के चेहरे कुछ दिन धोखा दे सकते हैं, लेकिन अपनों की पहचान कभी गलत नहीं होती।")], "courthouse gavel, steady theme"),
        ("meaningful_ending", "suspense", ["अर्जुन", "नंदिनी"], "Two brothers walking together at golden sunset along quiet town street",
         "शाम के वक्त दोनों भाई जब मोहल्ले की सड़क पर साथ टहलने निकले, तो पुराने पते की हर याद धीरे-धीरे लौटती महसूस हुई। जो सफर एक डरावनी आधी रात की दस्तक से शुरू हुआ था, उसने एक टूटे परिवार को हमेशा के लिए जोड़ दिया।",
         [("अर्जुन", "मुस्कुराते हुए भाई के कंधे पर हाथ रखकर", "अब कोई भी ट्रेन या अंधेरा हमें अलग नहीं कर पाएगा।")], "evening birds, hopeful guitar"),
        ("meaningful_ending", "suspense", ["अर्जुन"], "Warm glowing porch lamp at night with peaceful clear sky, front door safely bolted",
         "गायब इंसान की यह सच्ची कहानी आज भी सबक देती है कि किसी अजनबी की शक्ल से ज्यादा उसके इरादों और छोटी-छोटी सच्चाइयों पर ध्यान देना कितना ज़रूरी है।",
         [("अर्जुन", "शांत स्वर में", "खोए हुए लोग तब तक लापता रहते हैं जब तक अपनों की तलाश जिंदा रहती है।")], "warm cinematic outro swell"),
    ]
    return _make_story(
        category_id="missing_person",
        title="लापता ट्रेन यात्री: 12 साल बाद लौटा अनजान चेहरा",
        synopsis="बारह साल पहले चलती ट्रेन से गायब हुआ बड़ा भाई आधी रात को ठीक उसी हुलिए में दरवाज़े पर लौट आता है, लेकिन छोटे भाई को उसके हाथों में छुपा एक खौफ़नाक झूठ दिखाई देता है।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", emotional Indian thriller cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "नंदिनी" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="नकली हमशक्ल को पुलिस ने गिरफ्तार कर लिया और उसके कबूलनामे से मिले पहाड़ी क्लिनिक के सुराग की बदौलत अर्जुन ने बारह साल से बिछड़े अपने असली भाई को खोज निकाला।",
        conclusion_moral="चेहरे और आवाज़ की नकल की जा सकती है, लेकिन अपनों के बीच बसी सच्चाई और छोटी निशानियाँ हर झूठ को बेनकाब कर देती हैं।",
        thumbnail={
            "headline": "12 साल बाद कौन लौटा?",
            "visual_concept": "Shocked Indian young man at front door holding yellowed missing poster comparing to mysterious drenched stranger in rain",
            "image_prompt": "Cinematic Indian suspense poster, shocked young Indian man holding faded missing person poster under flickering porch light, mysterious silhouette in black raincoat standing in pouring rain, intense emotion, 8k",
        },
    )


def _mysterious_letters_story() -> dict[str, Any]:
    chars = [
        {"name": "विक्रम", "gender": "male", "age_group": "31 years old", "description": "Indian antiquarian book restorer wearing round glasses and brown jacket", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "अनन्या", "gender": "female", "age_group": "27 years old", "description": "Journalist in maroon scarf holding vintage fountain pen", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "पोस्टमैन रघुवीर", "gender": "male", "age_group": "56 years old", "description": "Retired old postman in faded khaki coat with leather mailbag", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "विक्रम", "gender": "male", "age_group": "31 years old", "physical_appearance": "Round spectacles, neat hair, brown corduroy jacket", "signature_attire": "Brown jacket, magnifying loupe", "personality": "Detail-oriented, calm under pressure"},
        {"name": "अनन्या", "gender": "female", "age_group": "27 years old", "physical_appearance": "Sharp dark eyes, maroon scarf, beige coat", "signature_attire": "Maroon scarf, reporter notepad", "personality": "Tenacious investigator"},
        {"name": "पोस्टमैन रघुवीर", "gender": "male", "age_group": "56 years old", "physical_appearance": "Silver hair, hunched shoulders, faded khaki cap", "signature_attire": "Khaki uniform coat, worn leather postbag", "personality": "Secretive, fiercely loyal to an old promise"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["विक्रम", "अनन्या"], "Antique wooden letterbox in foggy morning light with a yellowed red-wax-sealed envelope dated tomorrow",
         "तीन साल पहले गुजर चुके दादाजी की बिल्कुल असली लिखावट में सुबह ठीक छह बजे दरवाज़े के नीचे से एक पीला लिफाफा सरकाया गया। लिफाफे पर लाल लाख की वही पुरानी मुहर लगी थी जिसे दादाजी अपनी वसीयत सील करने के लिए इस्तेमाल करते थे, और डाक की तारीख ठीक अगले दिन की छपी हुई थी। विक्रम ने कांपती उँगलियों से खत खोला तो अंदर लाल स्याही से लिखा था कि आज रात नौ बजे पुराने पुल पर मत जाना, वरना आखिरी अस्तित्व भी मिट जाएगा।",
         [("अनन्या", "लिफाफे को लेंस से देखते हुए चौंककर", "विक्रम, यह कागज़ आज के बाज़ार का नहीं है... और इस स्याही में तो पुरानी राख की महक आ रही है!"), ("विक्रम", "कैलेंडर की तरफ इशारा करते हुए", "पर दादाजी के गुज़रने के तीन साल बाद उनकी लिखावट में कल की तारीख की चिट्ठी कौन भेज सकता है?")], "envelope tearing, eerie wind chime"),
        ("character_intro", "suspense", ["विक्रम", "अनन्या"], "Cozy vintage study cluttered with old manuscripts, brass desk lamp lighting red-ink handwritten letter",
         "पुस्तक और पांडुलिपि विशेषज्ञ होने के कारण विक्रम ने तुरंत अपने स्टूडियो के लैंप के नीचे अक्षरों के घुमाव और दबाव की जाँच की। हैरानी की बात यह थी कि एक-एक मात्रा और अंतिम बिंदु बिल्कुल उनके स्वर्गीय दादाजी के हाथ से मेल खा रहा था, यहाँ तक कि कागज़ पर चश्मे के पास गिरने वाली काली स्याही का वही पुराना धब्बा भी मौजूद था। तभी नीचे की घंटी बजी और विक्रम के बड़े भाई ने फोन करके ठीक नौ बजे पुराने पुल के पास मिलने के लिए बुलाया।",
         [("विक्रम", "फ़ोन रखकर घबराहट में", "बड़े भैया अभी-अभी ठीक नौ बजे उसी पुराने लोहे के पुल पर हिसाब करने के लिए बुला रहे हैं!"), ("अनन्या", "कोट उठाते हुए सतर्क स्वर में", "खत में भी ठीक इसी वक्त और इसी पुल का ज़िक्र था विक्रम, यह कोई इत्तेफाक नहीं हो सकता।")], "telephone ring, chair scraping"),
        ("first_strange_incident", "horror", ["विक्रम", "अनन्या"], "Old dark postbox alley in evening mist, faint silhouette dropping another letter and vanishing around brick corner",
         "घर से बाहर निकलते ही विक्रम की नज़र गली के मुहाने पर खड़े लाल डाक डिब्बे के पास पड़ी, जहाँ एक धुंधली आकृति खाकी कोट पहने चिट्ठी डालने के बाद पलक झपकते ही कोहरे में गायब हो गई। विक्रम दौड़कर कोने तक गया तो सड़क पूरी तरह खाली थी, लेकिन डाक डिब्बे के बाहर ज़मीन पर एक और मोमबत्ती से जला हुआ आधा लिफाफा पड़ा था। उस पर लिखा था कि 'पैतृक ज़मीन के गवाह को आज रात हमेशा के लिए खामोश किया जाएगा'।",
         [("अनन्या", "आधा जला कागज़ उठाते हुए", "किसी ने इसे जलाने की कोशिश की थी... लेकिन यह खाकी कोट वाला शख्स तुम्हारे परिवार का बहुत करीबी लगता है।"), ("विक्रम", "कागज़ जेब में रखते हुए", "हमें पुल पर पहुँचने से पहले इलाके के पुराने डाकघर जाना होगा, इस मुहर का राज़ वहीं मिलेगा।")], "footsteps echoing in alley, wind gust"),
        ("suspense_development", "suspense", ["विक्रम", "अनन्या", "पोस्टमैन रघुवीर"], "Dusty small-town Indian post office archive at dusk, brass ink stamps and aged logbooks under flickering bulb",
         "पुराने डाकघर के रिकॉर्ड रूम में पहुँचने पर उन्हें रिटायर्ड पोस्टमैन रघुवीर मिले, जो तीस साल तक दादाजी के मोहल्ले की डाक बाँटा करते थे। जैसे ही अनन्या ने लाल लाख वाली मुहर और चिट्ठी मेज़ पर रखी, रघुवीर का हाथ थम गया और उन्होंने जल्दी से रिकॉर्ड रूम का दरवाज़ा अंदर से बंद कर दिया। रघुवीर ने बताया कि तीन साल पहले दादाजी ने मरने से ठीक पहले उन्हें सात सीलबंद लिफाफे सौंपे थे और कहा था कि जब भी घर में बंटवारे की साज़िश हो, तब इन्हें भेजा जाए।",
         [("पोस्टमैन रघुवीर", "मेज़ से पुरानी डाक डायरी निकालते हुए", "बड़े बाबू को पहले ही भनक लग गई थी कि उनका बड़ा पोता लालच में आकर छोटे भाई को नुकसान पहुँचा सकता है।"), ("विक्रम", "चौंककर लिफाफा देखते हुए", "तो कल की तारीख और भैया की मीटिंग के बारे में उस खत में कैसे लिखा था रघुवीर काका?")], "old stamp thudding, flickering bulb buzz"),
        ("suspense_development", "horror", ["विक्रम", "अनन्या", "पोस्टमैन रघुवीर"], "Aged handwritten diary entry revealed beside rusted key and forged property stamp",
         "रघुवीर ने अपनी थैली से एक पुरानी नोटबुक निकाली जिसमें दादाजी के साथ उनकी आखिरी बातचीत दर्ज थी। लेकिन असली झटका तब लगा जब रघुवीर ने बताया कि उन्होंने पिछले तीन दिन से कोई चिट्ठी भेजी ही नहीं थी, बल्कि किसी ने उनके घर के पुराने बक्से से वे बचे हुए खाली लिफाफे और दादाजी की मुहर चुरा ली थी। यानी यह तीसरी चिट्ठी दादाजी ने नहीं, बल्कि किसी जीवित व्यक्ति ने आज की साज़िश को छुपाने या रोकने के लिए भेजी थी।",
         [("अनन्या", "तारीख पर उंगली रखते हुए", "अगर काका ने यह खत नहीं डाला, तो वह खाकी कोट पहनकर गली में कौन खड़ा था?"), ("पोस्टमैन रघुवीर", "चश्मा उतारकर घबराते हुए", "मेरे बक्से की चाबी तो सिर्फ मेरे भतीजे और तुम्हारे बड़े भाई के मुनीम के पास रहती थी!")], "paper rustling, urgent heartbeat pulse"),
        ("suspense_development", "suspense", ["विक्रम", "अनन्या"], "Dark steel girder bridge over rushing dark river at 8:50 PM, dense fog and distant car headlights",
         "रात के नौ बजने में दस मिनट बाकी थे जब विक्रम और अनन्या दौड़ते हुए उस पुराने लोहे के पुल के पास पहुँचे, जहाँ नीचे उफनती नदी का शोर गूँज रहा था। पुल के बीचोबीच बड़े भाई की काली सेडान गाड़ी खड़ी थी और उसकी हेडलाइट के सामने दो लोग आपस में किसी बैग को लेकर छीना-झपटी कर रहे थे। अनन्या ने तुरंत पुलिस हेल्पलाइन पर लोकेशन साझा की जबकि विक्रम तेज़ी से पुल के खंभे के पीछे जा छिपा।",
         [("विक्रम", "खंभे के पीछे से देखते हुए धीमे स्वर में", "वह दूसरा आदमी तो बड़े भैया का मुनीम है... और उसके हाथ में लोहे का रिंच है!"), ("अनन्या", "फ़ोन जेब में रखते हुए", "उसने तुम्हें भी बुलाया और भैया को भी, ताकि दोनों के झगड़े का इल्ज़ाम एक-दूसरे पर मढ़कर खुद प्रॉपर्टी के कागज़ ले उड़े!")], "rushing river water, metallic clang"),
        ("major_revelation", "horror", ["विक्रम", "अनन्या"], "Confrontation on misty bridge, cornered accountant dropping forged stamps and torn red-ink letters",
         "तभी विक्रम ने तेज़ी से आगे बढ़कर मुनीम की कलाई पकड़ ली और अनन्या ने कैमरे की तेज़ फ्लैश लाइट सीधे उसके चेहरे पर मार दी। अचानक रोशनी पड़ते ही मुनीम घबराकर पीछे हटा और उसके खुले बैग से रघुवीर काका का चुराया हुआ खाकी कोट, दादाजी की लिखावट की नकल करने वाले कार्बन पेपर और नकली लाल मुहर सड़क पर बिखर गए। बड़े भाई ने जब अपने ही मुनीम के बैग में यह सब देखा तो उनके पैरों तले ज़मीन खिसक गई।",
         [("विक्रम", "नकली मुहर ज़मीन से उठाते हुए", "तुमने हमें डराने के लिए मुर्दा दादाजी के नाम की झूठी चिट्ठियाँ लिखीं ताकि भैया को रास्ते से हटा सको!"), ("अनन्या", "वीडियो रिकॉर्डिंग दिखाते हुए", "अब तुम्हारा पूरा नाटक और नकली लिखावट कैमरे में कैद हो चुकी है।")], "camera flash click, bag zipper ripping"),
        ("suspense_development", "suspense", ["विक्रम", "अनन्या"], "Police van arriving at bridge entrance with flashing lights arresting the corrupt accountant",
         "दो मिनट के भीतर ही पुलिस की गश्ती वैन पुल के मुहाने पर आ रुकी और मुनीम को नकली दस्तावेज़ों व हमले की कोशिश के आरोप में हिरासत में ले लिया गया। बड़े भाई ने विक्रम का हाथ थामकर माफी माँगी क्योंकि वे मुनीम के बहकावे में आकर ही अपने छोटे भाई पर शक करने लगे थे। पुल की तेज़ हवा के बीच बिखरे हुए वे सारे कागज़ात सबूत के तौर पर इकट्ठे कर लिए गए।",
         [("विक्रम", "भाई के कंधे पर हाथ रखकर", "दादाजी हमेशा कहते थे कि घर में दरार तब पड़ती है जब बाहरी लोग कान भरते हैं।"), ("अनन्या", "पुलिस डायरी में हस्ताक्षर करते हुए", "आखिरकार इस लाल स्याही के खौफ़ की असली वजह सलाखों के पीछे पहुँच गई।")], "police siren fading, river wind"),
        ("climax", "suspense", ["विक्रम", "पोस्टमैन रघुवीर"], "Postman Raghuveer handing over the authentic seventh sealed envelope kept safely in iron postbox for three years",
         "अगली सुबह रघुवीर काका विक्रम के घर आए और उन्होंने अपने पुराने बक्से के गुप्त तले में सुरक्षित रखा दादाजी का असली सातवाँ लिफाफा दोनों भाइयों के सामने रखा। जब विक्रम ने वह असली मोहर तोड़ी, तो उसमें कोई डरावनी धमकी नहीं बल्कि दोनों पोतों के नाम एक भावुक संदेश, अंतिम वसीयत की मूल शर्तें और गाँव के स्कूल के लिए छोड़ी गई एक ट्रस्ट की चाबी थी।",
         [("पोस्टमैन रघुवीर", "मुस्कुराते हुए असली खत सौंपकर", "बड़े बाबू का असली संदेश डराने के लिए नहीं, आप दोनों को एक साथ जोड़े रखने के लिए था।"), ("विक्रम", "चश्मा उतारकर आँसू पोंछते हुए", "आज तीन साल बाद दादाजी की असली बात समझ में आई काका।")], "wax seal snapping, calm morning breeze"),
        ("shocking_twist", "suspense", ["विक्रम", "अनन्या"], "Close-up of authentic final letter showing grandmother's hidden note predicting that only honesty can unite the family",
         "असली खत के सबसे निचले कोने को पलटने पर अनन्या की नज़र एक छोटे से पोस्टस्क्रिप्ट पर पड़ी, जिसमें लिखा था कि 'रघुवीर केवल उस दिन यह आखिरी पत्र देना जब घर पर कोई बाहरी मुसीबत आए और दोनों भाई एक-दूसरे का साथ दें'। इस बात ने साफ कर दिया कि तीन साल पहले दादाजी को मुनीम की नीयत पर पहले ही संदेह हो चुका था।",
         [("अनन्या", "अचरज से पन्ना पलटते हुए", "तुम्हारे दादाजी ने तीन साल पहले ही इस खतरे को भांप लिया था विक्रम!"), ("विक्रम", "खत को सीने से लगाते हुए", "उसी दूरदर्शिता ने आज हमारे परिवार को बिखरने से बचा लिया।")], "soft harp note, paper folding"),
        ("meaningful_ending", "suspense", ["विक्रम", "अनन्या"], "Bright cozy book studio with framed authentic grandfather portrait and clean wooden letterbox outside",
         "उस घटना के बाद दोनों भाइयों ने मिलकर दादाजी के नाम का स्कूल ट्रस्ट शुरू किया और घर की पुरानी दुश्मनी हमेशा के लिए खत्म हो गई। अनन्या ने इस अद्भुत रहस्य पर एक विशेष लेख प्रकाशित किया जिसे पाठकों ने खूब सराहा।",
         [("विक्रम", "मेज़ पर नई किताब सजाते हुए", "अब इस डाक डिब्बे से कभी कोई डर की चिट्ठी नहीं निकलेगी अनन्या।"), ("अनन्या", "चाय के दो कप लाते हुए", "और हर सुराग का अंत हमेशा सच की रोशनी में ही होता है।")], "warm studio clock tick, calm flute"),
        ("meaningful_ending", "suspense", ["विक्रम"], "Old village post office in warm afternoon sunlight, postman Raghuveer smiling with fresh clean mailbag",
         "रघुवीर काका की ईमानदारी के लिए मोहल्ले वालों ने उन्हें सम्मानित किया और उन्होंने अपनी ज़िम्मेदारी पूरी होने पर चैन की साँस ली। पुरानी लाख की मुहर को परिवार की धरोहर के रूप में संभालकर रख लिया गया।",
         [("पोस्टमैन रघुवीर", "डाकघर की सीढ़ियों से उतरते हुए", "तीस साल की नौकरी में आज सबसे ज़रूरी चिट्ठी अपने सही पते पर पहुँच गई।")], "bicycle bell, pleasant afternoon breeze"),
        ("meaningful_ending", "suspense", ["विक्रम", "अनन्या"], "Peaceful illuminated iron bridge at night with steady traffic lights and calm river below",
         "उसी पुराने लोहे के पुल पर अब शाम को राहगीर बेफिक्र होकर गुजरते हैं और नदी के पानी में स्ट्रीट लाइट्स का अक्स झिलमिलाता है। जो रात कभी आखिरी चेतावनी मानी गई थी, वही एक नई शुरुआत बन गई।",
         [("विक्रम", "नदी की तरफ देखते हुए शांत मन से", "संदेश चाहे कागज़ पर हो या दिल में, सच हमेशा अपना रास्ता ढूंढ ही लेता है।")], "calm flowing river, ambient chord"),
        ("meaningful_ending", "suspense", ["विक्रम"], "Close-up of clean fountain pen resting on open blank diary under warm golden lamp",
         "मुर्दा पते से आई चिट्ठी का यह रहस्य आज भी सिखाता है कि अंधविश्वास और डर का सबसे बड़ा हथियार इंसानी लालच होता है।",
         [("विक्रम", "डायरी में आखिरी वाक्य लिखते हुए", "डर तब तक जीवित रहता है जब तक हम लिफाफा खोलकर सच पढ़ने की हिम्मत नहीं करते।")], "pen scratching paper"),
        ("meaningful_ending", "suspense", ["विक्रम", "अनन्या"], "Golden dawn over quiet Indian heritage neighborhood with birds flying across sky",
         "सूरज की पहली किरण के साथ गली में ताज़ा अखबार और साफ चिट्ठियाँ बंटने लगीं। परछाई किसकी थी का यह मामला हमेशा के लिए बंद हो चुका था।",
         [("अनन्या", "मुस्कुराते हुए नोटबुक बंद करके", "एक खत ने डराया ज़रूर, पर अंत में सच ने सब कुछ जोड़ दिया।")], "morning birds, warm outro music"),
    ]
    return _make_story(
        category_id="mysterious_letters",
        title="मुर्दा पते से आई चिट्ठी: लाल स्याही की चेतावनी",
        synopsis="तीन साल पहले गुजर चुके दादाजी की लिखावट में लाल स्याही से आई चिट्ठी कल की घटना की चेतावनी देती है। विक्रम और अनन्या पुराने डाकघर से जुड़े खौफ़नाक षड्यंत्र का पर्दाफाश करते हैं।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", mysterious Indian thriller cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "अनन्या" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="नकली चिट्ठियाँ भेजने वाला भ्रष्ट मुनीम पुल पर रंगे हाथों पकड़ा गया और दादाजी का असली सातवाँ पत्र सामने आने से पूरा परिवार फिर एक हो गया।",
        conclusion_moral="डर और अंधविश्वास के पीछे अक्सर किसी की सोची-समझी चालाकी छुपी होती है; शांत दिमाग और सही जाँच हर झूठ को पकड़ लेती है।",
        thumbnail={
            "headline": "मुर्दे की चिट्ठी!",
            "visual_concept": "Trembling hands holding yellowed parchment letter with blood-red wax seal and ominous Hindi warning under candlelight",
            "image_prompt": "Cinematic mystery poster, horrified Indian man reading yellowed vintage parchment letter written in red ink with broken red wax seal, flickering candle in dark dusty study, tense shadows, 8k",
        },
    )


def _shocking_twist_story() -> dict[str, Any]:
    chars = [
        {"name": "रोहन", "gender": "male", "age_group": "29 years old", "description": "Indian sound designer in dark hoodie with exhausted nervous eyes", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "काव्या", "gender": "female", "age_group": "27 years old", "description": "Clinical psychologist in grey coat with calm perceptive gaze", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "समीर", "gender": "male", "age_group": "30 years old", "description": "Rohan's business partner wearing black blazer and slick hair", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "रोहन", "gender": "male", "age_group": "29 years old", "physical_appearance": "Dark circles under eyes, dark hoodie, headphones around neck", "signature_attire": "Black hoodie, silver ring", "personality": "Sensitive to audio cues, increasingly paranoid"},
        {"name": "काव्या", "gender": "female", "age_group": "27 years old", "physical_appearance": "Calm composed face, spectacles, grey trench coat", "signature_attire": "Grey coat, wristwatch", "personality": "Observant, analytical, trustworthy"},
        {"name": "समीर", "gender": "male", "age_group": "30 years old", "physical_appearance": "Neat beard, sharp confident smile, black blazer", "signature_attire": "Black blazer, gold cufflinks", "personality": "Smooth-talking, calculating, manipulative"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["रोहन", "काव्या"], "Dark modern apartment living room at 2 AM, laptop showing CCTV screen where a shadow stands right behind seated Rohan",
         "रात के ठीक दो बजे अपने स्टूडियो की साउंड फाइल एडिट करते समय रोहन के लैपटॉप पर अचानक घर के हॉल का लाइव सीसीटीवी अलर्ट चमक उठा। स्क्रीन पर उसने देखा कि ठीक उसकी अपनी कुर्सी के पीछे पर्दे की आड़ में एक लंबा काला साया बिना हिले खड़ा हुआ है और उसके हाथ में काँच की एक छोटी शीशी है। रोहन ने घबराकर पीछे मुड़कर देखा तो कमरा एकदम खाली था, लेकिन कमरे की मेज़ पर ताज़ा छूटी हुई नींबू और कपूर की तेज़ महक हवा में तैर रही थी।",
         [("रोहन", "फ़ोन कान से लगाकर कांपती आवाज़ में", "काव्या, अभी मेरे कैमरे में कोई मेरे ठीक पीछे खड़ा दिखा, पर कमरे में कोई नहीं है!"), ("काव्या", "गंभीरता से समझाते हुए", "रोहन, तुम दरवाज़ा अंदर से बंद रखो और तुरंत अपने बिल्डिंग गार्ड को नीचे से ऊपर बुलाओ।")], "CCTV alert beep, chair spinning, wind chime"),
        ("character_intro", "suspense", ["रोहन", "समीर"], "Soundproof recording studio next morning, Sameer patting Rohan's shoulder while subtly glancing at unlocked glass cabinet",
         "अगली सुबह रोहन के बिजनेस पार्टनर समीर ने स्टूडियो आकर उसे पानी पिलाया और बड़े प्यार से समझाया कि लगातार रात में काम करने की वजह से शायद उसे वहम हो रहा है। समीर ने सुझाव दिया कि रोहन कुछ दिनों के लिए शहर से बाहर अपने फार्महाउस चला जाए और स्टूडियो के सारे बैंकिंग पासवर्ड तथा कंपनी के सर्वर की चाबी उसे सौंप दे। लेकिन रोहन की नज़र समीर के ब्रीफकेस पर पड़ी, जिसके बाहर वही सफ़ेद कीचड़ लगा था जो कल रात बालकनी में दिखा था।",
         [("समीर", "मीठे स्वर में चिंता जताते हुए", "यार रोहन, तुम अपनी सेहत का ख्याल रखो, एक हफ्ते मैं अकेले सारा क्लाइंट वर्क संभाल लूँगा।"), ("रोहन", "समीर के जूते देखते हुए शांत होकर", "तुम ठीक कह रहे हो समीर, पर जाने से पहले मैं खुद कल रात की पूरी रिकॉर्डिंग दोबारा सुनूँगा।")], "studio monitor hum, coffee mug thud"),
        ("first_strange_incident", "horror", ["रोहन", "काव्या"], "Audio waveform on dark monitor showing hidden ultrasonic hum and muffled footsteps behind studio wall",
         "समीर के जाने के बाद रोहन ने अपनी मनोवैज्ञानिक दोस्त काव्या को स्टूडियो बुलाया और कल रात के ऑडियो ट्रैक का स्पेक्ट्रोग्राम स्क्रीन पर खोला। उन्होंने पाया कि रात ठीक डेढ़ से दो बजे के बीच कमरे में इंसानी कानों से न सुनाई देने वाली एक अजीब अल्ट्रासोनिक फ्रीक्वेंसी बज रही थी, जिसकी वजह से इंसान को चक्कर और मतिभ्रम होने लगता है। ठीक उसी पल स्टूडियो के एयर-कंडीशनर वेंट के अंदर से एक बारीक लाल एलईडी लाइट चमकती हुई बुझ गई।",
         [("काव्या", "स्पेक्ट्रोग्राम देखकर हैरानी से", "यह कोई भूत नहीं है रोहन, कोई तकनीक की मदद से जानबूझकर तुम्हारे दिमाग में डर पैदा कर रहा है!"), ("रोहन", "सीढ़ी लगाकर वेंट का ढक्कन खोलते हुए", "मेरी साउंड कंपनी की बनाई इस तकनीक का एक्सेस तो सिर्फ मेरे और समीर के पास ही था!")], "low ultrasonic buzz, screwdriver turning"),
        ("suspense_development", "suspense", ["रोहन", "काव्या"], "Rohan pulling hidden micro-speaker and chemical vial dropper from ceiling AC duct with gloved hand",
         "एसी डक्ट के भीतर से रोहन को एक छोटा वायरलेस स्पीकर और टाइमर से जुड़ी एक काँच की शीशी मिली, जो हर रात ठीक दो बजे हवा में बेहोशी जैसा केमिकल छिड़कती थी। काव्या ने शीशी पर लगा बैच नंबर पढ़ा तो वह शहर की एक निजी फार्मेसी का निकला, जहाँ पिछले महीने कंपनी के नाम से भारी खरीदारी की गई थी। अब दोनों को यकीन हो चुका था कि यह पूरा भूत-प्रेत का खेल रोहन को पागल साबित कर कंपनी हड़पने की साज़िश है।",
         [("काव्या", "शीशी को प्लास्टिक बैग में रखते हुए", "अगर तुम आज फार्महाउस चले जाते, तो समीर अदालत में तुम्हें मानसिक रूप से अस्वस्थ साबित कर देता।"), ("रोहन", "सख्त लहजे में मुट्ठी बाँधते हुए", "अब मैं वही खेल खेलूँगा जो समीर चाहता है... लेकिन इस बार जाल हमारा होगा।")], "plastic bag rustle, tense pulsing bass"),
        ("suspense_development", "suspense", ["रोहन", "समीर"], "Rohan pretending to pack suitcase while handing decoy key envelope to smiling Sameer in hallway",
         "शाम के वक्त रोहन ने थके हुए होने का नाटक किया और समीर को फोन करके कहा कि वह दवा लेकर फार्महाउस निकल रहा है। समीर तुरंत अपार्टमेंट पहुँचा और बड़े दुख का दिखावा करते हुए रोहन को कार तक छोड़ने का नाटक करने लगा। लेकिन निकलने से ठीक पहले रोहन ने अपने दूसरे फोन को रिकॉर्डिंग मोड पर रखकर बुकशेल्फ के पीछे छुपा दिया था, जबकि काव्या पड़ोस के फ्लैट में लाइव वीडियो देख रही थी।",
         [("समीर", "सहानुभूति का नाटक करते हुए", "फिक्र मत करो दोस्त, तुम आराम करो... मैं आज रात तुम्हारे घर के ताले भी अच्छे से चेक कर लूँगा।"), ("रोहन", "बैग उठाकर मुस्कान छुपाते हुए", "बहुत शुक्रिया समीर, तुम्हारे बिना तो मैं शायद समझ ही नहीं पाता कि मेरे पीछे कौन खड़ा था।")], "zipper closing, elevator ding"),
        ("suspense_development", "horror", ["रोहन", "काव्या", "समीर"], "Live hidden camera feed showing Sameer entering dark apartment with duplicate keys and opening wall safe",
         "रोहन की गाड़ी गेट से बाहर निकलने के ठीक पंद्रह मिनट बाद, समीर अपनी डुप्लीकेट चाबी से अपार्टमेंट के अंदर दाखिल हुआ। छिपे हुए कैमरे में साफ़ दिखा कि समीर सीधे स्टडी रूम की तस्वीर के पीछे लगी डिजिटल तिजोरी के पास गया और अपने लैपटॉप से कंपनी के सारे शेयर ट्रांसफर करने की फाइलें निकालने लगा। तभी रोहन के फोन पर उसका सीधा ऑडियो अलर्ट बजा और समीर ने हड़बड़ाकर वेंट से अपना पुराना उपकरण निकालने की कोशिश की।",
         [("काव्या", "कंट्रोल स्क्रीन पर रिकॉर्डिंग सेव करते हुए", "सबूत बिल्कुल साफ है रोहन! पुलिस की गाड़ी अब बिल्डिंग के नीचे पहुँच चुकी है।"), ("रोहन", "लिफ्ट के बटन को दबाते हुए", "समीर को आज पता चलेगा कि आईने में दिखने वाला साया कभी अकेला नहीं होता।")], "keyboard clacking, lock beeping"),
        ("major_revelation", "horror", ["रोहन", "काव्या", "समीर"], "Apartment lights snapping on suddenly as Rohan, Kavya, and police block doorway before stunned Sameer",
         "जैसे ही समीर हाथ में कंपनी की हार्ड ड्राइव और नकली केमिकल शीशी लेकर मुड़ा, हॉल की सारी लाइटें एक साथ जल उठीं और दरवाज़े पर रोहन, काव्या तथा पुलिस इंस्पेक्टर खड़े थे। समीर के हाथ से हार्ड ड्राइव फर्श पर गिर गई और उसका शांत मुखौटा एक पल में चकनाचूर हो गया। काव्या ने उसके बैग से वही काला कोट और मास्क भी बरामद कर लिया जिसे पहनकर वह रात को सीसीटीवी कैमरे के सामने परछाई बनकर खड़ा होता था।",
         [("समीर", "घबराहट में पीछे हटते हुए", "रोहन... यह तुम क्या कर रहे हो? मैं तो सिर्फ तुम्हारी फाइलें सुरक्षित रखने आया था!"), ("रोहन", "ब्लैक मास्क उठाकर सामने फेंकते हुए", "सुरक्षित रखने या मुझे पागल बनाकर कंपनी के दस करोड़ के क्लाइंट हड़पने? मेरी सीसीटीवी फुटेज में यही कोट था!")], "lights snapping on, hard drive dropping"),
        ("suspense_development", "suspense", ["रोहन", "काव्या", "समीर"], "Police taking Sameer in handcuffs past shocked security guard while taking chemical vial as forensic evidence",
         "इंस्पेक्टर ने अल्ट्रासोनिक स्पीकर, केमिकल की शीशी, नकली चाबी और ट्रांसफर डॉक्यूमेंट्स तथा छिपी रिकॉर्डिंग को फॉरेंसिक सील में बंद कर लिया और समीर को धोखाधड़ी तथा जानलेवा मानसिक प्रताड़ना के आरोप में गिरफ्तार कर लिया। पूछताछ में पता चला कि समीर भारी सट्टेबाजी के कर्ज़ में डूबा हुआ था और उसने एक महीने पहले से ही रोहन को रास्ते से हटाने का यह वैज्ञानिक भूत वाला नाटक रचा था।",
         [("काव्या", "गहरी साँस लेकर", "इंसान को डराने के लिए हमेशा किसी प्रेत की ज़रूरत नहीं होती, कभी-कभी सबसे करीबी दोस्त का लालच ही काफी होता है।"), ("रोहन", "खिड़की खोलकर ताज़ा हवा लेते हुए", "अगर तुमने उस ऑडियो ट्रैक की जाँच न की होती, तो मैं शायद कभी सच जान ही नहीं पाता।")], "handcuffs clicking, police radio"),
        ("climax", "suspense", ["रोहन", "काव्या"], "Rohan smashing the fake ultrasonic gadget into bin and checking clean studio spectrogram",
         "सुबह के वक्त रोहन ने अपने स्टूडियो की सारी वेंट्स को अच्छे से साफ करवाया और सुरक्षा लॉक बदलवा दिए। जब उसने दोबारा अपने स्टूडियो का माइक ऑन किया, तो अब स्क्रीन पर केवल शांत हवा की स्वाभाविक लहरें दिख रही थीं। उसका दिमाग पूरी तरह से स्वस्थ और स्पष्ट था, और सालों की मेहनत से बनाई कंपनी सुरक्षित हाथों में बच गई थी।",
         [("रोहन", "काव्या की ओर देखकर कृतज्ञता से", "तुमने मेरी सेहत ही नहीं बल्कि मेरी पूरी ज़िंदगी बर्बाद होने से बचा ली।"), ("काव्या", "कंप्यूटर स्क्रीन बंद करते हुए", "हर डर का इलाज तब होता है जब हम आँख मूँदकर भागने के बजाय उसका सबूत ढूंढते हैं।")], "trash bin clank, gentle piano"),
        ("shocking_twist", "horror", ["रोहन", "काव्या"], "Kavya inspecting back of old framed company partnership agreement revealing third unknown witness signature forged two years ago",
         "कागज़ात समेटते हुए जब रोहन ने दो साल पुराने कंपनी रजिस्ट्रेशन के मूल पन्ने पलटे, तो दोनों के सामने एक और चौंकाने वाला मोड़ आ गया। समीर ने केवल इस हफ्ते नहीं, बल्कि दो साल पहले ही कंपनी शुरू करते वक्त रोहन के मृत पिता के जाली गवाह दस्तखत लगाकर मालिकाना हक में एक गुप्त क्लॉज जोड़ रखा था। यानी इस पूरे समय रोहन जिस साझेदारी पर भरोसा कर रहा था, उसकी नींव ही पहले दिन से झूठ पर रखी गई थी।",
         [("रोहन", "दस्तावेज़ पढ़कर स्तब्ध होते हुए", "दो साल पहले से... वह पहले दिन से ही इस कंपनी को अकेले हड़पने की तैयारी कर रहा था!"), ("काव्या", "पन्ना फाइल में लगाते हुए", "अच्छा हुआ समय रहते पूरा सच खुल गया रोहन, अब अदालत में यह जाली क्लॉज भी रद्द हो जाएगा।")], "paper tearing, dramatic bass pulse"),
        ("meaningful_ending", "suspense", ["रोहन", "काव्या"], "Bright sunlit modern studio with Rohan working peacefully on sound mix while Kavya reviews legal recovery papers",
         "कुछ हफ्तों के भीतर अदालत ने कंपनी के सभी जाली दस्तावेज़ रद्द कर दिए और रोहन को पूरा मालिकाना हक वापस मिल गया। अब वह नए सिरे से ईमानदार टीम के साथ काम कर रहा था और रात के दो बजे भी बिना किसी डर के अपना संगीत तैयार करता था।",
         [("रोहन", "हेडफोन उतारते हुए मुस्कुराकर", "अब आईने के पीछे कोई परछाई नहीं है, सिर्फ आगे बढ़ने का खुला रास्ता है।"), ("काव्या", "कॉफी कप उठाते हुए", "यही सच की सबसे बड़ी ताकत है रोहन।")], "clean studio chords, upbeat tone"),
        ("meaningful_ending", "suspense", ["रोहन"], "Close-up of shattered glass mirror reflection replaced by clear sunlit window in clean apartment",
         "जिस कमरे में कभी नींबू-कपूर और अल्ट्रासोनिक आवाजें गूँजती थीं, अब वहाँ सुबह की धूप और सुकून पसरा हुआ था। रोहन ने अपने अनुभव से सीखकर एक नया ऑडियो सुरक्षा सॉफ्टवेयर भी तैयार किया ताकि किसी और कलाकार के साथ ऐसा धोखा न हो सके।",
         [("रोहन", "खिड़की के बाहर देखते हुए", "भरोसा बहुत बड़ी चीज़ है, पर आँख बंद करके किया गया भरोसा ही सबसे बड़ा खतरा बन जाता है।")], "sunlit ambient music"),
        ("meaningful_ending", "suspense", ["रोहन", "काव्या"], "Courthouse steps in warm afternoon light, Rohan and Kavya walking down peacefully",
         "समीर को उसकी साज़िश और जालसाज़ी के लिए तीन साल की कैद की सज़ा सुनाई गई। अदालत से बाहर निकलते वक्त रोहन का मन पूरी तरह हल्का और निडर था।",
         [("काव्या", "फ़ाइल बैग में रखते हुए", "सबसे खतरनाक भूत वह होता है जिसे हमारा अपना करीबी बनकर रचा जाता है।")], "city traffic distant, soft chime"),
        ("meaningful_ending", "suspense", ["रोहन"], "Night skyline from peaceful balcony with clear stars and calm city lights",
         "इस कहानी ने हर दर्शक को यह कड़वा सच दिखाया कि कई बार हमारी परछाई में दुश्मन कोई बाहरी नहीं, बल्कि हमारे सबसे करीब खड़ा मुस्कुराता हुआ चेहरा होता है।",
         [("रोहन", "बालकनी से शहर देखते हुए", "अब मैं हर साए के पीछे का चेहरा पहचानना सीख गया हूँ।")], "night crickets, calm strings"),
        ("meaningful_ending", "suspense", ["रोहन"], "Wide view of peaceful modern recording desk under warm golden lamp",
         "कांच के पीछे का यह सच आज भी याद दिलाता है कि डर चाहे तकनीक से पैदा हो या अंधविश्वास से, जागरूकता और सही जाँच से हर साज़िश को हराया जा सकता है।",
         [("रोहन", "माइक बंद करते हुए", "परछाई किसकी थी? आखिरकार उस चेहरे से नकाब उतर ही गया।")], "warm outro chord"),
    ]
    return _make_story(
        category_id="shocking_twist_horror",
        title="कांच के पीछे का सच: भरोसा किस पर करें?",
        synopsis="रात के दो बजे सीसीटीवी कैमरे में अपने पीछे खड़ी रहस्यमयी परछाई देख रोहन खुद को पागल मानने लगता है, पर ऑडियो जाँच एक ऐसे करीबी का चेहरा बेनकाब करती है जिसकी उसने कल्पना भी नहीं की थी।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", psychological Indian noir thriller cinema, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "काव्या" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="असली भूत कोई आत्मा नहीं बल्कि रोहन का अपना बिजनेस पार्टनर समीर था, जो अल्ट्रासोनिक ध्वनि और रसायन से उसे पागल साबित कर कंपनी हड़पना चाहता था; पुलिस ने उसे रंगे हाथों गिरफ्तार कर लिया।",
        conclusion_moral="कभी-कभी सबसे डरावना साया किसी भूत का नहीं, बल्कि उस करीबी के लालच का होता है जिस पर हम आँख मूँदकर भरोसा करते हैं।",
        thumbnail={
            "headline": "भरोसा किस पर करें?",
            "visual_concept": "Fractured mirror showing terrified young man with sinister smiling partner silhouette behind him in dark studio",
            "image_prompt": "Cinematic psychological horror poster, shattered mirror reflection showing shocked young Indian man in dark hoodie with a sinister shadowy figure smiling right behind his shoulder, cold blue and crimson chiaroscuro lighting, 8k",
        },
    )


def _paranormal_fiction_story() -> dict[str, Any]:
    chars = [
        {"name": "नीरज", "gender": "male", "age_group": "33 years old", "description": "Indian antique clock restorer in brown apron and rolled sleeves", "voice_id_hint": "hi_IN-pratham-medium"},
        {"name": "प्रिया", "gender": "female", "age_group": "29 years old", "description": "Neeraj's wife, school teacher in blue cardigan with worried eyes", "voice_id_hint": "hi_IN-priyamvada-medium"},
        {"name": "पंडित देवदत्त", "gender": "male", "age_group": "64 years old", "description": "Scholar of ancient regional history in cream kurta and glasses", "voice_id_hint": "hi_IN-pratham-medium"},
    ]
    refs = [
        {"name": "नीरज", "gender": "male", "age_group": "33 years old", "physical_appearance": "Focused eyes, neatly trimmed beard, rolled white shirt sleeves", "signature_attire": "Brown leather watchmaker apron, silver loupe", "personality": "Craftsman who respects old artifacts"},
        {"name": "प्रिया", "gender": "female", "age_group": "29 years old", "physical_appearance": "Soft features, observant eyes, blue wool cardigan", "signature_attire": "Blue cardigan, simple stud earrings", "personality": "Intuitive, quick to notice spatial anomalies"},
        {"name": "पंडित देवदत्त", "gender": "male", "age_group": "64 years old", "physical_appearance": "Wise calm face, round gold spectacles, grey hair", "signature_attire": "Cream khadi kurta, woolen shawl", "personality": "Knowledgeable historian of occult lore"},
    ]
    raw_scenes = [
        ("opening_hook", "horror", ["नीरज", "प्रिया"], "Dark workshop room at 3:17 AM, antique brass wall clock ticking backwards while a long shadow creeps across blank wall without any person",
         "नीलांबर बाज़ार से नीरज जो डेढ़ सौ साल पुरानी पीतल की पेंडुलम घड़ी मरम्मत के लिए घर लाया था, उसकी सुइयाँ रात के ठीक सवा तीन के बाद अचानक उल्टी दिशा में घूमने लगीं। कमरा पूरी तरह खाली था और टेबल लैंप के सामने कोई खड़ा नहीं था, फिर भी दीवार पर एक ऊँचे कद के इंसान की लंबी काली परछाई अकेली हिलती हुई दरवाज़े की तरफ बढ़ने लगी। प्रिया की नींद घड़ी के तेज़ घंटे से खुली तो कमरे का एक-एक काँच का गिलास मेज़ पर अपने आप तीन इंच ऊपर हवा में तैर रहा था।",
         [("प्रिया", "चादर मुट्ठी में दबाकर कांपते हुए", "नीरज! मेज़ के ऊपर देखो... वह सारे बर्तन हवा में उठे हुए हैं और दीवार पर किसी की परछाई चल रही है!"), ("नीरज", "बिस्तर से उठकर चश्मा लगाते हुए", "हे ईश्वर! मैंने तो इस घड़ी की मुख्य कमानी शाम को ही निकालकर बाहर रख दी थी, फिर यह चल कैसे रही है?")], "heavy clock chimes, floating glass hum, wind"),
        ("character_intro", "suspense", ["नीरज", "प्रिया"], "Workshop bench next morning with antique ornate clock housing, dismantled brass gears, and scratched inside wood panel",
         "सुबह होने पर जब सूरज की रोशनी कमरे में फैली, तब जाकर हवा में ठंडक और मेज़ पर रखी चीज़ों की अजीब कंपन शांत हुई। नीरज ने घड़ी का पिछला लकड़ी का पल्ला खोला तो भीतर पीतल के पुर्जों के बीच लाल रेशमी कपड़े में लिपटा एक पुराना तांबे का ताबीज़ फँसा हुआ दिखाई दिया। उस ताबीज़ के ऊपर बहुत बारीक अक्षरों में सन् अठारह सौ अठानवे की एक तारीख और किसी की अधूरी अंतिम इच्छा खुदी हुई थी।",
         [("नीरज", "चिमटी से ताबीज़ निकालते हुए", "यह कोई साधारण घड़ी नहीं है प्रिया, इसके अंदर तांबे के प्लेट पर किसी ने पुराने समय का मंत्र या पता खोद रखा है।"), ("प्रिया", "खिड़की बंद करते हुए चिंतित होकर", "हमें इसे ठीक करने के बजाय तुरंत इस घड़ी के पुराने इतिहास के बारे में देवदत्त चाचा से पूछना चाहिए।")], "tweezers clink, clock spring rattle"),
        ("first_strange_incident", "horror", ["नीरज", "प्रिया"], "Kitchen dining table where wall shadow moves independently from ceiling lamp pointing directly toward hidden floorboard",
         "दोपहर के वक्त जब दोनों चाय पीने बैठे, तब भी उस घड़ी के पास से गुजरने वाले बल्ब की रोशनी एक अजीब छाया बना रही थी जो किसी भी वस्तु से मेल नहीं खाती थी। वह लंबी परछाई धीरे-धीरे मुड़ी और उसने अपने लंबे काले हाथ से कमरे के पुराने लकड़ी के संदूक की तरफ इशारा किया जहाँ घड़ी का पैकिंग बॉक्स रखा था। बॉक्स के अंदर छपे पुराने मालिक के नाम को देख प्रिया की साँस अटक गई क्योंकि वह नाम उसी पुराने अस्पताल के संस्थापक का था जो शहर के बाहर खंडहर बन चुका था।",
         [("प्रिया", "बॉक्स के लेबल को देखते हुए घबराहट में", "नीरज, यह परछाई हमसे कुछ कहना नहीं चाहती, यह बार-बार उस पुराने आश्रम के नाम की ओर इशारा कर रही है!"), ("नीरज", "डब्बे का लेबल पढ़ते हुए", "पर इस पते पर तो सालों से कोई नहीं रहता... आखिर इस घड़ी और उस बंद इमारत का आपस में क्या रिश्ता है?")], "eerie low drone, floorboards creak"),
        ("suspense_development", "suspense", ["नीरज", "पंडित देवदत्त"], "Library room lined with old regional gazetteers, Pandit Devdatt adjusting spectacles while comparing copper talisman symbol",
         "दो घंटे बाद नीरज वह तांबे का ताबीज़ लेकर इतिहासकार पंडित देवदत्त के घर पहुँचा और पुरानी अभिलेख फाइलें खँगालनी शुरू कीं। पंडित जी ने जब सन् अठारह सौ अठानवे का पुराना स्थानीय गजेटियर खोला, तो उसमें दर्ज था कि ठीक तीन बजकर सत्रह मिनट पर शहर की सबसे बड़ी घडियाल शाला में आग लगी थी। उस शाला के मुख्य कारीगर ने अपनी बेगुनाह बेटी को बचाने के लिए अपना जीवन दांव पर लगाया था, लेकिन अफ़वाह फैलाकर सारा इल्ज़ाम उस कारीगर पर मढ़ दिया गया।",
         [("पंडित देवदत्त", "किताब पर उंगली रखते हुए गंभीरता से", "उस कारीगर ने अपने निर्दोष होने के सारे कागज़ अपनी सबसे कीमती घड़ी के गुप्त खाने में सील कर दिए थे।"), ("नीरज", "आँखें चौड़ी करते हुए", "तो क्या वह अजीब परछाई और घड़ी का तीन सत्रह पर रुकना उसी अधूरे सच को बाहर लाने की कोशिश है?")], "heavy book slamming, paper flipping"),
        ("suspense_development", "horror", ["नीरज", "प्रिया", "पंडित देवदत्त"], "Workshop room turning ice cold as ornate clock door swings open revealing tiny brass spring compartment inside",
         "तीनों जब वापस नीरज की वर्कशॉप में पहुँचे, तो शाम ढलते ही कमरा फिर से बर्फ जैसा ठंडा हो गया और बंद घड़ी के अंदर से आधी रात के बाद का भारी घंटा अपने आप बज उठा। इस बार दीवार की लंबी परछाई घड़ी के ऊपर आकर ठहर गई और पेंडुलम इतनी तेज़ी से बाईं ओर टकराया कि नीचे की नक्काशीदार लकड़ी की पट्टी खुलकर बाहर आ गई। पट्टी के पीछे की खाली जगह में तेल से लिपटा चमड़े का एक बेहद पुराना छोटा थैला सुरक्षित पड़ा हुआ था।",
         [("प्रिया", "दीवार के साए की तरफ देखते हुए दबे स्वर में", "नीरज, जल्दी थैला बाहर निकालो... परछाई हमारी ओर ही झुक रही है!"), ("नीरज", "कांपते हाथों से चमड़े की थैली खींचते हुए", "मिल गया! अंदर से कोई पीतल की मुहर और एक मुड़ा हुआ पुराना दस्तावेज़ निकल रहा है।")], "loud clock chime, wind rushing indoors"),
        ("suspense_development", "suspense", ["नीरज", "पंडित देवदत्त"], "Aged 1898 parchment confession and gold watchmaker guild badge laid out under desk lamp",
         "चमड़े की थैली खोलते ही उसके अंदर से सन् अठारह सौ अठानवे के नगर पालिका मजिस्ट्रेट का वह असली प्रमाणपत्र निकला जिसे आग लगने से ठीक पहले चुराकर झूठा मुकदमा बनाया गया था। कागज़ पर साफ लिखा था कि घडियाल शाला में शॉर्ट सर्किट नहीं, बल्कि ज़मीन हड़पने वाले एक सेठ ने तेल डालकर आग लगवाई थी और कारीगर को बचाने के बजाय बाहर से ताला डाल दिया था। उस कारीगर के पोते आज भी शहर के पुराने बाज़ार में गरीबी और बदनामी झेल रहे थे।",
         [("पंडित देवदत्त", "दस्तावेज़ पढ़कर भावुक होते हुए", "सौ साल से ज़्यादा समय तक एक बेगुनाह कारीगर का परिवार इस झूठे कलंक को ढोता रहा!"), ("नीरज", "कागज़ संभालकर रखते हुए निश्चय से", "आज हम न सिर्फ इस दस्तावेज़ को शहर के संग्रहालय में रखवाएंगे, बल्कि उनके असली वंशजों को उनका हक भी दिलवाएंगे।")], "parchment crackling, soft chime"),
        ("major_revelation", "horror", ["नीरज", "प्रिया"], "Clock pendulum slowing down calmly as wall shadow gently lowers its raised arm toward peaceful equilibrium",
         "जैसे ही नीरज ने यह कसम खाई और घड़ी के भीतर के नट-बोल्ट दोबारा सही जगह कसे, दीवार पर फैली उस लंबी काली परछाई की उग्र मुद्रा एकदम शांत हो गई। हवा में तैरती हुई मेज़ की चीज़ें धीरे से बिना एक खरोंच आए अपनी जगह पर वापस बैठ गईं। कमरे की दमघोंटू ठंडक सामान्य हो गई और घड़ी की सुइयाँ पहली बार सही दिशा में चार बजने की ओर बढ़ने लगीं।",
         [("प्रिया", "मेज़ पर रखे गिलास को छूते हुए हैरानी से", "नीरज... आवाज़ें और ठंडक एकदम बंद हो गईं, जैसे उस साए ने हमारी बात सुन ली हो!"), ("नीरज", "ताबीज़ को सम्मान से रखते हुए", "सच्चा कलाकार हमेशा अपनी कृति में आत्मा छोड़ जाता है प्रिया, वह बस अपने सम्मान की वापसी चाहता था।")], "soft tick-tock, calming ambient tone"),
        ("suspense_development", "suspense", ["नीरज", "पंडित देवदत्त"], "Old city heritage office and museum curator verifying 1898 magistrate document under UV light",
         "अगले दिन सुबह नीरज और पंडित देवदत्त शहर के ऐतिहासिक अभिलेखागार और संग्रहालय के प्रमुख के पास पहुँचे। वैज्ञानिक जाँच में कागज़ की स्याही, चमड़े की थैली और तांबे के ताबीज़ की प्रामाणिकता सौ प्रतिशत असली साबित हुई। संग्रहालय ने तुरंत उस पुराने कारीगर का नाम शहर के सम्मान रजिस्टर में दोबारा दर्ज करने और उस ऐतिहासिक घड़ी को प्रदर्शित करने की स्वीकृति दे दी।",
         [("पंडित देवदत्त", "संग्रहालय प्रमुख से हाथ मिलाते हुए", "इतिहास में कभी-कभी अन्याय को मिटाने के लिए एक सदी का समय भी कम पड़ जाता है।"), ("नीरज", "प्रदर्शनी का कार्ड देखते हुए", "उनके परपोते जब यह खबर सुनेंगे, तो बरसों पुराना बोझ उनके सीने से उतर जाएगा।")], "camera flashes, gentle museum hum"),
        ("climax", "suspense", ["नीरज", "प्रिया"], "Elderly descendant of old watchmaker weeping joyfully while touching brass clock in bright sunlit museum hall",
         "शाम को संग्रहालय के छोटे से समारोह में जब उस कारीगर के अस्सी वर्षीय पोते को बुलाकर उनके दादाजी का सम्मान पत्र और वह ऐतिहासिक घड़ी दिखाई गई, तो उनकी आँखों से झर-झर आँसू बह निकले। जैसे ही उन्होंने घड़ी के शीशे को छुआ, तीन बजकर सत्रह मिनट के स्थान पर खड़ी पुरानी परछाई का आखिरी धुंधला निशान हमेशा के लिए उजाले में समा गया।",
         [("प्रिया", "दृश्य देखकर मुस्कुराते हुए", "देखा नीरज, एक पुरानी घड़ी ने सदी भर के बाद अपने मालिक को उसका सम्मान लौटा दिया।"), ("नीरज", "सुकून भरी साँस लेते हुए", "आज पहली बार यह घड़ी बिल्कुल ठीक समय दिखा रही है।")], "applause, warm melodic chime"),
        ("shocking_twist", "horror", ["नीरज", "प्रिया"], "Neeraj noticing the watchmaker descendant's surname matches the old brass plaque inside his own grandfather's workshop wall",
         "समारोह के बाद जब उस बुजुर्ग ने नीरज को अपनी पुरानी पारिवारिक डायरी दिखाई, तो नीरज के होश उड़ गए क्योंकि नीरज के अपने दादाजी ने ही आधी सदी पहले इस कारीगर के परिवार की मदद के लिए उस घड़ी को नीलामी से खरीदकर छिपाया था, पर समय से पहले ही उनकी मृत्यु हो जाने से यह बात अधूरी रह गई। यानी वह पुरानी घड़ी किसी इत्तेफाक से नहीं, बल्कि दादाजी के अधूरे वादे को पूरा करने के लिए ही नीरज के हाथों में वापस आई थी।",
         [("नीरज", "डायरी के पन्ने पर अपने दादा का नाम पढ़कर", "दादाजी ने जो वादा पचास साल पहले किया था, वह अनजाने में मेरे हाथों पूरा हुआ!"), ("प्रिया", "हाथ थामते हुए भावुक स्वर में", "इसीलिए शायद वह परछाई तुम्हारे कमरे से बाहर कहीं नहीं गई, उसे पता था तुम ही इसे समझोगे।")], "emotional cello chord, paper flip"),
        ("meaningful_ending", "suspense", ["नीरज", "प्रिया"], "Bright clean workshop room with normal daylight shadows, Neeraj smiling while repairing modern wristwatch",
         "घर लौटने के बाद से नीरज की वर्कशॉप में फिर कभी रात को कोई अजीब घटना नहीं हुई। कमरे की परछाइयाँ अब सिर्फ सूरज या लैंप की रोशनी के साथ ही चलती थीं और घड़ियाँ अपने स्वाभाविक समय पर टिक-टिक करती थीं।",
         [("प्रिया", "शाम की चाय मेज़ पर रखते हुए", "अब रात को घड़ी का घंटा सुनकर डर नहीं, बल्कि घर जैसा सुकून महसूस होता है।"), ("नीरज", "औज़ार संभालते हुए", "हर पुरानी चीज़ अपने भीतर एक कहानी समेटे रहती है प्रिया, बस सुनने वाला चाहिए।")], "gentle clock tick, teacup clink"),
        ("meaningful_ending", "suspense", ["नीरज", "पंडित देवदत्त"], "Museum plaque reading 'Honoring Master Craftsman 1898' beside gleaming restored brass pendulum clock",
         "संग्रहालय के मुख्य हॉल में आज भी वह पीतल की पेंडुलम घड़ी गर्व से खड़ी है और सैकड़ों लोग उसके नीचे लिखी सच्ची कहानी पढ़कर हैरान होते हैं।",
         [("पंडित देवदत्त", "पट्टिका की ओर देखते हुए", "सच्चाई समय की सुइयों की तरह होती है, कुछ देर रुक ज़रूर सकती है पर हमेशा आगे बढ़ती है।")], "soft crowd murmur, gentle chime"),
        ("meaningful_ending", "suspense", ["नीरज"], "Peaceful night balcony overlooking quiet Indian town under crisp moonlight",
         "रात के ठीक उस ऐतिहासिक पहर में नीरज की आँख खुली तो कमरा पूरी तरह शांत था और टेबल पर रखी हर वस्तु अपनी जगह पर स्थिर थी। जो अनसुलझा साया एक शताब्दी से भटक रहा था, वह अब हमेशा के लिए शांत हो चुका था।",
         [("नीरज", "मुस्कुराकर करवट बदलते हुए", "अब समय बिल्कुल सही रफ़्तार से चल रहा है।")], "night crickets, calm melody"),
        ("meaningful_ending", "suspense", ["नीरज", "प्रिया"], "Warm sunlit morning garden outside Neeraj's house with fresh flowers blooming",
         "अलौकिक घटनाओं की यह कहानी सिखाती है कि हर अनहोनी का उद्देश्य केवल डराना नहीं होता, कई बार वे किसी अनकही सच्चाई तक पहुँचने का माध्यम बन जाती हैं।",
         [("प्रिया", "सुबह के सूरज को देखते हुए", "अंधेरे से ज़्यादा ताकत हमेशा सच के उजाले में होती है।")], "morning birds, soft harp"),
        ("meaningful_ending", "suspense", ["नीरज"], "Close-up of brass pocket watch ticking steadily in warm golden light",
         "परछाई किसकी थी की इस अनोखी दास्तान ने शहर को सौ साल पुराने एक अनसुलझे न्याय से रूबरू कराया और एक कला को उसका खोया हुआ गौरव वापस दिलाया।",
         [("नीरज", "शांत स्वर में", "जब अतीत का हिसाब पूरा हो जाता है, तो वर्तमान अपने आप सुरक्षित हो जाता है।")], "warm cinematic outro"),
    ]
    return _make_story(
        category_id="paranormal_fiction",
        title="दीवार पर रेंगती परछाई: आधी रात की रुकी घड़ी",
        synopsis="नीरज के घर आई डेढ़ सौ साल पुरानी घड़ी ठीक 3:17 पर उल्टी चलने लगती है और दीवार पर एक स्वतंत्र परछाई सौ साल पुराने अनसुलझे अन्याय का राज़ खोलती है।",
        characters=chars,
        character_references=refs,
        scenes=[
            {
                "scene_number": idx + 1,
                "story_beat": b[0],
                "duration_estimate_sec": 42,
                "visual_description": b[3],
                "image_prompt": b[3] + ", supernatural Indian cinema, moody lighting, 8k",
                "narration": b[4],
                "dialogue": [
                    {"character": d[0], "acting_instruction": d[1], "line": d[2], "gender": "female" if d[0] == "प्रिया" else "male"}
                    for d in b[5]
                ],
                "mood": b[1],
                "characters_present": b[2],
                "sfx_hint": b[6],
            }
            for idx, b in enumerate(raw_scenes)
        ],
        ending="घड़ी के गुप्त खाने से सौ साल पुराना सच और असली दस्तावेज़ बरामद हुए; संग्रहालय में कारीगर का सम्मान बहाल होते ही अलौकिक गतिविधियाँ हमेशा के लिए शांत हो गईं।",
        conclusion_moral="सत्य को चाहे सौ साल की खामोशी में दफनाया जाए, वह समय आने पर अपना रास्ता खुद खोजकर सामने आ ही जाता है।",
        thumbnail={
            "headline": "परछाई किसकी थी?",
            "visual_concept": "Antique floating pendulum clock and eerie elongated shadow moving independently on dark bedroom wall in blue moonlight",
            "image_prompt": "Cinematic paranormal horror poster, shocked Indian man staring at glowing antique brass grandfather clock ticking backwards while an unnatural elongated black shadow creeps independently across wall, floating glass objects, cold blue moonlight, 8k",
        },
    )


def synthesize_seed_story(seed: StorySeed, topic: dict[str, Any] | None = None) -> dict[str, Any]:
    """
    Dynamically synthesize a unique, 15-scene, QC-passing Hindi horror/mystery story
    from a combinatorial StorySeed so no two runs ever repeat even without LLM access.
    """
    cat = get_category(seed.category_id)
    lead = seed.protagonist_name
    comp = seed.companion_name
    ant = seed.antagonist_name
    place = seed.setting_hi
    place_en = seed.setting_en
    obj = seed.catalyst_object_hi
    obj_en = seed.catalyst_object_en
    weather = seed.time_weather_hi
    weather_en = seed.time_weather_en

    short_place = place.split(" का ")[0].split(" की ")[0].split(" के ")[0].strip()
    short_obj = obj.split(" और ")[0].strip()
    obj_noun = short_obj.split()[-1] if short_obj.split() else "सुराग"
    obj_second = obj.split(" और ")[1].strip() if " और " in obj else obj_noun
    weather_word = weather.split()[0] if weather.split() else "अमावस्या"
    title_templates = [
        f"{short_place}: {lead} और {obj_noun} का रहस्य",
        f"{lead} की खौफ़नाक रात: {short_place} का {obj_noun} रहस्य",
        f"{ant} का काला जाल: {short_place} में {comp} का रहस्य",
        f"{weather_word} की रात: {short_place} में {lead} का रहस्य",
        f"{lead} बनाम {ant}: {short_place} के {obj_noun} का रहस्य",
        f"{comp} की चीख: {short_place} से मिला {obj_noun} रहस्य",
    ]
    raw_topic_title = (topic or {}).get("main_topic") or ""
    if raw_topic_title and "रहस्य" in raw_topic_title and lead in raw_topic_title:
        title = raw_topic_title
    else:
        hist = StoryHistoryRegistry()
        idx_hash = sum(ord(ch) for ch in seed.seed_id)
        title = title_templates[idx_hash % len(title_templates)]
        for offset in range(len(title_templates)):
            cand = title_templates[(idx_hash + offset) % len(title_templates)]
            if not hist.is_duplicate(cand, ""):
                title = cand
                break

    chars = [
        {
            "name": lead,
            "gender": seed.protagonist_gender,
            "age_group": "28 years old",
            "description": seed.protagonist_appearance_en,
            "voice_id_hint": "hi_IN-pratham-medium" if seed.protagonist_gender == "male" else "hi_IN-priyamvada-medium",
        },
        {
            "name": comp,
            "gender": seed.companion_gender,
            "age_group": "27 years old",
            "description": seed.companion_appearance_en,
            "voice_id_hint": "hi_IN-pratham-medium" if seed.companion_gender == "male" else "hi_IN-priyamvada-medium",
        },
    ]
    refs = [
        {
            "name": lead,
            "gender": seed.protagonist_gender,
            "age_group": "28 years old",
            "physical_appearance": seed.protagonist_appearance_en,
            "signature_attire": seed.protagonist_appearance_en,
            "personality": "Observant, courageous, sharp under pressure",
        },
        {
            "name": comp,
            "gender": seed.companion_gender,
            "age_group": "27 years old",
            "physical_appearance": seed.companion_appearance_en,
            "signature_attire": seed.companion_appearance_en,
            "personality": "Analytical, loyal, attentive to hidden clues",
        },
        {
            "name": ant,
            "gender": "male",
            "age_group": "52 years old",
            "physical_appearance": "Stern weathered Indian man, sharp narrow eyes, greying hair",
            "signature_attire": "Beige safari suit, heavy wristwatch",
            "personality": "Calculating, secretive, desperate to bury the past",
        },
    ]

    lg = seed.protagonist_gender
    cg = seed.companion_gender

    scene_specs = [
        (
            "opening_hook", "horror", [lead, comp],
            f"{weather_en}, outside {place_en}, {seed.protagonist_appearance_en} holding flashlight beam on cracked stone entrance",
            f"{weather} में {place} के मुख्य प्रवेश द्वार से अचानक लाल रोशनी और धातु के टकराने की तेज़ आवाज़ गूँज उठी। {seed.protagonist_role_hi} {lead} जैसे ही अपने साथी {comp} के साथ भीतर दाखिल हुआ, सामने के गलियारे का तापमान एकदम बर्फ जैसा गिर गया। प्रवेश पथ की गीली मिट्टी पर किसी भारी बूट्स के ताज़ा पदचिह्न साफ़ दिखाई दे रहे थे, मानो कुछ ही मिनट पहले कोई अंदर भागा हो।",
            [(lead, "टॉर्च की रोशनी ज़मीन पर डालते हुए सतर्क स्वर में", f"{comp}, फर्श पर देखो... यहाँ किसी के अभी-अभी अंदर भागने के ताज़ा चिह्न बने हुए हैं!"), (comp, "घबराकर पीछे मुड़ते हुए", f"लेकिन बाहर का मुख्य फाटक तो वर्षों से बंद पड़ा था {lead}, फिर भीतर कौन गया?")],
            "thunder, eerie wind, creaking iron gate",
        ),
        (
            "character_intro", "suspense", [lead, comp],
            f"Interior entrance hall of {place_en}, dusty pillars, {seed.companion_appearance_en} inspecting old wooden desk",
            f"भीतरी दालान में पहुँचते ही दोनों ने पुरानी मेज़ पर रखा {obj} देखा, जो धूल भरी जगह के बावजूद बिल्कुल साफ चमक रहा था। {seed.companion_role_hi} {comp} ने अपनी जेब से पुराने केस की अधूरी रिपोर्ट निकाली, जिसमें ठीक इसी {cat.name_hi} से जुड़ी बीस साल पुरानी अनसुलझी घटना का ज़िक्र दर्ज था। दीवार पर लगी पीतल की पट्टिका पर किसी ने ताज़ा कोयले से आधी रात की चेतावनी लिख रखी थी।",
            [(comp, "दस्तावेज़ की फाइल पलटते हुए", f"{lead}, इसी स्थान से बीस साल पहले कई गवाह अचानक लापता हो गए थे।"), (lead, "मेज़ के पास झुकते हुए गंभीरता से", f"लगता है यह {short_obj} हमें सीधे उस अनसुलझे कांड की जड़ तक ले जाएगा।")],
            "footsteps on stone, paper rustling",
        ),
        (
            "first_strange_incident", "horror", [lead, comp],
            f"Close-up of {obj_en} inside dimly lit {place_en} as shadows lengthen unnaturally across dusty wall",
            f"अचानक कोने में रखी पुरानी दीवार घड़ी उल्टी दिशा में टिक-टिक करने लगी और खिड़की के पास रखी मोमबत्तियाँ बिना माचिस के नीली लौ में भड़क उठीं। तभी {lead} के हाथ में पकड़े उस अनोखे {obj_noun} से हल्की कंपन हुई और पास वाली अलमारी का पल्ला अपने आप खुल गया। अलमारी के भीतर से एक ठंडा झोंका बाहर आया जिसमें गंधक और पुरानी राख की तेज़ महक घुली हुई थी।",
            [(comp, "पीछे हटते हुए हैरानी से", f"{lead}, हवा में अजीब सी ठंडक बढ़ गई है... जैसे कोई हमारे बिल्कुल करीब खड़ा हो!"), (lead, "टॉर्च ऊपर उठाते हुए", f"शांत रहो {comp}, कैमरा चालू रखो ताकि हर हरकत सबूत के तौर पर दर्ज हो सके।")],
            "clock ticking backwards, eerie fire whoosh",
        ),
        (
            "suspense_development", "suspense", [lead, comp],
            f"Hidden stone recess behind carved wooden shelf in {place_en}, {seed.protagonist_appearance_en} pulling out aged metal box",
            f"अलमारी की पिछली पट्टी पर उँगलियों से दस्तक देते ही {lead} को अंदर से खोखली गूँज सुनाई दी और एक गुप्त आला खुल गया। आले के भीतर कपड़े में लिपटा पुराना लेज़र बहीखाता और एक पुराना पहचान पत्र रखा हुआ था, जिस पर तारीख वर्षों पहले की थी। पन्ने पलटने पर दोनों की नज़र उस हस्ताक्षर पर टिक गई जो इलाके के प्रतिष्ठित व्यक्ति {ant} का था।",
            [(lead, "पन्ने की तरफ उंगली दिखाते हुए", f"इस पुराने बहीखाते पर तो {ant} के दस्तखत हैं, जिन्होंने कल हमें यहाँ आने से मना किया था!"), (comp, "नोटबुक में तारीख लिखते हुए", f"वही {seed.antagonist_role_hi} जो सबसे ज़्यादा इस जगह को शापित बताकर डराते हैं!")],
            "wood scraping, old paper turning",
        ),
        (
            "suspense_development", "horror", [lead, comp],
            f"Long dark staircase inside {place_en} with flickering amber lantern and looming shadow on cracked plaster wall",
            f"सीढ़ियों के ऊपर वाली मंज़िल से किसी भारी लकड़ी की मेज़ घसीटे जाने और दबी हुई सिसकी की आवाज़ नीचे तैरती आई। {comp} ने टॉर्च ऊपर घुमाई तो रेलिंग के पार एक लंबा काला साया तेज़ी से दाहिने गलियारे की तरफ सरकता दिखाई दिया। दोनों ने सावधानी से सीढ़ियाँ चढ़नी शुरू कीं तो हर कदम पर पुराने तख्ते ज़ोर से चरमरा उठे।",
            [(comp, "ऊपर की ओर इशारा करते हुए धीमे स्वर में", f"देखो {lead}, रेलिंग के पास कोई अंधेरे में छिपकर हमें ऊपर से देख रहा है!"), (lead, "कदम बढ़ाते हुए निश्चय से", f"आज जब तक पूरे सच से पर्दा नहीं उठता, हम नीचे वापस नहीं उतरेंगे।")],
            "creaking floorboards, distant weeping echo",
        ),
        (
            "suspense_development", "suspense", [lead, comp],
            f"Upper corridor heavy chained door in {place_en} with red scratches and glowing lantern light",
            f"ऊपरी गलियारे के अंत में एक भारी लकड़ी का दरवाज़ा मोटी जंजीरों से बाहर की तरफ से जकड़ा हुआ था। दरवाज़े की चौखट पर लाल रंग के अजीब चिह्न उकेरे गए थे, लेकिन कुंडी के पास के लोहे पर हाल ही में तेल डाले जाने की चमक साफ़ दिख रही थी। इससे साबित हो गया कि कोई जीवित व्यक्ति यहाँ नियमित रूप से आता-जाता रहा है।",
            [(lead, "कुंडी की चमक पर टॉर्च डालते हुए", f"भूत-प्रेत कुंडी पर मशीन का तेल नहीं लगाते {comp}, कोई इंसान इस कमरे को बाहर से बंद रखता है!"), (comp, "दरवाज़े के नीचे देखते हुए", f"चौखट के पास किसी ने छोटे चमड़े के थैले का टुकड़ा गिरा दिया है।")],
            "iron chains clinking, cold wind whistle",
        ),
        (
            "major_revelation", "suspense", [lead, comp],
            f"Secret desk drawer revealing {obj_en} matching old regional archive ledger inside {place_en}",
            f"बगल के छोटे कक्ष की मेज़ खँगालने पर {lead} को उस {obj_noun} का दूसरा अधूरा हिस्सा मिला, जिसमें दो दशक पहले की ज़मीन और गवाहों के असली बयान छुपे थे। उस दस्तावेज़ से स्पष्ट हुआ कि {ant} ने पैतृक संपत्ति और पुराना खज़ाना हड़पने के लिए निर्दोष गवाहों को इसी तहखाने में कैद कर अफ़वाह फैलाई थी। डर का यह पूरा माहौल असली अपराध को छुपाने के लिए रचा गया एक सोचा-समझा जाल था।",
            [(lead, "गहरे आक्रोश और हैरानी में", f"{comp}, इस कागज़ में साफ लिखा है कि {ant} ने ही पूरे परिवार को झूठे केस में फँसाया था!"), (comp, "कैमरे से हर पन्ने की छवि खींचते हुए", "यह सबूत अदालत में पूरे पुराने षड्यंत्र को एक झटके में खत्म कर देगा।")],
            "camera shutter clicks, heavy thunder",
        ),
        (
            "suspense_development", "horror", [lead, comp, ant],
            f"Shadowy corridor confrontation inside {place_en}, older man {ant} blocking stairway with heavy iron rod",
            f"अभी दोनों दस्तावेज़ समेट ही रहे थे कि मुख्य सीढ़ी पर भारी बूट्स की धमक सुनाई दी और गलियारे की बत्तियाँ एक-एक करके बुझने लगीं। सामने हाथ में लोहे की रॉड लिए {ant} खड़ा था, जिसकी आँखों में पकड़े जाने का खौफ़ और गुस्सा साफ़ चमक रहा था। उसने आगे बढ़कर बाहर निकलने का रास्ता रोक लिया और मेज़ पर रखे सारे कागज़ वापस माँगने लगा।",
            [(ant, "कठोर और क्रूर आवाज़ में धमकाते हुए", f"वो सारा सामान और सबूत यहीं मेज़ पर रख दो {lead}, वरना आज रात तुम दोनों बाहर नहीं जा पाओगे!"), (lead, "सामान पीछे छुपाते हुए निडरता से", f"आपका पुराना नाटक खत्म हो चुका है {ant}, थाने तक हमारी लोकेशन पहुँच चुकी है!")],
            "heavy footsteps, metal rod scraping stone",
        ),
        (
            "suspense_development", "suspense", [lead, comp, ant],
            f"Dynamic struggle in misty corridor of {place_en}, {lead} dodging iron rod and disarming {ant}",
            f"{ant} ने पूरी ताक़त से लोहे की रॉड घुमाकर हमला किया, लेकिन {lead} ने फुर्ती से झुककर वार खाली कर दिया। अगले ही पल {lead} ने उनकी कलाई पकड़कर रॉड दूर गिरा दी, जो खनखनाहट के साथ पत्थर के फर्श पर दूर जा फिसली। अपना बचाव टूटते देख {ant} लड़खड़ाकर दीवार से टकराए और घबराकर पीछे की तरफ भागने लगे।",
            [(comp, "रिकॉर्डिंग चालू रखते हुए आगे आकर", f"हमने आपकी पूरी धमकी और हमला कैमरे में कैद कर लिया है {ant}, अब भागने का कोई रास्ता नहीं!"), (ant, "घबराकर हाँफते हुए", f"तुम कुछ नहीं जानते... उस बंद कमरे के पीछे क्या छुपा है, वह मुझे कभी चैन से जीने नहीं देगा!")],
            "body scuffle thud, metal rod clatter",
        ),
        (
            "climax", "horror", [lead, comp, ant],
            f"Locked heavy wooden door bursting open into freezing blue mist inside {place_en}, exposing hidden underground vault",
            f"उसी क्षण तेज़ हवा के दबाव से बंद पड़े कमरे की पुरानी जंजीर खिसक गई और भारी लकड़ी का दरवाज़ा भीतर की ओर खुल गया। अंदर एक छोटा भूमिगत तहखाना बना हुआ था, जहाँ से सालों पुरानी जहरीली सीलन और चमगादड़ों का झुंड बाहर निकल पड़ा। कमरे के केंद्र में वही प्राचीन तिजोरी खुली पड़ी थी जिसके भीतर असली मालिकों के नाम की वसीयत और कीमती सामग्री सुरक्षित रखी हुई थी।",
            [(comp, "अंदर रोशनी डालते हुए चौंककर", f"{lead}, यहाँ कोई भूत नहीं है... यह तो असली माल छुपाने के लिए बनाया गया गुप्त तहखाना है!"), (ant, "घुटनों पर गिरकर सच कबूलते हुए", "हाँ! मैंने ही भूत की कहानियाँ गढ़ी थीं ताकि बीस साल तक कोई इस दरवाज़े को खोलने की हिम्मत न करे।")],
            "heavy door creaking open, rushing wind",
        ),
        (
            "shocking_twist", "suspense", [lead, comp, ant],
            f"{lead} examining hidden inner engraving on {obj_en} linking {seed.twist_hook_hi[:40]}",
            f"तभी {lead} ने उस रहस्यमयी {obj_noun} को रोशनी के सामने घुमाया, तो उसके निचले हिस्से पर खुदे एक गुप्त चिह्न और पारिवारिक नाम को देखकर सबके होश उड़ गए। {seed.twist_hook_hi} बीस साल पहले जिस गवाह के बारे में सबको लगा था कि वह खत्म हो चुका है, उसी ने चुपचाप ये सारे सुराग {lead} तक पहुँचाए थे ताकि सही वक़्त पर सच सामने आ सके।",
            [(lead, "गहरी साँस लेकर सच्चाई बताते हुए", f"इस कीमती {obj_noun} पर खुदा यह निशान बताता है कि पूरा सच शुरू से ही हमारे सामने था।"), (comp, "अविश्वास से सिर हिलाते हुए", f"दो दशक बाद आज जाकर इस पूरे {cat.name_hi} के रहस्य की आखिरी कड़ी जुड़ पाई है।")],
            "dramatic low chord, metallic chime",
        ),
        (
            "suspense_development", "suspense", [lead, comp, ant],
            f"Local police jeeps arriving outside {place_en} in pre-dawn mist with flashing red and blue lights",
            f"भोर से ठीक पहले बाहर से सरकारी गश्ती गाड़ियों के सायरन की आवाज़ गूँज उठी और दो वरिष्ठ अधिकारी टॉर्च लिए गलियारे में पहुँच गए। {lead} ने वह {obj_second}, लेज़र बहीखाता और {comp} की वीडियो रिकॉर्डिंग कानून के रखवालों के सुपुर्द कर दी। पुलिस ने तुरंत {ant} को हथकड़ी लगाकर हिरासत में ले लिया और गुप्त तहखाने को आधिकारिक तौर पर सील कर दिया।",
            [(lead, "दस्तावेज़ अफसर को सौंपते हुए", f"इंस्पेक्टर साहब, यह रहा पुराने धोखे, हमले और गुप्त तहखाने का पूरा पुख्ता सबूत।"), (comp, "कैमरा सुरक्षित रखते हुए", f"आखिरकार आज इस जगह को बरसों पुराना इंसाफ़ मिल ही गया {lead}।")],
            "police siren, handcuffs locking, radio chatter",
        ),
        (
            "meaningful_ending", "suspense", [lead, comp],
            f"Golden sunrise rays penetrating dusty arches of {place_en}, {lead} and {comp} walking out peacefully",
            f"सुबह के पाँच बजे जब सूरज की सुनहरी किरणें {place} के मेहराबों पर फैलीं, तो रात भर का सारा खौफ़ और धुंध छँट चुका था। बरसों से फैलाया गया अंधविश्वास का पर्दा पूरी तरह उठ चुका था और असली वारिसों को उनकी धरोहर वापस मिल गई। बाहर की ताज़ा हवा में अब न कोई डरावना साया था और न ही कोई अनसुलझा डर।",
            [(lead, "मुस्कुराते हुए बाहर कदम रखते हुए", f"सच्चाई चाहे जितने बरस अंधेरे में बंद रहे {comp}, आखिरकार उजाले में आ ही जाती है।"), (comp, "सुकून भरी मुस्कान के साथ", f"और अब यहाँ के लोग बिना किसी झूठे खौफ़ के चैन से रह सकेंगे।")],
            "morning birds chirping, warm breeze",
        ),
        (
            "meaningful_ending", "suspense", [lead, comp],
            f"Clean sunlit archival desk showing recovered {obj_en} beside closed solved case dossier",
            f"शहर लौटकर {lead} और {comp} ने इस पूरे मामले की सच्ची रिपोर्ट प्रकाशित की, जिसने पूरे क्षेत्र के लोगों की आँखें खोल दीं। स्थानीय प्रशासन ने उस पुरानी संपत्ति को सुरक्षित स्मारक घोषित कर दिया और अदालत ने {ant} को उसके अपराधों की कड़ी सज़ा सुनाई।",
            [(comp, "अखबार की नई प्रति मेज़ पर रखते हुए", "इस रिपोर्ट ने साबित कर दिया कि हर खौफ़नाक अफवाह के पीछे कोई ठोस वजह होती है।"), (lead, "कलम रखते हुए शांत स्वर में", "डर हमेशा अज्ञान से पैदा होता है, और सही जाँच से ही खत्म होता है।")],
            "gentle acoustic guitar, soft page flip",
        ),
        (
            "meaningful_ending", "suspense", [lead],
            f"Wide peaceful dawn view of {place_en} bathed in warm golden light with clear sky",
            f"{place} का वह बरसों पुराना रहस्य हमेशा के लिए सुलझ चुका था और परछाई किसकी थी की इस अनोखी दास्तान ने सभी को सत्य और साहस का महत्व समझाया। जहाँ कभी रात होते ही सन्नाटा और डर पसरता था, वहाँ अब उजाले और विश्वास की नई सुबह चमक रही थी।",
            [(lead, "क्षितिज की ओर देखते हुए निष्कर्ष देते हुए", "अतीत के गुनाहों को कितना भी दफ़न किया जाए, सच्चाई की परछाई गुनहगार को कभी नहीं छोड़ती।")],
            "warm cinematic outro music",
        ),
    ]

    scenes = [
        {
            "scene_number": idx + 1,
            "story_beat": sp[0],
            "duration_estimate_sec": 42,
            "visual_description": sp[3],
            "image_prompt": sp[3] + ", photorealistic 35mm Indian horror cinema, 8k",
            "narration": sp[4],
            "dialogue": [
                {
                    "character": d[0],
                    "acting_instruction": d[1],
                    "line": d[2],
                    "gender": (
                        seed.companion_gender if d[0] == comp
                        else ("male" if d[0] == ant else seed.protagonist_gender)
                    ),
                }
                for d in sp[5]
            ],
            "mood": sp[1],
            "characters_present": sp[2],
            "sfx_hint": sp[6],
        }
        for idx, sp in enumerate(scene_specs)
    ]

    headline = f"{short_place[:18]} का रहस्य!"
    if len(headline.split()) > 5:
        headline = " ".join(headline.split()[:4]) + "!"

    story = _make_story(
        category_id=seed.category_id,
        title=title,
        synopsis=f"{weather} में {place} से मिला {obj} {lead} और {comp} को {ant} के बीस साल पुराने खौफ़नाक षड्यंत्र तक ले जाता है।",
        characters=chars,
        character_references=refs,
        scenes=scenes,
        ending=f"{place} के गुप्त तहखाने से वह {obj_noun} और असली दस्तावेज़ बरामद हुए; पुलिस ने {ant} को गिरफ्तार कर बरसों पुराना रहस्य हमेशा के लिए सुलझा दिया।",
        conclusion_moral="अतीत के गुनाहों को चाहे कितनी भी गहरी खामोशी में दफ़न कर दिया जाए, सच्चाई की परछाई गुनहगार को कभी बख्शती नहीं है।",
        thumbnail={
            "headline": headline,
            "visual_concept": f"Shocked {seed.protagonist_appearance_en} holding {obj_en} at {place_en} while dark figure lurks behind",
            "image_prompt": (
                f"Ultra-realistic cinematic Bollywood horror movie poster, 35mm film still, "
                f"shocked {seed.protagonist_appearance_en} holding {obj_en} in trembling hands, "
                f"menacing dark silhouette in background of {place_en} during {weather_en}, "
                f"high contrast chiaroscuro lighting, 8k, NO TEXT NO WATERMARK"
            ),
        },
    )
    story["story_seed_id"] = seed.seed_id
    return story


def build_category_fallback_story(
    category_id: str,
    topic: dict[str, Any] | None = None,
    *,
    default_haveli_builder=None,
) -> dict[str, Any]:
    """Return a rich, non-repeating 15-scene Hindi story tailored specifically to category_id & seed."""
    cid = LEGACY_ALIASES.get(category_id, category_id)

    # Prefer unique combinatorial seed synthesis whenever topic carries a story_seed
    seed_dict = (topic or {}).get("story_seed")
    if isinstance(seed_dict, dict) and seed_dict.get("seed_id"):
        try:
            seed = StorySeed(**seed_dict)
            return synthesize_seed_story(seed, topic)
        except Exception:
            pass

    builders = {
        "witch_ghost": _witch_ghost_story,
        "mysterious_village": _mysterious_village_story,
        "locked_room_mystery": _locked_room_mystery_story,
        "missing_person": _missing_person_story,
        "mysterious_letters": _mysterious_letters_story,
        "shocking_twist_horror": _shocking_twist_story,
        "paranormal_fiction": _paranormal_fiction_story,
    }
    history = StoryHistoryRegistry()
    if cid in builders:
        story = builders[cid]()
        if not history.is_duplicate(story.get("title", ""), story.get("synopsis", "")):
            story["content_category_id"] = cid
            return story
        # Static template was already generated before — synthesize a brand-new unique one!
        return synthesize_seed_story(pick_unique_seed(cid, history=history), topic)

    # haunted_haveli or explicit fallback
    if default_haveli_builder is not None:
        story = default_haveli_builder(topic or {})
        if not history.is_duplicate(story.get("title", ""), story.get("synopsis", "")):
            story["content_category_id"] = "haunted_haveli"
            return story

    return synthesize_seed_story(pick_unique_seed(cid, history=history), topic)
