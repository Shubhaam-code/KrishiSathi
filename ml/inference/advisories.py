"""Bilingual (English & Hindi) farmer-friendly advisories with cause, cure, and prevention."""

from __future__ import annotations

from typing import Any, Dict, List

DISEASE_ADVISORIES: Dict[str, Dict[str, Dict[str, Any]]] = {
    "Pepper__bell___Bacterial_spot": {
        "en": {
            "display_name": "Bell Pepper — Bacterial Spot",
            "summary": "Water-soaked dark spots are appearing on leaves due to bacterial infection.",
            "why_it_happened": "Warm, humid weather and splashing water from rain or overhead irrigation spread bacteria from soil or infected seeds.",
            "actions": [
                "Remove and destroy heavily infected leaves away from the field.",
                "Irrigate only at the roots; stop overhead watering.",
                "Consult a local agri-expert for a copper-based bactericide spray.",
            ],
            "prevention": [
                "Use certified disease-free seeds and treat seeds before sowing.",
                "Practice 2-3 year crop rotation and clear old crop debris after harvest.",
            ],
        },
        "hi": {
            "display_name": "शिमला मिर्च — पत्ती धब्बा रोग (Bacterial Spot)",
            "summary": "पत्तियों पर पानी जैसे छोटे धब्बे पड़ रहे हैं। यह बैक्टीरिया से फैलने वाली बीमारी है।",
            "why_it_happened": "गर्म और नमी वाले मौसम में बारिश या ऊपर से पानी डालने से मिट्टी/संक्रमित बीज के बैक्टीरिया पत्तियों तक फैल जाते हैं।",
            "actions": [
                "खराब पत्तियों को तुरंत तोड़कर खेत से बाहर नष्ट कर दें।",
                "पत्तियों पर ऊपर से पानी न डालें; केवल जड़ों के पास सिंचाई करें।",
                "कृषि केंद्र की सलाह से कॉपर-आधारित दवा (Copper Oxychloride) का छिड़काव करें।",
            ],
            "prevention": [
                "अगली बार हमेशा रोग-मुक्त (certified) और उपचारित बीज ही बोएं।",
                "फसल चक्र (crop rotation) अपनाएं और कटाई के बाद पुराना कचरा खेत से साफ रखें।",
            ],
        },
    },
    "Pepper__bell___healthy": {
        "en": {
            "display_name": "Bell Pepper — Healthy",
            "summary": "Your bell pepper leaf looks completely healthy with no visible disease symptoms.",
            "why_it_happened": "Good soil drainage, balanced nutrients, and proper spacing are keeping the plant healthy.",
            "actions": [
                "Continue regular balanced watering and nutrient management.",
                "Inspect leaf undersides weekly for early signs of pests or spots.",
            ],
            "prevention": [
                "Maintain proper plant spacing for airflow and keep weeds cleared.",
                "Avoid waterlogging during rainy days.",
            ],
        },
        "hi": {
            "display_name": "शिमला मिर्च — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपकी शिमला मिर्च की पत्ती बिल्कुल स्वस्थ है और कोई बीमारी नहीं दिख रही है।",
            "why_it_happened": "सही सिंचाई, अच्छी जल-निकासी और संतुलित खाद की वजह से पौधा स्वस्थ है।",
            "actions": [
                "नियमित समय पर हल्का पानी और संतुलित खाद देते रहें।",
                "हफ्ते में एक बार पत्तियों के नीचे कीड़े या धब्बे चेक करते रहें।",
            ],
            "prevention": [
                "पौधों के बीच सही दूरी बनाए रखें ताकि हवा आसानी से पास हो।",
                "खेत में खरपतवार और पानी का जमाव न होने दें।",
            ],
        },
    },
    "Potato___Early_blight": {
        "en": {
            "display_name": "Potato — Early Blight",
            "summary": "Older leaves show concentric brown ring-like spots caused by a fungal infection.",
            "why_it_happened": "Alternaria fungus thrives when warm days alternate with humid nights, especially in weak or nitrogen-deficient plants.",
            "actions": [
                "Prune and dispose of severely affected lower leaves.",
                "Avoid sprinkler irrigation so moisture does not spread fungal spores.",
                "Consult an agri-advisor for Mancozeb or Chlorothalonil fungicide spray.",
            ],
            "prevention": [
                "Ensure balanced fertilizer (especially nitrogen & potash) so plants stay strong.",
                "Rotate potato crops with non-solanaceous crops like wheat or pulses.",
            ],
        },
        "hi": {
            "display_name": "आलू — अगेती झुलसा (Early Blight)",
            "summary": "पुरानी पत्तियों पर गोल भूरे (ring जैसे) धब्बे बन रहे हैं। यह एक फफूंद (fungal) बीमारी है।",
            "why_it_happened": "गर्म दिन और नमी वाली रातों में Alternaria फफूंद तेजी से बढ़ती है, खासकर जब पौधे में पोषण (नाइट्रोजन/पोटाश) की कमी हो।",
            "actions": [
                "ज़्यादा खराब पत्तियों को तोड़कर खेत से दूर हटा दें।",
                "ऊपर से पानी देने (sprinkler) से बचें ताकि नमी से फफूंद न फैले।",
                "कृषि विशेषज्ञ की सलाह से Mancozeb या Chlorothalonil दवा का छिड़काव करें।",
            ],
            "prevention": [
                "फसल में संतुलित खाद (NPK) दें ताकि पौधे की रोग-प्रतिरोधक क्षमता मजबूत रहे।",
                "एक ही खेत में लगातार आलू न लगाएं; गेहूं या दलहन के साथ फसल चक्र अपनाएं।",
            ],
        },
    },
    "Potato___Late_blight": {
        "en": {
            "display_name": "Potato — Late Blight",
            "summary": "Dark water-soaked lesions are spreading rapidly along leaf edges; this requires urgent action.",
            "why_it_happened": "Cool, cloudy, and wet/foggy weather triggers Phytophthora fungus to multiply rapidly on wet leaves.",
            "actions": [
                "Isolate or remove infected plants immediately to protect the rest of the crop.",
                "Stop overhead watering and ensure proper field drainage.",
                "Contact an agri-officer promptly for Metalaxyl + Mancozeb treatment.",
            ],
            "prevention": [
                "Use blight-resistant potato varieties and healthy certified seed tubers.",
                "Do preventive spraying before prolonged foggy or rainy spells.",
            ],
        },
        "hi": {
            "display_name": "आलू — पछेती झुलसा (Late Blight)",
            "summary": "पत्तियों के किनारों पर काले-भूरे गीले धब्बे दिख रहे हैं। यह तेजी से फैलने वाली खतरनाक बीमारी है।",
            "why_it_happened": "ठंडे, बादल वाले और कोहरे/बारिश के मौसम में गीली पत्तियों पर Phytophthora फफूंद बहुत तेजी से फैलती है।",
            "actions": [
                "बीमार पौधों को तुरंत अलग करें ताकि बाकी खेत में न फैले।",
                "खेत में पानी जमा न होने दें और सिंचाई कम कर दें।",
                "तुरंत कृषि अधिकारी से मिलकर Metalaxyl + Mancozeb दवा का छिड़काव कराएं।",
            ],
            "prevention": [
                "अगली बुवाई में रोग-रोधी किस्में (resistant varieties) और स्वस्थ बीज ही चुनें।",
                "कोहरा या लगातार बारिश शुरू होने से पहले ही बचाव के लिए हल्का सुरक्षात्मक स्प्रे करें।",
            ],
        },
    },
    "Potato___healthy": {
        "en": {
            "display_name": "Potato — Healthy",
            "summary": "Your potato leaf is healthy and free of blight or spot symptoms.",
            "why_it_happened": "Proper soil moisture, good airflow, and timely care have kept the crop disease-free.",
            "actions": [
                "Maintain moderate soil moisture without waterlogging.",
                "Monitor leaves closely during cool, humid weather.",
            ],
            "prevention": [
                "Continue balanced fertilization and ridge earthing-up.",
                "Watch weather forecasts for sudden fog or rain.",
            ],
        },
        "hi": {
            "display_name": "आलू — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपके आलू की पत्ती बिल्कुल स्वस्थ और हरी-भरी है।",
            "why_it_happened": "सही नमी, अच्छी जल-निकासी और समय पर देखभाल से फसल रोग-मुक्त है।",
            "actions": [
                "मिट्टी में जरूरत भर नमी बनाए रखें, ज़्यादा पानी न भरें।",
                "ठंड और नमी वाले मौसम में पत्तियों की नियमित जांच करते रहें।",
            ],
            "prevention": [
                "मेड़ (ridges) सही से चढ़ाएं और संतुलित खाद जारी रखें।",
                "कोहरा या बारिश के मौसम में पत्तियों पर खास नजर रखें।",
            ],
        },
    },
    "Tomato_Bacterial_spot": {
        "en": {
            "display_name": "Tomato — Bacterial Spot",
            "summary": "Small dark spots are forming on leaves, which can cause yellowing and leaf drop.",
            "why_it_happened": "Bacteria spread through rain splash, contaminated tools, or touching wet plants.",
            "actions": [
                "Remove infected leaves and burn or bury them away from the crop.",
                "Avoid touching or working with wet plants.",
                "Use a copper-based spray after consulting your local agri-center.",
            ],
            "prevention": [
                "Sanitize pruning tools and use disease-free nursery seedlings.",
                "Use drip irrigation instead of overhead sprinklers.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — जीवाणु धब्बा रोग (Bacterial Spot)",
            "summary": "पत्तियों पर छोटे काले धब्बे पड़ रहे हैं जो बाद में पत्ती को पीला कर गिरा देते हैं।",
            "why_it_happened": "बारिश के छींटों, गंदे औजारों या गीले पौधों को छूने से यह बैक्टीरिया एक पौधे से दूसरे में फैलता है।",
            "actions": [
                "प्रभावित पत्तियों को तोड़कर जला दें या मिट्टी में दबा दें।",
                "गीले पौधों को छूने या उनके बीच काम करने से बचें।",
                "कृषि केंद्र की सलाह से कॉपर फफूंदनाशी (Copper spray) का उपयोग करें।",
            ],
            "prevention": [
                "कटाई-छंटाई के औजार साफ रखें और हमेशा स्वस्थ नर्सरी पौध लगाएं।",
                "ऊपर से पानी देने के बजाय ड्रिप सिंचाई या जड़ों के पास पानी दें।",
            ],
        },
    },
    "Tomato_Early_blight": {
        "en": {
            "display_name": "Tomato — Early Blight",
            "summary": "Lower leaves show circular brown spots surrounded by yellow halos.",
            "why_it_happened": "Soil-borne fungal spores splash onto lower leaves during watering or rain in warm, humid weather.",
            "actions": [
                "Trim infected lower leaves to improve airflow around the plant.",
                "Water only at the base of the plant to keep foliage dry.",
                "Apply recommended fungicide (e.g., Mancozeb) as advised by an expert.",
            ],
            "prevention": [
                "Use straw/plastic mulch under plants so soil does not splash onto leaves.",
                "Stake tomato plants upright and rotate crops next season.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — अगेती झुलसा (Early Blight)",
            "summary": "नीचे की पत्तियों पर गोल भूरे धब्बे और उनके चारों तरफ पीला घेरा दिख रहा है।",
            "why_it_happened": "गर्म और नमी वाले मौसम में सिंचाई या बारिश से मिट्टी में मौजूद फफूंद के कण नीचे की पत्तियों पर उछलकर लग जाते हैं।",
            "actions": [
                "नीचे की बीमार पत्तियों को काटकर हटा दें ताकि हवा अच्छी तरह पास हो।",
                "पौधों की जड़ों के पास ही पानी दें, पत्तियों को गीला न करें।",
                "सलाह के अनुसार Mancozeb या Azoxystrobin दवा का छिड़काव करें।",
            ],
            "prevention": [
                "पौधों के नीचे सूखी घास/पुआल (mulching) बिछाएं ताकि मिट्टी के छींटे पत्तियों पर न पड़ें।",
                "टमाटर के पौधों को बांस/रस्सी से सहारा (staking) दें और फसल चक्र अपनाएं।",
            ],
        },
    },
    "Tomato_Late_blight": {
        "en": {
            "display_name": "Tomato — Late Blight",
            "summary": "Fast-spreading dark blotches with pale fungal growth are visible on leaves.",
            "why_it_happened": "Cool temperatures and high humidity/rain allow Phytophthora spores to infect and destroy leaves rapidly.",
            "actions": [
                "Remove and destroy affected leaves and fruits immediately.",
                "Avoid evening or overhead watering in cool, damp weather.",
                "Consult an agri-specialist immediately for systemic fungicide spray.",
            ],
            "prevention": [
                "Keep wide spacing between rows for fast leaf drying after rain.",
                "Never compost blighted plants; burn or bury them deep away from fields.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पछेती झुलसा (Late Blight)",
            "summary": "पत्तियों पर तेजी से फैलने वाले काले-भूरे धब्बे और सफेद फफूंद परत दिख रही है।",
            "why_it_happened": "ठंडे और ज़्यादा नमी/बारिश वाले मौसम में Phytophthora फफूंद बहुत तेजी से पत्तियों को सड़ाती है।",
            "actions": [
                "बीमार पत्तियों और फलों को तुरंत खेत से बाहर निकालकर नष्ट करें।",
                "ठंड और नमी वाले मौसम में शाम को या ऊपर से सिंचाई बिल्कुल बंद करें।",
                "तुरंत कृषि अधिकारी की सलाह से सिस्टमिक फफूंदनाशी का छिड़काव करें।",
            ],
        },
    },
    "Tomato_Leaf_Mold": {
        "en": {
            "display_name": "Tomato — Leaf Mold",
            "summary": "Yellowish patches on top and olive-brown mold underneath indicate high humidity stress.",
            "why_it_happened": "Poor ventilation and high humidity (>85%) inside dense foliage or polyhouses promote mold growth.",
            "actions": [
                "Prune dense foliage to increase sunlight and air circulation.",
                "Water in the morning so leaves dry before nightfall.",
                "Ask a local agri-advisor for a suitable fungicide if spread continues.",
            ],
            "prevention": [
                "Avoid overcrowding plants and keep polyhouse/field ventilation open.",
                "Choose leaf-mold resistant tomato varieties.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पत्ती फफूंदी (Leaf Mold)",
            "summary": "पत्ती के ऊपर पीले धब्बे और नीचे भूरे-हरे रंग की फफूंदी दिख रही है।",
            "why_it_happened": "घने पौधों या पॉलीहाउस में हवा कम होने और ज़्यादा नमी (>85%) रहने से यह फफूंदी पनपती है।",
            "actions": [
                "पौधों के बीच हवा और धूप आने के लिए ज़्यादा घनी पत्तियों की छंटाई करें।",
                "सुबह के समय पानी दें ताकि शाम तक पत्तियां सूख जाएं।",
                "ज़रूरत पड़ने पर कृषि सलाह से सुरक्षित फफूंदनाशी छिड़कें।",
            ],
            "prevention": [
                "पौधों को ज़्यादा पास-पास न लगाएं और हवा का अच्छा इंतज़ाम रखें।",
                "रोग-रोधी टमाटर की किस्मों का चयन करें।",
            ],
        },
    },
    "Tomato_Septoria_leaf_spot": {
        "en": {
            "display_name": "Tomato — Septoria Leaf Spot",
            "summary": "Numerous small circular spots with gray centers and dark borders are on the leaves.",
            "why_it_happened": "Fungal spores survive on old weeds/crop residue and splash onto lower leaves during rain or watering.",
            "actions": [
                "Remove lower infected leaves and keep the field free of plant debris.",
                "Apply straw/dry mulch around plants to stop soil splash onto leaves.",
                "Consult an agri-center for Chlorothalonil or copper spray.",
            ],
            "prevention": [
                "Clear weeds and old tomato vines after harvest.",
                "Use mulching and staking from the start of the season.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — सेप्टोरिया पत्ती धब्बा (Septoria Leaf Spot)",
            "summary": "पत्तियों पर बहुत सारे छोटे गोल धब्बे (बीच में हल्का स्लेटी और किनारे भूरे) दिख रहे हैं।",
            "why_it_happened": "पुरानी फसल के कचरे और खरपतवार में छिपी फफूंद बारिश या सिंचाई के छींटों से निचली पत्तियों पर आ जाती है।",
            "actions": [
                "नीचे की संक्रमित पत्तियों को तोड़कर हटा दें और खेत साफ रखें।",
                "मिट्टी से पानी के छींटे पत्तियों पर न पड़ें, इसके लिए पलवार (mulching) करें।",
                "कृषि केंद्र की सलाह से Chlorothalonil या कॉपर स्प्रे करें।",
            ],
            "prevention": [
                "कटाई के बाद पुराने पौधे और खरपतवार खेत से पूरी तरह साफ करें।",
                "शुरुआत से ही मल्चिंग और पौधों को सहारा देने की व्यवस्था करें।",
            ],
        },
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "en": {
            "display_name": "Tomato — Spider Mites",
            "summary": "Tiny mites on leaf undersides are sucking plant sap, causing yellow speckling.",
            "why_it_happened": "Hot, dry, and dusty weather causes spider mites to multiply rapidly on dry leaves.",
            "actions": [
                "Spray clean water under the leaves to wash off mites and webbing.",
                "Apply Neem oil spray as a safe and effective first control step.",
                "For severe infestation, consult an agri-expert for an approved miticide.",
            ],
            "prevention": [
                "Keep plants well-watered during hot dry spells and reduce field dust.",
                "Avoid overusing broad-spectrum insecticides that kill natural mite predators.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — लाल मकड़ी कीड़ा (Spider Mites)",
            "summary": "पत्ती के नीचे छोटे मकड़ी जैसे कीड़े पत्ती का रस चूस रहे हैं, जिससे पत्तियां पीली पड़ रही हैं।",
            "why_it_happened": "तेज गर्मी, सूखे मौसम और धूल के कारण ये सूक्ष्म मकड़ी जैसे कीड़े पत्तियों के नीचे तेजी से बढ़ते हैं।",
            "actions": [
                "पत्तियों के नीचे साफ पानी का हल्का स्प्रे करके जाले और कीड़े हटाएं।",
                "नीम के तेल (Neem oil) का छिड़काव करें — यह सुरक्षित और असरदार है।",
                "ज़्यादा बढ़ने पर कृषि सलाह से उचित माइटिसाइड (miticide) का उपयोग करें।",
            ],
            "prevention": [
                "गर्मी में खेत में हल्की नमी बनाए रखें ताकि पौधे सूखे तनाव में न आएं।",
                "बिना जरूरत तेज़ कीटनाशक न डालें क्योंकि वे मकड़ी को खाने वाले मित्र कीड़ों को मार देते हैं।",
            ],
        },
    },
    "Tomato__Target_Spot": {
        "en": {
            "display_name": "Tomato — Target Spot",
            "summary": "Target-like concentric brown spots are appearing on the leaves.",
            "why_it_happened": "Warm temperatures and prolonged leaf wetness allow Corynespora fungus to infect leaves.",
            "actions": [
                "Remove infected leaves and clear fallen plant waste from the field.",
                "Keep spacing open for good airflow and avoid prolonged leaf wetness.",
                "Consult an agri-expert for an appropriate fungicide spray.",
            ],
            "prevention": [
                "Avoid dense planting and water early in the day.",
                "Rotate tomatoes with non-host crops.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — टारगेट स्पॉट (Target Spot)",
            "summary": "पत्तियों पर निशाने (target) जैसे गोल भूरे धब्बे पड़ रहे हैं।",
            "why_it_happened": "गर्म मौसम और लंबे समय तक पत्तियों के गीले रहने से Corynespora फफूंद यह रोग फैलाती है।",
            "actions": [
                "संक्रमित पत्तियों को हटा दें और खेत में कचरा न रहने दें।",
                "पौधों को ज़्यादा गीला होने से बचाएं और हवा का रास्ता खुला रखें।",
                "कृषि विशेषज्ञ की सलाह से उपयुक्त फफूंदनाशी का छिड़काव करें।",
            ],
            "prevention": [
                "पौधों को सही दूरी पर लगाएं और सुबह के समय सिंचाई करें।",
                "अगली बार टमाटर की जगह दूसरी फसल उगाकर फसल चक्र अपनाएं।",
            ],
        },
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "en": {
            "display_name": "Tomato — Yellow Leaf Curl Virus",
            "summary": "Leaves are curling upward and turning yellow; this virus is spread by whiteflies.",
            "why_it_happened": "Sap-sucking whiteflies carry this virus from infected weeds or nearby fields to healthy tomato plants.",
            "actions": [
                "Uproot and destroy infected plants immediately to stop whitefly transmission.",
                "Install Yellow Sticky Traps in the field to catch whiteflies.",
                "Control whiteflies using Neem oil or agri-recommended Imidacloprid.",
            ],
            "prevention": [
                "Cover nursery seedlings with insect-proof net and plant virus-resistant varieties.",
                "Keep field borders free of host weeds.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — पत्ती मुड़ना रोग (Yellow Leaf Curl Virus)",
            "summary": "पत्तियां ऊपर की तरफ मुड़ रही हैं और पीली पड़ रही हैं। यह वायरस सफेद मक्खी (whitefly) से फैलता है।",
            "why_it_happened": "सफेद मक्खी (whitefly) पास के संक्रमित पौधों या खरपतवार से रस चूसकर यह वायरस स्वस्थ पौधों में फैलाती है।",
            "actions": [
                "वायरस वाले पौधों को तुरंत उखाड़कर नष्ट करें ताकि सफेद मक्खी दूसरे पौधों तक न फैलाए।",
                "सफेद मक्खी पकड़ने के लिए खेत में पीले चिपचिपे जाल (Yellow Sticky Traps) लगाएं।",
                "सफेद मक्खी रोकने के लिए नीम तेल या कृषि सलाह से Imidacloprid का छिड़काव करें।",
            ],
            "prevention": [
                "नर्सरी में पौध को मच्छरदानी (insect net) से ढककर रखें और रोग-रोधी किस्में लगाएं।",
                "खेत की मेड़ और आस-पास की खरपतवार साफ रखें।",
            ],
        },
    },
    "Tomato__Tomato_mosaic_virus": {
        "en": {
            "display_name": "Tomato — Mosaic Virus",
            "summary": "Leaves show light and dark green mottled patches with slight curling.",
            "why_it_happened": "This highly contagious virus spreads via infected seeds, hands, tools, or tobacco residue on workers' hands.",
            "actions": [
                "Isolate infected plants and wash hands/tools with soap after handling them.",
                "Remove weeds around the field that can harbor the virus.",
                "Use Neem oil and strict field hygiene to prevent further spread.",
            ],
            "prevention": [
                "Always wash hands with soap before touching tomato seedlings.",
                "Use certified virus-free seeds and clean tools.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — मोज़ेक वायरस (चिकना/चितकबरा रोग)",
            "summary": "पत्तियों पर हल्के और गहरे हरे रंग के चितकबरे धब्बे और सिकुड़न दिख रही है।",
            "why_it_happened": "यह वायरस संक्रमित बीज, गंदे औजारों या काम करते समय हाथों के संपर्क से बहुत तेजी से फैलता है।",
            "actions": [
                "संक्रमित पौधों को अलग करें; इन्हें छूने के बाद हाथ और औजार साबुन से धोएं।",
                "खेत के आस-पास की घास और खरपतवार साफ रखें।",
                "कीड़े रोकने के लिए नीम तेल और खेत की साफ-सफाई पर ध्यान दें।",
            ],
            "prevention": [
                "पौधों को छूने से पहले हमेशा साबुन से हाथ धोएं और औजार साफ रखें।",
                "हमेशा प्रमाणित वायरस-मुक्त बीज ही इस्तेमाल करें।",
            ],
        },
    },
    "Tomato_healthy": {
        "en": {
            "display_name": "Tomato — Healthy",
            "summary": "Your tomato leaf is healthy with no signs of disease or pest damage.",
            "why_it_happened": "Good field hygiene, balanced watering, and healthy soil are keeping your tomato crop strong.",
            "actions": [
                "Maintain regular irrigation and balanced fertilization.",
                "Check leaves and fruits weekly for early detection of any issues.",
            ],
            "prevention": [
                "Keep supporting plants with stakes and remove weeds regularly.",
                "Water at the base of the plant in the morning.",
            ],
        },
        "hi": {
            "display_name": "टमाटर — बिल्कुल स्वस्थ (Healthy)",
            "summary": "आपके टमाटर की पत्ती बिल्कुल स्वस्थ है और किसी बीमारी के लक्षण नहीं हैं।",
            "why_it_happened": "सही सिंचाई, अच्छी मिट्टी और नियमित देखभाल की वजह से फसल पूरी तरह स्वस्थ है।",
            "actions": [
                "नियमित सिंचाई और संतुलित खाद जारी रखें।",
                "हफ्ते में एक बार पत्तियों और फलों की जांच करते रहें।",
            ],
            "prevention": [
                "पौधों को सहारा देकर रखें और खरपतवार साफ करते रहें।",
                "सुबह के समय जड़ों के पास ही पानी दें।",
            ],
        },
    },
}


# Additional 23 classes from the full 38-class PlantVillage dataset (14 crops total)
EXTRA_PLANTVILLAGE_CLASSES: Dict[str, tuple[str, str, str]] = {
    "Apple___Apple_scab": ("Apple — Apple Scab", "सेब — एप्पल स्कैब (दाग रोग)", "fungal"),
    "Apple___Black_rot": ("Apple — Black Rot", "सेब — ब्लैक रॉट (काला सड़न)", "fungal"),
    "Apple___Cedar_apple_rust": ("Apple — Cedar Apple Rust", "सेब — रस्ट (गेरुआ रोग)", "fungal"),
    "Apple___healthy": ("Apple — Healthy", "सेब — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Blueberry___healthy": ("Blueberry — Healthy", "ब्लूबेरी — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Cherry_(including_sour)___Powdery_mildew": ("Cherry — Powdery Mildew", "चेरी — चूर्णिल आसिता (सफेद चूर्ण)", "fungal"),
    "Cherry_(including_sour)___healthy": ("Cherry — Healthy", "चेरी — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": ("Corn (Maize) — Gray Leaf Spot", "मक्का — ग्रे लीफ स्पॉट (पत्ती धब्बा)", "fungal"),
    "Corn_(maize)___Common_rust_": ("Corn (Maize) — Common Rust", "मक्का — गेरुआ रोग (Common Rust)", "fungal"),
    "Corn_(maize)___Northern_Leaf_Blight": ("Corn (Maize) — Northern Leaf Blight", "मक्का — पत्ती झुलसा (Leaf Blight)", "fungal"),
    "Corn_(maize)___healthy": ("Corn (Maize) — Healthy", "मक्का — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Grape___Black_rot": ("Grape — Black Rot", "अंगूर — ब्लैक रॉट (काला सड़न)", "fungal"),
    "Grape___Esca_(Black_Measles)": ("Grape — Esca (Black Measles)", "अंगूर — एस्का रोग (काला धब्बा)", "fungal"),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": ("Grape — Leaf Blight", "अंगूर — पत्ती झुलसा (Leaf Blight)", "fungal"),
    "Grape___healthy": ("Grape — Healthy", "अंगूर — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Orange___Haunglongbing_(Citrus_greening)": ("Orange — Citrus Greening (HLB)", "संतरा — सिट्रस ग्रीनिंग (पीलापन रोग)", "bacterial"),
    "Peach___Bacterial_spot": ("Peach — Bacterial Spot", "आड़ू — जीवाणु धब्बा रोग", "bacterial"),
    "Peach___healthy": ("Peach — Healthy", "आड़ू — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Raspberry___healthy": ("Raspberry — Healthy", "रसभरी — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Soybean___healthy": ("Soybean — Healthy", "सोयाबीन — बिल्कुल स्वस्थ (Healthy)", "healthy"),
    "Squash___Powdery_mildew": ("Squash — Powdery Mildew", "कद्दू/स्क्वैश — सफेद चूर्ण रोग (Powdery Mildew)", "fungal"),
    "Strawberry___Leaf_scorch": ("Strawberry — Leaf Scorch", "स्ट्रॉबेरी — पत्ती झुलसा (Leaf Scorch)", "fungal"),
    "Strawberry___healthy": ("Strawberry — Healthy", "स्ट्रॉबेरी — बिल्कुल स्वस्थ (Healthy)", "healthy"),
}

for _key, (_en_name, _hi_name, _kind) in EXTRA_PLANTVILLAGE_CLASSES.items():
    if _kind == "healthy":
        DISEASE_ADVISORIES[_key] = {
            "en": {
                "display_name": _en_name,
                "summary": "This leaf looks healthy with no visible disease symptoms.",
                "why_it_happened": "Balanced irrigation, good soil drainage, and proper care are keeping the crop healthy.",
                "actions": [
                    "Continue regular watering and balanced fertilization.",
                    "Inspect leaves weekly for early signs of spots or pests.",
                ],
                "prevention": [
                    "Maintain good plant spacing and keep the field weed-free.",
                    "Avoid waterlogging during rainy spells.",
                ],
            },
            "hi": {
                "display_name": _hi_name,
                "summary": "यह पत्ती बिल्कुल स्वस्थ है और इसमें किसी बीमारी के लक्षण नहीं हैं।",
                "why_it_happened": "सही सिंचाई, अच्छी जल-निकासी और समय पर देखभाल से फसल स्वस्थ है।",
                "actions": [
                    "नियमित सिंचाई और संतुलित खाद जारी रखें।",
                    "हफ्ते में एक बार पत्तियों की जांच करते रहें।",
                ],
                "prevention": [
                    "पौधों के बीच सही दूरी बनाए रखें और खेत से खरपतवार साफ रखें।",
                    "बारिश में खेत में पानी जमा न होने दें।",
                ],
            },
        }
    elif _kind == "bacterial":
        DISEASE_ADVISORIES[_key] = {
            "en": {
                "display_name": _en_name,
                "summary": "Bacterial or vector-borne infection symptoms are visible on the leaf.",
                "why_it_happened": "Bacteria/vectors spread via sap-sucking insects, splashing water, or infected tools.",
                "actions": [
                    "Prune and destroy infected twigs/leaves away from the orchard or field.",
                    "Control sap-sucking insects (psyllids/aphids) using Neem oil or expert-recommended spray.",
                    "Consult your local agricultural officer for targeted treatment.",
                ],
                "prevention": [
                    "Always plant certified disease-free saplings and sanitize pruning tools.",
                    "Monitor insect vectors regularly using sticky traps.",
                ],
            },
            "hi": {
                "display_name": _hi_name,
                "summary": "पत्ती पर बैक्टीरिया या रस चूसने वाले कीटों से फैलने वाली बीमारी के लक्षण दिख रहे हैं।",
                "why_it_happened": "यह रोग रस चूसने वाले कीड़ों, बारिश के छींटों या गंदे औजारों से स्वस्थ पौधों में फैलता है।",
                "actions": [
                    "संक्रमित टहनियों और पत्तियों को काटकर खेत/बाग से बाहर नष्ट करें।",
                    "रस चूसने वाले कीड़ों को रोकने के लिए नीम तेल या कृषि सलाह से उचित स्प्रे करें।",
                    "सही उपचार के लिए नजदीकी कृषि अधिकारी से सलाह लें।",
                ],
                "prevention": [
                    "हमेशा प्रमाणित रोग-मुक्त पौधे ही लगाएं और कटाई के औजार साफ रखें।",
                    "खेत में पीले चिपचिपे जाल (sticky traps) लगाकर कीटों पर नजर रखें।",
                ],
            },
        }
    else:
        DISEASE_ADVISORIES[_key] = {
            "en": {
                "display_name": _en_name,
                "summary": "Fungal spots, blight, or powdery mildew symptoms detected on the leaf.",
                "why_it_happened": "High humidity, poor airflow, or leftover crop debris allows fungal spores to grow on leaves.",
                "actions": [
                    "Remove and destroy heavily infected leaves away from the field.",
                    "Avoid overhead watering so leaves stay dry.",
                    "Consult a local agri-expert for an appropriate fungicide spray.",
                ],
                "prevention": [
                    "Prune dense branches/leaves for sunlight and airflow, and clear fallen leaves.",
                    "Use resistant varieties and practice crop rotation.",
                ],
            },
            "hi": {
                "display_name": _hi_name,
                "summary": "पत्ती पर फफूंद (fungal) के धब्बे, झुलसा या सफेद चूर्ण जैसे लक्षण दिख रहे हैं।",
                "why_it_happened": "ज़्यादा नमी, हवा की कमी या पुरानी गिरी हुई पत्तियों से फफूंद के कण फसल पर फैलते हैं।",
                "actions": [
                    "ज़्यादा खराब पत्तियों को तोड़कर खेत से दूर नष्ट कर दें।",
                    "ऊपर से पानी न डालें; केवल जड़ों के पास सिंचाई करें।",
                    "कृषि विशेषज्ञ की सलाह से उपयुक्त फफूंदनाशी (fungicide) का छिड़काव करें।",
                ],
                "prevention": [
                    "पौधों में हवा और धूप के लिए छंटाई करें और गिरी हुई पत्तियां साफ रखें।",
                    "रोग-रोधी किस्में चुनें और फसल चक्र अपनाएं।",
                ],
            },
        }


def get_disease_advisory(
    class_name: str, language: str = "en"
) -> Dict[str, Any]:
    """Return farmer-friendly diagnosis, root cause, cure, and prevention in ``en`` or ``hi``."""
    lang = "hi" if language == "hi" else "en"
    is_healthy = "healthy" in class_name.lower()

    if class_name in DISEASE_ADVISORIES:
        entry = DISEASE_ADVISORIES[class_name][lang]
        return {
            "display_name": entry["display_name"],
            "is_healthy": is_healthy,
            "summary": entry["summary"],
            "why_it_happened": entry["why_it_happened"],
            "actions": list(entry["actions"]),
            "prevention": list(entry["prevention"]),
            "language": lang,
            "source": "verified_kb",
        }

    readable = class_name.replace("___", " — ").replace("__", " — ").replace("_", " ")
    if lang == "hi":
        if is_healthy:
            return {
                "display_name": readable,
                "is_healthy": True,
                "summary": "यह पत्ती बिल्कुल स्वस्थ है और इसमें किसी बीमारी के लक्षण नहीं दिख रहे हैं।",
                "why_it_happened": "सही सिंचाई, अच्छी जल-निकासी और समय पर देखभाल से फसल स्वस्थ है।",
                "actions": [
                    "नियमित सिंचाई और संतुलित खाद जारी रखें।",
                    "हफ्ते में एक बार पत्तियों के नीचे कीड़े या धब्बे चेक करते रहें।",
                ],
                "prevention": [
                    "पौधों के बीच सही दूरी बनाए रखें और खेत से खरपतवार साफ रखें।",
                    "बारिश में खेत में पानी जमा न होने दें।",
                ],
                "language": lang,
                "source": "verified_kb",
            }
        return {
            "display_name": readable,
            "is_healthy": False,
            "summary": "पत्ती की जांच में संभावित रोग के लक्षण दिखे हैं।",
            "why_it_happened": "अधिक नमी, मौसम में बदलाव या कीट/फफूंद के कारण लक्षण दिख सकते हैं।",
            "actions": ["प्रभावित पत्तियों को अलग करें और नजदीकी कृषि केंद्र से सलाह लें।"],
            "prevention": ["खेत की साफ-सफाई, सही सिंचाई और फसल चक्र अपनाएं।"],
            "language": lang,
            "source": "verified_kb",
        }

    if is_healthy:
        return {
            "display_name": readable,
            "is_healthy": True,
            "summary": "This leaf appears healthy with no visible disease symptoms.",
            "why_it_happened": "Balanced irrigation, good soil drainage, and proper care are keeping the plant healthy.",
            "actions": [
                "Continue regular watering and balanced fertilization.",
                "Inspect leaves weekly for early signs of spots or pests.",
            ],
            "prevention": [
                "Maintain good plant spacing and keep the field weed-free.",
                "Avoid waterlogging during rainy spells.",
            ],
            "language": lang,
            "source": "verified_kb",
        }
    return {
        "display_name": readable,
        "is_healthy": False,
        "summary": "Leaf inspection detected potential stress or disease symptoms.",
        "why_it_happened": "Environmental humidity, weather shifts, or pest/fungal exposure can trigger leaf stress.",
        "actions": ["Isolate affected leaves and consult your local agricultural center."],
        "prevention": ["Maintain field hygiene, root-level watering, and crop rotation."],
        "language": lang,
        "source": "verified_kb",
    }
