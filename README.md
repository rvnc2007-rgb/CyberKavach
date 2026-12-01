# 🛡️ CyberKavach AI

**Public Cyber Fraud, Spam Call, Phishing & Scam Awareness Portal**

CyberKavach AI is an interactive full-stack cyber-safety platform designed to help everyday citizens recognize online scams, analyze suspicious SMS/WhatsApp messages, inspect phone numbers and links, explore 10-year Indian cybercrime trends, report scam incidents, and access official government reporting portals.

---

## ✨ Key Features

### 1. 🔍 Multilingual Scam, Spam & Telecom Checker
- **Multilingual ML Classification (`SPAM` vs. `HAM`):** Powered by a scikit-learn `FeatureUnion` pipeline (Unicode-aware Word TF-IDF + Character N-Gram TF-IDF + calibrated `SGDClassifier`) trained across **English, Hindi (Native & Hinglish), Telugu (Native & Tenglish), Bengali (Native & Banglish), and Marathi (Native & Marathlish)**.
- **URL Structure & Brand-Spoofing Inspector:** Parses links using `urllib.parse` / `URL` to flag direct IPv4 links, `@` host tricks, punycode (`xn--`) homographs, URL shorteners (`bit.ly`, `tinyurl.com`, etc.), high-risk TLDs (`.xyz`, `.top`, `.apk`, etc.), and lookalike domains impersonating Indian banks, UPI apps, IRCTC, EPFO, Parivahan, Internshala, and AICTE.
- **Indian Scam Pattern Guardrails:** Detects fake **Internship / Fee-for-Offer** scams, **"Digital Arrest"** CBI/Police/Customs impersonation, **Electricity Disconnection** threats, **Bank KYC / PAN suspension** traps, **UPI QR / PIN receive-money** scams, **Traffic E-Challan `.APK`** malware, and **Telegram/WhatsApp part-time task** scams.
- **Telecom & Caller ID Intelligence:** Validates genuine 10-digit Indian mobile numbers (`6–9` series), STD landlines, `1800/1860` toll-free numbers, `160`-series official service headers, and emergency helplines (`1930`, `112`), while flagging high-risk foreign prefixes (`+92`, `+855`, `+856`, `+84`, `+62`, `+234`) and low-entropy spoofed VoIP caller IDs.
- **Multimodal & Offline Resilience:** Supports screenshot OCR (`pytesseract` with Indic packs), call audio transcription (`SpeechRecognition`), browser voice input, and an automatic client-side fallback engine (`mFraudEngine.js`) if the FastAPI backend is offline.

### 2. 🌐 Regional Language Localization & Data Privacy Transparency
- **5-Language Interface:** Supports **English, हिन्दी (Hindi), বাংলা (Bengali), मराठी (Marathi), and తెలుగు (Telugu)** with automatic location-based language detection and live UI/content translation.
- **Left-Side Floating "Your Data & Privacy" Drawer/Page:** Explains in plain, point-wise language how user inputs, browser storage, and optional geolocation are handled—synced live with the selected webpage language.

### 3. 🚨 Live Trending Scams & Citizen Incident Ledger
- **Community Scam Reporting:** Citizens can register, edit, delete, and attach screenshot proof to scam experiences organized by year and month.
- **Automatic Pattern Promotion:** When 3 or more citizens report the same scam category, the Pattern Monitor automatically promotes it to the **Trending Scams** feed and flags reported scammer numbers in the Scam Checker.

### 4. 📊 10-Year Cybercrime & Telecom Trend Explorer (2017–2026)
- Interactive year-by-year bar charts comparing overall cyber fraud losses, domestic scam calls vs. international VoIP callers, SIM blocks, and channel-wise breakdowns.

### 5. 💬 Interactive Case Investigator & Official Portals Directory
- **Guided Case Investigator Chatbot:** Step-by-step triage for UPI/card fraud ("Golden Hour" freeze steps), Digital Arrest calls, `.APK` malware exposure, and blackmail.
- **Official National Cyber Portals Directory:** Filterable quick-access directory for **NCRP (`cybercrime.gov.in`)**, **Sanchar Saathi / Chakshu**, **Cyber Swachhta Kendra**, **CERT-In**, **NCIIPC**, **CyTrain**, and **I4C SAMANVAYA**.

---

## 🗂️ Project Structure

```text
CyberKavach/
├── backend/
│   ├── data/
│   │   ├── raw/                        # Raw multilingual, UCI SMS & Indian scam datasets
│   │   └── processed/                  # Generated unified_dataset.csv
│   ├── models/
│   │   └── ml_model.joblib             # Trained multilingual Word+Char TF-IDF + SGD model
│   ├── generate_multilingual_data.py   # Generates native + transliterated Indic scam/ham samples
│   ├── prepare_data.py                 # Normalizes Unicode (NFC), merges & deduplicates datasets
│   ├── train.py                        # Stratified train/test split, balancing, training & evaluation
│   ├── test_multilingual.py            # Unseen multilingual verification test suite
│   ├── main.py                         # FastAPI server (/api/analyze) with ML + URL + Telecom rules
│   └── requirements.txt                # Python dependencies
│
└── frontend/
    ├── src/
    │   ├── App.jsx                     # Main React application & multi-tab UI
    │   ├── DataPrivacyPage.jsx         # Left floating privacy button & translated data-handling page
    │   ├── mFraudEngine.js             # Client-side multilingual, URL & telecom fallback engine
    │   ├── translations.js             # Localization dictionaries, geolocation & translation cache
    │   └── main.jsx                    # React DOM entry point
    ├── index.html                      # HTML entry with Tailwind CSS CDN
    ├── package.json                    # Frontend dependencies & Vite scripts
    └── vite.config.js                  # Vite configuration
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+**
- **Node.js 20+** and **npm**
- *(Optional)* **Tesseract OCR** (with `eng`, `hin`, `tel`, `ben`, `mar` language data) for extracting text from uploaded screenshots.

---

### 1. Backend Setup, Model Training & Server

```bash
cd CyberKavach/backend

# Create and activate a virtual environment (recommended)
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
# source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

#### Train & Evaluate the Multilingual ML Model
*(Optional: Place the UCI SMS Spam Collection `SMSSpamCollection` or `uci_sms_spam.csv` inside `backend/data/raw/` before running `prepare_data.py` to enrich English SMS coverage.)*

```bash
# 1. Generate multilingual Hindi, Telugu, Bengali, Marathi & English samples
python generate_multilingual_data.py

# 2. Merge, clean, NFC-normalize, and deduplicate all raw datasets
python prepare_data.py

# 3. Split (80/20 stratified), train Word+Char TF-IDF + SGDClassifier, and evaluate per language
python train.py

# 4. Run the unseen multilingual test suite
python test_multilingual.py
```

#### Start the FastAPI Server
```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
The API will be available at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).

---

### 2. Frontend Setup & Development Server

Open a second terminal:

```bash
cd CyberKavach/frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```

Open **`http://localhost:5173`** in your browser.

*(Optional)* Create a `.env` file inside `frontend/` if your backend runs on a custom host/port:
```env
VITE_API_URL=http://127.0.0.1:8000
```

---

## 🔌 API Reference

### `POST /api/analyze`
Analyzes text, phone numbers, URLs, screenshots, or audio recordings.

- **Content-Type:** `multipart/form-data`
- **Form Fields:**
  - `text` *(optional string)*: SMS, WhatsApp message, phone number, or URL.
  - `lang` *(optional string, default `"en"`)*: Active UI language code (`en`, `hi`, `te`, `bn`, `mr`).
  - `file` *(optional file)*: Image screenshot (`image/*`), audio recording (`audio/*`), or `.apk` file.

#### Sample Response
```json
{
  "status": "DANGER",
  "prediction": "SPAM",
  "detected_language": "en",
  "score": 92,
  "is_fraud": true,
  "headline": "STOP! HIGH-RISK SCAM / PHISHING DETECTED",
  "simpleReason": "High-risk fraud patterns detected (Fake internship / fee-for-offer scam).",
  "actions": [
    "Do NOT click any link, download any .APK file, pay any registration/training fee, or stay on a video call.",
    "Genuine internships, banks, utility providers, and police never demand fees or threaten arrest over chat/calls.",
    "Block the sender and report immediately on 1930 or cybercrime.gov.in."
  ],
  "detected_indicators": [
    "Fake internship / fee-for-offer scam"
  ],
  "extracted_media_text": "",
  "modality": "text",
  "engine": "CyberKavach Multilingual Hybrid ML Engine (v1.4)"
}
```

---

## 🆘 Emergency Cybercrime Helplines (India)
- **National Cyber Crime Helpline:** Dial **`1930`**
- **National Cybercrime Reporting Portal:** [cybercrime.gov.in](https://cybercrime.gov.in)
- **Report Fraudulent Calls / SMS / Lost Phones:** [sancharsaathi.gov.in](https://sancharsaathi.gov.in)

---

## ⚠️ Disclaimer
CyberKavach AI is an educational and public-awareness tool. While it combines machine learning, URL structure heuristics, and telecom prefix intelligence to flag common scams, users should always verify financial, employment, or government requests directly through official channels and never share OTPs, CVVs, or UPI PINs with anyone.