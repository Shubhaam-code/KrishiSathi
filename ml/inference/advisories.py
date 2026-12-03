"""Farmer-friendly disease explanations and actionable advisories for all 15 classes."""

from __future__ import annotations

from typing import Any, Dict, List

DISEASE_ADVISORIES: Dict[str, Dict[str, Any]] = {
    "Pepper__bell___Bacterial_spot": {
        "display_name": "Shimla Mirch — Bacterial Spot (Patti Dhabba Rog)",
        "is_healthy": False,
        "summary": "Pattiyon aur fal par paani jaise chhote dhabbe pad rahe hain. Ye bacteria se failne wali bimari hai.",
        "actions": [
            "Kharab pattiyon ko turant tod kar khet se bahar nasht karein.",
            "Pattiyon par upar se paani na daalein; sirf jado (roots) mein sinchai karein.",
            "Krishi kendra ki salah se copper-based dawa (Copper Oxychloride) ka chhidkav karein.",
        ],
    },
    "Pepper__bell___healthy": {
        "display_name": "Shimla Mirch — Bilkul Swasth (Healthy)",
        "is_healthy": True,
        "summary": "Aapki shimla mirch ki patti bilkul swasth hai aur koi bimari nahi dikh rahi hai.",
        "actions": [
            "Niyamit samay par halka paani aur santulit khad dete rahein.",
            "Hafte mein ek baar pattiyon ke niche keede ya dhabbe check karte rahein.",
        ],
    },
    "Potato___Early_blight": {
        "display_name": "Aloo — Early Blight (Ageti Jhulsa)",
        "is_healthy": False,
        "summary": "Purani pattiyon par gol bhure (brown) ring jaise dhabbe ban rahe hain. Ye ek fungal bimari hai.",
        "actions": [
            "Zyada kharab pattiyon ko tod kar khet se door hata dein.",
            "Upar se paani dene (sprinkler) se bachein taaki nami se fungus na faile.",
            "Agri-expert ki salah se Mancozeb ya Chlorothalonil fungicide ka chhidkav karein.",
        ],
    },
    "Potato___Late_blight": {
        "display_name": "Aloo — Late Blight (Pachheti Jhulsa)",
        "is_healthy": False,
        "summary": "Pattiyon ke kinaron par kale-bhure gile dhabbe dikh rahe hain. Ye tezi se failne wali khatarnak bimari hai.",
        "actions": [
            "Bimar paudhon ko turant alag karein taaki baaki khet mein na faile.",
            "Khet mein paani jama na hone dein aur sinchai kam kar dein.",
            "Turant krishi visheshagya se milkar Metalaxyl + Mancozeb dawa ka chhidkav karayein.",
        ],
    },
    "Potato___healthy": {
        "display_name": "Aloo — Bilkul Swasth (Healthy)",
        "is_healthy": True,
        "summary": "Aapke aloo ki patti bilkul swasth aur hari-bhari hai.",
        "actions": [
            "Mitti mein zaroorat bhar nami banaye rakhein, zyada paani na bharein.",
            "Mausam mein nami badhne par pattiyon par dhabbon ki niyamit jaanch karein.",
        ],
    },
    "Tomato_Bacterial_spot": {
        "display_name": "Tamatar — Bacterial Spot (Jivanu Dhabba)",
        "is_healthy": False,
        "summary": "Pattiyon par chhote kale dhabbe pad rahe hain jo baad mein patti ko pila kar gira dete hain.",
        "actions": [
            "Affected pattiyon ko tod kar jala dein ya mitti mein daba dein.",
            "Gile paudhon ko chhune ya unke beech kaam karne se bachein (is se bacteria failta hai).",
            "Krishi kendra ki salah se Copper fungicide ka upyog karein.",
        ],
    },
    "Tomato_Early_blight": {
        "display_name": "Tamatar — Early Blight (Ageti Jhulsa)",
        "is_healthy": False,
        "summary": "Niche ki pattiyon par gol bhure dhabbe aur unke charon taraf pila ghera dikh raha hai.",
        "actions": [
            "Niche ki bimar pattiyon ko kaat kar hata dein taaki hawa achi tarah paas ho.",
            "Paudhon ki jado ke paas hi paani dein, pattiyon ko gila na karein.",
            "Salah ke anusaar Mancozeb ya Azoxystrobin fungicide ka chhidkav karein.",
        ],
    },
    "Tomato_Late_blight": {
        "display_name": "Tamatar — Late Blight (Pachheti Jhulsa)",
        "is_healthy": False,
        "summary": "Pattiyon par tezi se failne wale kale-bhure dhabbe aur safed fungal parat dikh rahi hai.",
        "actions": [
            "Bimar pattiyon aur falon ko turant khet se bahar nikal kar nasht karein.",
            "Thand aur nami wale mausam mein upar se sinchai bilkul band karein.",
            "Turant krishi adhikari ki salah se systemic fungicide ka chhidkav karein.",
        ],
    },
    "Tomato_Leaf_Mold": {
        "display_name": "Tamatar — Leaf Mold (Patti Fafundi)",
        "is_healthy": False,
        "summary": "Patti ke upar pile dhabbe aur niche bhure-hare rang ki fafundi (mold) dikh rahi hai.",
        "actions": [
            "Paudhon ke beech hawa aur dhoop aane ke liye zyada ghani pattiyon ki chhatai karein.",
            "Subah ke samay paani dein taaki shaam tak pattiyan sookh jayein.",
            "Zaroorat padne par krishi salah se surakshit fungicide chhidkein.",
        ],
    },
    "Tomato_Septoria_leaf_spot": {
        "display_name": "Tamatar — Septoria Leaf Spot",
        "is_healthy": False,
        "summary": "Pattiyon par bahut saare chhote gol dhabbe (beech mein grey aur kinare bhure) dikh rahe hain.",
        "actions": [
            "Niche ki infected pattiyon ko tod kar hata dein aur khet saaf rakhein.",
            "Mitti se paani ke chhinte pattiyon par na padein, iske liye mulching (ghas/pual) karein.",
            "Krishi kendra ki salah se Chlorothalonil ya Copper spray karein.",
        ],
    },
    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "display_name": "Tamatar — Spider Mites (Lal Makdi Keeda)",
        "is_healthy": False,
        "summary": "Patti ke niche chhote makdi jaise keede patti ka ras choos rahe hain, jisse pattiyan pili pad rahi hain.",
        "actions": [
            "Pattiyon ke niche saaf paani ka halka spray karke jaale aur keede hatayein.",
            "Neem oil (Neem ka tel) ka chhidkav karein — ye surakshit aur asardar hai.",
            "Zyada badhne par krishi salah se miticide (jaise Abamectin) ka upyog karein.",
        ],
    },
    "Tomato__Target_Spot": {
        "display_name": "Tamatar — Target Spot (Lakshya Dhabba)",
        "is_healthy": False,
        "summary": "Pattiyon par nishane (target) jaise gol bhure dhabbe pad rahe hain.",
        "actions": [
            "Infected pattiyon ko hata dein aur khet mein kachra na rehne dein.",
            "Paudhon ko zyada gila hone se bachayein aur hawa ka rasta khula rakhein.",
            "Agri-expert ki salah se upyukt fungicide ka chhidkav karein.",
        ],
    },
    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "display_name": "Tamatar — Yellow Leaf Curl Virus (Patti Mudna Rog)",
        "is_healthy": False,
        "summary": "Pattiyan upar ki taraf mud rahi hain aur pili pad rahi hain. Ye virus safed makkhi (whitefly) se failta hai.",
        "actions": [
            "Virus wale paudhon ko turant ukhad kar nasht karein taaki safed makkhi doosre paudhon tak na failaye.",
            "Safed makkhi pakadne ke liye khet mein Yellow Sticky Traps lagayein.",
            "Safed makkhi rokne ke liye Neem oil ya krishi salah se Imidacloprid ka chhidkav karein.",
        ],
    },
    "Tomato__Tomato_mosaic_virus": {
        "display_name": "Tamatar — Mosaic Virus (Chitkabra Rog)",
        "is_healthy": False,
        "summary": "Pattiyon par halke aur gehre hare rang ke chitkabre dhabbe aur sikudan dikh rahi hai.",
        "actions": [
            "Infected paudhon ko alag karein; inhe chhune ke baad haath aur auzar sabun se dhoyein.",
            "Khet ke aas-paas ki ghas aur kharpatwar saaf rakhein.",
            "Kisi bhi prakar ke keede rokne ke liye Neem oil aur saaf-safai par dhyan dein.",
        ],
    },
    "Tomato_healthy": {
        "display_name": "Tamatar — Bilkul Swasth (Healthy)",
        "is_healthy": True,
        "summary": "Aapke tamatar ki patti bilkul swasth hai aur kisi bimari ke lakshan nahi hain.",
        "actions": [
            "Niyamit sinchai aur santulit khad jaari rakhein.",
            "Hafte mein ek baar pattiyon aur falon ki jaanch karte rahein.",
        ],
    },
}


def get_disease_advisory(class_name: str) -> Dict[str, Any]:
    """Return farmer-friendly disease summary and action steps for ``class_name``."""
    if class_name in DISEASE_ADVISORIES:
        return DISEASE_ADVISORIES[class_name]

    readable = class_name.replace("___", " — ").replace("__", " — ").replace("_", " ")
    is_healthy = "healthy" in class_name.lower()
    actions: List[str] = (
        ["Niyamit sinchai aur paudhon ki dekhbhal jaari rakhein."]
        if is_healthy
        else [
            "Affected pattiyon ko alag karein aur upar se paani dene se bachein.",
            "Sahi upchar ke liye nazdiki krishi kendra se salah lein.",
        ]
    )
    return {
        "display_name": readable,
        "is_healthy": is_healthy,
        "summary": "Patti ki jaanch poori ho gayi hai.",
        "actions": actions,
    }
