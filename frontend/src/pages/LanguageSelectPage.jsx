import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Check, Search, Sparkles, X } from 'lucide-react';
import { motion } from 'framer-motion';
import { PageTransition, editorialEase } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { getLanguageMeta, SUPPORTED_LANGUAGES } from '../i18n/languages';

const POPULAR_CODES = ['en', 'hi', 'te', 'ta', 'kn', 'ml'];

const CONSTELLATION_FRAGMENTS = [
  {
    script: 'स्पष्ट योजना',
    label: 'Hindi',
    x: '4%',
    y: '8%',
    bg: 'rgba(255, 240, 234, 0.92)',
    border: 'rgba(242, 118, 86, 0.35)',
    color: '#D95A38',
    shadow: '0 10px 26px rgba(242, 118, 86, 0.16)',
  },
  {
    script: 'స్పష్టమైన ప్రణాళిక',
    label: 'Telugu',
    x: '50%',
    y: '2%',
    bg: 'rgba(235, 248, 247, 0.94)',
    border: 'rgba(22, 140, 135, 0.32)',
    color: '#12736E',
    shadow: '0 10px 26px rgba(22, 140, 135, 0.15)',
  },
  {
    script: 'உங்கள் மொழியில்',
    label: 'Tamil',
    x: '56%',
    y: '46%',
    bg: 'rgba(243, 240, 255, 0.94)',
    border: 'rgba(169, 154, 239, 0.45)',
    color: '#6352B8',
    shadow: '0 10px 26px rgba(169, 154, 239, 0.22)',
  },
  {
    script: 'خیالات سے وضاحت',
    label: 'Urdu',
    x: '2%',
    y: '58%',
    bg: 'rgba(255, 246, 238, 0.95)',
    border: 'rgba(242, 118, 86, 0.3)',
    color: '#252525',
    shadow: '0 10px 26px rgba(242, 118, 86, 0.12)',
    rtl: true,
  },
  {
    script: 'সহজ পরিকল্পনা',
    label: 'Bengali',
    x: '42%',
    y: '78%',
    bg: 'rgba(237, 249, 248, 0.95)',
    border: 'rgba(22, 140, 135, 0.3)',
    color: '#168C87',
    shadow: '0 10px 26px rgba(22, 140, 135, 0.14)',
  },
];

function LanguageTile({ lang, isSelected, onSelect, prominent = false }) {
  return (
    <motion.button
      type="button"
      onClick={() => onSelect(lang.code)}
      aria-pressed={isSelected}
      whileHover={{
        y: -2,
        boxShadow: isSelected
          ? '0 8px 22px rgba(242, 118, 86, 0.18)'
          : '0 8px 20px rgba(22, 140, 135, 0.12)',
      }}
      whileTap={{ scale: 0.98 }}
      dir={lang.dir}
      className="lang-tile"
      style={{
        textAlign: lang.dir === 'rtl' ? 'right' : 'left',
        padding: prominent ? '1rem 1.15rem' : '0.82rem 0.95rem',
        minHeight: prominent ? '76px' : '64px',
        borderRadius: '14px',
        border: isSelected
          ? '1.5px solid #F27656'
          : '1px solid rgba(37, 37, 37, 0.1)',
        background: isSelected
          ? 'linear-gradient(135deg, #FFF3EE 0%, #F4FBFB 100%)'
          : '#FFFFFF',
        boxShadow: isSelected
          ? '0 4px 16px rgba(242, 118, 86, 0.15)'
          : '0 2px 6px rgba(37, 37, 37, 0.03)',
        cursor: 'pointer',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '0.65rem',
        transition: 'border-color 0.18s ease, background 0.18s ease, box-shadow 0.18s ease',
      }}
    >
      <div style={{ minWidth: 0 }}>
        <div
          style={{
            fontWeight: 700,
            fontSize: prominent ? '1.22rem' : '1.05rem',
            color: isSelected ? '#D95A38' : '#252525',
            lineHeight: 1.3,
          }}
        >
          {lang.nativeName}
        </div>
        <div
          style={{
            fontSize: '0.78rem',
            color: isSelected ? '#168C87' : '#747474',
            marginTop: '0.16rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.38rem',
            fontWeight: isSelected ? 600 : 400,
          }}
        >
          <span>{lang.englishName}</span>
          {lang.dir === 'rtl' && (
            <span
              className="font-mono"
              style={{
                fontSize: '0.62rem',
                padding: '0.05rem 0.38rem',
                borderRadius: '999px',
                background: '#F4F1FA',
                color: '#6352B8',
              }}
            >
              RTL
            </span>
          )}
        </div>
      </div>

      <motion.span
        initial={false}
        animate={{ scale: isSelected ? 1 : 0.9 }}
        transition={{ duration: 0.16, ease: editorialEase }}
        style={{
          width: 24,
          height: 24,
          borderRadius: '999px',
          background: isSelected ? '#F27656' : '#FFF9F2',
          border: isSelected ? '1px solid #F27656' : '1px solid rgba(37, 37, 37, 0.16)',
          color: '#FFFFFF',
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexShrink: 0,
        }}
      >
        {isSelected && <Check size={13} strokeWidth={2.6} />}
      </motion.span>
    </motion.button>
  );
}

function MultilingualConstellation() {
  return (
    <div
      className="lang-constellation"
      aria-hidden="true"
      style={{
        position: 'relative',
        height: '295px',
        width: '100%',
      }}
    >
      {/* Soft pastel orbital rings */}
      <div
        style={{
          position: 'absolute',
          inset: '22px 18px',
          borderRadius: '999px',
          border: '1.5px dashed rgba(242, 118, 86, 0.25)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: '54px 62px',
          borderRadius: '999px',
          border: '1px solid rgba(169, 154, 239, 0.28)',
        }}
      />

      {/* Light Central AI Core Node */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '50%',
          transform: 'translate(-50%, -50%)',
          width: '96px',
          height: '96px',
          borderRadius: '28px',
          background: 'linear-gradient(135deg, #FFFDF9 0%, #FFEAE1 55%, #EEEAFF 100%)',
          border: '1.5px solid rgba(242, 118, 86, 0.35)',
          boxShadow: '0 14px 36px rgba(242, 118, 86, 0.18), 0 4px 12px rgba(169, 154, 239, 0.2)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.25rem',
        }}
      >
        <Sparkles size={22} color="#F27656" />
        <span className="font-mono" style={{ fontSize: '0.64rem', fontWeight: 700, letterSpacing: '0.08em', color: '#252525' }}>
          23 LANGS
        </span>
      </div>

      {/* Floating Pastel Native-Script Cards */}
      {CONSTELLATION_FRAGMENTS.map((item, idx) => (
        <motion.div
          key={item.label}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.08 * idx, ease: editorialEase }}
          dir={item.rtl ? 'rtl' : 'ltr'}
          style={{
            position: 'absolute',
            left: item.x,
            top: item.y,
            padding: '0.6rem 0.92rem',
            borderRadius: '14px',
            background: item.bg,
            border: `1px solid ${item.border}`,
            boxShadow: item.shadow,
            backdropFilter: 'blur(8px)',
          }}
        >
          <div style={{ fontSize: '0.96rem', fontWeight: 700, color: item.color, lineHeight: 1.25 }}>
            {item.script}
          </div>
          <div className="font-mono" style={{ fontSize: '0.62rem', color: '#747474', marginTop: '0.15rem' }}>
            {item.label}
          </div>
        </motion.div>
      ))}
    </div>
  );
}

export default function LanguageSelectPage() {
  const navigate = useNavigate();
  const { language, setLanguage } = useLanguage();
  const [selected, setSelected] = useState(language || 'en');
  const [query, setQuery] = useState('');

  const handleSelect = (code) => {
    setSelected(code);
    setLanguage(code, { markSelected: false });
  };

  const handleContinue = () => {
    setLanguage(selected, { markSelected: true });
    navigate('/login', { replace: true });
  };

  const selectedMeta = getLanguageMeta(selected);
  const trimmedQuery = query.trim().toLowerCase();

  const filteredLanguages = useMemo(() => {
    if (!trimmedQuery) return SUPPORTED_LANGUAGES;
    return SUPPORTED_LANGUAGES.filter(
      (lang) =>
        lang.englishName.toLowerCase().includes(trimmedQuery) ||
        lang.nativeName.toLowerCase().includes(trimmedQuery) ||
        lang.code.toLowerCase().includes(trimmedQuery)
    );
  }, [trimmedQuery]);

  const popularLanguages = useMemo(
    () =>
      POPULAR_CODES.map((code) => SUPPORTED_LANGUAGES.find((l) => l.code === code)).filter(
        Boolean
      ),
    []
  );

  const otherLanguages = useMemo(
    () => SUPPORTED_LANGUAGES.filter((l) => !POPULAR_CODES.includes(l.code)),
    []
  );

  return (
    <PageTransition>
      <div
        style={{
          position: 'relative',
          minHeight: '100vh',
          overflow: 'hidden',
          background: 'linear-gradient(155deg, #FFF9F2 0%, #FFFDF9 52%, #FFF5EE 100%)',
          color: '#252525',
          padding: 'clamp(1.25rem, 3vw, 2.5rem) clamp(1rem, 3vw, 2rem) 3.25rem',
        }}
      >
        {/* Soft Peach, Lavender & Teal Ambient Glows */}
        <div
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            pointerEvents: 'none',
            background:
              'radial-gradient(620px circle at 90% 10%, rgba(255, 213, 197, 0.55), transparent 62%), ' +
              'radial-gradient(540px circle at 8% 85%, rgba(22, 140, 135, 0.12), transparent 60%), ' +
              'radial-gradient(500px circle at 68% 34%, rgba(169, 154, 239, 0.2), transparent 64%)',
          }}
        />
        <div
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            pointerEvents: 'none',
            backgroundImage:
              'linear-gradient(to right, rgba(37, 37, 37, 0.032) 1px, transparent 1px), ' +
              'linear-gradient(to bottom, rgba(37, 37, 37, 0.032) 1px, transparent 1px)',
            backgroundSize: '48px 48px',
            maskImage: 'radial-gradient(ellipse 80% 70% at 50% 25%, #000 35%, transparent 100%)',
            WebkitMaskImage: 'radial-gradient(ellipse 80% 70% at 50% 25%, #000 35%, transparent 100%)',
          }}
        />

        <div style={{ position: 'relative', zIndex: 1, maxWidth: '1120px', marginInline: 'auto' }}>
          {/* Prominent Brand Lockup */}
          <header
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '1rem',
              marginBottom: 'clamp(1.75rem, 3.5vw, 2.5rem)',
            }}
          >
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.9rem' }}>
              <span
                style={{
                  width: 48,
                  height: 48,
                  borderRadius: '14px',
                  background: 'linear-gradient(135deg, #F27656 0%, #E25E3D 100%)',
                  boxShadow: '0 8px 22px rgba(242, 118, 86, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.35)',
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#FFFFFF',
                }}
              >
                <Sparkles size={22} />
              </span>
              <div>
                <div
                  className="font-display"
                  style={{
                    fontSize: 'clamp(1.65rem, 2.4vw, 2.1rem)',
                    fontWeight: 800,
                    letterSpacing: '-0.03em',
                    lineHeight: 1.05,
                    color: '#252525',
                  }}
                >
                  BriefReady
                </div>
                <div
                  className="font-mono"
                  style={{
                    fontSize: '0.68rem',
                    fontWeight: 600,
                    letterSpacing: '0.12em',
                    color: '#168C87',
                    marginTop: '0.2rem',
                  }}
                >
                  AI REQUIREMENT INTELLIGENCE
                </div>
              </div>
            </div>
          </header>

          {/* Bold Hero Section + Pastel Multilingual Constellation */}
          <section className="lang-hero-grid" style={{ marginBottom: '2.25rem' }}>
            <div>
              <h1
                className="font-display"
                style={{
                  margin: '0 0 1rem',
                  fontSize: 'clamp(2.25rem, 4.5vw, 3.65rem)',
                  lineHeight: 1.06,
                  letterSpacing: '-0.035em',
                  color: '#252525',
                }}
              >
                Your ideas. Your language.{' '}
                <span
                  style={{
                    background: 'linear-gradient(120deg, #F27656 0%, #E05A39 55%, #168C87 100%)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                  }}
                >
                  Your next big thing.
                </span>
              </h1>
              <p
                style={{
                  margin: 0,
                  fontSize: 'clamp(1rem, 1.35vw, 1.12rem)',
                  lineHeight: 1.65,
                  color: '#747474',
                  maxWidth: '54ch',
                }}
              >
                Turn conversations into clarity. Plan projects, understand clients, and build with
                confidence — all in your preferred language.
              </p>
            </div>

            <MultilingualConstellation />
          </section>

          {/* Light Interactive Language Studio Container */}
          <section
            style={{
              borderRadius: '24px',
              background: '#FFFDF9',
              border: '1px solid rgba(37, 37, 37, 0.08)',
              boxShadow: '0 18px 48px rgba(242, 118, 86, 0.08), 0 4px 16px rgba(37, 37, 37, 0.04)',
              padding: 'clamp(1.25rem, 3vw, 2rem)',
            }}
          >
            {/* Integrated Search Header */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: '1rem',
                paddingBottom: '1.25rem',
                marginBottom: '1.35rem',
                borderBottom: '1px solid rgba(37, 37, 37, 0.08)',
              }}
            >
              <div>
                <h2
                  className="font-display"
                  style={{ margin: 0, fontSize: '1.22rem', color: '#252525', letterSpacing: '-0.015em' }}
                >
                  Choose your workspace language
                </h2>
                <p style={{ margin: '0.2rem 0 0', fontSize: '0.88rem', color: '#747474' }}>
                  English + all 22 constitutionally scheduled Indian languages
                </p>
              </div>

              <div style={{ position: 'relative', width: '100%', maxWidth: '340px' }}>
                <Search
                  size={16}
                  color="#747474"
                  style={{
                    position: 'absolute',
                    left: '0.9rem',
                    top: '50%',
                    transform: 'translateY(-50%)',
                    pointerEvents: 'none',
                  }}
                />
                <input
                  type="text"
                  aria-label="Search languages"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search English or native name..."
                  className="input-field"
                  style={{
                    paddingLeft: '2.45rem',
                    paddingRight: query ? '2.3rem' : '0.95rem',
                    borderRadius: '11px',
                    background: '#FFFFFF',
                    color: '#252525',
                    border: '1px solid rgba(37, 37, 37, 0.14)',
                  }}
                />
                {query && (
                  <button
                    type="button"
                    aria-label="Clear language search"
                    onClick={() => setQuery('')}
                    style={{
                      position: 'absolute',
                      right: '0.65rem',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'transparent',
                      border: 'none',
                      color: '#747474',
                      cursor: 'pointer',
                      display: 'inline-flex',
                      padding: '0.2rem',
                    }}
                  >
                    <X size={15} />
                  </button>
                )}
              </div>
            </div>

            {/* Language Tiles */}
            {trimmedQuery ? (
              <div style={{ marginBottom: '1.5rem' }}>
                <div className="font-mono" style={{ fontSize: '0.72rem', color: '#F27656', fontWeight: 700, marginBottom: '0.8rem', letterSpacing: '0.08em' }}>
                  SEARCH RESULTS ({filteredLanguages.length})
                </div>
                {filteredLanguages.length === 0 ? (
                  <div
                    style={{
                      padding: '1.75rem',
                      borderRadius: '14px',
                      background: '#FFF9F2',
                      border: '1px solid rgba(37, 37, 37, 0.08)',
                      textAlign: 'center',
                      color: '#747474',
                    }}
                  >
                    No languages matched “{query}”. Try searching by English name (e.g. Hindi, Telugu, Urdu) or native script.
                  </div>
                ) : (
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fill, minmax(185px, 1fr))',
                      gap: '0.75rem',
                    }}
                  >
                    {filteredLanguages.map((lang) => (
                      <LanguageTile
                        key={lang.code}
                        lang={lang}
                        isSelected={selected === lang.code}
                        onSelect={handleSelect}
                      />
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div style={{ display: 'grid', gap: '1.5rem', marginBottom: '1.5rem' }}>
                <div>
                  <div className="font-mono" style={{ fontSize: '0.72rem', color: '#168C87', fontWeight: 700, marginBottom: '0.75rem', letterSpacing: '0.08em' }}>
                    POPULAR LANGUAGES
                  </div>
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fill, minmax(168px, 1fr))',
                      gap: '0.8rem',
                    }}
                  >
                    {popularLanguages.map((lang) => (
                      <LanguageTile
                        key={lang.code}
                        lang={lang}
                        isSelected={selected === lang.code}
                        onSelect={handleSelect}
                        prominent
                      />
                    ))}
                  </div>
                </div>

                <div>
                  <div className="font-mono" style={{ fontSize: '0.72rem', color: '#747474', fontWeight: 600, marginBottom: '0.75rem', letterSpacing: '0.08em' }}>
                    ALL SCHEDULED INDIAN LANGUAGES
                  </div>
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fill, minmax(172px, 1fr))',
                      gap: '0.68rem',
                    }}
                  >
                    {otherLanguages.map((lang) => (
                      <LanguageTile
                        key={lang.code}
                        lang={lang}
                        isSelected={selected === lang.code}
                        onSelect={handleSelect}
                      />
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Continuation Bar */}
            <div
              style={{
                paddingTop: '1.25rem',
                borderTop: '1px solid rgba(37, 37, 37, 0.08)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: '1rem',
              }}
            >
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                <div style={{ fontSize: '0.96rem', fontWeight: 600, color: '#252525' }} dir={selectedMeta.dir}>
                  Selected: <span style={{ color: '#F27656' }}>{selectedMeta.nativeName}</span>{' '}
                  <span style={{ color: '#747474', fontWeight: 400 }}>
                    ({selectedMeta.englishName})
                  </span>
                </div>
                <span style={{ fontSize: '0.85rem', color: '#747474' }}>
                  You can always change your language later.
                </span>
              </div>

              <motion.button
                type="button"
                whileHover={{ scale: 1.02, boxShadow: '0 10px 26px rgba(242, 118, 86, 0.36)' }}
                whileTap={{ scale: 0.98 }}
                onClick={handleContinue}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '0.55rem',
                  minHeight: '50px',
                  paddingInline: '2rem',
                  borderRadius: '14px',
                  border: 'none',
                  background: 'linear-gradient(135deg, #F27656 0%, #E25E3D 100%)',
                  color: '#FFFFFF',
                  fontFamily: 'var(--font-display)',
                  fontWeight: 700,
                  fontSize: '1rem',
                  cursor: 'pointer',
                  boxShadow: '0 6px 20px rgba(242, 118, 86, 0.28)',
                }}
              >
                Continue
                <ArrowRight size={17} />
              </motion.button>
            </div>
          </section>
        </div>
      </div>
    </PageTransition>
  );
}
