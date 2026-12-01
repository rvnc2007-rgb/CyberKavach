# backend/test_multilingual.py
import os
import unicodedata
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "ml_model.joblib")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Trained model not found at {MODEL_PATH}. Run train.py first.")

model = joblib.load(MODEL_PATH)

# Brand-new unseen messages (different wording from generate_multilingual_data.py)
TEST_CASES = [
    # Hindi (Native + Hinglish)
    ("SPAM", "hi", "आपका SBI खाता आज रात बंद हो जाएगा, अभी KYC लिंक पर क्लिक कर OTP डालें।"),
    ("HAM",  "hi", "माँ मैं शाम को 6 बजे तक घर पहुँच जाऊँगा, खाना बना रखना।"),
    ("SPAM", "hi-Latn", "Aapne 10 lakh lucky draw jeeta hai, turant processing fee bhejein."),
    ("HAM",  "hi-Latn", "Bhai kal morning 9 baje lab hai, notes le aana."),

    # Telugu (Native + Tenglish)
    ("SPAM", "te", "మీ బ్యాంక్ ఖాతా బ్లాక్ అవుతుంది, వెంటనే ఈ లింక్ క్లిక్ చేసి OTP పంపండి."),
    ("HAM",  "te", "అమ్మ నేను కాలేజీ నుండి ఇప్పుడే బయలుదేరాను, సాయంత్రం వస్తాను."),
    ("SPAM", "te-Latn", "Mee current bill unpaid undi, night 9 ki power cut chestharu, ventane call cheyandi."),
    ("HAM",  "te-Latn", "Bro repu class ki vastunnava? Record book submit cheyali."),

    # Bengali (Native + Banglish)
    ("SPAM", "bn", "আপনার ব্যাংক অ্যাকাউন্ট আজ ব্লক হয়ে যাবে, লিঙ্কে ক্লিক করে OTP দিন।"),
    ("HAM",  "bn", "মা আমি নিরাপদে কলেজে পৌঁছে গেছি, রাতে ফোন করব।"),
    ("SPAM", "bn-Latn", "Apnar lottery te 20 lakh taka legeche, prize pete fee pathan."),
    ("HAM",  "bn-Latn", "Kal sokale college e dekha hobe, time moto asis."),

    # Marathi (Native + Marathlish)
    ("SPAM", "mr", "तुमचे बँक खाते आज ब्लॉक होईल, लगेच लिंकवर क्लिक करून OTP द्या."),
    ("HAM",  "mr", "आई मी सुरक्षित पोहोचलो आहे, संध्याकाळी फोन करतो."),
    ("SPAM", "mr-Latn", "Tumche light bill bharlele nahi, aaj ratri connection cut hoil, challan.apk install kara."),
    ("HAM",  "mr-Latn", "Udya sakali lecture la bhetu, notes gheun ye."),

    # English
    ("SPAM", "en", "URGENT: Your electricity will be disconnected tonight. Download bill.apk immediately."),
    ("HAM",  "en", "Your login OTP is 492018. Do not share this with anyone."),
]

correct = 0
print(f"{'EXPECTED':8s} | {'PRED':6s} | {'PROB':6s} | {'LANG':8s} | RESULT & MESSAGE")
print("-" * 100)

for expected, lang, msg in TEST_CASES:
    norm = unicodedata.normalize("NFC", msg)
    prob = float(model.predict_proba([norm])[0][1])
    pred = "SPAM" if prob >= 0.50 else "HAM"
    is_pass = pred == expected
    correct += int(is_pass)
    status = "PASS" if is_pass else "FAIL"
    print(f"{expected:8s} | {pred:6s} | {prob:6.2f} | {lang:8s} | [{status}] {msg[:52]}")

print("-" * 100)
print(f"Unseen Multilingual Score: {correct}/{len(TEST_CASES)} ({correct / len(TEST_CASES) * 100:.1f}%)")