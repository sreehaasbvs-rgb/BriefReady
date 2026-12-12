import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { getLanguageMeta } from '../i18n/languages';
import { translate } from '../i18n/translations';

export const LANGUAGE_STORAGE_KEY = 'briefready_language';
export const LANGUAGE_SELECTED_KEY = 'briefready_language_selected';

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(() => {
    const saved = localStorage.getItem(LANGUAGE_STORAGE_KEY);
    return saved || 'en';
  });

  const [hasSelectedLanguage, setHasSelectedLanguage] = useState(() =>
    Boolean(localStorage.getItem(LANGUAGE_SELECTED_KEY))
  );

  const meta = getLanguageMeta(language);

  useEffect(() => {
    document.documentElement.lang = meta.code;
    document.documentElement.dir = meta.dir;
  }, [meta]);

  const setLanguage = useCallback((code, { markSelected = true } = {}) => {
    const valid = getLanguageMeta(code).code;
    localStorage.setItem(LANGUAGE_STORAGE_KEY, valid);
    if (markSelected) {
      localStorage.setItem(LANGUAGE_SELECTED_KEY, 'true');
      setHasSelectedLanguage(true);
    }
    setLanguageState(valid);
  }, []);

  const t = useCallback((key) => translate(language, key), [language]);

  return (
    <LanguageContext.Provider
      value={{
        language,
        dir: meta.dir,
        languageMeta: meta,
        hasSelectedLanguage,
        setLanguage,
        t,
      }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error('useLanguage must be used inside LanguageProvider');
  }
  return ctx;
}
