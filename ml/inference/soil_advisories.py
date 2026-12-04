"""Bilingual (English & Hindi) Indian soil classification advisories & crop guides."""

from __future__ import annotations

from typing import Any, Dict, List

SOIL_ADVISORIES: Dict[str, Dict[str, Dict[str, Any]]] = {
    "alluvial": {
        "en": {
            "display_name": "Alluvial Soil",
            "summary": "Fertile river-deposited soil rich in potash and lime, ideal for intensive farming.",
            "recommended_crops": "Wheat, Rice (Paddy), Sugarcane, Maize, Pulses, and Vegetables.",
            "actions": [
                "Supplement nitrogen with urea or vermicompost as alluvial soil can be low in nitrogen.",
                "Maintain regular irrigation schedules and avoid over-watering in low-lying fields.",
            ],
            "prevention": [
                "Practice crop rotation with legumes (pulses) to restore soil nitrogen naturally.",
                "Add organic farmyard manure (FYM) every season to keep soil structure loose.",
            ],
        },
        "hi": {
            "display_name": "जलोढ़ मिट्टी (Alluvial Soil)",
            "summary": "नदियों द्वारा लाई गई अत्यंत उपजाऊ मिट्टी, जिसमें पोटाश और चूना भरपूर होता है।",
            "recommended_crops": "गेहूँ, धान (चावल), गन्ना, मक्का, दालें और सब्ज़ियाँ।",
            "actions": [
                "इस मिट्टी में नाइट्रोजन की कमी हो सकती है, इसलिए केंचुआ खाद (vermicompost) या संतुलित नाइट्रोजन दें।",
                "निचले खेतों में जल-जमाव से बचें और नियमित सिंचाई करें।",
            ],
            "prevention": [
                "नाइट्रोजन बढ़ाने के लिए दलहन (दालों) के साथ फसल चक्र अपनाएं।",
                "हर सीजन गोबर की सड़ी खाद डालकर मिट्टी की उर्वरता बनाए रखें।",
            ],
        },
    },
    "black": {
        "en": {
            "display_name": "Black Soil (Regur / Cotton Soil)",
            "summary": "Clay-rich, moisture-retentive dark soil rich in calcium, magnesium, and iron.",
            "recommended_crops": "Cotton, Soybean, Groundnut, Jowar, Wheat, Gram, and Sunflower.",
            "actions": [
                "Ensure proper drainage channels so heavy clay does not waterlog roots during rain.",
                "Plough at optimal moisture; avoid working the soil when overly wet or rock-hard dry.",
            ],
            "prevention": [
                "Mix organic compost or gypsum if soil becomes too sticky or alkaline.",
                "Use raised-bed planting for crops sensitive to standing water.",
            ],
        },
        "hi": {
            "display_name": "काली मिट्टी / रेगुर मिट्टी (Black Soil)",
            "summary": "नमी सोखने की अद्भुत क्षमता वाली गहरी चिकनी मिट्टी, जो कैल्शियम और आयरन से भरपूर होती है।",
            "recommended_crops": "कपास, सोयाबीन, मूंगफली, ज्वार, गेहूँ, चना और सूरजमुखी।",
            "actions": [
                "बारिश में जल-निकासी (drainage) की अच्छी नालियां बनाएं ताकि जड़ें न सड़ें।",
                "ज़्यादा गीली या बहुत सूखी अवस्था में जुताई न करें; सही नमी पर ही खेत तैयार करें।",
            ],
            "prevention": [
                "मिट्टी को भुरभुरा रखने के लिए गोबर की खाद या जरूरत पर जिप्सम मिलाएं।",
                "पानी से संवेदनशील फसलों के लिए मेड़ (raised-bed) बनाकर बुवाई करें।",
            ],
        },
    },
    "red": {
        "en": {
            "display_name": "Red Soil",
            "summary": "Iron-rich porous soil with good drainage, typically low in nitrogen, phosphorus, and humus.",
            "recommended_crops": "Millets (Ragi/Bajra), Groundnut, Potato, Pulses, Tobacco, and Maize.",
            "actions": [
                "Enrich soil with organic compost and bio-fertilizers to boost water retention.",
                "Apply phosphorus and nitrogen fertilizers in split doses based on soil testing.",
            ],
            "prevention": [
                "Use mulching and drip irrigation to reduce moisture loss in porous red soil.",
                "Grow green manure crops (like dhaincha or sunhemp) before sowing main crops.",
            ],
        },
        "hi": {
            "display_name": "लाल मिट्टी (Red Soil)",
            "summary": "आयरन से भरपूर भुरभुरी मिट्टी जिसमें जल-निकासी अच्छी होती है, पर नाइट्रोजन और ह्यूमस कम होता है।",
            "recommended_crops": "बाजरा, रागी, मूंगफली, आलू, दालें, तंबाकू और मक्का।",
            "actions": [
                "पानी रोकने की क्षमता बढ़ाने के लिए गोबर की खाद और जैविक खाद मिलाएं।",
                "मिट्टी जांच के अनुसार नाइट्रोजन और फॉस्फोरस को किस्तों में दें।",
            ],
            "prevention": [
                "नमी बचाने के लिए मल्चिंग (पुआल बिछाना) और ड्रिप सिंचाई अपनाएं।",
                "मुख्य फसल से पहले हरी खाद (ढैंचा/सनई) उगाकर मिट्टी में मिलाएं।",
            ],
        },
    },
    "laterite": {
        "en": {
            "display_name": "Laterite Soil",
            "summary": "Acidic, iron- and aluminum-rich soil formed in heavy rainfall regions; low in fertility without manure.",
            "recommended_crops": "Tea, Coffee, Cashew, Coconut, Rubber, Tapioca, and Spices.",
            "actions": [
                "Apply agricultural lime (dolomite) to balance soil acidity (low pH).",
                "Add heavy doses of organic manure and potash for better crop yield.",
            ],
            "prevention": [
                "Build contour bunds/terraces on slopes to prevent soil erosion during heavy rain.",
                "Maintain mulch cover around tree bases to protect topsoil nutrients.",
            ],
        },
        "hi": {
            "display_name": "लैटेराइट मिट्टी (Laterite Soil)",
            "summary": "अधिक बारिश वाले क्षेत्रों की अम्लीय (acidic) मिट्टी, जिसमें आयरन और एल्युमिनियम अधिक होता है।",
            "recommended_crops": "चाय, कॉफी, काजू, नारियल, रबर, टैपिओका और मसाले।",
            "actions": [
                "मिट्टी की अम्लता (कम pH) को संतुलित करने के लिए कृषि चूना (lime) मिलाएं।",
                "अच्छी उपज के लिए पर्याप्त जैविक खाद और पोटाश का उपयोग करें।",
            ],
            "prevention": [
                "तेज बारिश में मिट्टी बहने से रोकने के लिए ढलानों पर मेड़बंदी (contour bunding) करें।",
                "पेड़ों के आसपास मल्चिंग करके ऊपरी उपजाऊ परत को बचाएं।",
            ],
        },
    },
    "clay": {
        "en": {
            "display_name": "Clay Soil",
            "summary": "Fine-grained, dense soil that holds water and nutrients tightly but drains slowly.",
            "recommended_crops": "Rice (Paddy), Wheat, Broccoli, Cabbage, and Sugarcane.",
            "actions": [
                "Mix coarse sand and well-rotted compost to improve aeration and drainage.",
                "Avoid heavy tractor traffic on wet clay to prevent soil compaction.",
            ],
            "prevention": [
                "Use raised beds for root vegetables and add organic matter every season.",
                "Ensure field outlets are clear before monsoon.",
            ],
        },
        "hi": {
            "display_name": "चिकनी मिट्टी (Clay Soil)",
            "summary": "बारीक कणों वाली घनी मिट्टी जो पानी और पोषक तत्वों को लंबे समय तक रोककर रखती है।",
            "recommended_crops": "धान (चावल), गेहूँ, गोभी, ब्रोकोली और गन्ना।",
            "actions": [
                "हवा और जल-निकासी सुधारने के लिए मिट्टी में गोबर की सड़ी खाद या थोड़ी रेत मिलाएं।",
                "गीली मिट्टी में भारी मशीन/ट्रैक्टर न चलाएं ताकि मिट्टी सख्त न हो।",
            ],
            "prevention": [
                "जड़ वाली सब्ज़ियों के लिए उठी हुई क्यारियां (raised beds) बनाएं।",
                "मानसून से पहले खेत से अतिरिक्त पानी निकलने का रास्ता साफ रखें।",
            ],
        },
    },
    "sandy": {
        "en": {
            "display_name": "Sandy / Desert (Arid) Soil",
            "summary": "Coarse, fast-draining soil low in organic matter and moisture retention.",
            "recommended_crops": "Bajra (Pearl Millet), Guar, Mustard, Watermelon, Groundnut, and Date Palm.",
            "actions": [
                "Water more frequently in smaller amounts (drip or sprinkler irrigation works best).",
                "Add plenty of organic compost, clay, or pond silt to help hold water and nutrients.",
            ],
            "prevention": [
                "Plant windbreaks and keep crop residue mulch to stop wind erosion.",
                "Split fertilizer applications so nutrients do not wash away quickly.",
            ],
        },
        "hi": {
            "display_name": "बलुई / मरुस्थलीय मिट्टी (Sandy / Desert Soil)",
            "summary": "मोटे कणों वाली रेतीली मिट्टी जिसमें पानी जल्दी नीचे चला जाता है और नमी कम रुकती है।",
            "recommended_crops": "बाजरा, ग्वार, सरसों, तरबूज, मूंगफली और खजूर।",
            "actions": [
                "एक साथ ज़्यादा पानी देने के बजाय कम मात्रा में बार-बार सिंचाई करें (ड्रिप/स्प्रिंकलर बेस्ट है)।",
                "पानी रोकने की क्षमता बढ़ाने के लिए खूब गोबर खाद या तालाब की चिकनी मिट्टी मिलाएं।",
            ],
            "prevention": [
                "तेज हवा से मिट्टी उड़ने से रोकने के लिए खेत के किनारे पेड़ (windbreaks) लगाएं।",
                "खाद को एक साथ न डालकर छोटे-छोटे हिस्सों में दें।",
            ],
        },
    },
    "peaty": {
        "en": {
            "display_name": "Peaty / Marshy Soil",
            "summary": "Dark, heavy, organic-matter-rich soil common in humid, waterlogged areas.",
            "recommended_crops": "Rice (Paddy), Jute, Root Crops, and Acid-Tolerant Vegetables.",
            "actions": [
                "Improve surface drainage and aerate the soil before planting.",
                "Apply lime if the soil is strongly acidic.",
            ],
            "prevention": [
                "Maintain proper drainage channels to prevent prolonged stagnation.",
                "Test soil pH before each cropping cycle.",
            ],
        },
        "hi": {
            "display_name": "पीट / दलदली मिट्टी (Peaty Soil)",
            "summary": "नमी और जल-जमाव वाले क्षेत्रों की गहरे रंग की मिट्टी जिसमें जैविक पदार्थ बहुत अधिक होता है।",
            "recommended_crops": "धान (चावल), जूट और नमी सहने वाली सब्ज़ियाँ।",
            "actions": [
                "बुवाई से पहले अतिरिक्त पानी निकालने और मिट्टी में हवा लगने की व्यवस्था करें।",
                "अधिक अम्लीय होने पर कृषि चूना (lime) का उपयोग करें।",
            ],
            "prevention": [
                "खेत में पानी के निकास की नालियां हमेशा खुली रखें।",
                "हर फसल से पहले मिट्टी के pH की जांच कराएं।",
            ],
        },
    },
    "yellow": {
        "en": {
            "display_name": "Yellow Soil (Hydrated Red/Yellow Soil)",
            "summary": "Hydrated iron-oxide soil with moderate fertility, often found in eastern and southern India.",
            "recommended_crops": "Rice, Maize, Groundnut, Pulses, and Oilseeds.",
            "actions": [
                "Incorporate farmyard manure and green manure to improve nitrogen and humus.",
                "Use balanced NPK fertilizer guided by soil health card testing.",
            ],
            "prevention": [
                "Practice crop rotation with legumes and prevent topsoil runoff.",
                "Maintain mulching during dry intervals.",
            ],
        },
        "hi": {
            "display_name": "पीली मिट्टी (Yellow Soil)",
            "summary": "नमी के कारण पीले रंग की दिखने वाली आयरन-युक्त मिट्टी, जो पूर्वी और दक्षिणी भारत में पाई जाती है।",
            "recommended_crops": "धान, मक्का, मूंगफली, दालें और तिलहन।",
            "actions": [
                "नाइट्रोजन और ह्यूमस बढ़ाने के लिए गोबर खाद और हरी खाद मिलाएं।",
                "मृदा स्वास्थ्य कार्ड (Soil Health Card) के अनुसार संतुलित NPK खाद दें।",
            ],
            "prevention": [
                "दालों के साथ फसल चक्र अपनाएं और ऊपरी मिट्टी को बहने से बचाएं।",
                "सूखे के समय मल्चिंग का उपयोग करें।",
            ],
        },
    },
}


def get_soil_advisory(class_name: str, language: str = "en") -> Dict[str, Any]:
    """Return bilingual Indian soil advisory and crop recommendations."""
    lang = "hi" if language == "hi" else "en"
    normalized = class_name.lower().replace("_", " ").replace("-", " ")

    matched_key = None
    for key in SOIL_ADVISORIES:
        if key in normalized:
            matched_key = key
            break
    if matched_key is None and ("desert" in normalized or "arid" in normalized):
        matched_key = "sandy"
    elif matched_key is None and ("regur" in normalized or "cinder" in normalized):
        matched_key = "black"
    elif matched_key is None and "loam" in normalized:
        matched_key = "alluvial"

    if matched_key is not None:
        entry = SOIL_ADVISORIES[matched_key][lang]
        return {
            "display_name": entry["display_name"],
            "is_healthy": True,
            "summary": entry["summary"],
            "why_it_happened": f"Best Crops: {entry['recommended_crops']}"
            if lang == "en"
            else f"उपयुक्त फसलें: {entry['recommended_crops']}",
            "recommended_crops": entry["recommended_crops"],
            "actions": list(entry["actions"]),
            "prevention": list(entry["prevention"]),
            "language": lang,
            "source": "verified_soil_kb",
        }

    readable = class_name.replace("_", " ").title()
    if lang == "hi":
        return {
            "display_name": readable,
            "is_healthy": True,
            "summary": "मिट्टी के प्रकार की पहचान पूरी हो गई है।",
            "why_it_happened": "उपयुक्त फसलें: स्थानीय मौसम और सिंचाई के अनुसार गेहूँ, दालें या सब्ज़ियाँ।",
            "recommended_crops": "स्थानीय मौसम के अनुसार फसलें",
            "actions": ["नजदीकी कृषि केंद्र से मिट्टी का pH और NPK परीक्षण कराएं।"],
            "prevention": ["हर सीजन जैविक खाद मिलाएं और फसल चक्र अपनाएं।"],
            "language": lang,
            "source": "verified_soil_kb",
        }
    return {
        "display_name": readable,
        "is_healthy": True,
        "summary": "Soil type classification completed.",
        "why_it_happened": "Best Crops: Select local crops suited to your seasonal rainfall and irrigation.",
        "recommended_crops": "Locally suited seasonal crops",
        "actions": ["Test soil pH and NPK at your nearest Soil Testing Lab for exact fertilizer doses."],
        "prevention": ["Add organic compost every season and practice crop rotation."],
        "language": lang,
        "source": "verified_soil_kb",
    }
