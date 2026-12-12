import { useEffect, useMemo, useState } from 'react';
import { Check, ChevronRight, Globe, Search, X } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';
import { editorialEase } from '../motion/MotionPrimitives';
import { useLanguage } from '../../context/LanguageContext';
import { SUPPORTED_LANGUAGES } from '../../i18n/languages';

const POPULAR_CODES = ['en', 'hi', 'te', 'ta', 'kn', 'ml'];

export function AuthLanguageBar() {
  const { language, languageMeta, setLanguage, t } = useLanguage();
  const [modalOpen, setModalOpen] = useState(false);
  const [query, setQuery] = useState('');

  useEffect(() => {
    if (!modalOpen) return undefined;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') setModalOpen(false);
    };
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [modalOpen]);

  const displayedPills = useMemo(() => {
    const base = POPULAR_CODES.map((code) =>
      SUPPORTED_LANGUAGES.find((l) => l.code === code)
    ).filter(Boolean);
    if (!POPULAR_CODES.includes(language)) {
      return [languageMeta, ...base.slice(0, 5)];
    }
    return base;
  }, [language, languageMeta]);

  const trimmed = query.trim().toLowerCase();
  const filteredLanguages = useMemo(() => {
    if (!trimmed) return SUPPORTED_LANGUAGES;
    return SUPPORTED_LANGUAGES.filter(
      (lang) =>
        lang.englishName.toLowerCase().includes(trimmed) ||
        lang.nativeName.toLowerCase().includes(trimmed) ||
        lang.code.toLowerCase().includes(trimmed)
    );
  }, [trimmed]);

  const handleSelect = (code) => {
    setLanguage(code, { markSelected: true });
    setModalOpen(false);
    setQuery('');
  };

  return (
    <div
      style={{
        width: '100%',
        maxWidth: '580px',
        borderRadius: '16px',
        background: '#FFFDF9',
        border: '1px solid rgba(37, 37, 37, 0.08)',
        boxShadow: '0 4px 18px rgba(37, 37, 37, 0.04)',
        padding: '0.65rem 0.9rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '0.5rem',
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '0.4rem',
          flex: 1,
          minWidth: 0,
        }}
      >
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.32rem',
            fontSize: '0.76rem',
            fontWeight: 600,
            color: '#168C87',
            marginRight: '0.2rem',
          }}
        >
          <Globe size={14} color="#168C87" />
        </span>

        {displayedPills.map((lang) => {
          const isSelected = language === lang.code;
          return (
            <motion.button
              key={lang.code}
              type="button"
              aria-pressed={isSelected}
              onClick={() => handleSelect(lang.code)}
              whileHover={{ y: -1 }}
              whileTap={{ scale: 0.97 }}
              dir={lang.dir}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.32rem',
                padding: '0.32rem 0.68rem',
                borderRadius: '999px',
                border: isSelected
                  ? '1.5px solid #F27656'
                  : '1px solid rgba(37, 37, 37, 0.1)',
                background: isSelected
                  ? 'linear-gradient(135deg, #FFF3EE 0%, #F4FBFB 100%)'
                  : '#FFFFFF',
                color: isSelected ? '#D95A38' : '#252525',
                fontSize: '0.82rem',
                fontWeight: isSelected ? 700 : 500,
                cursor: 'pointer',
                boxShadow: isSelected ? '0 2px 8px rgba(242, 118, 86, 0.15)' : 'none',
                transition: 'border-color 0.16s ease, background 0.16s ease',
              }}
            >
              <span>{lang.nativeName}</span>
              {isSelected && <Check size={12} strokeWidth={2.8} color="#F27656" />}
            </motion.button>
          );
        })}
      </div>

      <button
        type="button"
        onClick={() => setModalOpen(true)}
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.25rem',
          padding: '0.34rem 0.72rem',
          borderRadius: '999px',
          border: '1px solid rgba(22, 140, 135, 0.25)',
          background: 'rgba(22, 140, 135, 0.06)',
          color: '#168C87',
          fontSize: '0.78rem',
          fontWeight: 600,
          cursor: 'pointer',
          whiteSpace: 'nowrap',
        }}
      >
        <span>{t('auth.lang.viewAll')}</span>
        <ChevronRight size={13} />
      </button>

      {/* Full 23-Language Searchable Modal */}
      <AnimatePresence>
        {modalOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setModalOpen(false)}
            style={{
              position: 'fixed',
              inset: 0,
              zIndex: 100,
              background: 'rgba(37, 37, 37, 0.42)',
              backdropFilter: 'blur(4px)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '1rem',
            }}
          >
            <motion.div
              initial={{ opacity: 0, y: 12, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 8, scale: 0.98 }}
              transition={{ duration: 0.18, ease: editorialEase }}
              onClick={(e) => e.stopPropagation()}
              role="dialog"
              aria-modal="true"
              aria-label="Choose your preferred language"
              style={{
                width: '100%',
                maxWidth: '640px',
                maxHeight: '85vh',
                display: 'flex',
                flexDirection: 'column',
                borderRadius: '20px',
                background: '#FFFDF9',
                border: '1px solid rgba(37, 37, 37, 0.1)',
                boxShadow: '0 24px 60px rgba(37, 37, 37, 0.22)',
                overflow: 'hidden',
              }}
            >
              <div
                style={{
                  padding: '1.15rem 1.35rem',
                  borderBottom: '1px solid rgba(37, 37, 37, 0.08)',
                  background: '#FFF9F2',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: '1rem',
                }}
              >
                <div>
                  <h3 className="font-display" style={{ margin: 0, fontSize: '1.18rem', color: '#252525' }}>
                    {t('auth.lang.modalTitle')}
                  </h3>
                  <p style={{ margin: '0.15rem 0 0', fontSize: '0.82rem', color: '#747474' }}>
                    {t('auth.lang.modalSub')}
                  </p>
                </div>
                <button
                  type="button"
                  aria-label="Close language picker"
                  onClick={() => setModalOpen(false)}
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: '999px',
                    border: '1px solid rgba(37, 37, 37, 0.12)',
                    background: '#FFFFFF',
                    color: '#252525',
                    cursor: 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <X size={16} />
                </button>
              </div>

              <div style={{ padding: '0.9rem 1.35rem 0.5rem' }}>
                <div style={{ position: 'relative' }}>
                  <Search
                    size={15}
                    color="#747474"
                    style={{
                      position: 'absolute',
                      left: '0.85rem',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      pointerEvents: 'none',
                    }}
                  />
                  <input
                    type="text"
                    autoFocus
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder={t('auth.lang.searchPlaceholder')}
                    className="input-field"
                    style={{
                      paddingLeft: '2.35rem',
                      paddingRight: query ? '2.2rem' : '0.9rem',
                      borderRadius: '11px',
                    }}
                  />
                  {query && (
                    <button
                      type="button"
                      aria-label="Clear search"
                      onClick={() => setQuery('')}
                      style={{
                        position: 'absolute',
                        right: '0.6rem',
                        top: '50%',
                        transform: 'translateY(-50%)',
                        background: 'transparent',
                        border: 'none',
                        color: '#747474',
                        cursor: 'pointer',
                        display: 'inline-flex',
                      }}
                    >
                      <X size={15} />
                    </button>
                  )}
                </div>
              </div>

              <div
                style={{
                  padding: '0.65rem 1.35rem 1.35rem',
                  overflowY: 'auto',
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fill, minmax(170px, 1fr))',
                  gap: '0.6rem',
                }}
              >
                {filteredLanguages.length === 0 ? (
                  <div style={{ gridColumn: '1 / -1', padding: '1.5rem', textAlign: 'center', color: '#747474' }}>
                    {t('auth.lang.noMatch')}
                  </div>
                ) : (
                  filteredLanguages.map((lang) => {
                    const isSelected = lang.code === language;
                    return (
                      <button
                        key={lang.code}
                        type="button"
                        dir={lang.dir}
                        onClick={() => handleSelect(lang.code)}
                        style={{
                          textAlign: lang.dir === 'rtl' ? 'right' : 'left',
                          padding: '0.7rem 0.85rem',
                          borderRadius: '12px',
                          border: isSelected
                            ? '1.5px solid #F27656'
                            : '1px solid rgba(37, 37, 37, 0.1)',
                          background: isSelected
                            ? 'linear-gradient(135deg, #FFF3EE 0%, #F4FBFB 100%)'
                            : '#FFFFFF',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '0.5rem',
                        }}
                      >
                        <div style={{ minWidth: 0 }}>
                          <div style={{ fontWeight: 700, fontSize: '0.98rem', color: isSelected ? '#D95A38' : '#252525' }}>
                            {lang.nativeName}
                          </div>
                          <div style={{ fontSize: '0.74rem', color: '#747474', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                            <span>{lang.englishName}</span>
                            {lang.dir === 'rtl' && (
                              <span className="font-mono" style={{ fontSize: '0.6rem', padding: '0.02rem 0.3rem', borderRadius: '999px', background: '#F4F1FA', color: '#6352B8' }}>
                                RTL
                              </span>
                            )}
                          </div>
                        </div>
                        {isSelected && <Check size={14} color="#F27656" style={{ flexShrink: 0 }} />}
                      </button>
                    );
                  })
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export { AuthLanguageBar as AuthLanguageSection, AuthLanguageBar as LanguageSelectorPopover };
