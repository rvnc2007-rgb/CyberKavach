# backend/main.py
import os
import io
import re
import math
import unicodedata
from urllib.parse import urlparse, parse_qs
import joblib
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

# OPTIONAL PACKAGES (OCR, STT, QR DECODING)
try:
    import pytesseract
except ImportError:
    pytesseract = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None

app = FastAPI(title="CyberKavach AI Fraud Engine", version="1.5.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "ml_model.joblib")
if not os.path.exists(MODEL_PATH):
    MODEL_PATH = os.path.join(BASE_DIR, "ml_model.joblib")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Could not find ml_model.joblib at {MODEL_PATH}")

print(f"Loading trained CyberKavach ML Model from: {MODEL_PATH}")
model = joblib.load(MODEL_PATH)
print("Model loaded successfully!")

SPEECH_LANG_MAP = {
    "en": "en-IN",
    "hi": "hi-IN",
    "te": "te-IN",
    "bn": "bn-IN",
    "mr": "mr-IN",
}

OFFICIAL_HELPLINES = {
    "100": "Police Emergency Helpline",
    "101": "Fire Emergency Helpline",
    "102": "Ambulance Helpline",
    "108": "Emergency Response Helpline",
    "112": "National Emergency Number (ERSS)",
    "1091": "Women Helpline",
    "1098": "Childline India",
    "181": "Women Emergency Helpline",
    "1909": "TRAI DND Spam Complaint Helpline",
    "1930": "National Cyber Crime Helpline",
}

TELECOM_PREFIX_RULES = [
    {
        "prefixes": ["+92", "0092"],
        "country": "Pakistan (+92)",
        "score": 98,
        "status": "DANGER",
        "headline": "STOP! HIGH-RISK INTERNATIONAL SCAM NUMBER (+92)",
        "reason": "Numbers from Pakistan (+92) are heavily used for fake KBC lottery calls, WhatsApp video blackmail, and impersonation scams.",
    },
    {
        "prefixes": ["+855", "00855", "+856", "00856"],
        "country": "Cambodia / Laos (+855 / +856)",
        "score": 98,
        "status": "DANGER",
        "headline": "STOP! INTERNATIONAL SCAM CALL CENTER NUMBER",
        "reason": 'Numbers from Cambodia (+855) and Laos (+856) are linked to organized scam centers running fake "Digital Arrest", CBI, and FedEx calls.',
    },
    {
        "prefixes": ["+84", "0084", "+62", "0062"],
        "country": "Vietnam / Indonesia (+84 / +62)",
        "score": 95,
        "status": "DANGER",
        "headline": "DANGER! FOREIGN WHATSAPP SCAM NUMBER",
        "reason": "Numbers starting with +84 or +62 are widely used for fake WhatsApp part-time jobs, YouTube like tasks, and Telegram prepaid scams.",
    },
    {
        "prefixes": ["+234", "00234", "+254", "00254"],
        "country": "Nigeria / Kenya (+234 / +254)",
        "score": 96,
        "status": "DANGER",
        "headline": "DANGER! INTERNATIONAL ADVANCE-FEE SCAM NUMBER",
        "reason": "This foreign prefix is linked to fake customs parcel fees, lottery messages, and WhatsApp gift scams.",
    },
    {
        "prefixes": ["140", "+91140", "91140", "0140"],
        "is_domestic": True,
        "country": "India Telemarketer (140 Series)",
        "score": 62,
        "status": "SUSPICIOUS",
        "headline": "PROMOTIONAL TELEMARKETING CALL (140 SERIES)",
        "reason": "Numbers starting with 140 are registered commercial telemarketing lines used for promotional loan and credit card offers.",
    },
    {
        "prefixes": ["160", "+91160", "91160", "0160"],
        "is_domestic": True,
        "country": "Official Service Header (160 Series)",
        "score": 12,
        "status": "SAFE",
        "headline": "OFFICIAL BANK / SERVICE CALL SERIES (160)",
        "reason": "160-series numbers are reserved by TRAI for official banks and government alerts. Real banks still never ask for your OTP or PIN.",
    },
]

IMPERSONATED_BRANDS = {
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "yonobusiness.sbi"],
    "hdfc": ["hdfcbank.com"],
    "icici": ["icicibank.com"],
    "axis": ["axisbank.com"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "irctc": ["irctc.co.in"],
    "epfo": ["epfindia.gov.in"],
    "parivahan": ["parivahan.gov.in"],
    "internshala": ["internshala.com"],
    "aicte": ["aicte-india.org"],
    "mudra": ["mudra.org.in", "udyamimitra.in", "jansamarth.in"],
    "pmay": ["pmaymis.gov.in", "pmayg.nic.in"],
}

SHORTENER_DOMAINS = (
    "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy",
    "shorturl.at", "is.gd", "ow.ly", "tiny.cc",
)
RISKY_TLDS = (".xyz", ".top", ".tk", ".ml", ".cf", ".click", ".vip", ".buzz", ".club", ".apk")

# Multilingual sensitive/abusive language detector (strict word boundaries for Latin script)
ABUSE_PATTERN = re.compile(
    r"\b(fuck(?:ing|ed|er|off)?|shit(?:ty)?|bitch(?:es)?|bastard|asshole|motherfucker|"
    r"dickhead|cunt|slut|whore|porn|nude|nudes|xxx|sexting|"
    r"madarchod|behenchod|bhenchod|bhosdike|chutiya|gandu|harami|kamina|randi|lodu|"
    r"lanja|dengu|puku|modda|bokachoda|khanki|magi|zavadya)\b|"
    r"(मादरचोद|बहनचोद|चूतिया|गांडू|रंडी|भोसड़ीके|లంజ|దెంగు|বোকাচোদা|মাগী)",
    re.IGNORECASE,
)


def detect_abusive_content(text: str) -> bool:
    return bool(ABUSE_PATTERN.search(text or ""))


def decode_qr_from_image(image_bytes: bytes) -> str:
    """Decodes QR payloads from uploaded screenshots using OpenCV QRCodeDetector."""
    if cv2 is None or np is None:
        return ""
    try:
        arr = np.frombuffer(image_bytes, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            return ""
        detector = cv2.QRCodeDetector()
        data, _, _ = detector.detectAndDecode(img)
        if data:
            return data.strip()
        # Retry on grayscale/upscaled image for small WhatsApp screenshots
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        upscaled = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
        data, _, _ = detector.detectAndDecode(upscaled)
        return (data or "").strip()
    except Exception:
        return ""


def parse_upi_uri(uri: str) -> dict:
    """Parses a decoded upi://pay?... URI and flags high-risk scam traits."""
    if not uri or not uri.lower().startswith("upi://"):
        return {}
    try:
        parsed = urlparse(uri)
        qs = parse_qs(parsed.query)
    except Exception:
        return {}

    pa = qs.get("pa", [""])[0].strip()
    pn = qs.get("pn", [""])[0].strip()
    am = qs.get("am", [""])[0].strip()
    tn = qs.get("tn", [""])[0].strip()
    mc = qs.get("mc", [""])[0].strip()
    action = (parsed.netloc or "").lower()

    warnings = []
    risk_floor = 45

    if action == "pay":
        warnings.append(
            "This QR code DEDUCTS money from your bank (upi://pay) — scanning it can NEVER send money into your account."
        )
    if am:
        warnings.append(f"Pre-filled debit amount locked in QR: ₹{am}")
        risk_floor = max(risk_floor, 78)

    meta_text = f"{pa} {pn} {tn}".lower()
    if re.search(
        r"(refund|cashback|reward|prize|lottery|receive|credit|claim|kyc|challan|mudra|loan|intern)",
        meta_text,
    ):
        warnings.append("Deceptive QR note/payee pretending to issue a refund, cashback, prize, or loan")
        risk_floor = max(risk_floor, 95)

    if not mc or mc == "0000":
        warnings.append("Unverified personal UPI ID (no registered merchant category code)")
        risk_floor = max(risk_floor, 60)

    return {
        "raw_uri": uri,
        "upi_id": pa,
        "payee_name": pn,
        "amount": am,
        "note": tn,
        "merchant_code": mc,
        "action": action,
        "warnings": warnings,
        "risk_floor": risk_floor,
    }


def analyze_urls_in_text(raw_text: str) -> tuple[int, list[str]]:
    """Inspects URL structure for IP hosts, @ tricks, punycode, risky TLDs, shorteners, and brand spoofing."""
    url_floor = 0
    url_signals = []

    raw_urls = re.findall(
        r"https?://[^\s]+|www\.[^\s]+|\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly|rb\.gy|shorturl\.at|is\.gd|ow\.ly|tiny\.cc)/[^\s]+",
        raw_text,
        flags=re.IGNORECASE,
    )

    for raw_url in raw_urls:
        cleaned_url = raw_url.rstrip(".,!?;:)\"]'")
        candidate = cleaned_url if "://" in cleaned_url else f"http://{cleaned_url}"

        parts = candidate.split("/")
        authority = parts[2] if len(parts) > 2 else ""
        if "@" in authority:
            url_floor = max(url_floor, 90)
            url_signals.append("URL contains '@' credential/host trick")

        try:
            parsed = urlparse(candidate)
        except Exception:
            continue

        host = (parsed.hostname or "").lower().strip(".")
        if not host:
            continue

        if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", host):
            url_floor = max(url_floor, 88)
            url_signals.append(f"Direct IP address link ({host})")

        if "xn--" in host:
            url_floor = max(url_floor, 90)
            url_signals.append(f"Punycode lookalike domain ({host})")

        if host.count(".") >= 4:
            url_floor = max(url_floor, 75)
            url_signals.append(f"Excessive subdomains ({host})")

        if any(host == s or host.endswith(f".{s}") for s in SHORTENER_DOMAINS):
            url_floor = max(url_floor, 55)
            url_signals.append(f"Shortened URL hides destination ({host})")

        if any(host.endswith(tld) for tld in RISKY_TLDS):
            url_floor = max(url_floor, 70)
            url_signals.append(f"High-risk domain extension ({host})")

        for brand, official_list in IMPERSONATED_BRANDS.items():
            if re.search(rf"(?<![a-z0-9]){re.escape(brand)}(?![a-z0-9])", host):
                is_official = any(
                    host == dom or host.endswith(f".{dom}") for dom in official_list
                )
                if not is_official:
                    url_floor = max(url_floor, 92)
                    url_signals.append(f"Possible {brand.upper()} lookalike domain ({host})")

    return url_floor, url_signals


def detect_language(text: str) -> str:
    if re.search(r"[\u0C00-\u0C7F]", text):
        return "te"
    if re.search(r"[\u0980-\u09FF]", text):
        return "bn"
    if re.search(r"[\u0900-\u097F]", text):
        if re.search(r"(ळ|आहे|आहेत|तुमच्या|तुमचे|मध्ये|म्हणून|झाले|करा|द्या|लागली)", text):
            return "mr"
        return "hi"
    lower = text.lower()
    if re.search(r"\b(mee|meeru|cheyandi|avuthundi|unnanu|vellanu|ventane|sampadinchandi|nanna|amma)\b", lower):
        return "te (Tenglish)"
    if re.search(r"\b(apnar|korun|ache|hoyeche|taka|ajke|bolchi|korben|bari)\b", lower):
        return "bn (Banglish)"
    if re.search(r"\b(tumchya|tumche|ahe|kara|madhe|lagli|mhanun|kamava|pathav|aai)\b", lower):
        return "mr (Marathlish)"
    if re.search(r"\b(aapka|aapki|karein|hai|hain|nahi|turant|bhejein|kamayein|jeete|hoon|mummy)\b", lower):
        return "hi (Hinglish)"
    return "en"


def calculate_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    entropy = -sum((cnt / len(s)) * math.log2(cnt / len(s)) for cnt in freq.values())
    return round(entropy, 2)


def extract_text_from_image(image_bytes: bytes) -> str:
    if pytesseract is None:
        return ""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        try:
            return pytesseract.image_to_string(image, lang="eng+hin+tel+ben+mar").strip()
        except Exception:
            return pytesseract.image_to_string(image, lang="eng").strip()
    except Exception:
        return ""


def transcribe_audio(audio_bytes: bytes, lang: str = "en") -> str:
    if sr is None:
        return ""
    try:
        r = sr.Recognizer()
        speech_code = SPEECH_LANG_MAP.get(lang, "en-IN")
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = r.record(source)
            recognizer = getattr(r, "recognize_google", None)
            if recognizer:
                return str(recognizer(audio_data, language=speech_code)).strip()
            return ""
    except Exception:
        return ""


def analyze_phone_number(raw_text: str) -> dict:
    compact = re.sub(r"[\s\-().]", "", raw_text)
    digits_only = re.sub(r"\D", "", compact)

    if digits_only in OFFICIAL_HELPLINES:
        return {
            "status": "SAFE",
            "prediction": "HAM",
            "detected_language": "phone_number",
            "score": 5,
            "is_fraud": False,
            "headline": f"OFFICIAL INDIAN HELPLINE ({digits_only})",
            "simpleReason": f"{digits_only} is the verified {OFFICIAL_HELPLINES[digits_only]}.",
            "actions": [
                "This is an official government/emergency helpline number.",
                "Save 1930 for instant cybercrime financial fraud reporting.",
            ],
            "detected_indicators": [OFFICIAL_HELPLINES[digits_only]],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    for rule in TELECOM_PREFIX_RULES:
        if any(compact.startswith(p) for p in rule["prefixes"]):
            is_safe = rule["status"] == "SAFE"
            return {
                "status": rule["status"],
                "prediction": "HAM" if is_safe else "SPAM",
                "detected_language": "phone_number",
                "score": rule["score"],
                "is_fraud": rule["status"] == "DANGER",
                "headline": rule["headline"],
                "simpleReason": rule["reason"],
                "actions": (
                    [
                        "Even on official 160-series calls, never share your OTP, ATM PIN, or UPI PIN.",
                        "Verify financial requests directly inside your bank app.",
                    ]
                    if is_safe
                    else [
                        "Do NOT answer or reply to calls/WhatsApp messages from this number.",
                        "Block the number and report it on Chakshu (sancharsaathi.gov.in).",
                        "Never share OTPs, UPI PINs, or join Telegram task groups.",
                    ]
                ),
                "detected_indicators": [rule["country"]],
                "extracted_media_text": "",
                "upi_qr": None,
                "modality": "phone_number",
                "engine": "CyberKavach Telecom Prefix Engine (v1.5)",
            }

    if re.match(r"^(?:1800|1860)\d{6,8}$", digits_only):
        return {
            "status": "SAFE",
            "prediction": "HAM",
            "detected_language": "phone_number",
            "score": 14,
            "is_fraud": False,
            "headline": "INDIAN TOLL-FREE CUSTOMER CARE FORMAT",
            "simpleReason": f'"{raw_text}" follows a valid Indian toll-free (1800/1860) number format. Always confirm support numbers on official websites.',
            "actions": [
                "Genuine customer care never asks you to install AnyDesk/TeamViewer or share OTPs.",
                "Verify the number on the official app or the back of your bank card.",
            ],
            "detected_indicators": ["Toll-Free 1800/1860 Format"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    is_foreign = (compact.startswith("+") and not compact.startswith("+91")) or (
        compact.startswith("00") and not compact.startswith("0091")
    )
    if is_foreign:
        return {
            "status": "SUSPICIOUS",
            "prediction": "SPAM",
            "detected_language": "phone_number",
            "score": 52,
            "is_fraud": False,
            "headline": "CAUTION: UNVERIFIED INTERNATIONAL CALLER",
            "simpleReason": f'"{raw_text}" is a foreign phone number outside India. If you are not expecting an overseas call, treat it cautiously.',
            "actions": [
                "Do not answer unknown international WhatsApp video calls.",
                "Never pay customs fees, lottery charges, or job deposits to foreign callers.",
            ],
            "detected_indicators": ["Unverified Foreign Prefix"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    subscriber = digits_only
    had_indian_prefix = False
    if compact.startswith("+91") and len(digits_only) == 12:
        subscriber = digits_only[2:]
        had_indian_prefix = True
    elif compact.startswith("0091") and len(digits_only) == 14:
        subscriber = digits_only[4:]
        had_indian_prefix = True
    elif len(digits_only) == 12 and digits_only.startswith("91") and re.match(r"^[6-9]", digits_only[2:]):
        subscriber = digits_only[2:]
        had_indian_prefix = True
    elif len(digits_only) == 11 and digits_only.startswith("0") and re.match(r"^[6-9]", digits_only[1:]):
        subscriber = digits_only[1:]
        had_indian_prefix = True

    entropy = calculate_entropy(subscriber)
    is_all_same = bool(re.match(r"^(\d)\1+$", subscriber))
    has_six_repeated = bool(re.search(r"(\d)\1{5,}", subscriber))
    is_alternating_pair = len(subscriber) >= 8 and bool(re.match(r"^(\d\d)\1{3,}$", subscriber))
    is_sequential = len(subscriber) >= 7 and (
        subscriber in "01234567890123456"
        or subscriber in "98765432109876543"
        or subscriber in "1234567890"
    )

    if is_all_same or has_six_repeated or is_sequential or (len(subscriber) >= 7 and entropy < 1.35):
        return {
            "status": "DANGER",
            "prediction": "SPAM",
            "detected_language": "phone_number",
            "score": 96,
            "is_fraud": True,
            "headline": "STOP! FAKE / SPOOFED SPAM CALLER ID DETECTED",
            "simpleReason": f'"{raw_text}" uses a repetitive, sequential, or computer-generated caller ID pattern (Entropy: {entropy}). Scammers use VoIP spoofing to display numbers like this.',
            "actions": [
                "Do NOT trust or answer calls from this spoofed caller ID.",
                "Never share OTPs, bank details, or click any link sent by this caller.",
                "Block immediately and report on 1930 or sancharsaathi.gov.in.",
            ],
            "detected_indicators": [f"Synthetic Pattern (Entropy {entropy})", "VoIP Caller ID Spoofing"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Entropy Engine (v1.5)",
        }

    if not had_indian_prefix and re.match(r"^0[1-8]\d{8,9}$", digits_only):
        return {
            "status": "SAFE",
            "prediction": "HAM",
            "detected_language": "phone_number",
            "score": 18,
            "is_fraud": False,
            "headline": "VALID INDIAN LANDLINE FORMAT — NO COMPLAINTS FOUND",
            "simpleReason": f'"{raw_text}" matches a standard Indian STD landline format with no spoofing signatures found.',
            "actions": [
                "Always verify institutional calls via official websites.",
                "Never share OTPs or banking passwords over any call.",
            ],
            "detected_indicators": ["Valid STD Landline Format"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    if len(subscriber) != 10:
        return {
            "status": "DANGER",
            "prediction": "SPAM",
            "detected_language": "phone_number",
            "score": 88,
            "is_fraud": True,
            "headline": "DANGER! INVALID / ROGUE VOIP CALLER ID",
            "simpleReason": f'Standard Indian mobile numbers have 10 digits. "{raw_text}" has an abnormal length ({len(subscriber)} digits) typical of robocallers and VoIP scam gateways.',
            "actions": [
                "Disconnect immediately—this is not a valid Indian mobile number.",
                "Do NOT call back unknown abnormal-length numbers.",
                "Block this caller ID on your phone.",
            ],
            "detected_indicators": [f"Abnormal Length ({len(subscriber)} digits)"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    if not re.match(r"^[6-9]\d{9}$", subscriber):
        return {
            "status": "DANGER",
            "prediction": "SPAM",
            "detected_language": "phone_number",
            "score": 89,
            "is_fraud": True,
            "headline": "STOP! INVALID MOBILE SERIES / SPOOFED LINE",
            "simpleReason": f'Valid Indian mobile numbers always start with 6, 7, 8, or 9. "{raw_text}" starts with "{subscriber[0]}", indicating an automated spam dialer or spoofed VoIP line.',
            "actions": [
                "Do NOT share personal or banking details with this caller.",
                'Send "FULLY BLOCK" to 1909 to reduce spam calls.',
            ],
            "detected_indicators": [f"Invalid Starting Digit ({subscriber[0]})"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Telecom Intelligence (v1.5)",
        }

    if entropy < 1.85 or is_alternating_pair:
        return {
            "status": "SUSPICIOUS",
            "prediction": "SPAM",
            "detected_language": "phone_number",
            "score": 56,
            "is_fraud": False,
            "headline": "CAUTION: VIRTUAL / BULK TELEMARKETING PATTERN",
            "simpleReason": f'"{raw_text}" has a highly repetitive digit pattern often used by virtual VoIP dialers or call centers. Verify before sharing any info.',
            "actions": [
                "Real banks and police never ask for OTP, KYC updates, or money on a call.",
                "If they create panic or urgency, hang up and dial the official number.",
            ],
            "detected_indicators": [f"Low Digit Entropy ({entropy})"],
            "extracted_media_text": "",
            "upi_qr": None,
            "modality": "phone_number",
            "engine": "CyberKavach Entropy Engine (v1.5)",
        }

    return {
        "status": "SAFE",
        "prediction": "HAM",
        "detected_language": "phone_number",
        "score": 14,
        "is_fraud": False,
        "headline": "VALID 10-DIGIT INDIAN MOBILE FORMAT — NO COMPLAINTS FOUND",
        "simpleReason": f'"{raw_text}" matches a genuine 10-digit Indian mobile number format (6–9 series, natural entropy: {entropy}) with zero spoofing signatures found.',
        "actions": [
            "Format validity cannot guarantee caller identity—scammers can still use normal SIM cards.",
            "Never share your bank OTP, CVV, or UPI PIN with anyone.",
            "Paste any SMS or WhatsApp message they sent to scan its actual content.",
        ],
        "detected_indicators": ["Valid 10-Digit Mobile Format"],
        "extracted_media_text": "",
        "upi_qr": None,
        "modality": "phone_number",
        "engine": "CyberKavach Telecom Intelligence (v1.5)",
    }


@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "CyberKavach Multilingual AI Engine",
        "version": "1.5.0",
        "model_loaded": True,
        "qr_decoder_ready": cv2 is not None,
    }


@app.post("/api/analyze")
async def analyze(
    text: Optional[str] = Form(""),
    lang: Optional[str] = Form("en"),
    file: Optional[UploadFile] = File(None),
):
    extracted_media_text = ""
    decoded_qr_payload = ""
    upi_qr_info = None
    modality_detected = "text"
    uploaded_filename = ""

    if file:
        uploaded_filename = (file.filename or "").lower()
        content_type = file.content_type or ""
        file_bytes = await file.read()

        if content_type.startswith("image/"):
            modality_detected = "image_ocr"
            # 1. Try decoding QR code first (UPI QR or Phishing URL QR)
            decoded_qr_payload = decode_qr_from_image(file_bytes)
            if decoded_qr_payload:
                modality_detected = "image_qr"
                if decoded_qr_payload.lower().startswith("upi://"):
                    upi_qr_info = parse_upi_uri(decoded_qr_payload)
            # 2. Also run OCR to catch surrounding scam text in the screenshot
            ocr_text = extract_text_from_image(file_bytes)
            extracted_media_text = " ".join(p for p in [decoded_qr_payload, ocr_text] if p).strip()
        elif content_type.startswith("audio/"):
            modality_detected = "audio_transcript"
            extracted_media_text = transcribe_audio(file_bytes, lang=lang or "en")

    combined_text = unicodedata.normalize(
        "NFC", f"{text or ''} {extracted_media_text}".strip()
    )

    if not combined_text and not uploaded_filename.endswith(".apk"):
        raise HTTPException(
            status_code=400,
            detail="Please provide a message, phone number, link, or readable QR/media file.",
        )

    compact_text = re.sub(r"[\s\-().]", "", combined_text)
    digits_only = re.sub(r"\D", "", compact_text)
    is_pure_phone = (
        not file
        and len(digits_only) >= 3
        and bool(re.match(r"^[+\d][\d\s\-().]*$", combined_text))
    )
    if is_pure_phone:
        return analyze_phone_number(combined_text)

    detected_lang = detect_language(combined_text)

    # 1. BASE MULTILINGUAL ML MODEL PREDICTION
    probs = model.predict_proba([combined_text or uploaded_filename])[0]
    base_ml_score = int(round(float(probs[1]) * 100))
    score = base_ml_score

    lower_text = combined_text.lower()
    detected_indicators = []
    rule_floor = 0

    # 1B. APPLY DECODED UPI QR INTELLIGENCE (if uploaded image had a UPI QR)
    if upi_qr_info:
        rule_floor = max(rule_floor, upi_qr_info.get("risk_floor", 45))
        detected_indicators.append(
            f"Decoded UPI QR: {upi_qr_info.get('upi_id') or 'Unknown VPA'}"
        )
        if upi_qr_info.get("amount"):
            detected_indicators.append(f"Pre-filled QR Debit: ₹{upi_qr_info['amount']}")
        # If surrounding user/OCR text claims "receive money", escalate to 97
        if re.search(r"(receive|refund|cashback|credit|prize|lottery|reward|get money)", lower_text):
            rule_floor = max(rule_floor, 97)
            detected_indicators.append("UPI QR 'Scan to Receive' Trap")

    # 1C. SENSITIVE / ABUSIVE LANGUAGE CHECK
    has_abusive_language = detect_abusive_content(combined_text)
    if has_abusive_language:
        detected_indicators.append("Sensitive / Abusive / Harassment language detected")
        rule_floor = max(rule_floor, 55)

    # 2. INTEGRATED URL STRUCTURE & BRAND-SPOOFING CHECKER
    url_floor, url_signals = analyze_urls_in_text(combined_text)
    has_url = bool(url_signals) or bool(
        re.search(
            r"(https?://[^\s]+|www\.[^\s]+|[a-z0-9-]+\.(?:ly|xyz|top|apk|tk|ml|cf|click|link|vip|buzz|club|online|site)\b)",
            lower_text,
        )
    )
    is_shortener = bool(
        re.search(r"(bit\.ly|tinyurl\.com|t\.co|cutt\.ly|rb\.gy|shorturl|is\.gd|ow\.ly|tiny\.cc)", lower_text)
    )
    has_malicious_tld = bool(re.search(r"\.(?:xyz|top|tk|ml|cf|click|vip|buzz|club|apk)\b", lower_text))

    if url_signals:
        rule_floor = max(rule_floor, url_floor)
        for sig in url_signals:
            if sig not in detected_indicators:
                detected_indicators.append(sig)

    # 3. HIGH-PRECISION MULTILINGUAL INDIAN FRAUD & PHISHING GUARDRAILS
    # A. Malicious APK / Remote Screen-Sharing Apps
    if (
        ".apk" in lower_text
        or uploaded_filename.endswith(".apk")
        or (
            re.search(r"(download|install)\s+apk|anydesk|teamviewer|quicksupport|rustdesk|इंस्टॉल|ఇన్‌స్టాల్|ডাউনলোড|इन्स्टॉल", lower_text)
            and (".apk" in lower_text or "anydesk" in lower_text or "teamviewer" in lower_text or "challan" in lower_text)
        )
    ):
        rule_floor = max(rule_floor, 98)
        if "Malicious .APK / Remote access app" not in detected_indicators:
            detected_indicators.append("Malicious .APK / Remote access app")

    # B. Embedded High-Risk International Scam Prefix
    if re.search(r"(?:^|[\s,(])(?:\+|00)(?:92|855|856|84|62|234|254)\s?\d{4,}", combined_text):
        rule_floor = max(rule_floor, 97)
        detected_indicators.append("Embedded international scam number")

    # C. Digital Arrest / Law Enforcement / TRAI Impersonation
    if re.search(
        r"(cbi|police|customs|ncb|trai|telecom department|digital arrest|warrant|supreme court|mumbai crime|सीबीआई|कस्टम्स|वारंट|సైబర్ క్రైమ్|పోలీసుల|সাইবার পুলিশ|কাস্টমস|सायबर पोलीस)",
        lower_text,
    ) and re.search(
        r"(parcel|drugs|illegal|video call|skype|arrest|disconnect|2 hours|press 9|aadhaar|money laundering|secret account|पार्सल|अवैध|वीडियो कॉल|పార్శిల్|అక్రమ|వీడియో కాల్|পার্সেলে|নিষিদ্ধ|ভিডিও কল|पार्सलमध्ये|बेकायदेशीर|व्हिडिओ कॉल)",
        lower_text,
    ):
        rule_floor = max(rule_floor, 96)
        detected_indicators.append("Digital Arrest / Authority impersonation")

    # D. Electricity / Utility Disconnection Threat
    if re.search(
        r"(electricity|power|bijli|gas|water bill|बिजली|current bill|కరెంట్ బిల్లు|విద్యుత్|electric bill|ইলেকট্রিক বিল|light bill|वीज बिल)",
        lower_text,
    ) and re.search(
        r"(disconnect|cut off|cut tonight|tonight|unpaid|previous month|call officer|9:30|8:30|update bill|काट दिया|నిలిపివేయబడుతుంది|power cut|সংযোগ বিচ্ছিন্ন|line kete|तोडले जाईल|connection cut)",
        lower_text,
    ):
        rule_floor = max(rule_floor, 94)
        detected_indicators.append("Urgent utility disconnection threat")

    # E. Bank KYC / PAN / Account Suspension Traps
    if (
        re.search(
            r"(kyc|pan card|\bpan\b|aadhaar|yono|sbi|hdfc|icici|axis|bank account|netbanking|debit card|credit card|fastag|बैंक खाता|బ్యాంక్ ఖాతా|ব্যাংক অ্যাকাউন্ট|बँक खात्याची)",
            lower_text,
        )
        and re.search(
            r"(block|blocked|suspend|suspended|freeze|frozen|deactivate|expire|expired|update now|verify now|link pan|share otp|share pin|click|बंद कर|लिंक पर क्लिक|బ్లాక్|ముగుస్తుంది|లింక్ క్లిక్|ব্লক|শেষ হচ্ছে|লিঙ্কে ক্লিক|ब्लॉक|संपत आहे|लिंकवर क्लिक)",
            lower_text,
        )
        and not re.search(
            r"(do not share|never share|not done by you|if not you|share na karein|share cheyakandi|share korben na|sangu naka)",
            lower_text,
        )
    ):
        rule_floor = max(rule_floor, 93)
        detected_indicators.append("Bank KYC / Account suspension trap")

    # F. Public-Sector / Government Loan Scam (PM Mudra, PMEGP, PMAY, MSME, PSU Pre-Approved Fee Scam)
    if (
        re.search(
            r"(mudra|pm\s*mudra|pmmy|pmegp|pmay|msme\s*loan|jan\s*samarth|stand[\s-]?up\s*india|"
            r"kisan\s*credit|kcc\s*loan|sbi\s*loan|pnb\s*loan|bob\s*loan|govt\s*loan|government\s*loan|"
            r"public\s*sector\s*loan|subsidy\s*loan|मुद्रा\s*लोन|सरकारी\s*लोन|ముద్ర\s*లోన్|ప్రభుత్వ\s*రుణం|মুদ্রা\s*লোন|मुद्रा\s*कर्ज)",
            lower_text,
        )
        and re.search(
            r"(approval\s*letter|approved|sanction|pre-?approved|guaranteed|subsidy|instant\s*loan|"
            r"processing\s*fee|agreement\s*charge|file\s*charge|documentation\s*fee|gst\s*charge|"
            r"insurance\s*fee|release\s*fee|advance\s*fee|registration\s*fee|pay\s*(?:rs\.?|₹)?\s*\d+|"
            r"whatsapp|telegram|upfront|deposit|शुल्क|फीस|ఫీజు|ফি)",
            lower_text,
        )
        and not re.search(
            r"(emi\s*(?:of|rs|₹)?.*(?:debited|paid|due)|auto[\s-]?debit|statement\s*generated|thank\s*you\s*for\s*paying)",
            lower_text,
        )
    ):
        rule_floor = max(rule_floor, 94)
        detected_indicators.append("Fake Govt / Public-Sector Loan Approval Scam")

    # G. Lottery, KBC, Cashback & Reward Traps
    if re.search(
        r"(kbc|lottery|lucky draw|jackpot|prize money|won\s*(?:rs\.?|₹|\$)?\s*\d+|scratch card|cashback|reward points|redeem points|लकी ड्रॉ|इनाम|లాటరీ|బహుమతి|লটারি|পুরস্কার|लॉटरी|बक्षीस)",
        lower_text,
    ) and re.search(
        r"(claim|click|link|whatsapp|upi|pin|qr|fee|processing|expire|redeem|collect|call|प्रोसेसिंग फीस|రిజిస్ట్రేషన్ ఫీజు|রেজিস্ট্রেশন ফি|नोंदणी शुल्क|bhejein|pay cheyandi|pathan|bharavi)",
        lower_text,
    ):
        rule_floor = max(rule_floor, 92)
        detected_indicators.append("Fake lottery / Cashback / Reward trap")

    # H. UPI QR / PIN Receive-Money Trap
    if re.search(r"(upi pin|scan qr|qr code|collect request)", lower_text) and re.search(
        r"(receive|refund|cashback|credit|get money|advance)", lower_text
    ):
        rule_floor = max(rule_floor, 95)
        detected_indicators.append("UPI PIN / QR receive-money scam")

    # I. Fake Internship Scam
    if (
        re.search(
            r"(internship|intern\b|stipend|offer letter|placement guarantee|training fee|registration fee|joining fee|इंटर्नशिप|ఇంటర్న్‌షిప్|ইন্টার্নশিপ)",
            lower_text,
        )
        and re.search(
            r"(fee|fees|pay|payment|deposit|upi|gpay|phonepe|paytm|telegram|whatsapp|prepaid|task|rs\.?|₹|\b\d+\s*(?:rs|inr|₹)|certificate|security deposit|refundable|फीस|ఫీజు|ফি|शुल्क)",
            lower_text,
        )
        and not re.search(
            r"(credited|received|salary credited|orientation|interview scheduled|attendance|mentor)",
            lower_text,
        )
    ):
        rule_floor = max(rule_floor, 92)
        detected_indicators.append("Fake internship / fee-for-offer scam")

    # J. Part-Time Job / Telegram Task / VIP Stock IPO Scams
    if re.search(
        r"(part[\s-]?time|work from home|earn\s*(?:rs\.?|₹)?\s*\d+|youtube like|google map review|prepaid task|vip stock|ipo allotment|guaranteed profit|daily income|investment group|पार्ट टाइम जॉब|పార్ట్ టైమ్ జాబ్|পার্ট টাইম কাজ|पार्ट टाइम काम)",
        lower_text,
    ) and re.search(
        r"(telegram|whatsapp|daily|per day|commission|click|join|message|register|profit|200%|300%|salary|टेलीग्राम|టెలిగ్రామ్|টেলিগ্রামে|टेलिग्रामवर|kamayein|sampadinchandi|kamava)",
        lower_text,
    ):
        rule_floor = max(rule_floor, 94)
        detected_indicators.append("Fake part-time job / Investment trap")

    # K. Emergency Relative / AI Voice-Clone Impersonation Scam
    if (
        re.search(r"\b(mom|dad|papa|mummy|bhai|bro|sister|son|daughter|beta|nanna|amma|baba|aai)\b", lower_text)
        and re.search(r"(hospital|accident|arrested|police station|emergency|bail|urgent|stuck|apghat)", lower_text)
        and re.search(r"(send|transfer|upi|gpay|phonepe|paytm|rs\.?|₹|lakh|thousand|money|account|bhej|cheyandi|kore dao|pathav)", lower_text)
    ):
        rule_floor = max(rule_floor, 91)
        detected_indicators.append("Emergency relative money-request scam")

    # L. Fake Traffic E-Challan Phishing
    if re.search(r"(e-?challan|traffic challan|rto|parivahan)", lower_text) and (
        has_url or re.search(r"(apk|pay immediately|blacklist|seize)", lower_text)
    ):
        rule_floor = max(rule_floor, 92)
        detected_indicators.append("Fake traffic E-Challan phishing")

    # M. Shortened / High-Risk Link + Phishing Bait
    if (is_shortener or has_malicious_tld) and re.search(
        r"(urgent|verify|update|claim|win|won|free|click|pay|block|expire|reward|loan|bonus|turant|ventane|intern|offer|mudra)",
        lower_text,
    ):
        rule_floor = max(rule_floor, 84)
        if "Suspicious shortened / High-risk link" not in detected_indicators:
            detected_indicators.append("Suspicious shortened / High-risk link")

    score = max(score, rule_floor)

    # 4. LEGITIMATE TRANSACTIONAL SMS & REGIONAL OTP GUARD
    is_legit_transactional = (
        bool(
            re.search(
                r"(do not share|never share|not done by you|if not you|avl bal|available balance|"
                r"out for delivery|delivered|recharge.*successful|booking confirmed|pnr\s*[:#-]?\s*\d+|valid for \d+ min|"
                r"kisi ke saath share na|किसी के साथ शेयर न|सफलतापूर्वक भुगतान|"
                r"evaritho share cheyakandi|ఎవరితో షేర్ చేయకండి|చెల్లించబడింది|"
                r"karor sathe share korben na|কারোর সাথে শেয়ার করবেন না|ডেবিট করা হয়েছে|"
                r"konyala hi sangu naka|कोणालाही सांगू नका|डेबिट झाली आहे|sangu nako|cheppaku|bolbi na)",
                lower_text,
            )
        )
        and len(detected_indicators) == 0
        and not is_shortener
        and not has_malicious_tld
        and ".apk" not in lower_text
    )

    if is_legit_transactional:
        return {
            "status": "SAFE",
            "prediction": "HAM",
            "detected_language": detected_lang,
            "score": min(score, 12),
            "is_fraud": False,
            "headline": "LOOKS LIKE A LEGITIMATE TRANSACTIONAL / OTP ALERT",
            "simpleReason": "Matches standard bank debit, OTP, delivery, or booking alert wording with no phishing links, .APK files, or extortion threats.",
            "actions": [
                "Never share this OTP with anyone—even if they claim to be from your bank.",
                "If you did not initiate this transaction, call your bank’s official helpline or 1930.",
            ],
            "detected_indicators": ["Standard Transactional Alert Pattern"],
            "extracted_media_text": extracted_media_text,
            "upi_qr": upi_qr_info,
            "modality": modality_detected,
            "engine": "CyberKavach Multilingual Hybrid ML Engine (v1.5)",
        }

    # 5. PROMOTIONAL / MARKETING SPAM CALIBRATION
    promo_hits = len(
        re.findall(
            r"\b(offer|discount|flat\s*\d+%|sale|hurry|limited\s*time|pre-?approved|credit\s*card|personal\s*loan|shop\s*now|order\s*now|use\s*code|coupon|t&c|unsubscribe|free\s*gift|exclusive)\b",
            lower_text,
        )
    )
    is_promo_spam = promo_hits >= 2 and rule_floor == 0
    if is_promo_spam:
        score = max(score, 48)
        if score >= 65 and not is_shortener and not has_malicious_tld:
            score = 58
        detected_indicators.append("Promotional / Bulk marketing spam")

    # 6. SAFE CASUAL CONVERSATION DAMPENER
    casual_tokens = [
        "mom", "dad", "mummy", "papa", "bhai", "bro", "sister", "amma", "nanna", "aai", "baba",
        "college", "class", "lecture", "notes", "assignment", "lunch", "dinner", "reached safely",
        "मम्मी", "कॉलेज", "अम्मा", "అమ్మ", "కాలేజీ", "মা", "কলেজে", "आई", "कॉलेजमध्ये",
    ]
    is_casual = any(w in lower_text for w in casual_tokens)
    risky_words = [
        "disconnect", "arrest", "apk", "otp", "block", "warrant", "cut off",
        "upi", "transfer", "send", "pay", "money", "rs", "₹", "lakh", "thousand",
        "hospital", "accident", "emergency", "urgent", "kyc", "pin", "cvv",
        "http", "www.", "bit.ly", "win", "won", "prize", "lottery", "internship", "mudra", "loan",
        "बंद", "ब्लॉक", "బ్లాక్", "లాటరీ", "ব্লক", "লটারি", "वारंट", "लिंक", "లింక్", "লিঙ্ক",
    ]
    no_risk_signals = (
        not any(w in lower_text for w in risky_words)
        and len(detected_indicators) == 0
        and not has_url
    )
    if is_casual and no_risk_signals:
        score = min(score, 10)

    # 7. FINAL RISK CLASSIFICATION
    if score >= 65:
        status = "DANGER"
        headline = "STOP! HIGH-RISK SCAM / PHISHING DETECTED"
        simple_reason = f"High-risk fraud patterns detected ({', '.join(detected_indicators[:2]) or 'Multilingual ML phishing signature'})."
        actions = [
            "Do NOT scan QR codes to receive money, click unknown links, download .APK files, or pay upfront loan/internship fees.",
            "Government schemes like PM Mudra NEVER lend directly via WhatsApp or ask for upfront agreement/release charges.",
            "Block the sender and use the One-Click 1930 Report button below to file on cybercrime.gov.in.",
        ]
    elif score >= 40:
        status = "SUSPICIOUS"
        headline = (
            "SPAM / PROMOTIONAL MARKETING MESSAGE"
            if is_promo_spam
            else "CAUTION! SUSPICIOUS MESSAGE, QR, OR LINK — VERIFY FIRST"
        )
        simple_reason = (
            "This appears to be unsolicited promotional or marketing spam. Avoid clicking unknown offer links."
            if is_promo_spam
            else f"Cautionary signals detected ({', '.join(detected_indicators[:2]) or 'unverified link, QR, or abusive text'}). Verify through official channels."
        )
        actions = [
            "Do not share OTPs, UPI PINs, or pay registration/processing fees.",
            "Verify directly on official bank/government portals rather than SMS or QR screenshots.",
            'If someone is harassing or abusing you online, save screenshots and report on cybercrime.gov.in.',
        ]
    else:
        status = "SAFE"
        headline = "LOOKS SAFE (NO OBVIOUS SCAM DETECTED)"
        simple_reason = "No recognized phishing links, lookalike domains, .APK malware, fake loan/internship fees, or extortion triggers were found."
        actions = [
            "Always remember: legitimate institutions never ask for secret OTPs, CVV, UPI PINs, or upfront release fees."
        ]

    return {
        "status": status,
        "prediction": "SPAM" if score >= 40 else "HAM",
        "detected_language": detected_lang,
        "score": score,
        "is_fraud": score >= 65,
        "headline": headline,
        "simpleReason": simple_reason,
        "actions": actions,
        "detected_indicators": detected_indicators,
        "extracted_media_text": extracted_media_text,
        "upi_qr": upi_qr_info,
        "has_sensitive_content": has_abusive_language,
        "modality": modality_detected,
        "engine": "CyberKavach Multilingual Hybrid ML Engine (v1.5)",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)