# backend/generate_multilingual_data.py
import os
import random
import unicodedata
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_CSV = os.path.join(BASE_DIR, "data", "raw", "multilingual_scam_dataset.csv")


def build_templates():
    # (language, label: 1=SCAM/SPAM, 0=SAFE/HAM, base_text)
    items = [
        # ================= HINDI (Native + Hinglish) =================
        ("hi", 1, "Aapka SBI bank KYC aaj expire ho raha hai. Account block hone se bachane ke liye link par click karein: bit.ly/kyc-sbi"),
        ("hi", 1, "आपका बैंक खाता KYC अपडेट न करने के कारण आज बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें और OTP दर्ज करें।"),
        ("hi", 1, "CBI aur Mumbai Police se baat kar rahe hain. Aapke Aadhaar parcel mein drugs mile hain, digital arrest ke liye call cut na karein."),
        ("hi", 1, "सीबीआई और कस्टम्स विभाग से अधिकारी बोल रहे हैं। आपके पार्सल में अवैध सामान मिला है, वीडियो कॉल पर बने रहें वरना वारंट जारी होगा।"),
        ("hi", 1, "Badhai ho! Aapne KBC lottery mein 25 lakh rupaye jeete hain. Prize claim karne ke liye registration fee bhejein."),
        ("hi", 1, "बधाई हो! आपका नंबर लकी ड्रॉ में ₹15,00,000 जीत चुका है। इनाम पाने के लिए प्रोसेसिंग फीस ट्रांसफर करें।"),
        ("hi", 1, "Ghar baithe part time job karein aur roz 4000 se 8000 kamayein. Sirf YouTube video like karein, Telegram par sampark karein."),
        ("hi", 1, "पार्ट टाइम जॉब: घर बैठे यूट्यूब वीडियो लाइक करके रोज़ ₹5,000 कमाएं। प्रीपेड टास्क के लिए टेलीग्राम पर जुड़ें।"),
        ("hi", 1, "Aapki bijli aaj raat 9:30 baje disconnect kar di jayegi kyunki pichle mahine ka bill update nahi hai. Officer ko call karein."),
        ("hi", 1, "आपका बिजली कनेक्शन आज रात 9 बजे काट दिया जाएगा। तुरंत दिए गए नंबर पर बात करें या RTO_Challan.apk इंस्टॉल करें।"),
        ("hi", 1, "Traffic e-challan pending hai, gaadi seize ho sakti hai. Challan app download karein: challan-pay.apk"),
        ("hi", 1, "Papa main hospital mein admit hoon, urgent accident ho gaya hai, jaldi se 20000 UPI par bhej do."),

        ("hi", 0, "Mummy main college safely pahunch gaya hoon, shaam ko call karta hoon."),
        ("hi", 0, "मम्मी मैं कॉलेज सुरक्षित पहुँच गया हूँ, शाम को बात करता हूँ।"),
        ("hi", 0, "Aapka Swiggy order OTP 482910 hai. Kisi ke saath share na karein."),
        ("hi", 0, "आपके खाते से ₹320 UPI के माध्यम से सफलतापूर्वक भुगतान किया गया है।"),
        ("hi", 0, "Kal dopahar 2 baje project meeting hai, notes tayar rakhna."),
        ("hi", 0, "Aaj lunch mein kya khana hai? Ghar jaldi aana."),

        # ================= TELUGU (Native + Tenglish) =================
        ("te", 1, "Mee bank account KYC ee roju expire avuthundi. Account block avvakunda ee link click chesi OTP ivvandi."),
        ("te", 1, "మీ బ్యాంక్ ఖాతా KYC ఈరోజు ముగుస్తుంది. అకౌంట్ బ్లాక్ కాకుండా వెంటనే లింక్ క్లిక్ చేసి వివరాలు అప్‌డేట్ చేయండి."),
        ("te", 1, "Meeru CBI / Police officer tho matladuthunnaru. Mee parcel lo drugs dorikayi, digital arrest call cut cheyakandi."),
        ("te", 1, "మేము సైబర్ క్రైమ్ / CBI పోలీసుల నుండి మాట్లాడుతున్నాము. మీ పేరు మీద పార్శిల్‌లో అక్రమ వస్తువులు ఉన్నాయి, వీడియో కాల్ కట్ చేయవద్దు."),
        ("te", 1, "Mee phone number ki 25 lakhs lottery vachindi. Prize claim cheyadaniki fee pay cheyandi."),
        ("te", 1, "అభినందనలు! మీ నంబర్‌కు ₹20 లక్షల లాటరీ తగిలింది. బహుమతి పొందడానికి రిజిస్ట్రేషన్ ఫీజు చెల్లించండి."),
        ("te", 1, "Inti nundi part time job chesi roju 5000 sampadinchandi. Telegram lo join ayyi task complete cheyandi."),
        ("te", 1, "పార్ట్ టైమ్ జాబ్: ఇంట్లో నుండే యూట్యూబ్ వీడియోలు లైక్ చేస్తూ రోజుకు ₹4,000 సంపాదించండి. టెలిగ్రామ్‌లో సంప్రదించండి."),
        ("te", 1, "Mee current bill update avaledu, ee roju night 9 ki power cut chestharu. Ventane call cheyandi."),
        ("te", 1, "మీ కరెంట్ బిల్లు అప్‌డేట్ కాలేదు, ఈ రాత్రి 9 గంటలకు విద్యుత్ నిలిపివేయబడుతుంది. Traffic_Challan.apk ఇన్‌స్టాల్ చేయండి."),
        ("te", 1, "Nanna naku accident ayyindi hospital lo unnanu, urgent ga 15000 UPI cheyandi."),

        ("te", 0, "Amma nenu college ki safe ga vellanu, evening call chesthanu."),
        ("te", 0, "అమ్మ నేను కాలేజీకి క్షేమంగా చేరుకున్నాను, సాయంత్రం ఫోన్ చేస్తాను."),
        ("te", 0, "Mee OTP 739204. Evaritho share cheyakandi."),
        ("te", 0, "మీ ఖాతా నుండి UPI ద్వారా ₹650 చెల్లించబడింది."),
        ("te", 0, "Repu morning 10 ki lab exam undi, record book teesukura."),
        ("te", 0, "Lunch ayinda? Evaru ayina OTP adigithe cheppaku."),

        # ================= BENGALI (Native + Banglish) =================
        ("bn", 1, "Apnar bank account KYC ajke expire hobe. Account block hotey parey, link e click kore OTP din."),
        ("bn", 1, "আপনার ব্যাংক অ্যাকাউন্টের KYC আজ শেষ হচ্ছে। অ্যাকাউন্ট ব্লক এড়াতে লিঙ্কে ক্লিক করে তথ্য আপডেট করুন।"),
        ("bn", 1, "Ami CBI / Police bolchi. Apnar parcel e illegal jinish ache, digital arrest call katben na."),
        ("bn", 1, "আমরা সাইবার পুলিশ ও কাস্টমস থেকে বলছি। আপনার পার্সেলে নিষিদ্ধ সামগ্রী পাওয়া গেছে, ভিডিও কল কাটবেন না।"),
        ("bn", 1, "Abhinandan! Apnar number e 25 lakh taka lottery legeche. Taka pete processing fee pathan."),
        ("bn", 1, "অভিনন্দন! আপনার নম্বরে ₹২৫ লক্ষ টাকার লটারি লেগেছে। পুরস্কার পেতে রেজিস্ট্রেশন ফি জমা দিন।"),
        ("bn", 1, "Bari boshe part time kaj kore din e 4000 taka aay korun. Telegram e message korun."),
        ("bn", 1, "পার্ট টাইম কাজ: বাড়ি বসে ইউটিউব ভিডিও লাইক করে রোজ ₹৪,০০০ আয় করুন। টেলিগ্রামে যোগাযোগ করুন।"),
        ("bn", 1, "Apnar electric bill update hoyni, aj rate 9 taray line kete debe. Challan.apk install korun."),
        ("bn", 1, "আপনার ইলেকট্রিক বিল আপডেট হয়নি, আজ রাত ৯টায় সংযোগ বিচ্ছিন্ন করা হবে। Traffic_EChallan.apk ডাউনলোড করুন।"),
        ("bn", 1, "Baba amar accident hoyeche hospital e achi, urgent 12000 UPI kore dao."),

        ("bn", 0, "Ma ami college e safe e pouchhe gechi, bikale phone korbo."),
        ("bn", 0, "মা আমি কলেজে নিরাপদে পৌঁছে গেছি, বিকেলে ফোন করব।"),
        ("bn", 0, "Apnar OTP holo 918273. Karor sathe share korben na."),
        ("bn", 0, "আপনার অ্যাকাউন্ট থেকে UPI-এর মাধ্যমে ₹২৮০ ডেবিট করা হয়েছে।"),
        ("bn", 0, "Kal sokal 11 tay class ache, time moto asbe."),
        ("bn", 0, "Dinner kore nili? Bank er kono OTP karor sathe bolbi na."),

        # ================= MARATHI (Native + Marathlish) =================
        ("mr", 1, "Tumchya bank khatchi KYC aaj sampat ahe. Khate block hou naye mhanun link var click karun OTP dya."),
        ("mr", 1, "तुमच्या बँक खात्याची KYC आज संपत आहे. खाते ब्लॉक होऊ नये म्हणून लिंकवर क्लिक करून OTP द्या."),
        ("mr", 1, "Ami CBI / Police boltoy. Tumchya parcel madhe drugs sapadlet, digital arrest call cut karu naka."),
        ("mr", 1, "आम्ही सायबर पोलीस आणि कस्टम्स बोलत आहोत. तुमच्या पार्सलमध्ये बेकायदेशीर वस्तू सापडल्या आहेत, व्हिडिओ कॉल कट करू नका."),
        ("mr", 1, "Abhinandan! Tumchya number la 25 lakh chi lottery lagli ahe. Bakshis sathi fee bharavi lagel."),
        ("mr", 1, "अभिनंदन! तुमच्या नंबरला ₹२५ लाखांची लॉटरी लागली आहे. बक्षीस मिळवण्यासाठी नोंदणी शुल्क भरा."),
        ("mr", 1, "Ghara basun part time kam karun roz 4000 kamava. YouTube video like kara, Telegram var sampark sadha."),
        ("mr", 1, "पार्ट टाइम जॉब: घरी बसून यूट्यूब व्हिडिओ लाईक करून दररोज ₹४,००० कमवा. टेलिग्रामवर संपर्क साधा."),
        ("mr", 1, "Tumche light bill bharlele nahi, aaj ratri 9 vajta connection cut hoil. Challan.apk install kara."),
        ("mr", 1, "तुमचे वीज बिल अपडेट झालेले नाही, आज रात्री ९ वाजता वीज कनेक्शन तोडले जाईल. RTO_Challan.apk इन्स्टॉल करा."),
        ("mr", 1, "Aai maza apghat jhala ahe hospital madhe ahe, lavkar 18000 UPI pathav."),

        ("mr", 0, "Aai mi college madhe safe pohochlo ahe, sandhyakali call karto."),
        ("mr", 0, "आई मी कॉलेजमध्ये सुरक्षित पोहोचलो आहे, संध्याकाळी फोन करतो."),
        ("mr", 0, "Tumcha OTP 647382 ahe. Konyala hi sangu naka."),
        ("mr", 0, "तुमच्या खात्यातून UPI द्वारे ₹५२० रक्कम डेबिट झाली आहे."),
        ("mr", 0, "Udya sakali 9:30 la lecture ahe, notes gheun ye."),
        ("mr", 0, "Jevan jhale ka? Konala hi UPI PIN sangu nako."),

        # ================= ENGLISH (Baseline) =================
        ("en", 1, "URGENT: Your bank account PAN KYC expires today. Account will be suspended. Verify at bit.ly/kyc-now"),
        ("en", 1, "CBI and Cyber Police alert: A parcel with illegal items is in your name. Do not disconnect digital arrest call."),
        ("en", 1, "Congratulations! You won Rs 25,00,000 in KBC lucky draw. Pay processing fee to claim prize."),
        ("en", 1, "Part time job: Earn Rs 5000 daily liking YouTube videos. Join Telegram group for prepaid tasks."),
        ("en", 1, "Your electricity power will be disconnected tonight at 9:30 PM due to unpaid bill. Install bill.apk"),
        ("en", 1, "Dad I had an accident and I am in the hospital, urgently send Rs 25000 via UPI."),

        ("en", 0, "Mom, reached college safely. Will call you after class."),
        ("en", 0, "Your OTP for login is 839201. Valid for 10 minutes. Do not share with anyone."),
        ("en", 0, "Rs 240 debited from your bank account via UPI. If not done by you, call your bank."),
        ("en", 0, "Reminder: Team project review is scheduled tomorrow at 3 PM."),
    ]

    scam_suffixes = {
        "hi": ["", " Turant karwai karein.", " Link par abhi click karein."],
        "te": ["", " Ventane charyalu teesukondi.", " Ee link ipude click cheyandi."],
        "bn": ["", " Taratari byabostha nin.", " Link e ekhuni click korun."],
        "mr": ["", " Lavkar karwai kara.", " Link var lagech click kara."],
        "en": ["", " Act immediately.", " Click the link right now."],
    }
    safe_suffixes = {
        "hi": ["", " Aaram se rehna.", " Sham ko milte hain."],
        "te": ["", " Jagrattha ga undu.", " Sayantram kaluddam."],
        "bn": ["", " Sabdhane thako.", " Bikale dekha hobe."],
        "mr": ["", " Kalji ghe.", " Sandhyakali bhetu."],
        "en": ["", " Take care.", " Talk to you later."],
    }

    rows = []
    rng = random.Random(42)
    for lang, label, base in items:
        base = unicodedata.normalize("NFC", base)
        rows.append({"language": lang, "text": base, "label": label})
        suffix_pool = scam_suffixes[lang] if label == 1 else safe_suffixes[lang]
        for sfx in suffix_pool[1:]:
            rows.append({"language": lang, "text": f"{base} {sfx}".strip(), "label": label})
        alt = base.replace("!", ".").replace("?", ".")
        if rng.random() < 0.7:
            rows.append({"language": lang, "text": alt, "label": label})

    df = pd.DataFrame(rows).drop_duplicates(subset=["language", "text", "label"]).reset_index(drop=True)
    return df


def main():
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    df = build_templates()
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    print(f"Saved {len(df)} multilingual samples to {OUTPUT_CSV}")
    print("\nCounts by language and label (0=HAM, 1=SPAM/SCAM):")
    print(df.groupby(["language", "label"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()