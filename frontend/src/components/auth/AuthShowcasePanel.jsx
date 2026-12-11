import { Link } from 'react-router-dom';
import { FileText, Layers, MessageSquare, SearchCheck, Sparkles } from 'lucide-react';
import { AuthBrandVisuals } from '../visuals/AmbientBackground';

const CORE_HIGHLIGHTS = [
  {
    icon: Layers,
    label: 'Extract project requirements',
  },
  {
    icon: SearchCheck,
    label: 'Verify requirements with source evidence',
  },
  {
    icon: MessageSquare,
    label: 'Identify gaps and clarify client expectations',
  },
  {
    icon: FileText,
    label: 'Generate development-ready reports',
  },
];

export function AuthShowcasePanel() {
  return (
    <div className="auth-brand-panel">
      <AuthBrandVisuals />

      <Link
        to="/"
        style={{
          position: 'relative',
          zIndex: 1,
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.8rem',
        }}
      >
        <span
          style={{
            width: 40,
            height: 40,
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #E77B5B 0%, #D86948 100%)',
            boxShadow: '0 4px 14px rgba(231, 123, 91, 0.38)',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#FFFFFF',
          }}
        >
          <Sparkles size={18} />
        </span>
        <span
          className="font-display"
          style={{ fontSize: '1.5rem', letterSpacing: '-0.02em', color: '#FAF8F3' }}
        >
          BriefReady
        </span>
      </Link>

      <div style={{ position: 'relative', zIndex: 1, maxWidth: '520px', margin: '2.5rem 0' }}>
        <div
          className="font-mono"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.45rem',
            padding: '0.3rem 0.72rem',
            borderRadius: '999px',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '1px solid rgba(250, 248, 243, 0.18)',
            fontSize: '0.7rem',
            letterSpacing: '0.08em',
            color: '#F5C5B6',
          }}
        >
          <span style={{ width: 6, height: 6, borderRadius: '999px', background: '#E77B5B' }} />
          AI-POWERED REQUIREMENT INTELLIGENCE
        </div>

        <h2
          className="font-display"
          style={{
            fontSize: 'clamp(2rem, 3.4vw, 2.7rem)',
            lineHeight: 1.1,
            letterSpacing: '-0.028em',
            margin: '1.1rem 0 0.95rem',
            color: '#FFFFFF',
          }}
        >
          Turn unclear client briefs into{' '}
          <span style={{ color: '#F5C5B6' }}>development-ready plans</span>.
        </h2>

        <p
          style={{
            margin: '0 0 2rem',
            fontSize: '1rem',
            lineHeight: 1.6,
            color: 'rgba(250, 248, 243, 0.82)',
            maxWidth: '46ch',
          }}
        >
          Turn client conversations into clear requirements and actionable development plans.
        </p>

        <div
          className="auth-brand-cards auth-feature-grid"
          style={{ gap: '1rem 1.35rem' }}
        >
          {CORE_HIGHLIGHTS.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.label}
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '0.65rem',
                }}
              >
                <span
                  style={{
                    width: 28,
                    height: 28,
                    borderRadius: '8px',
                    background: 'rgba(231, 123, 91, 0.16)',
                    border: '1px solid rgba(231, 123, 91, 0.32)',
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#F5C5B6',
                    flexShrink: 0,
                    marginTop: '0.05rem',
                  }}
                >
                  <Icon size={14} />
                </span>
                <span
                  style={{
                    fontSize: '0.9rem',
                    fontWeight: 500,
                    lineHeight: 1.45,
                    color: 'rgba(250, 248, 243, 0.92)',
                  }}
                >
                  {item.label}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      <div
        className="font-mono"
        style={{ position: 'relative', zIndex: 1, fontSize: '0.72rem', opacity: 0.65 }}
      >
        BriefReady · AI Requirement Intelligence
      </div>
    </div>
  );
}
