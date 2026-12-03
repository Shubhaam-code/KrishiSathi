"""Bilingual (English & Hindi) farmer-friendly disease advisories for all 15 classes."""

from __future__ import annotations

from typing import Any, Dict, List

DISEASE_ADVISORIES: Dict[str, Dict[str, Dict[str, Any]]] = {
    "Pepper__bell___Bacterial_spot": {
        "en": {
            "display_name": "Bell Pepper — Bacterial Spot",
            "summary": "Small water-soaked spots are appearing on leaves and fruits due to bacterial infection.",
            "actions": [
                "Remove and destroy heavily infected leaves away from the field.",
                "Avoid overhead watering; irrigate only near the roots.",
                "Consult a local agri-expert for a copper-based bactericide spray.",
            ],
        },
        "hi": {
            "display_name": "शिमला मिर्च — पत्ती धब्बा रोग (Bacterial Spot)",
            "summary": "पत्तियों और फल पर पानी जैसे छोटे धब्बे पड़ रहे हैं। यह बैक्टीरिया से फैलने वाली बीमारी है।",
            "actions": [
                "खराब पत्तियों को तुरंत तोड़कर खेत से बाहर नष्ट कर दें।",
                "पत्तियों पर ऊपर से पानी न डालें; केवल जड़ों के पास सिंचाई करें।",
                "कृषि केंद्र की सलाह से कॉपर-आधारित दवा (Copper Oxychloride) का छिड़काव करें।",
            ],
        },
    },
    "Pepper__bell___healthy": {
        "en": {
            "display_name": "Bell Pepper — Healthy",
            "summary": "Your bell pepper leaf looks completely healthy with no visible disease symptoms.",
            "actions": [
                "Continue regular balanced watering and nutrient management.",
                "Inspect leaf undersides weekly for early signs of pests or spots.",
            ],
        },
        "hi": {
            "display_name": "शिमला मिर्च — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपकी शिमला मिर्च की पत्ती बिल्कुल स्वस्थ है और कोई बीमारी नहीं दिख रही है।",
            "actions": [
                "नियमित समय पर हल्का पानी और संतुलित खाद देते रहें।",
                "हफ्ते में एक बार पत्तियों के नीचे कीड़े या धब्बे चेक करते रहें।",
            ],
        },
    },
    "Potato___Early_blight": {
        "en": {
            "display_name": "Potato — Early Blight",
            "summary": "Older leaves show concentric brown ring-like spots caused by a fungal infection.",
            "actions": [
                "Prune and dispose of severely affected lower leaves.",
                "Avoid sprinkler irrigation so moisture does not spread fungal spores.",
                "Consult an agri-advisor for Mancozeb or Chlorothalonil fungicide spray.",
            ],
        },
        "hi": {
            "display_name": "आलू — अगेती झुलसा (Early Blight)",
            "summary": "पुरानी पत्तियों पर गोल भूरे (ring जैसे) धब्बे बन रहे हैं। यह एक फफूंद (fungal) बीमारी है।",
            "actions": [
                "ज़्यादा खराब पत्तियों को तोड़कर खेत से दूर हटा दें।",
                "ऊपर से पानी देने (sprinkler) से बचें ताकि नमी से फफूंद न फैले।",
                "कृषि विशेषज्ञ की सलाह से Mancozeb या Chlorothalonil दवा का छिड़काव करें।",
            ],
        },
    },
    "Potato___Late_blight": {
        "en": {
            "display_name": "Potato — Late Blight",
            "summary": "Dark water-soaked lesions are spreading rapidly along leaf edges; this requires urgent action.",
            "actions": [
                "Isolate or remove infected plants immediately to protect the rest of the crop.",
                "Stop overhead watering and ensure proper field drainage.",
                "Contact an agri-officer promptly for Metalaxyl + Mancozeb treatment.",
            ],
        },
        "hi": {
            "display_name": "आलू — पछेती झुलसा (Late Blight)",
            "summary": "पत्तियों के किनारों पर काले-भूरे गीले धब्बे दिख रहे हैं। यह तेजी से फैलने वाली खतरनाक बीमारी है।",
            "actions": [
                "बीमार पौधों को तुरंत अलग करें ताकि बाकी खेत में न फैले।",
                "खेत में पानी जमा न होने दें और सिंचाई कम कर दें।",
                "तुरंत कृषि अधिकारी से मिलकर Metalaxyl + Mancozeb दवा का छिड़काव कराएं।",
            ],
        },
    },
    "Potato___healthy": {
        "en": {
            "display_name": "Potato — Healthy",
            "summary": "Your potato leaf is healthy and free of blight or spot symptoms.",
            "actions": [
                "Maintain moderate soil moisture without waterlogging.",
                "Monitor leaves closely during cool, humid weather.",
            ],
        },
        "hi": {
            "display_name": "आलू — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपके आलू की पत्ती बिल्कुल स्वस्थ और हरी-भरी है।",
            "actions": [
                "मिट्टी में जरूरत भर नमी बनाए रखें, ज़्यादा पानी न भरें।",
                "ठंड और नमी वाले मौसम में पत्तियों की नियमित जांच करते रहें।",
            ],
        },
    },
    "Tomato_Bacterial_spot": {
        "en": {
            "display_name": "Tomato — Bacterial Spot",
            "summary": "Small dark spots are forming on leaves, which can cause yellowing and leaf drop.",
            "actions": [
                "Remove infected leaves and burn or bury them away from the crop.",
                "Avoid touching or working with wet plants to prevent spreading bacteria.",
                "Use a copper-based spray after consulting your local agri-center.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — जीवाणु धब्बा रोग (Bacterial Spot)",
            "summary": "पत्तियों पर छोटे काले धब्बे पड़ रहे हैं जो बाद में पत्ती को पीला कर गिरा देते हैं।",
            "actions": [
                "प्रभावित पत्तियों को तोड़कर जला दें या मिट्टी में दबा दें।",
                "गीले पौधों को छूने या उनके बीच काम करने से बचें (इससे बैक्टीरिया फैलता है)।",
                "कृषि केंद्र की सलाह से कॉपर फफूंदनाशी (Copper spray) का उपयोग करें।",
            ],
        },
    },
    "Tomato_Early_blight": {
        "en": {
            "display_name": "Tomato — Early Blight",
            "summary": "Lower leaves show circular brown spots surrounded by yellow halos.",
            "actions": [
                "Trim infected lower leaves to improve airflow around the plant.",
                "Water only at the base of the plant to keep foliage dry.",
                "Apply recommended fungicide (e.g., Mancozeb) as advised by an expert.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — अगेती झुलसा (Early Blight)",
            "summary": "नीचे की पत्तियों पर गोल भूरे धब्बे और उनके चारों तरफ पीला घेरा दिख रहा है।",
            "actions": [
                "नीचे की बीमार पत्तियों को काटकर हटा दें ताकि हवा अच्छी तरह पास हो।",
                "पौधों की जड़ों के पास ही पानी दें, पत्तियों को गीला न करें।",
                "सलाह के अनुसार Mancozeb या Azoxystrobin दवा का छिड़काव करें।",
            ],
        },
    },
    "Tomato_Late_blight": {
        "en": {
            "display_name": "Tomato — Late Blight",
            "summary": "Fast-spreading dark blotches with pale fungal growth are visible on leaves.",
            "actions": [
                "Remove and destroy affected leaves and fruits immediately.",
                "Avoid evening or overhead watering in cool, damp weather.",
                "Consult an agri-specialist immediately for systemic fungicide spray.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पछेती झुलसा (Late Blight)",
            "summary": "पत्तियों पर तेजी से फैलने वाले काले-भूरे धब्बे और सफेद फफूंद परत दिख रही है।",
            "actions": [
                "बीमार पत्तियों और फलों को तुरंत खेत से बाहर निकालकर नष्ट करें।",
                "ठंड और नमी वाले मौसम में ऊपर से सिंचाई बिल्कुल बंद करें।",
                "तुरंत कृषि अधिकारी की सलाह से सिस्टमिक फफूंदनाशी का छिड़काव करें।",
            ],
        },
    },
    "Tomato_Leaf_Mold": {
        "en": {
            "display_name": "Tomato — Leaf Mold",
            "summary": "Yellowish patches on top and olive-brown mold underneath indicate high humidity stress.",
            "actions": [
                "Prune dense foliage to increase sunlight and air circulation.",
                "Water in the morning so leaves dry before nightfall.",
                "Ask a local agri-advisor for a suitable fungicide if spread continues.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पत्ती फफूंदी (Leaf Mold)",
            "summary": "पत्ती के ऊपर पीले धब्बे और नीचे भूरे-हरे रंग की फफूंदी दिख रही है।",
            "actions": [
                "पौधों के बीच हवा और धूप आने के लिए ज़्यादा घनी पत्तियों की छंटाई करें।",
                "सुबह के समय पानी दें ताकि शाम तक पत्तियां सूख जाएं।",
                "ज़रूरत पड़ने पर कृषि सलाह से सुरक्षित फफूंदनाशी छिड़कें।",
            ],
        },
    },
    "Tomato_Septoria_leaf_spot": {
        "en": {
            "display_name": "Tomato — Septoria Leaf Spot",
            "summary": "Numerous small circular spots with gray centers and dark borders are on the leaves.",
            "actions": [
                "Remove lower infected leaves and keep the field free of plant debris.",
                "Apply straw/dry mulch around plants to stop soil splash onto leaves.",
                "Consult an agri-center for Chlorothalonil or copper spray.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — सेप्टोरिया पत्ती धब्बा (Septoria Leaf Spot)",
            "summary": "पत्तियों पर बहुत सारे छोटे गोल धब्बे (बीच में हल्का स्लेटी और किनारे भूरे) दिख रहे हैं।",
            "actions": [
                "नीचे की संक्रमित पत्तियों को तोड़कर हटा दें और खेत साफ रखें।",
                "मिट्टी से पानी के छींटे पत्तियों पर न पड़ें, इसके लिए पलवार (mulching) करें।",
                "कृषि केंद्र की सलाह से Chlorothalonil या कॉपर स्प्रे करें।",
            ],
        },
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "en": {
            "display_name": "Tomato — Spider Mites",
            "summary": "Tiny mites on leaf undersides are sucking plant sap, causing yellow speckling.",
            "actions": [
                "Spray clean water under the leaves to wash off mites and webbing.",
                "Apply Neem oil spray as a safe and effective first control step.",
                "For severe infestation, consult an agri-expert for an approved miticide.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — लाल मकड़ी कीड़ा (Spider Mites)",
            "summary": "पत्ती के नीचे छोटे मकड़ी जैसे कीड़े पत्ती का रस चूस रहे हैं, जिससे पत्तियां पीली पड़ रही हैं।",
            "actions": [
                "पत्तियों के नीचे साफ पानी का हल्का स्प्रे करके जाले और कीड़े हटाएं।",
                "नीम के तेल (Neem oil) का छिड़काव करें — यह सुरक्षित और असरदार है।",
                "ज़्यादा बढ़ने पर कृषि सलाह से उचित माइटिसाइड (miticide) का उपयोग करें।",
            ],
        },
    },
    "Tomato__Target_Spot": {
        "en": {
            "display_name": "Tomato — Target Spot",
            "summary": "Target-like concentric brown spots are appearing on the leaves.",
            "actions": [
                "Remove infected leaves and clear fallen plant waste from the field.",
                "Keep spacing open for good airflow and avoid prolonged leaf wetness.",
                "Consult an agri-expert for an appropriate fungicide spray.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — टारगेट स्पॉट (Target Spot)",
            "summary": "पत्तियों पर निशाने (target) जैसे गोल भूरे धब्बे पड़ रहे हैं।",
            "actions": [
                "संक्रमित पत्तियों को हटा दें और खेत में कचरा न रहने दें।",
                "पौधों को ज़्यादा गीला होने से बचाएं और हवा का रास्ता खुला रखें।",
                "कृषि विशेषज्ञ की सलाह से उपयुक्त फफूंदनाशी का छिड़काव करें।",
            ],
        },
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "en": {
            "display_name": "Tomato — Yellow Leaf Curl Virus",
            "summary": "Leaves are curling upward and turning yellow; this virus is spread by whiteflies.",
            "actions": [
                "Uproot and destroy infected plants immediately to stop whitefly transmission.",
                "Install Yellow Sticky Traps in the field to catch whiteflies.",
                "Control whiteflies using Neem oil or agri-recommended Imidacloprid.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पत्ती मुड़ना रोग (Yellow Leaf Curl Virus)",
            "summary": "पत्तियां ऊपर की तरफ मुड़ रही हैं और पीली पड़ रही हैं। यह वायरस सफेद मक्खी (whitefly) से फैलता है।",
            "actions": [
                "वायरस वाले पौधों को तुरंत उखाड़कर नष्ट करें ताकि सफेद मक्खी दूसरे पौधों तक न फैलाए।",
                "सफेद मक्खी पकड़ने के लिए खेत में पीले चिपचिपे जाल (Yellow Sticky Traps) लगाएं।",
                "सफेद मक्खी रोकने के लिए नीम तेल या कृषि सलाह से Imidacloprid का छिड़काव करें।",
            ],
        },
    },
    "Tomato__Tomato_mosaic_virus": {
        "en": {
            "display_name": "Tomato — Mosaic Virus",
            "summary": "Leaves show light and dark green mottled patches with slight curling.",
            "actions": [
                "Isolate infected plants and wash hands/tools with soap after handling them.",
                "Remove weeds around the field that can harbor the virus.",
                "Keep the crop clean and use Neem oil to discourage sap-sucking pests.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — मोज़ेक वायरस (चिकना/चितकबरा रोग)",
            "summary": "पत्तियों पर हल्के और गहरे हरे रंग के चितकबरे धब्बे और सिकुड़न दिख रही है।",
            "actions": [
                "संक्रमित पौधों को अलग करें; इन्हें छूने के बाद हाथ और औजार साबुन से धोएं।",
                "खेत के आस-पास की घास और खरपतवार साफ रखें।",
                "कीड़े रोकने के लिए नीम तेल और खेत की साफ-सफाई पर ध्यान दें।",
            ],
        },
    },
    "Tomato_healthy": {
        "en": {
            "display_name": "Tomato — Healthy",
            "summary": "Your tomato leaf is healthy with no signs of disease or pest damage.",
            "actions": [
                "Maintain regular irrigation and balanced fertilization.",
                "Check leaves and fruits weekly for early detection of any issues.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपके टमाटर की पत्ती बिल्कुल स्वस्थ है और किसी बीमारी के लक्षण नहीं हैं।",
            "actions": [
                "नियमित सिंचाई और संतुलित खाद जारी रखें।",
                "हफ्ते में एक बार पत्तियों और फलों की जांच करते रहें।",
            ],
        },
    },
}


def get_disease_advisory(
    class_name: str, language: str = "en"
) -> Dict[str, Any]:
    """Return farmer-friendly disease summary and action steps in ``en`` or ``hi``."""
    lang = "hi" if language == "hi" else "en"
    is_healthy = "healthy" in class_name.lower()

    if class_name in DISEASE_ADVISORIES:
        entry = DISEASE_ADVISORIES[class_name][lang]
        return {
            "display_name": entry["display_name"],
            "is_healthy": is_healthy,
            "summary": entry["summary"],
            "actions": list(entry["actions"]),
            "language": lang,
            "source": "verified_kb",
        }

    readable = class_name.replace("___", " — ").replace("__", " — ").replace("_", " ")
    if lang == "hi":
        summary = "पत्ती की जांच पूरी हो गई है।"
        actions: List[str] = (
            ["नियमित सिंचाई और पौधों की देखभाल जारी रखें।"]
            if is_healthy
            else [
                "प्रभावित पत्तियों को अलग करें और ऊपर से पानी देने से बचें।",
                "सही उपचार के लिए नजदीकी कृषि केंद्र से सलाह लें।",
            ]
        )
    else:
        summary = "Leaf inspection completed."
        actions = (
            ["Continue regular watering and routine crop monitoring."]
            if is_healthy
            else [
                "Isolate affected leaves and avoid overhead watering.",
                "Consult your local agricultural advisory center for treatment.",
            ]
        )

    return {
        "display_name": readable,
        "is_healthy": is_healthy,
        "summary": summary,
        "actions": actions,
        "language": lang,
        "source": "verified_kb",
    }
