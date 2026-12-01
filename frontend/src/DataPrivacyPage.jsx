import React from 'react';
import { ShieldCheck, Lock, ArrowLeft, ArrowRight, CheckCircle2 } from 'lucide-react';

const PRIVACY_CONTENT = {
  en: {
    buttonLabel: 'Your Data & Privacy',
    badge: 'Data & Privacy Promise',
    title: 'How Your Data Is Handled',
    subtitle: 'Simple, clear points explaining what happens to your information when you use CyberKavach.',
    backBtn: 'Back to Scam Checker',
    points: [
      {
        title: 'We never ask for secret banking details',
        text: 'CyberKavach never asks for or stores your bank password, ATM PIN, CVV, OTP, or UPI PIN.'
      },
      {
        title: 'Checked only to give you a safety result',
        text: 'Any SMS, phone number, link, screenshot, or audio you check is used only to detect scams and show you safety advice.'
      },
      {
        title: 'Works privately even if the server is offline',
        text: 'If the backend AI server is unavailable, your browser runs a local check directly on your own device without sending data out.'
      },
      {
        title: 'Your Citizen Reports stay in your browser',
        text: 'Scam experiences you register are saved locally in your browser storage. You can edit or permanently delete them anytime.'
      },
      {
        title: 'Location is optional and only for language',
        text: 'If you allow location access, it is used only once to pick your regional Indian language. If you deny it, the app stays in English and you can switch anytime.'
      },
      {
        title: 'Zero selling or advertising',
        text: 'We do not sell your messages, phone numbers, or reports to advertisers or third-party marketers.'
      }
    ],
    footerNote: 'Tip: Even on trusted websites, never type your real OTP or UPI PIN into any form.'
  },
  hi: {
    buttonLabel: 'आपका डेटा और गोपनीयता',
    badge: 'डेटा और गोपनीयता वादा',
    title: 'आपका डेटा कैसे संभाला जाता है',
    subtitle: 'साइबरकवच का उपयोग करते समय आपकी जानकारी के साथ क्या होता है, आसान भाषा में समझें।',
    backBtn: 'स्कैम चेकर पर वापस जाएं',
    points: [
      {
        title: 'हम कभी गुप्त बैंकिंग जानकारी नहीं मांगते',
        text: 'साइबरकवच कभी आपका बैंक पासवर्ड, ATM PIN, CVV, OTP या UPI PIN नहीं मांगता और न ही सेव करता है।'
      },
      {
        title: 'केवल सुरक्षा परिणाम दिखाने के लिए जांच',
        text: 'आप जो भी SMS, फोन नंबर, लिंक, स्क्रीनशॉट या ऑडियो जांचते हैं, उसका उपयोग केवल स्कैम पहचानने और सुरक्षा सलाह देने के लिए होता है।'
      },
      {
        title: 'सर्वर बंद होने पर भी निजी रूप से काम करता है',
        text: 'यदि बैकएंड सर्वर उपलब्ध न हो, तो आपका ब्राउज़र बिना बाहर डेटा भेजे सीधे आपके डिवाइस पर जांच करता है।'
      },
      {
        title: 'आपकी नागरिक रिपोर्ट आपके ब्राउज़र में रहती है',
        text: 'आप जो स्कैम अनुभव दर्ज करते हैं वे आपके अपने ब्राउज़र में सेव होते हैं। आप उन्हें कभी भी बदल या हटा सकते हैं।'
      },
      {
        title: 'लोकेशन वैकल्पिक है और केवल भाषा के लिए है',
        text: 'अनुमति देने पर लोकेशन का उपयोग केवल आपकी क्षेत्रीय भारतीय भाषा चुनने के लिए होता है। आप ऊपर से भाषा कभी भी बदल सकते हैं।'
      },
      {
        title: 'कोई बिक्री या विज्ञापन नहीं',
        text: 'हम आपके संदेश, फोन नंबर या रिपोर्ट किसी विज्ञापन कंपनी को नहीं बेचते।'
      }
    ],
    footerNote: 'सुझाव: किसी भी वेबसाइट या फॉर्म में कभी अपना असली OTP या UPI PIN न डालें।'
  },
  te: {
    buttonLabel: 'మీ డేటా & గోప్యత',
    badge: 'డేటా & గోప్యత హామీ',
    title: 'మీ డేటాను మేము ఎలా నిర్వహిస్తాము',
    subtitle: 'మీరు సైబర్‌కవచ్ ఉపయోగించినప్పుడు మీ సమాచారం ఎలా ఉపయోగించబడుతుందో సులభమైన భాషలో తెలుసుకోండి.',
    backBtn: 'స్కామ్ చెకర్‌కు తిరిగి వెళ్ళండి',
    points: [
      {
        title: 'రహస్య బ్యాంకింగ్ వివరాలు ఎప్పుడూ అడగము',
        text: 'సైబర్‌కవచ్ మీ బ్యాంక్ పాస్‌వర్డ్, ATM PIN, CVV, OTP లేదా UPI PIN ఎప్పుడూ అడగదు మరియు సేవ్ చేయదు.'
      },
      {
        title: 'భద్రతా ఫలితం చూపించడానికి మాత్రమే తనిఖీ',
        text: 'మీరు తనిఖీ చేసే SMS, ఫోన్ నంబర్, లింక్, స్క్రీన్‌షాట్ లేదా ఆడియో కేవలం స్కామ్ గుర్తించి సలహా ఇవ్వడానికి మాత్రమే ఉపయోగించబడుతుంది.'
      },
      {
        title: 'సర్వర్ ఆఫ్‌లైన్‌లో ఉన్నా ప్రైవేట్‌గా పనిచేస్తుంది',
        text: 'బ్యాకెండ్ సర్వర్ అందుబాటులో లేకపోతే, మీ బ్రౌజర్ డేటాను బయటకు పంపకుండానే నేరుగా మీ డివైస్‌లో తనిఖీ చేస్తుంది.'
      },
      {
        title: 'మీ పౌర ఫిర్యాదులు మీ బ్రౌజర్‌లోనే ఉంటాయి',
        text: 'మీరు నమోదు చేసిన స్కామ్ అనుభవాలు మీ బ్రౌజర్ స్టోరేజ్‌లోనే సేవ్ అవుతాయి. వాటిని మీరు ఎప్పుడైనా మార్చవచ్చు లేదా తొలగించవచ్చు.'
      },
      {
        title: 'లొకేషన్ ఐచ్ఛికం — కేవలం భాష కోసమే',
        text: 'మీరు అనుమతి ఇస్తే మాత్రమే ప్రాంతీయ భాషను ఎంచుకోవడానికి లొకేషన్ ఉపయోగించబడుతుంది. మీరు ఎప్పుడైనా భాషను మార్చుకోవచ్చు.'
      },
      {
        title: 'డేటా అమ్మకం లేదా ప్రకటనలు లేవు',
        text: 'మేము మీ సందేశాలు, ఫోన్ నంబర్లు లేదా ఫిర్యాదులను ఏ ప్రకటనదారులకు అమ్మము.'
      }
    ],
    footerNote: 'సూచన: ఏ వెబ్‌సైట్‌లోనైనా మీ అసలు OTP లేదా UPI PIN ఎప్పుడూ నమోదు చేయకండి.'
  },
  bn: {
    buttonLabel: 'আপনার ডেটা ও গোপনীয়তা',
    badge: 'ডেটা ও গোপনীয়তা প্রতিশ্রুতি',
    title: 'আপনার ডেটা কীভাবে পরিচালিত হয়',
    subtitle: 'সাইবারকবচ ব্যবহার করার সময় আপনার তথ্য কীভাবে ব্যবহৃত হয় তা সহজ ভাষায় জানুন।',
    backBtn: 'স্ক্যাম চেকারে ফিরে যান',
    points: [
      {
        title: 'আমরা কখনো গোপন ব্যাংকিং তথ্য চাই না',
        text: 'সাইবারকবচ কখনো আপনার ব্যাংক পাসওয়ার্ড, ATM PIN, CVV, OTP বা UPI PIN চায় না বা সংরক্ষণ করে না।'
      },
      {
        title: 'শুধুমাত্র নিরাপত্তার ফলাফল দেখাতে যাচাই করা হয়',
        text: 'আপনি যে SMS, ফোন নম্বর, লিঙ্ক, স্ক্রিনশট বা অডিও যাচাই করেন তা কেবল স্ক্যাম শনাক্ত ও পরামর্শ দিতে ব্যবহৃত হয়।'
      },
      {
        title: 'সার্ভার অফলাইনে থাকলেও ব্যক্তিগতভাবে কাজ করে',
        text: 'ব্যাকএন্ড সার্ভার বন্ধ থাকলে আপনার ব্রাউজার বাইরে ডেটা না পাঠিয়েই আপনার ডিভাইসে স্থানীয়ভাবে যাচাই করে।'
      },
      {
        title: 'নাগরিক রিপোর্ট আপনার ব্রাউজারেই থাকে',
        text: 'আপনার নথিভুক্ত স্ক্যাম অভিজ্ঞতাগুলো আপনার নিজের ব্রাউজারে সংরক্ষিত থাকে। আপনি যেকোনো সময় এগুলো সম্পাদনা বা মুছতে পারেন।'
      },
      {
        title: 'লোকেশন ঐচ্ছিক ও কেবল ভাষার জন্য',
        text: 'অনুমতি দিলে কেবল আপনার আঞ্চলিক ভাষা বেছে নিতে লোকেশন ব্যবহৃত হয়। আপনি যেকোনো সময় ভাষা পরিবর্তন করতে পারেন।'
      },
      {
        title: 'কোনো বিক্রি বা বিজ্ঞাপন নেই',
        text: 'আমরা আপনার বার্তা, ফোন নম্বর বা রিপোর্ট কোনো বিজ্ঞাপনদাতার কাছে বিক্রি করি না।'
      }
    ],
    footerNote: 'পরামর্শ: কোনো ওয়েবসাইট বা ফর্মে কখনো আপনার আসল OTP বা UPI PIN দেবেন না।'
  },
  mr: {
    buttonLabel: 'तुमचा डेटा आणि गोपनीयता',
    badge: 'डेटा आणि गोपनीयता हमी',
    title: 'तुमचा डेटा कसा हाताळला जातो',
    subtitle: 'सायबरकवच वापरताना तुमच्या माहितीचे काय होते हे अगदी सोप्या भाषेत समजून घ्या.',
    backBtn: 'स्कॅम चेकरवर परत जा',
    points: [
      {
        title: 'आम्ही कधीही गुप्त बँकिंग माहिती मागत नाही',
        text: 'सायबरकवच कधीही तुमचा बँक पासवर्ड, ATM PIN, CVV, OTP किंवा UPI PIN मागत नाही किंवा साठवत नाही.'
      },
      {
        title: 'फक्त सुरक्षिततेचा निकाल दाखवण्यासाठी तपासणी',
        text: 'तुम्ही तपासलेला कोणताही SMS, फोन नंबर, लिंक, स्क्रीनशॉट किंवा ऑडिओ फक्त फसवणूक ओळखण्यासाठी आणि सल्ला देण्यासाठी वापरला जातो.'
      },
      {
        title: 'सर्व्हर बंद असला तरी खाजगीरीत्या काम करते',
        text: 'बॅकएंड सर्व्हर उपलब्ध नसल्यास तुमचा ब्राउझर बाहेर डेटा न पाठवता थेट तुमच्या डिव्हाइसवर तपासणी करतो.'
      },
      {
        title: 'तुमच्या नागरिक तक्रारी तुमच्या ब्राउझरमध्ये राहतात',
        text: 'तुम्ही नोंदवलेले अनुभव तुमच्या ब्राउझरमध्ये जतन होतात. तुम्ही ते कधीही संपादित करू किंवा काढून टाकू शकता.'
      },
      {
        title: 'लोकेशन ऐच्छिक आहे आणि फक्त भाषेसाठी आहे',
        text: 'परवानगी दिल्यास फक्त तुमची प्रादेशिक भाषा निवडण्यासाठी लोकेशन वापरले जाते. तुम्ही कधीही भाषा बदलू शकता.'
      },
      {
        title: 'विक्री किंवा जाहिराती नाहीत',
        text: 'आम्ही तुमचे संदेश, फोन नंबर किंवा तक्रारी कोणत्याही जाहिरातदारांना विकत नाही.'
      }
    ],
    footerNote: 'टीप: कोणत्याही वेबसाइटवर किंवा फॉर्ममध्ये तुमचा खरा OTP किंवा UPI PIN कधीही टाकू नका.'
  }
};

/**
 * Left-side floating edge button (text + arrow mark) synced with webpage language.
 */
export function DataPrivacyFloatingButton({ lang, activeTab, onClick }) {
  const content = PRIVACY_CONTENT[lang] || PRIVACY_CONTENT.en;
  const isActive = activeTab === 'privacy';

  return (
    <button
      type="button"
      onClick={onClick}
      className={`fixed left-0 top-1/2 -translate-y-1/2 z-40 group flex items-center gap-2 pl-3 pr-3.5 py-2.5 rounded-r-2xl shadow-xl border-y-2 border-r-2 transition-all duration-200 hover:pl-4 ${
        isActive
          ? 'bg-emerald-500 text-slate-950 border-white font-black'
          : 'bg-slate-900/95 hover:bg-slate-800 text-white border-emerald-400 font-extrabold'
      }`}
      title={content.buttonLabel}
    >
      <Lock
        className={`w-4 h-4 shrink-0 ${
          isActive ? 'text-slate-950' : 'text-emerald-400'
        }`}
      />
      <span className="text-xs sm:text-sm whitespace-nowrap">
        {content.buttonLabel}
      </span>
      <ArrowRight className="w-4 h-4 shrink-0 transition-transform group-hover:translate-x-1" />
    </button>
  );
}

/**
 * Full synced Data Handling & Privacy page (translates automatically with `lang`).
 */
export function DataPrivacyPage({ lang, onBack }) {
  const content = PRIVACY_CONTENT[lang] || PRIVACY_CONTENT.en;

  return (
    <div className="space-y-6">
      <div className="bg-slate-900 text-white rounded-3xl p-6 shadow-xl border-2 border-emerald-500 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 bg-emerald-500/20 border border-emerald-400/40 text-emerald-300 text-xs font-black px-3 py-1 rounded-full uppercase">
            <Lock className="w-3.5 h-3.5" />
            <span>{content.badge}</span>
          </div>
          <h2 className="text-2xl md:text-3xl font-black tracking-tight">
            {content.title}
          </h2>
          <p className="text-sm text-slate-300 font-medium">{content.subtitle}</p>
        </div>

        <button
          type="button"
          onClick={onBack}
          className="bg-white hover:bg-slate-100 text-slate-900 font-extrabold text-xs md:text-sm px-4 py-2.5 rounded-xl flex items-center gap-2 shrink-0 shadow"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>{content.backBtn}</span>
        </button>
      </div>

      <div className="bg-white rounded-3xl shadow-md border border-slate-200 p-5 md:p-7 space-y-4">
        <ul className="space-y-4">
          {content.points.map((pt, index) => (
            <li
              key={index}
              className="flex items-start gap-3.5 bg-slate-50 border border-slate-200 rounded-2xl p-4"
            >
              <div className="bg-emerald-100 text-emerald-700 w-8 h-8 rounded-full flex items-center justify-center font-black text-sm shrink-0 mt-0.5">
                {index + 1}
              </div>
              <div className="space-y-1">
                <h3 className="font-extrabold text-slate-900 text-base flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                  <span>{pt.title}</span>
                </h3>
                <p className="text-sm text-slate-700 font-medium leading-relaxed">
                  {pt.text}
                </p>
              </div>
            </li>
          ))}
        </ul>

        <div className="bg-emerald-50 border-2 border-emerald-200 rounded-2xl p-4 flex items-center gap-3 text-emerald-950 font-extrabold text-sm">
          <ShieldCheck className="w-6 h-6 text-emerald-600 shrink-0" />
          <span>{content.footerNote}</span>
        </div>
      </div>
    </div>
  );
}