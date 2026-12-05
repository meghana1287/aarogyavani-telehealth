import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import eng from './locales/eng.json';
import tel from './locales/tel.json';
import hin from './locales/hin.json';
import mar from './locales/mar.json';
import kan from './locales/kan.json';

export const SUPPORTED_LANGUAGES = {
  eng: {
    code: 'eng',
    bcp47: 'en-IN',
    label: 'English',
    nativeLabel: 'English',
    direction: 'ltr',
    fontFamily: 'Inter, sans-serif'
  },
  tel: {
    code: 'tel',
    bcp47: 'te-IN',
    label: 'Telugu',
    nativeLabel: 'తెలుగు',
    direction: 'ltr',
    fontFamily: 'Noto Sans Telugu, sans-serif'
  },
  hin: {
    code: 'hin',
    bcp47: 'hi-IN',
    label: 'Hindi',
    nativeLabel: 'हिन्दी',
    direction: 'ltr',
    fontFamily: 'Noto Sans Devanagari, sans-serif'
  },
  mar: {
    code: 'mar',
    bcp47: 'mr-IN',
    label: 'Marathi',
    nativeLabel: 'मराठी',
    direction: 'ltr',
    fontFamily: 'Noto Sans Devanagari, sans-serif'
  },
  kan: {
    code: 'kan',
    bcp47: 'kn-IN',
    label: 'Kannada',
    nativeLabel: 'ಕನ್ನಡ',
    direction: 'ltr',
    fontFamily: 'Noto Sans Kannada, sans-serif'
  }
};

const savedLanguage = localStorage.getItem('aarogyavani_language') || 'eng';

i18n
  .use(initReactI18next)
  .init({
    resources: {
      eng: { translation: eng },
      tel: { translation: tel },
      hin: { translation: hin },
      mar: { translation: mar },
      kan: { translation: kan }
    },
    lng: savedLanguage,
    fallbackLng: 'eng',
    interpolation: {
      escapeValue: false // React already escapes values safely
    },
    react: {
      useSuspense: false
    }
  });

// Apply document language attribute and font styling on language change
const applyLanguageAttributes = (langCode) => {
  const langConfig = SUPPORTED_LANGUAGES[langCode] || SUPPORTED_LANGUAGES.eng;
  document.documentElement.lang = langConfig.code;
  document.documentElement.setAttribute('dir', langConfig.direction);
  
  // Set class on body for specialized CSS ligatures and line-heights
  document.body.classList.remove('lang-eng', 'lang-tel', 'lang-hin', 'lang-mar', 'lang-kan');
  document.body.classList.add(`lang-${langConfig.code}`);
};

applyLanguageAttributes(i18n.language);

i18n.on('languageChanged', (lang) => {
  localStorage.setItem('aarogyavani_language', lang);
  applyLanguageAttributes(lang);
});

export default i18n;
