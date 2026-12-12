import { AlertCircle } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

export function ErrorBanner({ message, onRetry }) {
  const { t } = useLanguage();
  if (!message) return null;
  return (
    <div
      role="alert"
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '1rem',
        padding: '0.9rem 1.15rem',
        borderRadius: 'var(--radius-md)',
        background: 'var(--accent-coral-dim)',
        border: '1px solid var(--accent-coral-border)',
        color: 'var(--text-primary)',
        marginBottom: '1.25rem',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', fontSize: '0.9rem', fontWeight: 500 }}>
        <AlertCircle size={17} color="var(--accent-coral-hover)" style={{ flexShrink: 0 }} />
        <span>{message}</span>
      </div>
      {onRetry && (
        <button
          type="button"
          className="btn-secondary"
          onClick={onRetry}
          style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem' }}
        >
          {t('common.retry')}
        </button>
      )}
    </div>
  );
}
