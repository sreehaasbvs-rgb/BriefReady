export const SUPPORTED_LANGUAGES = [
  { code: 'en', nativeName: 'English', englishName: 'English', dir: 'ltr' },
  { code: 'hi', nativeName: 'हिन्दी', englishName: 'Hindi', dir: 'ltr' },
  { code: 'te', nativeName: 'తెలుగు', englishName: 'Telugu', dir: 'ltr' },
  { code: 'ta', nativeName: 'தமிழ்', englishName: 'Tamil', dir: 'ltr' },
  { code: 'kn', nativeName: 'ಕನ್ನಡ', englishName: 'Kannada', dir: 'ltr' },
  { code: 'ml', nativeName: 'മലയാളം', englishName: 'Malayalam', dir: 'ltr' },
  { code: 'bn', nativeName: 'বাংলা', englishName: 'Bengali', dir: 'ltr' },
  { code: 'mr', nativeName: 'मराठी', englishName: 'Marathi', dir: 'ltr' },
  { code: 'gu', nativeName: 'ગુજરાતી', englishName: 'Gujarati', dir: 'ltr' },
  { code: 'pa', nativeName: 'ਪੰਜਾਬੀ', englishName: 'Punjabi', dir: 'ltr' },
  { code: 'ur', nativeName: 'اردو', englishName: 'Urdu', dir: 'rtl' },
  { code: 'as', nativeName: 'অসমীয়া', englishName: 'Assamese', dir: 'ltr' },
  { code: 'or', nativeName: 'ଓଡ଼ିଆ', englishName: 'Odia', dir: 'ltr' },
  { code: 'ne', nativeName: 'नेपाली', englishName: 'Nepali', dir: 'ltr' },
  { code: 'kok', nativeName: 'कोंकणी', englishName: 'Konkani', dir: 'ltr' },
  { code: 'mai', nativeName: 'मैथिली', englishName: 'Maithili', dir: 'ltr' },
  { code: 'doi', nativeName: 'डोगरी', englishName: 'Dogri', dir: 'ltr' },
  { code: 'brx', nativeName: 'बड़ो', englishName: 'Bodo', dir: 'ltr' },
  { code: 'sa', nativeName: 'संस्कृतम्', englishName: 'Sanskrit', dir: 'ltr' },
  { code: 'mni', nativeName: 'ꯃꯩꯇꯩꯂꯣꯟ', englishName: 'Manipuri (Meitei)', dir: 'ltr' },
  { code: 'sat', nativeName: 'ᱥᱟᱱᱛᱟᱲᱤ', englishName: 'Santali', dir: 'ltr' },
  { code: 'ks', nativeName: 'کٲشُر', englishName: 'Kashmiri', dir: 'rtl' },
  { code: 'sd', nativeName: 'سنڌي', englishName: 'Sindhi', dir: 'rtl' },
];

export const LANGUAGE_MAP = Object.fromEntries(
  SUPPORTED_LANGUAGES.map((lang) => [lang.code, lang])
);

export function getLanguageMeta(code) {
  return LANGUAGE_MAP[code] || LANGUAGE_MAP.en;
}
