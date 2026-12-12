import { SUPPORTED_LANGUAGES } from './languages.js';
import {
  OPTION_LABELS_GROUP_1,
  PROVENANCE_TEMPLATES_GROUP_1,
  QUESTION_PROMPTS_GROUP_1,
  RATIONALE_DESCRIPTIONS_GROUP_1,
} from './localizeQuestionDataGroup1.js';
import {
  OPTION_LABELS_GROUP_2,
  PROVENANCE_TEMPLATES_GROUP_2,
  QUESTION_PROMPTS_GROUP_2,
  RATIONALE_DESCRIPTIONS_GROUP_2,
} from './localizeQuestionDataGroup2.js';

const SUPPORTED_QUESTION_LOCALES = new Set(
  SUPPORTED_LANGUAGES.map((lang) => lang.code).filter((code) => code !== 'en'),
);

export function normalizeLocaleCode(lang) {
  if (!lang || typeof lang !== 'string') return 'en';
  const base = lang.trim().toLowerCase().split(/[-_]/)[0];
  return SUPPORTED_QUESTION_LOCALES.has(base) ? base : 'en';
}

export function normalizeLookupText(text) {
  if (typeof text !== 'string') return '';
  return text.replace(/\s+/g, ' ').trim();
}

const QUESTION_PROMPTS = {
  te: {
    'Could you share the specific outcome or user workflow you expect here?':
      'ఇక్కడ మీరు ఆశిస్తున్న ఖచ్చితమైన ఫలితం లేదా యూజర్ వర్క్‌ఫ్లోను పంచుకోగలరా?',
    'Should customers complete orders or bookings directly online, or submit a request without online payment?':
      'కస్టమర్లు ఆర్డర్లు లేదా బుకింగ్‌లను నేరుగా ఆన్‌లైన్‌లో పూర్తి చేయాలా, లేదా ఆన్‌లైన్ చెల్లింపు లేకుండా అభ్యర్థనను సమర్పించాలా?',
    'Roughly how many people do you expect to use the platform at the same time?':
      'ఒకే సమయంలో సుమారు ఎంత మంది ఈ ప్లాట్‌ఫారమ్‌ను ఉపయోగిస్తారని మీరు భావిస్తున్నారు?',
    'How would you like customers to pay for their orders?':
      'కస్టమర్లు తమ ఆర్డర్లకు ఎలా చెల్లించాలని మీరు కోరుకుంటున్నారు?',
    'Who should be able to access the website?':
      'ఈ వెబ్‌సైట్‌ను ఎవరు ఉపయోగించగలగాలి?',
    'Do you need different access levels for team members or admins?':
      'టీమ్ సభ్యులు లేదా అడ్మిన్ల కోసం వేర్వేరు యాక్సెస్ స్థాయిలు అవసరమా?',
    'What kind of information or files will users need to save or upload?':
      'వినియోగదారులు ఎలాంటి సమాచారం లేదా ఫైళ్లను సేవ్ చేయాలి లేదా అప్‌లోడ్ చేయాలి?',
    'How would you like customers to receive updates about their orders?':
      'కస్టమర్లు తమ ఆర్డర్ల గురించి అప్డేట్లను ఎలా పొందాలని మీరు కోరుకుంటున్నారు?',
    'Are there any existing tools or services you want this connected to?':
      'దీనిని మీరు కనెక్ట్ చేయాలనుకుంటున్న ప్రస్తుత టూల్స్ లేదా సర్వీసులు ఏవైనా ఉన్నాయా?',
    'Will the platform handle sensitive personal, health, or financial information?':
      'ఈ ప్లాట్‌ఫారమ్ సున్నితమైన వ్యక్తిగత, ఆరోగ్య లేదా ఆర్థిక సమాచారాన్ని నిర్వహిస్తుందా?',
    'Do you already have a website domain or hosting account?':
      'మీకు ఇప్పటికే వెబ్‌సైట్ డొమైన్ లేదా హోస్టింగ్ ఖాతా ఉందా?',
    'What visual style, color palette, or brand feel would you like for the design?':
      'డిజైన్ కోసం మీరు ఎలాంటి విజువల్ స్టైల్ లేదా రంగులను కోరుకుంటున్నారు?',
    'Would you like to update items, prices, or content yourself through an admin dashboard?':
      'అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా అంశాలు, ధరలు లేదా కంటెంట్‌ను మీరే అప్‌డేట్ చేయాలనుకుంటున్నారా?',
    'Would you like to update content, items, or prices yourself through an admin dashboard?':
      'అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా కంటెంట్, అంశాలు లేదా ధరలను మీరే అప్‌డేట్ చేయాలనుకుంటున్నారా?',
    'What is your target launch timeframe, and would you prefer to launch core features first?':
      'మీరు ఎప్పటిలోగా లాంచ్ చేయాలనుకుంటున్నారు, మరియు ముందుగా ప్రధాన ఫీచర్లను లాంచ్ చేయాలనుకుంటున్నారా?',
    'We noticed conflicting rules in your brief—which behavior should apply?':
      'మీ బ్రీఫ్‌లో పరస్పర విరుద్ధమైన నియమాలు కనిపించాయి—ఏ విధానం వర్తించాలి?',
    'Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?':
      'మేము కనెక్ట్ చేయాల్సిన ప్రస్తుత టూల్స్, ఖాతాలు లేదా హోస్టింగ్ మీ వద్ద ఉన్నాయా, లేక వాటిని మేమే సెటప్ చేయాలా?',
    'What level of speed or simultaneous usage should we plan for?':
      'ఎంత వేగం లేదా ఒకేసారి ఎంతమంది వినియోగదారుల కోసం మేము ప్లాన్ చేయాలి?',
    'What specific steps or outcome should happen when users use this feature?':
      'వినియోగదారులు ఈ ఫీచర్‌ను ఉపయోగించినప్పుడు ఏ ఖచ్చితమైన దశలు లేదా ఫలితం జరగాలి?',
    'How should customers receive their orders (for example, pickup, local delivery, or shipping)?':
      'కస్టమర్లు తమ ఆర్డర్లను ఎలా పొందాలి (ఉదాహరణకు పికప్, లోకల్ డెలివరీ లేదా షిప్పింగ్)?',
    'What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?':
      'ఫాస్ట్ డెలివరీ కోసం లక్ష్య డెలివరీ సమయ వ్యవధి (ఉదాహరణకు 30 నిమిషాలు లేదా అదే రోజు) మరియు డెలివరీ పరిధి లేదా సర్వీస్ జోన్లు ఏవి వర్తించాలి?',
    'What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?':
      'కూపన్ల కోసం ఎలాంటి డిస్కౌంట్ నియమాలు వర్తించాలి (ఉదాహరణకు ఫ్లాట్ మొత్తం లేదా శాతం తగ్గింపు, కనీస ఆర్డర్ విలువ మరియు గడువు నియమాలు)?',
    'What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?':
      'మీ ప్రస్తుత ఇన్వెంటరీ లేదా పాత డేటా ప్రస్తుతం ఏ ఫార్మాట్ లేదా సిస్టమ్‌లో నిల్వ చేయబడి ఉంది (ఉదాహరణకు CSV, Excel, Tally లేదా POS సాఫ్ట్‌వేర్)?',
  },
  hi: {
    'Could you share the specific outcome or user workflow you expect here?':
      'क्या आप यहां अपेक्षित सटीक परिणाम या उपयोगकर्ता वर्कफ़्लो साझा कर सकते हैं?',
    'Should customers complete orders or bookings directly online, or submit a request without online payment?':
      'क्या ग्राहकों को ऑर्डर या बुकिंग सीधे ऑनलाइन पूरी करनी चाहिए, या बिना ऑनलाइन भुगतान के अनुरोध भेजना चाहिए?',
    'Roughly how many people do you expect to use the platform at the same time?':
      'एक ही समय में लगभग कितने लोग इस प्लेटफ़ॉर्म का उपयोग करेंगे, ऐसा आपका अनुमान है?',
    'How would you like customers to pay for their orders?':
      'ग्राहक अपने ऑर्डर का भुगतान कैसे करेंगे?',
    'Who should be able to access the website?':
      'वेबसाइट का उपयोग कौन-कौन कर सकेगा?',
    'Do you need different access levels for team members or admins?':
      'क्या टीम के सदस्यों या एडमिन के लिए अलग-अलग एक्सेस स्तर चाहिए?',
    'What kind of information or files will users need to save or upload?':
      'उपयोगकर्ताओं को किस प्रकार की जानकारी या फाइलें सेव या अपलोड करनी होंगी?',
    'How would you like customers to receive updates about their orders?':
      'ग्राहकों को उनके ऑर्डर की जानकारी कैसे मिलनी चाहिए?',
    'Are there any existing tools or services you want this connected to?':
      'क्या कोई मौजूदा टूल या सेवा है जिसे आप इससे जोड़ना चाहते हैं?',
    'Will the platform handle sensitive personal, health, or financial information?':
      'क्या यह प्लेटफॉर्म संवेदनशील व्यक्तिगत, स्वास्थ्य या वित्तीय जानकारी संभालेगा?',
    'Do you already have a website domain or hosting account?':
      'क्या आपके पास पहले से वेबसाइट डोमेन या होस्टिंग अकाउंट है?',
    'What visual style, color palette, or brand feel would you like for the design?':
      'डिज़ाइन के लिए आप किस तरह का विज़ुअल स्टाइल, रंग या ब्रांड लुक चाहते हैं?',
    'Would you like to update items, prices, or content yourself through an admin dashboard?':
      'क्या आप एडमिन डैशबोर्ड के माध्यम से आइटम, कीमतें या सामग्री स्वयं अपडेट करना चाहेंगे?',
    'Would you like to update content, items, or prices yourself through an admin dashboard?':
      'क्या आप एडमिन डैशबोर्ड के माध्यम से सामग्री, आइटम या कीमतें स्वयं अपडेट करना चाहेंगे?',
    'What is your target launch timeframe, and would you prefer to launch core features first?':
      'आपका लक्षित लॉन्च समय क्या है, और क्या आप पहले मुख्य फीचर्स लॉन्च करना चाहेंगे?',
    'We noticed conflicting rules in your brief—which behavior should apply?':
      'आपके ब्रीफ में परस्पर विरोधी नियम दिखे हैं—इनमें से कौन-सा व्यवहार लागू होना चाहिए?',
    'Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?':
      'क्या आपके पास पहले से कोई टूल, अकाउंट या होस्टिंग है जिसे आप जोड़ना चाहते हैं, या हम आपके लिए सेटअप करें?',
    'What level of speed or simultaneous usage should we plan for?':
      'हमें किस स्तर की गति या एक साथ उपयोग क्षमता की योजना बनानी चाहिए?',
    'What specific steps or outcome should happen when users use this feature?':
      'जब उपयोगकर्ता इस सुविधा का उपयोग करें तो कौन-से सटीक चरण या परिणाम होने चाहिए?',
    'How should customers receive their orders (for example, pickup, local delivery, or shipping)?':
      'ग्राहकों को उनके ऑर्डर कैसे मिलने चाहिए (उदाहरण के लिए पिकअप, लोकल डिलीवरी या शिपिंग)?',
    'What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?':
      'फास्ट डिलीवरी के लिए लक्षित डिलीवरी समय सीमा (जैसे 30 मिनट या उसी दिन) और डिलीवरी दायरा या सर्विस ज़ोन क्या होने चाहिए?',
    'What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?':
      'कूपन के लिए कौन-से डिस्काउंट नियम लागू होने चाहिए (जैसे फिक्स्ड राशि या प्रतिशत छूट, न्यूनतम ऑर्डर राशि और समाप्ति नियम)?',
    'What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?':
      'आपकी मौजूदा इन्वेंटरी या पुराना डेटा वर्तमान में किस फ़ॉर्मेट या सिस्टम में संग्रहीत है (उदाहरण के लिए CSV, Excel, Tally या POS सॉफ़्टवेयर)?',
  },
  ta: {
    'Could you share the specific outcome or user workflow you expect here?':
      'இங்கு நீங்கள் எதிர்பார்க்கும் குறிப்பிட்ட விளைவு அல்லது பயனர் செயல்முறையைப் பகிர முடியுமா?',
    'Should customers complete orders or bookings directly online, or submit a request without online payment?':
      'வாடிக்கையாளர்கள் ஆர்டர்கள் அல்லது முன்பதிவுகளை நேரடியாக ஆன்லைனில் முடிக்க வேண்டுமா, அல்லது ஆன்லைன் கட்டணம் இல்லாமல் கோரிக்கை சமர்ப்பிக்க வேண்டுமா?',
    'Roughly how many people do you expect to use the platform at the same time?':
      'ஒரே நேரத்தில் சுமார் எத்தனை பேர் இந்தத் தளத்தைப் பயன்படுத்துவார்கள் என்று எதிர்பார்க்கிறீர்கள்?',
    'How would you like customers to pay for their orders?':
      'வாடிக்கையாளர்கள் தங்கள் ஆர்டர்களுக்கு எவ்வாறு பணம் செலுத்த வேண்டும்?',
    'Who should be able to access the website?':
      'இணையதளத்தை யார் அணுக வேண்டும்?',
    'Do you need different access levels for team members or admins?':
      'குழு உறுப்பினர்கள் அல்லது நிர்வாகிகளுக்கு வெவ்வேறு அணுகல் நிலைகள் தேவையா?',
    'What kind of information or files will users need to save or upload?':
      'பயனர்கள் எந்த வகையான தகவல்கள் அல்லது கோப்புகளைச் சேமிக்க அல்லது பதிவேற்ற வேண்டும்?',
    'How would you like customers to receive updates about their orders?':
      'வாடிக்கையாளர்கள் தங்கள் ஆர்டர் பற்றிய தகவல்களை எவ்வாறு பெற வேண்டும்?',
    'Are there any existing tools or services you want this connected to?':
      'இதனுடன் இணைக்க வேண்டிய தற்போதைய கருவிகள் அல்லது சேவைகள் ஏதேனும் உள்ளதா?',
    'Will the platform handle sensitive personal, health, or financial information?':
      'இந்தத் தளம் முக்கியமான தனிப்பட்ட, சுகாதார அல்லது நிதி தகவல்களைக் கையாளுமா?',
    'Do you already have a website domain or hosting account?':
      'உங்களிடம் ஏற்கனவே டொமைன் அல்லது ஹோஸ்டிங் கணக்கு உள்ளதா?',
    'What visual style, color palette, or brand feel would you like for the design?':
      'வடிவமைப்பிற்கு எந்த வகையான தோற்றம், வண்ணங்கள் அல்லது பிராண்ட் பாணியை விரும்புகிறீர்கள்?',
    'Would you like to update items, prices, or content yourself through an admin dashboard?':
      'நிர்வாக டாஷ்போர்டு மூலம் பொருட்கள், விலைகள் அல்லது உள்ளடக்கத்தை நீங்களே புதுப்பிக்க விரும்புகிறீர்களா?',
    'Would you like to update content, items, or prices yourself through an admin dashboard?':
      'நிர்வாக டாஷ்போர்டு மூலம் உள்ளடக்கம், பொருட்கள் அல்லது விலைகளை நீங்களே புதுப்பிக்க விரும்புகிறீர்களா?',
    'What is your target launch timeframe, and would you prefer to launch core features first?':
      'உங்கள் இலக்கு வெளியீட்டு காலம் என்ன, முதலில் முக்கிய அம்சங்களை வெளியிட விரும்புகிறீர்களா?',
    'We noticed conflicting rules in your brief—which behavior should apply?':
      'உங்கள் குறிப்பில் முரண்பட்ட விதிகள் காணப்பட்டன—எந்த நடத்தை செயல்படுத்தப்பட வேண்டும்?',
    'Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?':
      'இணைக்க வேண்டிய தற்போதைய கருவிகள், கணக்குகள் அல்லது ஹோஸ்டிங் உங்களிடம் உள்ளதா, அல்லது நாங்கள் அமைத்துத் தர வேண்டுமா?',
    'What level of speed or simultaneous usage should we plan for?':
      'எந்த அளவிலான வேகம் அல்லது ஒரே நேர பயன்பாட்டிற்காக நாம் திட்டமிட வேண்டும்?',
    'What specific steps or outcome should happen when users use this feature?':
      'பயனர்கள் இந்த அம்சத்தைப் பயன்படுத்தும்போது என்ன குறிப்பிட்ட படிகள் அல்லது விளைவு நடக்க வேண்டும்?',
    'How should customers receive their orders (for example, pickup, local delivery, or shipping)?':
      'வாடிக்கையாளர்கள் தங்கள் ஆர்டர்களை எவ்வாறு பெற வேண்டும் (உதாரணமாக பிக்கப், உள்ளூர் டெலிவரி அல்லது ஷிப்பிங்)?',
    'What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?':
      'விரைவான டெலிவரிக்கு இலக்கு டெலிவரி நேர வரம்பு (எடுத்துக்காட்டாக 30 நிமிடங்கள் அல்லது அதே நாள்) மற்றும் டெலிவரி பகுதி எல்லைகள் என்னவாக இருக்க வேண்டும்?',
    'What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?':
      'கூப்பன்களுக்கு என்ன தள்ளுபடி விதிகள் பொருந்த வேண்டும் (எ.கா. நிலையான தொகை அல்லது சதவீதத் தள்ளுபடி, குறைந்தபட்ச ஆர்டர் மதிப்பு மற்றும் காலாவதி விதிகள்)?',
    'What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?':
      'உங்கள் தற்போதைய சரக்கு அல்லது பழைய தரவு எந்த வடிவத்தில் அல்லது அமைப்பில் சேமிக்கப்பட்டுள்ளது (எ.கா. CSV, Excel, Tally அல்லது POS மென்பொருள்)?',
  },
  kn: {
    'Could you share the specific outcome or user workflow you expect here?':
      'ಇಲ್ಲಿ ನೀವು ನಿರೀಕ್ಷಿಸುವ ನಿರ್ದಿಷ್ಟ ಫಲಿತಾಂಶ ಅಥವಾ ಬಳಕೆದಾರರ ವರ್ಕ್‌ಫ್ಲೋವನ್ನು ಹಂಚಿಕೊಳ್ಳಬಹುದೇ?',
    'Should customers complete orders or bookings directly online, or submit a request without online payment?':
      'ಗ್ರಾಹಕರು ಆರ್ಡರ್‌ಗಳು ಅಥವಾ ಬುಕಿಂಗ್‌ಗಳನ್ನು ನೇರವಾಗಿ ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಪೂರ್ಣಗೊಳಿಸಬೇಕೇ, ಅಥವಾ ಆನ್‌ಲೈನ್ ಪಾವತಿ ಇಲ್ಲದೆ ವಿನಂತಿ ಸಲ್ಲಿಸಬೇಕೇ?',
    'Roughly how many people do you expect to use the platform at the same time?':
      'ಒಂದೇ ಸಮಯದಲ್ಲಿ ಸುಮಾರು ಎಷ್ಟು ಜನರು ಈ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಅನ್ನು ಬಳಸುತ್ತಾರೆಂದು ನೀವು ನಿರೀಕ್ಷಿಸುತ್ತೀರಿ?',
    'How would you like customers to pay for their orders?':
      'ಗ್ರಾಹಕರು ತಮ್ಮ ಆರ್ಡರ್‌ಗಳಿಗೆ ಹೇಗೆ ಪಾವತಿಸಬೇಕೆಂದು ನೀವು ಬಯಸುತ್ತೀರಿ?',
    'Who should be able to access the website?':
      'ವೆಬ್‌ಸೈಟ್ ಅನ್ನು ಯಾರು ಪ್ರವೇಶಿಸಲು ಸಾಧ್ಯವಾಗಬೇಕು?',
    'Do you need different access levels for team members or admins?':
      'ತಂಡದ ಸದಸ್ಯರು ಅಥವಾ ಅಡ್ಮಿನ್‌ಗಳಿಗೆ ವಿಭಿನ್ನ ಪ್ರವೇಶ ಮಟ್ಟಗಳು ಬೇಕೇ?',
    'What kind of information or files will users need to save or upload?':
      'ಬಳಕೆದಾರರು ಯಾವ ರೀತಿಯ ಮಾಹಿತಿ ಅಥವಾ ಫೈಲ್‌ಗಳನ್ನು ಉಳಿಸಬೇಕು ಅಥವಾ ಅಪ್‌ಲೋಡ್ ಮಾಡಬೇಕು?',
    'How would you like customers to receive updates about their orders?':
      'ಗ್ರಾಹಕರು ತಮ್ಮ ಆರ್ಡರ್‌ಗಳ ಕುರಿತು ಅಪ್‌ಡೇಟ್‌ಗಳನ್ನು ಹೇಗೆ ಪಡೆಯಬೇಕೆಂದು ನೀವು ಬಯಸುತ್ತೀರಿ?',
    'Are there any existing tools or services you want this connected to?':
      'ಇದಕ್ಕೆ ನೀವು ಸಂಪರ್ಕಿಸಲು ಬಯಸುವ ಯಾವುದೇ ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಟೂಲ್‌ಗಳು ಅಥವಾ ಸೇವೆಗಳಿವೆಯೇ?',
    'Will the platform handle sensitive personal, health, or financial information?':
      'ಈ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಸೂಕ್ಷ್ಮ ವೈಯಕ್ತಿಕ, ಆರೋಗ್ಯ ಅಥವಾ ಹಣಕಾಸಿನ ಮಾಹಿತಿಯನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆಯೇ?',
    'Do you already have a website domain or hosting account?':
      'ನಿಮ್ಮಲ್ಲಿ ಈಗಾಗಲೇ ವೆಬ್‌ಸೈಟ್ ಡೊಮೇನ್ ಅಥವಾ ಹೋಸ್ಟಿಂಗ್ ಖಾತೆ ಇದೆಯೇ?',
    'What visual style, color palette, or brand feel would you like for the design?':
      'ವಿನ್ಯಾಸಕ್ಕಾಗಿ ನೀವು ಯಾವ ರೀತಿಯ ದೃಶ್ಯ ಶೈಲಿ, ಬಣ್ಣಗಳು ಅಥವಾ ಬ್ರ್ಯಾಂಡ್ ಅನುಭವವನ್ನು ಬಯಸುತ್ತೀರಿ?',
    'Would you like to update items, prices, or content yourself through an admin dashboard?':
      'ಅಡ್ಮಿನ್ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಮೂಲಕ ವಸ್ತುಗಳು, ಬೆಲೆಗಳು ಅಥವಾ ವಿಷಯವನ್ನು ನೀವೇ ನವೀಕರಿಸಲು ಬಯಸುತ್ತೀರಾ?',
    'Would you like to update content, items, or prices yourself through an admin dashboard?':
      'ಅಡ್ಮಿನ್ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಮೂಲಕ ವಿಷಯ, ವಸ್ತುಗಳು ಅಥವಾ ಬೆಲೆಗಳನ್ನು ನೀವೇ ನವೀಕರಿಸಲು ಬಯಸುತ್ತೀರಾ?',
    'What is your target launch timeframe, and would you prefer to launch core features first?':
      'ನಿಮ್ಮ ಗುರಿ ಬಿಡುಗಡೆ ಸಮಯ ಯಾವುದು, ಮತ್ತು ಮೊದಲು ಪ್ರಮುಖ ವೈಶಿಷ್ಟ್ಯಗಳನ್ನು ಪ್ರಾರಂಭಿಸಲು ಬಯಸುತ್ತೀರಾ?',
    'We noticed conflicting rules in your brief—which behavior should apply?':
      'ನಿಮ್ಮ ಬ್ರೀಫ್‌ನಲ್ಲಿ ಪರಸ್ಪರ ವಿರುದ್ಧವಾದ ನಿಯಮಗಳು ಕಂಡುಬಂದಿವೆ—ಯಾವ ನಿಯಮ ಅನ್ವಯಿಸಬೇಕು?',
    'Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?':
      'ನಾವು ಸಂಪರ್ಕಿಸಲು ನೀವು ಬಯಸುವ ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಟೂಲ್‌ಗಳು, ಖಾತೆಗಳು ಅಥವಾ ಹೋಸ್ಟಿಂಗ್ ನಿಮ್ಮಲ್ಲಿದೆಯೇ, ಅಥವಾ ನಾವೇ ಅವುಗಳನ್ನು ಸೆಟಪ್ ಮಾಡಬೇಕೇ?',
    'What level of speed or simultaneous usage should we plan for?':
      'ನಾವು ಯಾವ ಮಟ್ಟದ ವೇಗ ಅಥವಾ ಏಕಕಾಲಿಕ ಬಳಕೆಗಾಗಿ ಯೋಜಿಸಬೇಕು?',
    'What specific steps or outcome should happen when users use this feature?':
      'ಬಳಕೆದಾರರು ಈ ವೈಶಿಷ್ಟ್ಯವನ್ನು ಬಳಸಿದಾಗ ಯಾವ ನಿರ್ದಿಷ್ಟ ಹಂತಗಳು ಅಥವಾ ಫಲಿತಾಂಶ ನಡೆಯಬೇಕು?',
    'How should customers receive their orders (for example, pickup, local delivery, or shipping)?':
      'ಗ್ರಾಹಕರು ತಮ್ಮ ಆರ್ಡರ್‌ಗಳನ್ನು ಹೇಗೆ ಪಡೆಯಬೇಕು (ಉದಾಹರಣೆಗೆ ಪಿಕಪ್, ಸ್ಥಳೀಯ ಡೆಲಿವರಿ ಅಥವಾ ಶಿಪ್ಪಿಂಗ್)?',
    'What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?':
      'ವೇಗದ ಡೆಲಿವರಿಗೆ ಗುರಿ ಡೆಲಿವರಿ ಸಮಯದ ಮಿತಿ (ಉದಾಹರಣೆಗೆ 30 ನಿಮಿಷಗಳು ಅಥವಾ ಅದೇ ದಿನ) ಮತ್ತು ಡೆಲಿವರಿ ವ್ಯಾಪ್ತಿ ಅಥವಾ ಸೇವಾ ವಲಯಗಳು ಯಾವುವು?',
    'What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?':
      'ಕೂಪನ್‌ಗಳಿಗೆ ಯಾವ ರಿಯಾಯಿತಿ ನಿಯಮಗಳು ಅನ್ವಯಿಸಬೇಕು (ಉದಾಹರಣೆಗೆ ನಿಗದಿತ ಮೊತ್ತ ಅಥವಾ ಶೇಕಡಾವಾರು ರಿಯಾಯಿತಿ, ಕನಿಷ್ಠ ಆರ್ಡರ್ ಮೌಲ್ಯ ಮತ್ತು ಅವಧಿ ಮೀರುವ ನಿಯಮಗಳು)?',
    'What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?':
      'ನಿಮ್ಮ ಪ್ರಸ್ತುತ ಇನ್ವೆಂಟರಿ ಅಥವಾ ಹಳೆಯ ಡೇಟಾ ಪ್ರಸ್ತುತ ಯಾವ ಫಾರ್ಮ್ಯಾಟ್ ಅಥವಾ ಸಿಸ್ಟಮ್‌ನಲ್ಲಿ ಸಂಗ್ರಹವಾಗಿದೆ (ಉದಾಹರಣೆಗೆ CSV, Excel, Tally ಅಥವಾ POS ಸಾಫ್ಟ್‌ವೇರ್)?',
  },
  ml: {
    'Could you share the specific outcome or user workflow you expect here?':
      'ഇവിടെ നിങ്ങൾ പ്രതീക്ഷിക്കുന്ന കൃത്യമായ ഫലമോ യൂസർ വർക്ക്‌ഫ്ലോയോ പങ്കുവെക്കാമോ?',
    'Should customers complete orders or bookings directly online, or submit a request without online payment?':
      'ഉപഭോക്താക്കൾ ഓർഡറുകളോ ബുക്കിംഗുകളോ നേരിട്ട് ഓൺലൈനായി പൂർത്തിയാക്കണോ, അതോ ഓൺലൈൻ പേയ്‌മെന്റില്ലാതെ അഭ്യർത്ഥന സമർപ്പിക്കണോ?',
    'Roughly how many people do you expect to use the platform at the same time?':
      'ഒരേ സമയം ഏകദേശം എത്ര പേർ ഈ പ്ലാറ്റ്‌ഫോം ഉപയോഗിക്കുമെന്ന് നിങ്ങൾ പ്രതീക്ഷിക്കുന്നു?',
    'How would you like customers to pay for their orders?':
      'ഉപഭോക്താക്കൾ അവരുടെ ഓർഡറുകൾക്ക് എങ്ങനെയാണ് പണം നൽകേണ്ടത്?',
    'Who should be able to access the website?':
      'വെബ്‌സൈറ്റ് ആർക്കെല്ലാം ആക്‌സസ് ചെയ്യാൻ കഴിയണം?',
    'Do you need different access levels for team members or admins?':
      'ടീം അംഗങ്ങൾക്കോ അഡ്മിൻമാർക്കോ വ്യത്യസ്ത ആക്‌സസ് ലെവലുകൾ ആവശ്യമുണ്ടോ?',
    'What kind of information or files will users need to save or upload?':
      'ഉപയോക്താക്കൾ ഏത് തരത്തിലുള്ള വിവരങ്ങളോ ഫയലുകളോ സേവ് ചെയ്യുകയോ അപ്‌ലോഡ് ചെയ്യുകയോ ചെയ്യേണ്ടിവരും?',
    'How would you like customers to receive updates about their orders?':
      'ഉപഭോക്താക്കൾക്ക് അവരുടെ ഓർഡറുകളെക്കുറിച്ചുള്ള അപ്‌ഡേറ്റുകൾ എങ്ങനെ ലഭിക്കണം?',
    'Are there any existing tools or services you want this connected to?':
      'ഇതുമായി ബന്ധിപ്പിക്കാൻ നിങ്ങൾ ആഗ്രഹിക്കുന്ന നിലവിലുള്ള ടൂളുകളോ സേവനങ്ങളോ ഉണ്ടോ?',
    'Will the platform handle sensitive personal, health, or financial information?':
      'ഈ പ്ലാറ്റ്‌ഫോം സെൻസിറ്റീവായ വ്യക്തിഗത, ആരോഗ്യ, അല്ലെങ്കിൽ സാമ്പത്തിക വിവരങ്ങൾ കൈകാര്യം ചെയ്യുമോ?',
    'Do you already have a website domain or hosting account?':
      'നിങ്ങൾക്ക് ഇതിനകം ഒരു വെബ്‌സൈറ്റ് ഡൊമെയ്‌നോ ഹോസ്റ്റിംഗ് അക്കൗണ്ടോ ഉണ്ടോ?',
    'What visual style, color palette, or brand feel would you like for the design?':
      'ഡിസൈനിനായി ഏത് തരത്തിലുള്ള വിഷ്വൽ ശൈലി, നിറങ്ങൾ അല്ലെങ്കിൽ ബ്രാൻഡ് ഫീൽ ആണ് നിങ്ങൾ ആഗ്രഹിക്കുന്നത്?',
    'Would you like to update items, prices, or content yourself through an admin dashboard?':
      'ഒരു അഡ്മിൻ ഡാഷ്‌ബോർഡ് വഴി ഇനങ്ങൾ, വിലകൾ അല്ലെങ്കിൽ ഉള്ളടക്കം നിങ്ങൾ തന്നെ അപ്‌ഡേറ്റ് ചെയ്യാൻ ആഗ്രഹിക്കുന്നുണ്ടോ?',
    'Would you like to update content, items, or prices yourself through an admin dashboard?':
      'ഒരു അഡ്മിൻ ഡാഷ്‌ബോർഡ് വഴി ഉള്ളടക്കം, ഇനങ്ങൾ അല്ലെങ്കിൽ വിലകൾ നിങ്ങൾ തന്നെ അപ്‌ഡേറ്റ് ചെയ്യാൻ ആഗ്രഹിക്കുന്നുണ്ടോ?',
    'What is your target launch timeframe, and would you prefer to launch core features first?':
      'നിങ്ങൾ ലക്ഷ്യമിടുന്ന ലോഞ്ച് സമയം ഏതാണ്, കൂടാതെ പ്രധാന ഫീച്ചറുകൾ ആദ്യം ലോഞ്ച് ചെയ്യാൻ താൽപ്പര്യമുണ്ടോ?',
    'We noticed conflicting rules in your brief—which behavior should apply?':
      'നിങ്ങളുടെ ബ്രീഫിൽ പരസ്പരവിരുദ്ധമായ നിയമങ്ങൾ ശ്രദ്ധയിൽപ്പെട്ടു—ഏത് രീതിയാണ് നടപ്പാക്കേണ്ടത്?',
    'Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?':
      'ഞങ്ങൾ ബന്ധിപ്പിക്കേണ്ട നിലവിലുള്ള ടൂളുകളോ അക്കൗണ്ടുകളോ ഹോസ്റ്റിംഗോ നിങ്ങളുടെ പക്കലുണ്ടോ, അതോ ഞങ്ങൾ അവ സജ്ജീകരിക്കണോ?',
    'What level of speed or simultaneous usage should we plan for?':
      'ഏത് തലത്തിലുള്ള വേഗതയോ ഒരേസമയ ഉപയോഗക്ഷമതയോ ആണ് ഞങ്ങൾ ആസൂത്രണം ചെയ്യേണ്ടത്?',
    'What specific steps or outcome should happen when users use this feature?':
      'ഉപയോക്താക്കൾ ഈ ഫീച്ചർ ഉപയോഗിക്കുമ്പോൾ ഏത് കൃത്യമായ ഘട്ടങ്ങളോ ഫലമോ ആണ് ഉണ്ടാകേണ്ടത്?',
    'How should customers receive their orders (for example, pickup, local delivery, or shipping)?':
      'ഉപഭോക്താക്കൾക്ക് അവരുടെ ഓർഡറുകൾ എങ്ങനെ ലഭിക്കണം (ഉദാഹരണത്തിന് പിക്കപ്പ്, ലോക്കൽ ഡെലിവറി അല്ലെങ്കിൽ ഷിപ്പിംഗ്)?',
    'What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?':
      'വേഗത്തിലുള്ള ഡെലിവറിക്ക് ലക്ഷ്യമിടുന്ന ഡെലിവറി സമയപരിധി (ഉദാഹരണത്തിന് 30 മിനിറ്റ് അല്ലെങ്കിൽ അതേ ദിവസം) കൂടാതെ ഡെലിവറി പരിധി അല്ലെങ്കിൽ സർവീസ് സോണുകൾ എന്തായിരിക്കണം?',
    'What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?':
      'കൂപ്പണുകൾക്ക് ഏത് ഡിസ്കൗണ്ട് നിയമങ്ങളാണ് ബാധകമാകേണ്ടത് (ഉദാഹരണത്തിന് ഫ്ലാറ്റ് തുക അല്ലെങ്കിൽ ശതമാനം കിഴിവ്, കുറഞ്ഞ ഓർഡർ തുക, കാലാവധി നിയമങ്ങൾ)?',
    'What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?':
      'നിങ്ങളുടെ നിലവിലുള്ള ഇൻവെന്ററി അല്ലെങ്കിൽ പഴയ ഡാറ്റ ഇപ്പോൾ ഏത് ഫോർമാറ്റിലോ സിസ്റ്റത്തിലോ ആണ് സൂക്ഷിച്ചിരിക്കുന്നത് (ഉദാഹരണത്തിന് CSV, Excel, Tally അല്ലെങ്കിൽ POS സോഫ്റ്റ്‌വെയർ)?',
  },
  ...QUESTION_PROMPTS_GROUP_1,
  ...QUESTION_PROMPTS_GROUP_2,
};

const OPTION_LABELS = {
  te: {
    'Complete and pay directly online': 'ఆన్‌లైన్‌లో నేరుగా పూర్తి చేసి చెల్లించండి',
    'Submit a request without online payment': 'ఆన్‌లైన్ చెల్లింపు లేకుండా అభ్యర్థనను సమర్పించండి',
    'Anyone visiting the website': 'వెబ్‌సైట్‌ను సందర్శించే ఎవరైనా',
    'Registered users only': 'నమోదిత వినియోగదారులు మాత్రమే',
    'Both customers and administrators': 'కస్టమర్లు మరియు అడ్మినిస్ట్రేటర్లు ఇద్దరూ',
    'Only one admin account': 'ఒకే ఒక అడ్మిన్ ఖాతా',
    'Multiple staff or admin roles': 'బహుళ సిబ్బంది లేదా అడ్మిన్ పాత్రలు',
    'No admin dashboard needed': 'అడ్మిన్ డ్యాష్‌బోర్డ్ అవసరం లేదు',
    Email: 'ఇమెయిల్',
    SMS: 'ఎస్ఎంఎస్ (SMS)',
    WhatsApp: 'వాట్సాప్ (WhatsApp)',
    'Website notifications': 'వెబ్‌సైట్ నోటిఫికేషన్లు',
    'Customer profiles': 'కస్టమర్ ప్రొఫైల్‌లు',
    'Images or media files': 'చిత్రాలు లేదా మీడియా ఫైళ్లు',
    'Order or booking history': 'ఆర్డర్ లేదా బుకింగ్ చరిత్ర',
    'Documents or PDFs': 'డాక్యుమెంట్లు లేదా PDFలు',
    'Small group (under 100)': 'చిన్న సమూహం (100 లోపు)',
    'Medium audience (100 to 1,000)': 'మధ్యస్థ వినియోగదారులు (100 నుండి 1,000)',
    'Large public launch (1,000+)': 'పెద్ద పబ్లిక్ లాంచ్ (1,000+)',
    'Yes, already set up': 'అవును, ఇప్పటికే సెటప్ చేయబడింది',
    'No, I need help setting this up': 'లేదు, దీనిని సెటప్ చేయడానికి నాకు సహాయం కావాలి',
    'Not sure yet': 'ఇంకా స్పష్టంగా తెలియదు',
    Other: 'ఇతర',
    UPI: 'యూపీఐ (UPI)',
    'Credit or debit card': 'క్రెడిట్ లేదా డెబిట్ కార్డ్',
    'Cash on delivery': 'క్యాష్ ఆన్ డెలివరీ',
    'Net banking': 'నెట్ బ్యాంకింగ్',
    'I will update it myself via an admin dashboard': 'అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా నేనే అప్డేట్ చేస్తాను',
    'My team will manage it': 'మా టీమ్ దీనిని నిర్వహిస్తుంది',
    'I would like ongoing developer support': 'నిరంతర డెవలపర్ సపోర్ట్ కావాలి',
    'Pickup or takeaway': 'పికప్ లేదా టేక్‌అవే',
    'Local delivery': 'లోకల్ డెలివరీ',
    'Standard shipping': 'స్టాండర్డ్ షిప్పింగ్',
    'Digital delivery': 'డిజిటల్ డెలివరీ',
    'Launch core features first within 2-4 weeks': 'ముందుగా ప్రధాన ఫీచర్లను 2-4 వారాల్లో లాంచ్ చేయండి',
    'Full-featured launch within 1-2 months': '1-2 నెలల్లో పూర్తి ఫీచర్లతో లాంచ్ చేయండి',
    'Flexible timeline based on scope': 'స్కోప్ ఆధారంగా అనువైన సమయ వ్యవధి',
    'We already have them': 'మా వద్ద ఇప్పటికే ఉన్నాయి',
    'Please set them up for us': 'దయచేసి మా కోసం సెటప్ చేయండి',
    'Clean and minimalist': 'క్లీన్ మరియు మినిమలిస్ట్',
    'Warm and welcoming': 'వెచ్చని మరియు ఆహ్లాదకరమైన',
    'Bold and modern': 'బోల్డ్ మరియు ఆధునికమైన',
    'Match my existing brand or logo': 'నా ప్రస్తుత బ్రాండ్ లేదా లోగోకు సరిపోయేలా',
    'Yes, via an easy-to-use admin dashboard': 'అవును, సులభమైన అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా',
    'No, a developer will handle updates': 'లేదు, అప్డేట్లను డెవలపర్ నిర్వహిస్తారు',
    'Standard fast loading for small to medium traffic': 'చిన్న నుండి మధ్యస్థ ట్రాఫిక్ కోసం సాధారణ వేగవంతమైన లోడింగ్',
    'High traffic with real-time responsiveness': 'రియల్-టైమ్ ప్రతిస్పందనతో అధిక ట్రాఫిక్',
    Yes: 'అవును',
    No: 'కాదు',
    'Excel or CSV spreadsheet': 'Excel లేదా CSV స్ప్రెడ్‌షీట్',
    Tally: 'టాలీ (Tally)',
    'Existing POS system': 'ప్రస్తుత POS సిస్టమ్',
  },
  hi: {
    'Complete and pay directly online': 'सीधे ऑनलाइन पूरा करें और भुगतान करें',
    'Submit a request without online payment': 'बिना ऑनलाइन भुगतान के अनुरोध भेजें',
    'Anyone visiting the website': 'वेबसाइट पर आने वाला कोई भी व्यक्ति',
    'Registered users only': 'केवल पंजीकृत उपयोगकर्ता',
    'Both customers and administrators': 'ग्राहक और एडमिनिस्ट्रेटर दोनों',
    'Only one admin account': 'केवल एक एडमिन अकाउंट',
    'Multiple staff or admin roles': 'कई स्टाफ या एडमिन भूमिकाएं',
    'No admin dashboard needed': 'एडमिन डैशबोर्ड की आवश्यकता नहीं है',
    Email: 'ईमेल',
    SMS: 'एसएमएस (SMS)',
    WhatsApp: 'व्हाट्सऐप (WhatsApp)',
    'Website notifications': 'वेबसाइट सूचनाएं',
    'Customer profiles': 'ग्राहक प्रोफ़ाइल',
    'Images or media files': 'छवियां या मीडिया फाइलें',
    'Order or booking history': 'ऑर्डर या बुकिंग इतिहास',
    'Documents or PDFs': 'दस्तावेज़ या PDF',
    'Small group (under 100)': 'छोटा समूह (100 से कम)',
    'Medium audience (100 to 1,000)': 'मध्यम दर्शक (100 से 1,000)',
    'Large public launch (1,000+)': 'बड़ा सार्वजनिक लॉन्च (1,000+)',
    'Yes, already set up': 'हां, पहले से सेटअप है',
    'No, I need help setting this up': 'नहीं, मुझे इसे सेटअप करने में सहायता चाहिए',
    'Not sure yet': 'अभी निश्चित नहीं है',
    Other: 'अन्य',
    UPI: 'यूपीआई (UPI)',
    'Credit or debit card': 'क्रेडिट या डेबिट कार्ड',
    'Cash on delivery': 'कैश ऑन डिलीवरी',
    'Net banking': 'नेट बैंकिंग',
    'I will update it myself via an admin dashboard': 'मैं इसे एडमिन डैशबोर्ड से स्वयं अपडेट करूंगा',
    'My team will manage it': 'मेरी टीम इसे प्रबंधित करेगी',
    'I would like ongoing developer support': 'मुझे निरंतर डेवलपर सहायता चाहिए',
    'Pickup or takeaway': 'पिकअप या टेकअवे',
    'Local delivery': 'लोकल डिलीवरी',
    'Standard shipping': 'मानक शिपिंग',
    'Digital delivery': 'डिजिटल डिलीवरी',
    'Launch core features first within 2-4 weeks': 'पहले मुख्य फीचर्स 2-4 सप्ताह में लॉन्च करें',
    'Full-featured launch within 1-2 months': '1-2 महीनों में पूर्ण फीचर्स के साथ लॉन्च करें',
    'Flexible timeline based on scope': 'दायरे के अनुसार लचीली समय-सीमा',
    'We already have them': 'हमारे पास पहले से मौजूद हैं',
    'Please set them up for us': 'कृपया हमारे लिए इन्हें सेटअप करें',
    'Clean and minimalist': 'स्वच्छ और मिनिमलिस्ट',
    'Warm and welcoming': 'सौम्य और आकर्षक',
    'Bold and modern': 'बोल्ड और आधुनिक',
    'Match my existing brand or logo': 'मेरे मौजूदा ब्रांड या लोगो से मेल खाए',
    'Yes, via an easy-to-use admin dashboard': 'हां, उपयोग में आसान एडमिन डैशबोर्ड के माध्यम से',
    'No, a developer will handle updates': 'नहीं, अपडेट डेवलपर संभालेंगे',
    'Standard fast loading for small to medium traffic': 'छोटे से मध्यम ट्रैफिक के लिए मानक तेज़ लोडिंग',
    'High traffic with real-time responsiveness': 'रीयल-टाइम रिस्पॉन्स के साथ उच्च ट्रैफिक',
    Yes: 'हां',
    No: 'नहीं',
    'Excel or CSV spreadsheet': 'Excel या CSV स्प्रेडशीट',
    Tally: 'टैली (Tally)',
    'Existing POS system': 'मौजूदा POS सिस्टम',
  },
  ta: {
    'Complete and pay directly online': 'ஆன்லைனில் நேரடியாக முடித்து பணம் செலுத்தவும்',
    'Submit a request without online payment': 'ஆன்லைன் கட்டணம் இல்லாமல் கோரிக்கையைச் சமர்ப்பிக்கவும்',
    'Anyone visiting the website': 'இணையதளத்தைப் பார்வையிடும் எவரும்',
    'Registered users only': 'பதிவு செய்த பயனர்கள் மட்டும்',
    'Both customers and administrators': 'வாடிக்கையாளர்கள் மற்றும் நிர்வாகிகள் இருவரும்',
    'Only one admin account': 'ஒரே ஒரு நிர்வாகக் கணக்கு மட்டும்',
    'Multiple staff or admin roles': 'பல பணியாளர் அல்லது நிர்வாகப் பொறுப்புகள்',
    'No admin dashboard needed': 'நிர்வாக டாஷ்போர்டு தேவையில்லை',
    Email: 'மின்னஞ்சல்',
    SMS: 'எஸ்எம்எஸ் (SMS)',
    WhatsApp: 'வாட்ஸ்அப் (WhatsApp)',
    'Website notifications': 'இணையதள அறிவிப்புகள்',
    'Customer profiles': 'வாடிக்கையாளர் சுயவிவரங்கள்',
    'Images or media files': 'படங்கள் அல்லது மீடியா கோப்புகள்',
    'Order or booking history': 'ஆர்டர் அல்லது முன்பதிவு வரலாறு',
    'Documents or PDFs': 'ஆவணங்கள் அல்லது PDFகள்',
    'Small group (under 100)': 'சிறிய குழு (100-க்குள்)',
    'Medium audience (100 to 1,000)': 'நடுத்தரப் பயனர்கள் (100 முதல் 1,000)',
    'Large public launch (1,000+)': 'பெரிய பொது வெளியீடு (1,000+)',
    'Yes, already set up': 'ஆம், ஏற்கனவே அமைக்கப்பட்டுள்ளது',
    'No, I need help setting this up': 'இல்லை, இதை அமைக்க எனக்கு உதவி தேவை',
    'Not sure yet': 'இன்னும் உறுதியாகத் தெரியவில்லை',
    Other: 'மற்றவை',
    UPI: 'யுபிஐ (UPI)',
    'Credit or debit card': 'கிரெடிட் அல்லது டெபிட் கார்டு',
    'Cash on delivery': 'டெலிவரியின் போது பணம்',
    'Net banking': 'நெட் பேங்கிங்',
    'I will update it myself via an admin dashboard': 'நிர்வாக டாஷ்போர்டு மூலம் நானே புதுப்பிப்பேன்',
    'My team will manage it': 'எனது குழு இதை நிர்வகிக்கும்',
    'I would like ongoing developer support': 'தொடர்ச்சியான டெவலப்பர் உதவி தேவை',
    'Pickup or takeaway': 'பிக்கப் அல்லது டேக்அவே',
    'Local delivery': 'உள்ளூர் டெலிவரி',
    'Standard shipping': 'நிலையான ஷிப்பிங்',
    'Digital delivery': 'டிஜிட்டல் டெலிவரி',
    'Launch core features first within 2-4 weeks': 'முதலில் முக்கிய அம்சங்களை 2-4 வாரங்களில் வெளியிடவும்',
    'Full-featured launch within 1-2 months': '1-2 மாதங்களில் முழு அம்சங்களுடன் வெளியிடவும்',
    'Flexible timeline based on scope': 'திட்ட அளவைப் பொறுத்து நெகிழ்வான கால அளவு',
    'We already have them': 'எங்களிடம் ஏற்கனவே உள்ளன',
    'Please set them up for us': 'தயவுசெய்து எங்களுக்காக அமைக்கவும்',
    'Clean and minimalist': 'தூய்மையான மற்றும் எளிமையான',
    'Warm and welcoming': 'நட்பான மற்றும் வரவேற்கத்தக்க',
    'Bold and modern': 'தைரியமான மற்றும் நவீன',
    'Match my existing brand or logo': 'எனது தற்போதைய பிராண்ட் அல்லது லோகோவுடன் பொருந்தும் வகையில்',
    'Yes, via an easy-to-use admin dashboard': 'ஆம், எளிமையான நிர்வாக டாஷ்போர்டு மூலம்',
    'No, a developer will handle updates': 'இல்லை, புதுப்பிப்புகளை டெவலப்பர் கையாள்வார்',
    'Standard fast loading for small to medium traffic': 'சிறிய முதல் நடுத்தர போக்குவரத்திற்கான விரைவான ஏற்றுதல்',
    'High traffic with real-time responsiveness': 'நிகழ்நேர பதிலளிப்புடன் அதிக போக்குவரத்து',
    Yes: 'ஆம்',
    No: 'இல்லை',
    'Excel or CSV spreadsheet': 'Excel அல்லது CSV விரிதாள்',
    Tally: 'டாலி (Tally)',
    'Existing POS system': 'தற்போதைய POS அமைப்பு',
  },
  kn: {
    'Complete and pay directly online': 'ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ನೇರವಾಗಿ ಪೂರ್ಣಗೊಳಿಸಿ ಪಾವತಿಸಿ',
    'Submit a request without online payment': 'ಆನ್‌ಲೈನ್ ಪಾವತಿ ಇಲ್ಲದೆ ವಿನಂತಿಯನ್ನು ಸಲ್ಲಿಸಿ',
    'Anyone visiting the website': 'ವೆಬ್‌ಸೈಟ್‌ಗೆ ಭೇಟಿ ನೀಡುವ ಯಾರಾದರೂ',
    'Registered users only': 'ನೋಂದಾಯಿತ ಬಳಕೆದಾರರು ಮಾತ್ರ',
    'Both customers and administrators': 'ಗ್ರಾಹಕರು ಮತ್ತು ನಿರ್ವಾಹಕರು ಇಬ್ಬರೂ',
    'Only one admin account': 'ಕೇವಲ ಒಂದು ಅಡ್ಮಿನ್ ಖಾತೆ',
    'Multiple staff or admin roles': 'ಬಹು ಸಿಬ್ಬಂದಿ ಅಥವಾ ಅಡ್ಮಿನ್ ಪಾತ್ರಗಳು',
    'No admin dashboard needed': 'ಅಡ್ಮಿನ್ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಅಗತ್ಯವಿಲ್ಲ',
    Email: 'ಇಮೇಲ್',
    SMS: 'ಎಸ್‌ಎಂಎಸ್ (SMS)',
    WhatsApp: 'ವಾಟ್ಸಾಪ್ (WhatsApp)',
    'Website notifications': 'ವೆಬ್‌ಸೈಟ್ ಅಧಿಸೂಚನೆಗಳು',
    'Customer profiles': 'ಗ್ರಾಹಕರ ಪ್ರೊಫೈಲ್‌ಗಳು',
    'Images or media files': 'ಚಿತ್ರಗಳು ಅಥವಾ ಮೀಡಿಯಾ ಫೈಲ್‌ಗಳು',
    'Order or booking history': 'ಆರ್ಡರ್ ಅಥವಾ ಬುಕಿಂಗ್ ಇತಿಹಾಸ',
    'Documents or PDFs': 'ದಾಖಲೆಗಳು ಅಥವಾ PDFಗಳು',
    'Small group (under 100)': 'ಸಣ್ಣ ಗುಂಪು (100 ಕ್ಕಿಂತ ಕಡಿಮೆ)',
    'Medium audience (100 to 1,000)': 'ಮಧ್ಯಮ ಬಳಕೆದಾರರು (100 ರಿಂದ 1,000)',
    'Large public launch (1,000+)': 'ದೊಡ್ಡ ಸಾರ್ವಜನಿಕ ಬಿಡುಗಡೆ (1,000+)',
    'Yes, already set up': 'ಹೌದು, ಈಗಾಗಲೇ ಸೆಟಪ್ ಆಗಿದೆ',
    'No, I need help setting this up': 'ಇಲ್ಲ, ಇದನ್ನು ಸೆಟಪ್ ಮಾಡಲು ನನಗೆ ಸಹಾಯ ಬೇಕು',
    'Not sure yet': 'ಇನ್ನೂ ಖಚಿತವಾಗಿಲ್ಲ',
    Other: 'ಇತರೆ',
    UPI: 'ಯುಪಿಐ (UPI)',
    'Credit or debit card': 'ಕ್ರೆಡಿಟ್ ಅಥವಾ ಡೆಬಿಟ್ ಕಾರ್ಡ್',
    'Cash on delivery': 'ಕ್ಯಾಶ್ ಆನ್ ಡೆಲಿವರಿ',
    'Net banking': 'ನೆಟ್ ಬ್ಯಾಂಕಿಂಗ್',
    'I will update it myself via an admin dashboard': 'ಅಡ್ಮಿನ್ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಮೂಲಕ ನಾನೇ ನವೀಕರಿಸುತ್ತೇನೆ',
    'My team will manage it': 'ನನ್ನ ತಂಡ ಇದನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ',
    'I would like ongoing developer support': 'ನಿರಂತರ ಡೆವಲಪರ್ ಬೆಂಬಲ ಬೇಕು',
    'Pickup or takeaway': 'ಪಿಕಪ್ ಅಥವಾ ಟೇಕ್‌ಅವೇ',
    'Local delivery': 'ಸ್ಥಳೀಯ ಡೆಲಿವರಿ',
    'Standard shipping': 'ಸ್ಟ್ಯಾಂಡರ್ಡ್ ಶಿಪ್ಪಿಂಗ್',
    'Digital delivery': 'ಡಿಜಿಟಲ್ ಡೆಲಿವರಿ',
    'Launch core features first within 2-4 weeks': 'ಮೊದಲು ಪ್ರಮುಖ ವೈಶಿಷ್ಟ್ಯಗಳನ್ನು 2-4 ವಾರಗಳಲ್ಲಿ ಪ್ರಾರಂಭಿಸಿ',
    'Full-featured launch within 1-2 months': '1-2 ತಿಂಗಳಲ್ಲಿ ಸಂಪೂರ್ಣ ವೈಶಿಷ್ಟ್ಯಗಳೊಂದಿಗೆ ಪ್ರಾರಂಭಿಸಿ',
    'Flexible timeline based on scope': 'ವ್ಯಾಪ್ತಿಯ ಆಧಾರದ ಮೇಲೆ ಹೊಂದಿಕೊಳ್ಳುವ ಸಮಯ',
    'We already have them': 'ನಮ್ಮಲ್ಲಿ ಈಗಾಗಲೇ ಇವೆ',
    'Please set them up for us': 'ದಯವಿಟ್ಟು ನಮಗಾಗಿ ಅವುಗಳನ್ನು ಸೆಟಪ್ ಮಾಡಿ',
    'Clean and minimalist': 'ಸ್ವಚ್ಛ ಮತ್ತು ಸರಳ',
    'Warm and welcoming': 'ಆತ್ಮೀಯ ಮತ್ತು ಆಕರ್ಷಕ',
    'Bold and modern': 'ಬೋಲ್ಡ್ ಮತ್ತು ಆಧುನಿಕ',
    'Match my existing brand or logo': 'ನನ್ನ ಪ್ರಸ್ತುತ ಬ್ರ್ಯಾಂಡ್ ಅಥವಾ ಲೋಗೋಗೆ ಹೊಂದುವಂತೆ',
    'Yes, via an easy-to-use admin dashboard': 'ಹೌದು, ಸುಲಭವಾದ ಅಡ್ಮಿನ್ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಮೂಲಕ',
    'No, a developer will handle updates': 'ಇಲ್ಲ, ನವೀಕರಣಗಳನ್ನು ಡೆವಲಪರ್ ನಿರ್ವಹಿಸುತ್ತಾರೆ',
    'Standard fast loading for small to medium traffic': 'ಸಣ್ಣದಿಂದ ಮಧ್ಯಮ ಟ್ರಾಫಿಕ್‌ಗೆ ವೇಗದ ಲೋಡಿಂಗ್',
    'High traffic with real-time responsiveness': 'ರಿಯಲ್-ಟೈಮ್ ಪ್ರತಿಕ್ರಿಯೆಯೊಂದಿಗೆ ಹೆಚ್ಚಿನ ಟ್ರಾಫಿಕ್',
    Yes: 'ಹೌದು',
    No: 'ಇಲ್ಲ',
    'Excel or CSV spreadsheet': 'Excel ಅಥವಾ CSV ಸ್ಪ್ರೆಡ್‌ಶೀಟ್',
    Tally: 'ಟ್ಯಾಲಿ (Tally)',
    'Existing POS system': 'ಪ್ರಸ್ತುತ POS ಸಿಸ್ಟಮ್',
  },
  ml: {
    'Complete and pay directly online': 'ഓൺലൈനിൽ നേരിട്ട് പൂർത്തിയാക്കി പണമടയ്ക്കുക',
    'Submit a request without online payment': 'ഓൺലൈൻ പേയ്‌മെന്റില്ലാതെ അഭ്യർത്ഥന സമർപ്പിക്കുക',
    'Anyone visiting the website': 'വെബ്‌സൈറ്റ് സന്ദർശിക്കുന്ന ആർക്കും',
    'Registered users only': 'രജിസ്റ്റർ ചെയ്ത ഉപയോക്താക്കൾക്ക് മാത്രം',
    'Both customers and administrators': 'ഉപഭോക്താക്കൾക്കും അഡ്മിനിസ്ട്രേറ്റർമാർക്കും',
    'Only one admin account': 'ഒരു അഡ്മിൻ അക്കൗണ്ട് മാത്രം',
    'Multiple staff or admin roles': 'ഒന്നിലധികം സ്റ്റാഫ് അല്ലെങ്കിൽ അഡ്മിൻ റോളുകൾ',
    'No admin dashboard needed': 'അഡ്മിൻ ഡാഷ്‌ബോർഡ് ആവശ്യമില്ല',
    Email: 'ഇമെയിൽ',
    SMS: 'എസ്എംഎസ് (SMS)',
    WhatsApp: 'വാട്സ്ആപ്പ് (WhatsApp)',
    'Website notifications': 'വെബ്‌സൈറ്റ് അറിയിപ്പുകൾ',
    'Customer profiles': 'ഉപഭോക്തൃ പ്രൊഫൈലുകൾ',
    'Images or media files': 'ചിത്രങ്ങളോ മീഡിയ ഫയലുകളോ',
    'Order or booking history': 'ഓർഡർ അല്ലെങ്കിൽ ബുക്കിംഗ് ചരിത്രം',
    'Documents or PDFs': 'രേഖകളോ PDF-കളോ',
    'Small group (under 100)': 'ചെറിയ കൂട്ടം (100-ൽ താഴെ)',
    'Medium audience (100 to 1,000)': 'ഇടത്തരം ഉപയോക്താക്കൾ (100 മുതൽ 1,000 വരെ)',
    'Large public launch (1,000+)': 'വലിയ പൊതു ലോഞ്ച് (1,000+)',
    'Yes, already set up': 'അതെ, ഇതിനകം സജ്ജീകരിച്ചിട്ടുണ്ട്',
    'No, I need help setting this up': 'ഇല്ല, ഇത് സജ്ജീകരിക്കാൻ എനിക്ക് സഹായം വേണം',
    'Not sure yet': 'ഇതുവരെ ഉറപ്പില്ല',
    Other: 'മറ്റുള്ളവ',
    UPI: 'യുപിഐ (UPI)',
    'Credit or debit card': 'ക്രെഡിറ്റ് അല്ലെങ്കിൽ ഡെബിറ്റ് കാർഡ്',
    'Cash on delivery': 'ക്യാഷ് ഓൺ ഡെലിവറി',
    'Net banking': 'നെറ്റ് ബാങ്കിംഗ്',
    'I will update it myself via an admin dashboard': 'അഡ്മിൻ ഡാഷ്‌ബോർഡ് വഴി ഞാൻ തന്നെ അപ്‌ഡേറ്റ് ചെയ്യും',
    'My team will manage it': 'എന്റെ ടീം ഇത് കൈകാര്യം ചെയ്യും',
    'I would like ongoing developer support': 'തുടർച്ചയായ ഡെവലപ്പർ പിന്തുണ ആവശ്യമാണ്',
    'Pickup or takeaway': 'പിക്കപ്പ് അല്ലെങ്കിൽ ടേക്ക്അവേ',
    'Local delivery': 'ലോക്കൽ ഡെലിവറി',
    'Standard shipping': 'സ്റ്റാൻഡേർഡ് ഷിപ്പിംഗ്',
    'Digital delivery': 'ഡിജിറ്റൽ ഡെലിവറി',
    'Launch core features first within 2-4 weeks': 'ആദ്യം പ്രധാന ഫീച്ചറുകൾ 2-4 ആഴ്ചയ്ക്കുള്ളിൽ ലോഞ്ച് ചെയ്യുക',
    'Full-featured launch within 1-2 months': '1-2 മാസത്തിനുള്ളിൽ പൂർണ്ണ ഫീച്ചറുകളോടെ ലോഞ്ച് ചെയ്യുക',
    'Flexible timeline based on scope': 'വ്യാപ്തി അടിസ്ഥാനമാക്കിയുള്ള വഴക്കമുള്ള സമയപരിധി',
    'We already have them': 'ഞങ്ങളുടെ പക്കൽ ഇതിനകം ഉണ്ട്',
    'Please set them up for us': 'ദയവായി ഞങ്ങൾക്കായി അവ സജ്ജീകരിക്കുക',
    'Clean and minimalist': 'വൃത്തിയുള്ളതും ലളിതവുമായ',
    'Warm and welcoming': 'സൗഹൃദപരവും ആകർഷകവുമായ',
    'Bold and modern': 'ബോൾഡും ആധുനികവുമായ',
    'Match my existing brand or logo': 'എന്റെ നിലവിലുള്ള ബ്രാൻഡിനോ ലോഗോയ്ക്കോ അനുയോജ്യമായി',
    'Yes, via an easy-to-use admin dashboard': 'അതെ, ഉപയോഗിക്കാൻ എളുപ്പമുള്ള അഡ്മിൻ ഡാഷ്‌ബോർഡ് വഴി',
    'No, a developer will handle updates': 'ഇല്ല, അപ്‌ഡേറ്റുകൾ ഡെവലപ്പർ കൈകാര്യം ചെയ്യും',
    'Standard fast loading for small to medium traffic': 'ചെറുതും ഇടത്തരവുമായ ട്രാഫിക്കിന് വേഗത്തിലുള്ള ലോഡിംഗ്',
    'High traffic with real-time responsiveness': 'റിയൽ-ടൈം പ്രതികരണത്തോടുകൂടിയ ഉയർന്ന ട്രാഫിക്',
    Yes: 'അതെ',
    No: 'ഇല്ല',
    'Excel or CSV spreadsheet': 'Excel അല്ലെങ്കിൽ CSV സ്പ്രെഡ്ഷീറ്റ്',
    Tally: 'ടാലി (Tally)',
    'Existing POS system': 'നിലവിലുള്ള POS സിസ്റ്റം',
  },
  ...OPTION_LABELS_GROUP_1,
  ...OPTION_LABELS_GROUP_2,
};

const RATIONALE_DESCRIPTIONS = {
  te: {
    'The project involves selling or orders, so we need to know how customers should pay.':
      'ఈ ప్రాజెక్ట్‌లో అమ్మకాలు లేదా ఆర్డర్లు ఉన్నాయి, కాబట్టి కస్టమర్లు ఎలా చెల్లించాలో మేము తెలుసుకోవాలి.',
    'We need to know who should be able to sign in or access different parts of the site.':
      'సైట్‌లోని వివిధ భాగాలలో ఎవరు సైన్ ఇన్ చేయాలి లేదా యాక్సెస్ చేయగలగాలి అనేది మేము తెలుసుకోవాలి.',
    'Different team members may need different levels of control.':
      'వివిధ టీమ్ సభ్యులకు వేర్వేరు నియంత్రణ స్థాయిలు అవసరం కావచ్చు.',
    'Knowing what customers or staff need to save helps plan storage and backups.':
      'కస్టమర్లు లేదా సిబ్బంది ఏమి సేవ్ చేయాలో తెలుసుకోవడం స్టోరేజ్ మరియు బ్యాకప్‌లను ప్లాన్ చేయడంలో సహాయపడుతుంది.',
    'We need to know how customers should be notified about orders or bookings.':
      'ఆర్డర్లు లేదా బుకింగ్‌ల గురించి కస్టమర్లకు ఎలా తెలియజేయాలో మేము తెలుసుకోవాలి.',
    'Connecting to existing tools affects development scope.':
      'ప్రస్తుత టూల్స్‌కు కనెక్ట్ చేయడం డెవలప్‌మెంట్ పరిధిని ప్రభావితం చేస్తుంది.',
    'Handling sensitive personal or financial information requires extra privacy safeguards.':
      'సున్నితమైన వ్యక్తిగత లేదా ఆర్థిక సమాచారాన్ని నిర్వహించడానికి అదనపు గోప్యతా రక్షణలు అవసరం.',
    'Knowing your expected traffic helps size the platform appropriately.':
      'మీరు ఆశించే ట్రాఫిక్ తెలుసుకోవడం ప్లాట్‌ఫారమ్ సామర్థ్యాన్ని సరిగ్గా అంచనా వేయడానికి సహాయపడుతుంది.',
    'Knowing whether a domain or hosting account exists helps plan launch steps.':
      'డొమైన్ లేదా హోస్టింగ్ ఖాతా ఉందో లేదో తెలుసుకోవడం లాంచ్ దశలను ప్లాన్ చేయడంలో సహాయపడుతుంది.',
    'Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.':
      'లాంచ్ తర్వాత అప్డేట్లను మీరు ఎలా నిర్వహించాలనుకుంటున్నారో తెలుసుకోవడం అడ్మిన్ ఎడిటింగ్ ఇంటర్‌ఫేస్ అవసరమా కాదా అని నిర్ణయించడానికి సహాయపడుతుంది.',
    'Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.':
      'ఆన్‌లైన్ ఆర్డరింగ్ విధానాలు కస్టమర్లు ఆర్డర్లను పికప్ చేసుకుంటారా, లోకల్ డెలివరీ పొందుతారా లేదా షిప్పింగ్ ఉపయోగిస్తారా అనే దానిపై ఆధారపడి ఉంటాయి.',
    'Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.':
      'లాంచ్ సమయాన్ని మరియు ముందుగా ప్రధాన వెర్షన్‌తో ప్రారంభించాలా వద్దా అనేది స్పష్టం చేయడం రోడ్‌మ్యాప్‌ను ప్రాధాన్యత ఇవ్వడానికి సహాయపడుతుంది.',
    'Requirement needs clarification.':
      'ఈ అవసరానికి మరింత స్పష్టీకరణ అవసరం.',
    'Requirement is unclear and needs clarification.':
      'ఈ అవసరం అస్పష్టంగా ఉంది మరియు స్పష్టీకరణ అవసరం.',
    'Important project detail is missing.':
      'ముఖ్యమైన ప్రాజెక్ట్ వివరాలు లోపించాయి.',
    'Added by freelancer':
      'ఫ్రీలాన్సర్ జోడించారు',
    'Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.':
      'అసలు వివరణలో ఆధారం ఉంది, కానీ అవసరం అస్పష్టంగా ఉంది మరియు సమీక్ష అవసరం.',
    'Requirement is directly supported by its source sentence in the original description.':
      'అసలు వివరణలోని మూల వాక్యం ద్వారా ఈ అవసరం నేరుగా నిర్ధారించబడింది.',
    'Requirement partially matches the source sentence and needs manual review.':
      'ఈ అవసరం మూల వాక్యంతో పాక్షికంగా మాత్రమే సరిపోలుతుంది మరియు మాన్యువల్ సమీక్ష అవసరం.',
    'Client indicated this feature is deferred for later (not confirmed for initial scope).':
      'ఈ ఫీచర్‌ను క్లయింట్ తర్వాతకు వాయిదా వేశారు (ప్రారంభ స్కోప్‌కు నిర్ధారించబడలేదు).',
    'Requirement conflicts with another access/authentication statement in the brief and requires client clarification.':
      'ఈ అవసరం బ్రీఫ్‌లోని మరో యాక్సెస్/లాగిన్ ప్రకటనతో విభేదిస్తోంది మరియు క్లయింట్ స్పష్టీకరణ అవసరం.',
    'Requirement conflicts with another payment statement in the brief and requires client clarification.':
      'ఈ అవసరం బ్రీఫ్‌లోని మరో చెల్లింపు ప్రకటనతో విభేదిస్తోంది మరియు క్లయింట్ స్పష్టీకరణ అవసరం.',
    'Requirement negation conflicts with the supporting source sentence.':
      'అవసరంలోని వ్యతిరేక అర్థం మూల వాక్యంతో విభేదిస్తోంది.',
    'Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.':
      'ఫాస్ట్ లేదా ఎక్స్‌ప్రెస్ డెలివరీకి స్పష్టమైన డెలివరీ సమయ వ్యవధి (SLA) మరియు కవరేజ్ పరిధి లేదా జోన్లు అవసరం.',
    'Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.':
      'కూపన్లు మరియు డిస్కౌంట్లకు తగ్గింపు రకం, కనీస ఆర్డర్ మొత్తం మరియు గడువు నియమాలు స్పష్టంగా ఉండాలి.',
    'Importing existing inventory or legacy data requires knowing the source file format or system.':
      'ప్రస్తుత ఇన్వెంటరీ లేదా పాత డేటాను దిగుమతి చేయడానికి సోర్స్ ఫైల్ ఫార్మాట్ లేదా సిస్టమ్ తెలుసుకోవడం అవసరం.',
  },
  hi: {
    'The project involves selling or orders, so we need to know how customers should pay.':
      'इस प्रोजेक्ट में बिक्री या ऑर्डर शामिल हैं, इसलिए हमें जानना ज़रूरी है कि ग्राहक भुगतान कैसे करेंगे।',
    'We need to know who should be able to sign in or access different parts of the site.':
      'हमें यह जानना आवश्यक है कि साइट के विभिन्न हिस्सों में कौन साइन इन या एक्सेस कर सकेगा।',
    'Different team members may need different levels of control.':
      'टीम के अलग-अलग सदस्यों को अलग-अलग नियंत्रण स्तर की आवश्यकता हो सकती है।',
    'Knowing what customers or staff need to save helps plan storage and backups.':
      'ग्राहकों या स्टाफ को क्या सेव करना है यह जानने से स्टोरेज और बैकअप की योजना बनाने में मदद मिलती है।',
    'We need to know how customers should be notified about orders or bookings.':
      'हमें यह जानना आवश्यक है कि ग्राहकों को ऑर्डर या बुकिंग की सूचना कैसे मिलनी चाहिए।',
    'Connecting to existing tools affects development scope.':
      'मौजूदा टूल्स से जोड़ना डेवलपमेंट के दायरे को प्रभावित करता है।',
    'Handling sensitive personal or financial information requires extra privacy safeguards.':
      'संवेदनशील व्यक्तिगत या वित्तीय जानकारी संभालने के लिए अतिरिक्त गोपनीयता सुरक्षा की आवश्यकता होती है।',
    'Knowing your expected traffic helps size the platform appropriately.':
      'अपेक्षित ट्रैफिक जानने से प्लेटफ़ॉर्म की क्षमता को सही ढंग से तय करने में मदद मिलती है।',
    'Knowing whether a domain or hosting account exists helps plan launch steps.':
      'डोमेन या होस्टिंग अकाउंट मौजूद है या नहीं यह जानने से लॉन्च के चरणों की योजना बनाने में मदद मिलती है।',
    'Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.':
      'लॉन्च के बाद आप अपडेट कैसे प्रबंधित करेंगे यह जानने से एडमिन एडिटिंग इंटरफ़ेस की आवश्यकता तय करने में मदद मिलती है।',
    'Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.':
      'ऑनलाइन ऑर्डरिंग प्रक्रिया इस बात पर निर्भर करती है कि ग्राहक ऑर्डर पिकअप करेंगे, लोकल डिलीवरी लेंगे या शिपिंग उपयोग करेंगे।',
    'Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.':
      'लॉन्च समय और पहले मुख्य संस्करण से शुरुआत करने की प्राथमिकता स्पष्ट करने से रोडमैप तय करने में मदद मिलती है।',
    'Requirement needs clarification.':
      'इस आवश्यकता पर स्पष्टीकरण की जरूरत है।',
    'Requirement is unclear and needs clarification.':
      'यह आवश्यकता अस्पष्ट है और स्पष्टीकरण की आवश्यकता है।',
    'Important project detail is missing.':
      'महत्वपूर्ण प्रोजेक्ट विवरण गायब है।',
    'Added by freelancer':
      'फ़्रीलांसर द्वारा जोड़ा गया',
    'Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.':
      'मूल विवरण में साक्ष्य मौजूद है, लेकिन यह आवश्यकता अस्पष्ट है और समीक्षा की आवश्यकता है।',
    'Requirement is directly supported by its source sentence in the original description.':
      'मूल विवरण के स्रोत वाक्य द्वारा यह आवश्यकता सीधे समर्थित है।',
    'Requirement partially matches the source sentence and needs manual review.':
      'यह आवश्यकता स्रोत वाक्य से आंशिक रूप से मेल खाती है और मैन्युअल समीक्षा की आवश्यकता है।',
    'Client indicated this feature is deferred for later (not confirmed for initial scope).':
      'क्लाइंट ने संकेत दिया कि यह सुविधा बाद के लिए टाली गई है (प्रारंभिक दायरे में पुष्ट नहीं है)।',
    'Requirement conflicts with another access/authentication statement in the brief and requires client clarification.':
      'यह आवश्यकता ब्रीफ में किसी अन्य एक्सेस/प्रमाणीकरण कथन से विरोधाभासी है और क्लाइंट स्पष्टीकरण आवश्यक है।',
    'Requirement conflicts with another payment statement in the brief and requires client clarification.':
      'यह आवश्यकता ब्रीफ में किसी अन्य भुगतान कथन से विरोधाभासी है और क्लाइंट स्पष्टीकरण आवश्यक है।',
    'Requirement negation conflicts with the supporting source sentence.':
      'आवश्यकता का नकारात्मक रूप सहायक स्रोत वाक्य से मेल नहीं खाता।',
    'Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.':
      'फास्ट या एक्सप्रेस डिलीवरी के लिए स्पष्ट डिलीवरी समय सीमा (SLA) और कवरेज दायरा या ज़ोन आवश्यक हैं।',
    'Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.':
      'कूपन और डिस्काउंट के लिए छूट के प्रकार, न्यूनतम ऑर्डर राशि और समाप्ति नियमों की स्पष्टता आवश्यक है।',
    'Importing existing inventory or legacy data requires knowing the source file format or system.':
      'मौजूदा इन्वेंटरी या पुराने डेटा को इम्पोर्ट करने के लिए स्रोत फ़ाइल फ़ॉर्मेट या सिस्टम जानना आवश्यक है।',
  },
  ta: {
    'The project involves selling or orders, so we need to know how customers should pay.':
      'இந்தத் திட்டத்தில் விற்பனை அல்லது ஆர்டர்கள் உள்ளதால், வாடிக்கையாளர்கள் எவ்வாறு பணம் செலுத்த வேண்டும் என்பதை அறிய வேண்டும்.',
    'We need to know who should be able to sign in or access different parts of the site.':
      'தளத்தின் வெவ்வேறு பகுதிகளில் யார் உள்நுழைய அல்லது அணுக முடியும் என்பதை அறிய வேண்டும்.',
    'Different team members may need different levels of control.':
      'வெவ்வேறு குழு உறுப்பினர்களுக்கு வெவ்வேறு அளவிலான கட்டுப்பாடு தேவைப்படலாம்.',
    'Knowing what customers or staff need to save helps plan storage and backups.':
      'வாடிக்கையாளர்கள் அல்லது பணியாளர்கள் எதைச் சேமிக்க வேண்டும் என்பதை அறிவது சேமிப்பகம் மற்றும் காப்புப்பிரதியைத் திட்டமிட உதவுகிறது.',
    'We need to know how customers should be notified about orders or bookings.':
      'ஆர்டர்கள் அல்லது முன்பதிவுகள் குறித்து வாடிக்கையாளர்களுக்கு எவ்வாறு தெரிவிக்க வேண்டும் என்பதை அறிய வேண்டும்.',
    'Connecting to existing tools affects development scope.':
      'ஏற்கனவே உள்ள கருவிகளுடன் இணைப்பது மேம்பாட்டு அளவைப் பாதிக்கும்.',
    'Handling sensitive personal or financial information requires extra privacy safeguards.':
      'முக்கியமான தனிப்பட்ட அல்லது நிதி தகவல்களைக் கையாள கூடுதல் தனியுரிமை பாதுகாப்புகள் தேவை.',
    'Knowing your expected traffic helps size the platform appropriately.':
      'எதிர்பார்க்கப்படும் போக்குவரத்தை அறிவது தளத்தின் திறனை சரியாக அமைக்க உதவுகிறது.',
    'Knowing whether a domain or hosting account exists helps plan launch steps.':
      'டொமைன் அல்லது ஹோஸ்டிங் கணக்கு உள்ளதா என்பதை அறிவது வெளியீட்டு படிகளைத் திட்டமிட உதவுகிறது.',
    'Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.':
      'வெளியீட்டிற்குப் பிறகு புதுப்பிப்புகளை எவ்வாறு நிர்வகிக்க விரும்புகிறீர்கள் என்பதை அறிவது நிர்வாகத் திருத்த இடைமுகம் தேவையா என்பதைத் தீர்மானிக்க உதவும்.',
    'Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.':
      'ஆன்லைன் ஆர்டர் செயல்முறை வாடிக்கையாளர்கள் ஆர்டரை நேரில் எடுப்பதா, உள்ளூர் டெலிவரியா அல்லது ஷிப்பிங்கா என்பதைப் பொறுத்தது.',
    'Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.':
      'வெளியீட்டு நேரத்தையும் முதலில் அடிப்படை பதிப்பைத் தொடங்குவதையும் தெளிவுபடுத்துவது செயல் திட்டத்தை வரிசைப்படுத்த உதவுகிறது.',
    'Requirement needs clarification.':
      'இந்தத் தேவைக்குத் தெளிவுபடுத்தல் அவசியம்.',
    'Requirement is unclear and needs clarification.':
      'இந்தத் தேவை தெளிவற்றதாக உள்ளது, விளக்கம் தேவை.',
    'Important project detail is missing.':
      'முக்கியமான திட்ட விவரம் விடுபட்டுள்ளது.',
    'Added by freelancer':
      'ஃப்ரீலான்சரால் சேர்க்கப்பட்டது',
    'Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.':
      'அசல் விளக்கத்தில் ஆதாரம் உள்ளது, ஆனால் தேவை தெளிவற்றதாக உள்ளதால் மதிப்பாய்வு தேவை.',
    'Requirement is directly supported by its source sentence in the original description.':
      'அசல் விளக்கத்தில் உள்ள மூல வாக்கியத்தால் இந்தத் தேவை நேரடியாக ஆதரிக்கப்படுகிறது.',
    'Requirement partially matches the source sentence and needs manual review.':
      'இந்தத் தேவை மூல வாக்கியத்துடன் பகுதியாக மட்டுமே பொருந்துகிறது, கைமுறை மதிப்பாய்வு தேவை.',
    'Client indicated this feature is deferred for later (not confirmed for initial scope).':
      'இந்த அம்சம் பின்னர் சேர்க்கப்படும் என வாடிக்கையாளர் குறிப்பிட்டுள்ளார் (ஆரம்ப வரம்பில் உறுதிப்படுத்தப்படவில்லை).',
    'Requirement conflicts with another access/authentication statement in the brief and requires client clarification.':
      'இந்தத் தேவை குறிப்பில் உள்ள மற்றொரு அணுகல்/அங்கீகாரக் கூற்றுடன் முரண்படுகிறது; வாடிக்கையாளர் விளக்கம் தேவை.',
    'Requirement conflicts with another payment statement in the brief and requires client clarification.':
      'இந்தத் தேவை குறிப்பில் உள்ள மற்றொரு கட்டணக் கூற்றுடன் முரண்படுகிறது; வாடிக்கையாளர் விளக்கம் தேவை.',
    'Requirement negation conflicts with the supporting source sentence.':
      'தேவையின் எதிர்மறைப் பொருள் ஆதார வாக்கியத்துடன் முரண்படுகிறது.',
    'Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.':
      'விரைவு அல்லது எக்ஸ்பிரஸ் டெலிவரிக்கு தெளிவான டெலிவரி நேர வரம்பு (SLA) மற்றும் சேவைப் பகுதி தேவை.',
    'Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.':
      'கூப்பன்கள் மற்றும் தள்ளுபடிகளுக்கு தள்ளுபடி வகை, குறைந்தபட்ச ஆர்டர் தொகை மற்றும் காலாவதி விதிகள் தெளிவாக இருக்க வேண்டும்.',
    'Importing existing inventory or legacy data requires knowing the source file format or system.':
      'ஏற்கனவே உள்ள சரக்கு அல்லது பழைய தரவை இறக்குமதி செய்ய மூல கோப்பு வடிவம் அல்லது அமைப்பை அறிய வேண்டும்.',
  },
  kn: {
    'The project involves selling or orders, so we need to know how customers should pay.':
      'ಈ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ ಮಾರಾಟ ಅಥವಾ ಆರ್ಡರ್‌ಗಳು ಒಳಗೊಂಡಿರುವುದರಿಂದ ಗ್ರಾಹಕರು ಹೇಗೆ ಪಾವತಿಸಬೇಕೆಂದು ತಿಳಿಯಬೇಕು.',
    'We need to know who should be able to sign in or access different parts of the site.':
      'ಸೈಟ್‌ನ ವಿವಿಧ ಭಾಗಗಳಿಗೆ ಯಾರು ಸೈನ್ ಇನ್ ಮಾಡಬೇಕು ಅಥವಾ ಪ್ರವೇಶ ಹೊಂದಿರಬೇಕು ಎಂಬುದನ್ನು ನಾವು ತಿಳಿಯಬೇಕು.',
    'Different team members may need different levels of control.':
      'ವಿವಿಧ ತಂಡದ ಸದಸ್ಯರಿಗೆ ವಿಭಿನ್ನ ಮಟ್ಟದ ನಿಯಂತ್ರಣ ಬೇಕಾಗಬಹುದು.',
    'Knowing what customers or staff need to save helps plan storage and backups.':
      'ಗ್ರಾಹಕರು ಅಥವಾ ಸಿಬ್ಬಂದಿ ಏನನ್ನು ಉಳಿಸಬೇಕೆಂದು ತಿಳಿಯುವುದು ಸಂಗ್ರಹಣೆ ಮತ್ತು ಬ್ಯಾಕಪ್‌ಗಳನ್ನು ಯೋಜಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.',
    'We need to know how customers should be notified about orders or bookings.':
      'ಆರ್ಡರ್‌ಗಳು ಅಥವಾ ಬುಕಿಂಗ್‌ಗಳ ಬಗ್ಗೆ ಗ್ರಾಹಕರಿಗೆ ಹೇಗೆ ತಿಳಿಸಬೇಕು ಎಂಬುದನ್ನು ನಾವು ತಿಳಿಯಬೇಕು.',
    'Connecting to existing tools affects development scope.':
      'ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಟೂಲ್‌ಗಳಿಗೆ ಸಂಪರ್ಕಿಸುವುದು ಅಭಿವೃದ್ಧಿ ವ್ಯಾಪ್ತಿಯ ಮೇಲೆ ಪರಿಣಾಮ ಬೀರುತ್ತದೆ.',
    'Handling sensitive personal or financial information requires extra privacy safeguards.':
      'ಸೂಕ್ಷ್ಮ ವೈಯಕ್ತಿಕ ಅಥವಾ ಹಣಕಾಸಿನ ಮಾಹಿತಿಯನ್ನು ನಿರ್ವಹಿಸಲು ಹೆಚ್ಚುವರಿ ಗೌಪ್ಯತಾ ರಕ್ಷಣೆಗಳು ಅಗತ್ಯವಿದೆ.',
    'Knowing your expected traffic helps size the platform appropriately.':
      'ನಿರೀಕ್ಷಿತ ಟ್ರಾಫಿಕ್ ತಿಳಿಯುವುದು ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಸಾಮರ್ಥ್ಯವನ್ನು ಸರಿಯಾಗಿ ನಿರ್ಧರಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.',
    'Knowing whether a domain or hosting account exists helps plan launch steps.':
      'ಡೊಮೇನ್ ಅಥವಾ ಹೋಸ್ಟಿಂಗ್ ಖಾತೆ ಇದೆಯೇ ಎಂದು ತಿಳಿಯುವುದು ಬಿಡುಗಡೆ ಹಂತಗಳನ್ನು ಯೋಜಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.',
    'Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.':
      'ಬಿಡುಗಡೆಯ ನಂತರ ನವೀಕರಣಗಳನ್ನು ಹೇಗೆ ನಿರ್ವಹಿಸಬೇಕೆಂದು ತಿಳಿಯುವುದು ಅಡ್ಮಿನ್ ಎಡಿಟಿಂಗ್ ಇಂಟರ್‌ಫೇಸ್ ಅಗತ್ಯವಿದೆಯೇ ಎಂದು ನಿರ್ಧರಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.',
    'Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.':
      'ಆನ್‌ಲೈನ್ ಆರ್ಡರ್ ಪ್ರಕ್ರಿಯೆಯು ಗ್ರಾಹಕರು ಆರ್ಡರ್ ಅನ್ನು ಪಿಕಪ್ ಮಾಡುತ್ತಾರೆಯೇ, ಸ್ಥಳೀಯ ಡೆಲಿವರಿ ಪಡೆಯುತ್ತಾರೆಯೇ ಅಥವಾ ಶಿಪ್ಪಿಂಗ್ ಬಳಸುತ್ತಾರೆಯೇ ಎಂಬುದರ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿದೆ.',
    'Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.':
      'ಬಿಡುಗಡೆ ಸಮಯ ಮತ್ತು ಪ್ರಮುಖ ಆವೃತ್ತಿಯೊಂದಿಗೆ ಪ್ರಾರಂಭಿಸಬೇಕೇ ಎಂಬುದನ್ನು ಸ್ಪಷ್ಟಪಡಿಸುವುದು ರೋಡ್‌ಮ್ಯಾಪ್ ಆದ್ಯತೆ ನೀಡಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ.',
    'Requirement needs clarification.':
      'ಈ ಅಗತ್ಯಕ್ಕೆ ಸ್ಪಷ್ಟೀಕರಣದ ಅಗತ್ಯವಿದೆ.',
    'Requirement is unclear and needs clarification.':
      'ಈ ಅಗತ್ಯ ಅಸ್ಪಷ್ಟವಾಗಿದೆ ಮತ್ತು ಸ್ಪಷ್ಟೀಕರಣ ಬೇಕು.',
    'Important project detail is missing.':
      'ಪ್ರಮುಖ ಪ್ರಾಜೆಕ್ಟ್ ವಿವರ ಕಾಣೆಯಾಗಿದೆ.',
    'Added by freelancer':
      'ಫ್ರೀಲ್ಯಾನ್ಸರ್ ಸೇರಿಸಿದ್ದಾರೆ',
    'Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.':
      'ಮೂಲ ವಿವರಣೆಯಲ್ಲಿ ಆಧಾರವಿದೆ, ಆದರೆ ಈ ಅಗತ್ಯ ಅಸ್ಪಷ್ಟವಾಗಿದ್ದು ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ.',
    'Requirement is directly supported by its source sentence in the original description.':
      'ಮೂಲ ವಿವರಣೆಯ ಮೂಲ ವಾಕ್ಯದಿಂದ ಈ ಅಗತ್ಯವು ನೇರವಾಗಿ ಬೆಂಬಲಿತವಾಗಿದೆ.',
    'Requirement partially matches the source sentence and needs manual review.':
      'ಈ ಅಗತ್ಯವು ಮೂಲ ವಾಕ್ಯಕ್ಕೆ ಭಾಗಶಃ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ ಮತ್ತು ಕೈಯಾರೆ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ.',
    'Client indicated this feature is deferred for later (not confirmed for initial scope).':
      'ಈ ವೈಶಿಷ್ಟ್ಯವನ್ನು ನಂತರಕ್ಕೆ ಮುಂದೂಡಲಾಗಿದೆ ಎಂದು ಗ್ರಾಹಕರು ಸೂಚಿಸಿದ್ದಾರೆ (ಆರಂಭಿಕ ವ್ಯಾಪ್ತಿಗೆ ದೃಢೀಕರಿಸಿಲ್ಲ).',
    'Requirement conflicts with another access/authentication statement in the brief and requires client clarification.':
      'ಈ ಅಗತ್ಯವು ಬ್ರೀಫ್‌ನಲ್ಲಿರುವ ಮತ್ತೊಂದು ಪ್ರವೇಶ/ದೃಢೀಕರಣ ಹೇಳಿಕೆಗೆ ವಿರುದ್ಧವಾಗಿದೆ ಮತ್ತು ಗ್ರಾಹಕರ ಸ್ಪಷ್ಟೀಕರಣ ಅಗತ್ಯವಿದೆ.',
    'Requirement conflicts with another payment statement in the brief and requires client clarification.':
      'ಈ ಅಗತ್ಯವು ಬ್ರೀಫ್‌ನಲ್ಲಿರುವ ಮತ್ತೊಂದು ಪಾವತಿ ಹೇಳಿಕೆಗೆ ವಿರುದ್ಧವಾಗಿದೆ ಮತ್ತು ಗ್ರಾಹಕರ ಸ್ಪಷ್ಟೀಕರಣ ಅಗತ್ಯವಿದೆ.',
    'Requirement negation conflicts with the supporting source sentence.':
      'ಅಗತ್ಯದ ನಿರಾಕರಣಾ ಅರ್ಥವು ಆಧಾರ ವಾಕ್ಯದೊಂದಿಗೆ ವಿರುದ್ಧವಾಗಿದೆ.',
    'Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.':
      'ವೇಗದ ಅಥವಾ ಎಕ್ಸ್‌ಪ್ರೆಸ್ ಡೆಲಿವರಿಗೆ ಸ್ಪಷ್ಟವಾದ ಡೆಲಿವರಿ ಸಮಯ ಮಿತಿ (SLA) ಮತ್ತು ಸೇವಾ ವ್ಯಾಪ್ತಿ ಅಥವಾ ವಲಯಗಳು ಅಗತ್ಯವಿದೆ.',
    'Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.':
      'ಕೂಪನ್‌ಗಳು ಮತ್ತು ರಿಯಾಯಿತಿಗಳಿಗೆ ರಿಯಾಯಿತಿ ಪ್ರಕಾರ, ಕನಿಷ್ಠ ಆರ್ಡರ್ ಮೊತ್ತ ಮತ್ತು ಅವಧಿ ಮೀರುವ ನಿಯಮಗಳು ಸ್ಪಷ್ಟವಾಗಿರಬೇಕು.',
    'Importing existing inventory or legacy data requires knowing the source file format or system.':
      'ಪ್ರಸ್ತುತ ಇನ್ವೆಂಟರಿ ಅಥವಾ ಹಳೆಯ ಡೇಟಾವನ್ನು ಆಮದು ಮಾಡಿಕೊಳ್ಳಲು ಮೂಲ ಫೈಲ್ ಫಾರ್ಮ್ಯಾಟ್ ಅಥವಾ ಸಿಸ್ಟಮ್ ತಿಳಿಯುವುದು ಅಗತ್ಯವಿದೆ.',
  },
  ml: {
    'The project involves selling or orders, so we need to know how customers should pay.':
      'ഈ പ്രോജക്റ്റിൽ വിൽപ്പനയോ ഓർഡറുകളോ ഉൾപ്പെടുന്നതിനാൽ ഉപഭോക്താക്കൾ എങ്ങനെ പണമടയ്ക്കണമെന്ന് അറിയേണ്ടതുണ്ട്.',
    'We need to know who should be able to sign in or access different parts of the site.':
      'സൈറ്റിന്റെ വിവിധ ഭാഗങ്ങളിൽ ആർക്കൊക്കെ സൈൻ ഇൻ ചെയ്യാനോ ആക്‌സസ് ചെയ്യാനോ കഴിയണമെന്ന് അറിയേണ്ടതുണ്ട്.',
    'Different team members may need different levels of control.':
      'വ്യത്യസ്ത ടീം അംഗങ്ങൾക്ക് വ്യത്യസ്ത നിയന്ത്രണ നിലവാരങ്ങൾ ആവശ്യമായി വന്നേക്കാം.',
    'Knowing what customers or staff need to save helps plan storage and backups.':
      'ഉപഭോക്താക്കളോ ജീവനക്കാരോ എന്താണ് സേവ് ചെയ്യേണ്ടതെന്ന് അറിയുന്നത് സ്റ്റോറേജും ബാക്കപ്പുകളും ആസൂത്രണം ചെയ്യാൻ സഹായിക്കുന്നു.',
    'We need to know how customers should be notified about orders or bookings.':
      'ഓർഡറുകളെക്കുറിച്ചോ ബുക്കിംഗുകളെക്കുറിച്ചോ ഉപഭോക്താക്കളെ എങ്ങനെ അറിയിക്കണമെന്ന് അറിയേണ്ടതുണ്ട്.',
    'Connecting to existing tools affects development scope.':
      'നിലവിലുള്ള ടൂളുകളുമായി ബന്ധിപ്പിക്കുന്നത് ഡെവലപ്‌മെന്റ് വ്യാപ്തിയെ ബാധിക്കും.',
    'Handling sensitive personal or financial information requires extra privacy safeguards.':
      'സെൻസിറ്റീവായ വ്യക്തിഗത അല്ലെങ്കിൽ സാമ്പത്തിക വിവരങ്ങൾ കൈകാര്യം ചെയ്യുന്നതിന് അധിക സ്വകാര്യതാ സുരക്ഷാ സംവിധാനങ്ങൾ ആവശ്യമാണ്.',
    'Knowing your expected traffic helps size the platform appropriately.':
      'പ്രതീക്ഷിക്കുന്ന ട്രാഫിക് അറിയുന്നത് പ്ലാറ്റ്‌ഫോമിന്റെ ശേഷി ശരിയായി നിർണ്ണയിക്കാൻ സഹായിക്കുന്നു.',
    'Knowing whether a domain or hosting account exists helps plan launch steps.':
      'ഡൊമെയ്‌നോ ഹോസ്റ്റിംഗ് അക്കൗണ്ടോ ഉണ്ടോ എന്ന് അറിയുന്നത് ലോഞ്ച് ഘട്ടങ്ങൾ ആസൂത്രണം ചെയ്യാൻ സഹായിക്കുന്നു.',
    'Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.':
      'ലോഞ്ചിന് ശേഷം അപ്‌ഡേറ്റുകൾ എങ്ങനെ കൈകാര്യം ചെയ്യണമെന്ന് അറിയുന്നത് അഡ്മിൻ എഡിറ്റിംഗ് ഇന്റർഫേസ് ആവശ്യമുണ്ടോ എന്ന് തീരുമാനിക്കാൻ സഹായിക്കുന്നു.',
    'Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.':
      'ഓൺലൈൻ ഓർഡർ പ്രവർത്തനങ്ങൾ ഉപഭോക്താക്കൾ ഓർഡർ പിക്കപ്പ് ചെയ്യുമോ, ലോക്കൽ ഡെലിവറി സ്വീകരിക്കുമോ, അതോ ഷിപ്പിംഗ് ഉപയോഗിക്കുമോ എന്നതിനെ ആശ്രയിച്ചിരിക്കുന്നു.',
    'Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.':
      'ലോഞ്ച് സമയവും ആദ്യം പ്രധാന ഫീച്ചറുകളോടെ തുടങ്ങണമോ എന്നതും വ്യക്തമാക്കുന്നത് റോഡ്‌മാപ്പ് മുൻഗണന നൽകാൻ സഹായിക്കുന്നു.',
    'Requirement needs clarification.':
      'ഈ ആവശ്യകതയ്ക്ക് വ്യക്തത ആവശ്യമാണ്.',
    'Requirement is unclear and needs clarification.':
      'ഈ ആവശ്യകത വ്യക്തമല്ല, വിശദീകരണം ആവശ്യമാണ്.',
    'Important project detail is missing.':
      'പ്രധാനപ്പെട്ട പ്രോജക്റ്റ് വിവരം വിട്ടുപോയിട്ടുണ്ട്.',
    'Added by freelancer':
      'ഫ്രീലാൻസർ ചേർത്തത്',
    'Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.':
      'യഥാർത്ഥ വിവരണത്തിൽ തെളിവുണ്ട്, പക്ഷേ ആവശ്യകത അവ്യക്തമായതിനാൽ അവലോകനം ആവശ്യമാണ്.',
    'Requirement is directly supported by its source sentence in the original description.':
      'യഥാർത്ഥ വിവരണത്തിലെ മൂല വാക്യം ഈ ആവശ്യകതയെ നേരിട്ട് പിന്തുണയ്ക്കുന്നു.',
    'Requirement partially matches the source sentence and needs manual review.':
      'ഈ ആവശ്യകത മൂല വാക്യവുമായി ഭാഗികമായി മാത്രമേ പൊരുത്തപ്പെടുന്നുള്ളൂ, മാനുവൽ അവലോകനം ആവശ്യമാണ്.',
    'Client indicated this feature is deferred for later (not confirmed for initial scope).':
      'ഈ ഫീച്ചർ പിന്നീടത്തേക്ക് മാറ്റിവച്ചതായി ക്ലയന്റ് സൂചിപ്പിച്ചു (പ്രാരംഭ വ്യാപ്തിയിൽ സ്ഥിരീകരിച്ചിട്ടില്ല).',
    'Requirement conflicts with another access/authentication statement in the brief and requires client clarification.':
      'ഈ ആവശ്യകത ബ്രീഫിലെ മറ്റൊരു ആക്‌സസ്/ലോഗിൻ പ്രസ്താവനയുമായി പൊരുത്തപ്പെടുന്നില്ല; ക്ലയന്റ് വ്യക്തത ആവശ്യമാണ്.',
    'Requirement conflicts with another payment statement in the brief and requires client clarification.':
      'ഈ ആവശ്യകത ബ്രീഫിലെ മറ്റൊരു പേയ്‌മെന്റ് പ്രസ്താവനയുമായി പൊരുത്തപ്പെടുന്നില്ല; ക്ലയന്റ് വ്യക്തത ആവശ്യമാണ്.',
    'Requirement negation conflicts with the supporting source sentence.':
      'ആവശ്യകതയുടെ നിഷേധാർത്ഥം മൂല വാക്യവുമായി പൊരുത്തപ്പെടുന്നില്ല.',
    'Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.':
      'വേഗത്തിലുള്ളതോ എക്സ്പ്രസ് ഡെലിവറിക്കോ വ്യക്തമായ ഡെലിവറി സമയപരിധിയും (SLA) സേവന പരിധിയും ആവശ്യമാണ്.',
    'Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.':
      'കൂപ്പണുകൾക്കും ഡിസ്കൗണ്ടുകൾക്കും കിഴിവിന്റെ തരം, കുറഞ്ഞ ഓർഡർ തുക, കാലാവധി നിയമങ്ങൾ എന്നിവ വ്യക്തമായിരിക്കണം.',
    'Importing existing inventory or legacy data requires knowing the source file format or system.':
      'നിലവിലുള്ള ഇൻവെന്ററി അല്ലെങ്കിൽ പഴയ ഡാറ്റ ഇംപോർട്ട് ചെയ്യുന്നതിന് ഉറവിട ഫയൽ ഫോർമാറ്റോ സിസ്റ്റമോ അറിയേണ്ടതുണ്ട്.',
  },
  ...RATIONALE_DESCRIPTIONS_GROUP_1,
  ...RATIONALE_DESCRIPTIONS_GROUP_2,
};

const PROVENANCE_UNCERTAIN_RE =
  /^Normalized from (.+?) message;\s*interpretation is uncertain and requires review\s*\(original text preserved in evidence\)\.?$/i;

const PROVENANCE_SUPPORTED_RE =
  /^Normalized from (.+?) client message;\s*original quote preserved in evidence\s*\(translated text is not an exact client quotation\)\.?$/i;

const CLIENT_ANSWER_EVIDENCE_RE =
  /^Client answered '(.+)' to '(.+)'$/i;

const DETAILS_SUFFIX_RE = /^(.*?)\s*\(Details:\s*(.+)\)\s*$/i;
const OTHER_PREFIX_RE = /^Other:\s*(.+)$/i;

const PROVENANCE_TEMPLATES = {
  te: {
    uncertain: (lang) =>
      `${lang} సందేశం నుండి సాధారణీకరించబడింది; అర్థం అనిశ్చితంగా ఉంది మరియు సమీక్ష అవసరం (అసలు పాఠ్యం సాక్ష్యంలో భద్రపరచబడింది).`,
    supported: (lang) =>
      `${lang} క్లయింట్ సందేశం నుండి సాధారణీకరించబడింది; అసలు వాక్యం సాక్ష్యంలో భద్రపరచబడింది (అనువదించిన పాఠ్యం ఖచ్చితమైన క్లయింట్ ఉల్లేఖనం కాదు).`,
    clientAnswered: (ans, q) => `క్లయింట్ '${q}' కు '${ans}' అని సమాధానం ఇచ్చారు`,
    detailsLabel: (details) => `వివరాలు: ${details}`,
  },
  hi: {
    uncertain: (lang) =>
      `${lang} संदेश से सामान्यीकृत; व्याख्या अनिश्चित है और समीक्षा आवश्यक है (मूल पाठ साक्ष्य में सुरक्षित है)।`,
    supported: (lang) =>
      `${lang} क्लाइंट संदेश से सामान्यीकृत; मूल उद्धरण साक्ष्य में सुरक्षित है (अनुवादित पाठ क्लाइंट का सटीक उद्धरण नहीं है)।`,
    clientAnswered: (ans, q) => `क्लाइंट ने '${q}' का उत्तर '${ans}' दिया`,
    detailsLabel: (details) => `विवरण: ${details}`,
  },
  ta: {
    uncertain: (lang) =>
      `${lang} செய்தியிலிருந்து இயல்பாக்கப்பட்டது; விளக்கம் நிச்சயமற்றது மற்றும் மதிப்பாய்வு தேவை (அசல் உரை ஆதாரத்தில் பாதுகாக்கப்பட்டுள்ளது).`,
    supported: (lang) =>
      `${lang} வாடிக்கையாளர் செய்தியிலிருந்து இயல்பாக்கப்பட்டது; அசல் மேற்கோள் ஆதாரத்தில் பாதுகாக்கப்பட்டுள்ளது (மொழிபெயர்க்கப்பட்ட உரை நேரடி வாடிக்கையாளர் மேற்கோள் அல்ல).`,
    clientAnswered: (ans, q) => `வாடிக்கையாளர் '${q}' என்பதற்கு '${ans}' எனப் பதிலளித்தார்`,
    detailsLabel: (details) => `விவரங்கள்: ${details}`,
  },
  kn: {
    uncertain: (lang) =>
      `${lang} ಸಂದೇಶದಿಂದ ಸಾಮಾನ್ಯೀಕರಿಸಲಾಗಿದೆ; ಅರ್ಥ ಅನಿಶ್ಚಿತವಾಗಿದೆ ಮತ್ತು ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ (ಮೂಲ ಪಠ್ಯವನ್ನು ಆಧಾರದಲ್ಲಿ ಉಳಿಸಲಾಗಿದೆ).`,
    supported: (lang) =>
      `${lang} ಗ್ರಾಹಕರ ಸಂದೇಶದಿಂದ ಸಾಮಾನ್ಯೀಕರಿಸಲಾಗಿದೆ; ಮೂಲ ಉಲ್ಲೇಖವನ್ನು ಆಧಾರದಲ್ಲಿ ಉಳಿಸಲಾಗಿದೆ (ಅನುವಾದಿತ ಪಠ್ಯವು ನಿಖರವಾದ ಗ್ರಾಹಕ ಉಲ್ಲೇಖವಲ್ಲ).`,
    clientAnswered: (ans, q) => `ಗ್ರಾಹಕರು '${q}' ಗೆ '${ans}' ಎಂದು ಉತ್ತರಿಸಿದ್ದಾರೆ`,
    detailsLabel: (details) => `ವಿವರಗಳು: ${details}`,
  },
  ml: {
    uncertain: (lang) =>
      `${lang} സന്ദേശത്തിൽ നിന്ന് സാധാരണീകരിച്ചത്; വ്യാഖ്യാനം അനിശ്ചിതത്വത്തിലാണ്, അവലോകനം ആവശ്യമാണ് (യഥാർത്ഥ വാചകം തെളിവിൽ സംരക്ഷിച്ചിരിക്കുന്നു).`,
    supported: (lang) =>
      `${lang} ക്ലയന്റ് സന്ദേശത്തിൽ നിന്ന് സാധാരണീകരിച്ചത്; യഥാർത്ഥ ഉദ്ധരണി തെളിവിൽ സംരക്ഷിച്ചിരിക്കുന്നു (വിവർത്തനം ചെയ്ത വാചകം ക്ലയന്റിന്റെ കൃത്യമായ ഉദ്ധരണിയല്ല).`,
    clientAnswered: (ans, q) => `ക്ലയന്റ് '${q}' എന്നതിന് '${ans}' എന്ന് മറുപടി നൽകി`,
    detailsLabel: (details) => `വിശദാംശങ്ങൾ: ${details}`,
  },
  ...PROVENANCE_TEMPLATES_GROUP_1,
  ...PROVENANCE_TEMPLATES_GROUP_2,
};

export {
  QUESTION_PROMPTS,
  OPTION_LABELS,
  RATIONALE_DESCRIPTIONS,
  PROVENANCE_TEMPLATES,
};

function buildNormalizedMap(byLocale) {
  const result = {};
  for (const [locale, entries] of Object.entries(byLocale)) {
    const map = new Map();
    for (const [key, value] of Object.entries(entries)) {
      map.set(normalizeLookupText(key), value);
    }
    result[locale] = map;
  }
  return result;
}

const NORMALIZED_PROMPTS = buildNormalizedMap(QUESTION_PROMPTS);
const NORMALIZED_OPTIONS = buildNormalizedMap(OPTION_LABELS);
const NORMALIZED_REASONS = buildNormalizedMap(RATIONALE_DESCRIPTIONS);

// Reverse lookup from backend-persisted localized prompts back to canonical English prompt
const REVERSE_PROMPT_TO_EN = (() => {
  const map = new Map();
  for (const entries of Object.values(QUESTION_PROMPTS)) {
    for (const [enPrompt, localizedPrompt] of Object.entries(entries)) {
      const normLoc = normalizeLookupText(localizedPrompt);
      if (normLoc && !map.has(normLoc)) {
        map.set(normLoc, enPrompt);
      }
    }
  }
  return map;
})();

export function localizeQuestionPrompt(text, lang) {
  if (typeof text !== 'string' || !text.trim()) return text || '';
  const code = normalizeLocaleCode(lang);
  const normalized = normalizeLookupText(text);
  const canonicalEn = REVERSE_PROMPT_TO_EN.get(normalized) || normalized;
  if (code === 'en') {
    return REVERSE_PROMPT_TO_EN.has(normalized) ? canonicalEn : text;
  }
  return NORMALIZED_PROMPTS[code]?.get(canonicalEn) || text;
}

export function localizeOptionLabel(option, lang) {
  if (typeof option !== 'string' || !option.trim()) return option || '';
  const code = normalizeLocaleCode(lang);
  if (code === 'en') return option;
  const normalized = normalizeLookupText(option);
  return NORMALIZED_OPTIONS[code]?.get(normalized) || option;
}

export function localizeQuestionReason(reason, lang) {
  if (typeof reason !== 'string' || !reason.trim()) return reason || '';
  const code = normalizeLocaleCode(lang);
  if (code === 'en') return reason;

  const normalized = normalizeLookupText(reason);
  const templates = PROVENANCE_TEMPLATES[code];

  const uncertainMatch = normalized.match(PROVENANCE_UNCERTAIN_RE);
  if (uncertainMatch && templates) {
    return templates.uncertain(uncertainMatch[1]);
  }

  const supportedMatch = normalized.match(PROVENANCE_SUPPORTED_RE);
  if (supportedMatch && templates) {
    return templates.supported(supportedMatch[1]);
  }

  return NORMALIZED_REASONS[code]?.get(normalized) || reason;
}

export function localizeAnswerDisplay(answer, lang) {
  if (typeof answer !== 'string' || !answer.trim()) return answer || '';
  const code = normalizeLocaleCode(lang);
  if (code === 'en') return answer;

  let mainPart = answer.trim();
  let detailsText = '';
  const detailsMatch = mainPart.match(DETAILS_SUFFIX_RE);
  if (detailsMatch) {
    mainPart = detailsMatch[1].trim();
    detailsText = detailsMatch[2].trim();
  }

  const localizeSingleToken = (token) => {
    const trimmed = token.trim();
    const otherMatch = trimmed.match(OTHER_PREFIX_RE);
    if (otherMatch) {
      const otherLabel = localizeOptionLabel('Other', code);
      return `${otherLabel}: ${otherMatch[1].trim()}`;
    }
    return localizeOptionLabel(trimmed, code);
  };

  let localizedMain;
  if (mainPart.includes(',')) {
    const parts = mainPart.split(',').map((p) => p.trim()).filter(Boolean);
    const hasRecognizedOption = parts.some(
      (part) =>
        OTHER_PREFIX_RE.test(part) ||
        NORMALIZED_OPTIONS[code]?.has(normalizeLookupText(part))
    );
    localizedMain = hasRecognizedOption
      ? parts.map(localizeSingleToken).join(', ')
      : mainPart;
  } else {
    localizedMain = localizeSingleToken(mainPart);
  }

  if (detailsText) {
    const templates = PROVENANCE_TEMPLATES[code];
    const detailsSegment = templates
      ? templates.detailsLabel(detailsText)
      : `Details: ${detailsText}`;
    return `${localizedMain} (${detailsSegment})`;
  }

  return localizedMain;
}

export function localizeEvidenceText(evidence, lang) {
  if (typeof evidence !== 'string' || !evidence.trim()) return evidence || '';
  const code = normalizeLocaleCode(lang);
  if (code === 'en') return evidence;

  const normalized = normalizeLookupText(evidence);
  const match = normalized.match(CLIENT_ANSWER_EVIDENCE_RE);
  if (match && PROVENANCE_TEMPLATES[code]) {
    const localizedAns = localizeAnswerDisplay(match[1], code);
    const localizedQ = localizeQuestionPrompt(match[2], code);
    return PROVENANCE_TEMPLATES[code].clientAnswered(localizedAns, localizedQ);
  }

  return localizeQuestionReason(evidence, code);
}

export function localizeQuestionCard(question, lang) {
  if (!question || typeof question !== 'object') {
    return {
      questionText: '',
      reason: '',
      options: [],
    };
  }

  const rawPrompt = question.question_text ?? question.question ?? '';
  const rawOptions = Array.isArray(question.options) ? question.options : [];

  return {
    ...question,
    questionText: localizeQuestionPrompt(rawPrompt, lang),
    reason: localizeQuestionReason(question.reason || '', lang),
    options: rawOptions.map((opt) => ({
      value: opt,
      label: localizeOptionLabel(opt, lang),
    })),
  };
}
