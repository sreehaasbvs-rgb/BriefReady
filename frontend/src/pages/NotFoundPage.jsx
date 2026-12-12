import { Link } from 'react-router-dom';
import { ArrowLeft, FileQuestion } from 'lucide-react';
import { PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';

export default function NotFoundPage() {
  const { t } = useLanguage();
  return (
    <PageTransition>
      <div
        style={{
          minHeight: '100vh',
          background: 'var(--bg-canvas)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '2rem',
        }}
      >
        <div className="surface-elevated" style={{ maxWidth: '480px', width: '100%', padding: '2.5rem', textAlign: 'center' }}>
          <div
            style={{
              width: 44,
              height: 44,
              margin: '0 auto 1.25rem',
              borderRadius: 'var(--radius-md)',
              background: 'var(--accent-coral-dim)',
              border: '1px solid var(--accent-coral-border)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--accent-coral)',
            }}
          >
            <FileQuestion size={20} />
          </div>
          <span className="font-mono" style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
            {t('notFound.eyebrow')}
          </span>
          <h1 className="font-display" style={{ fontSize: '2rem', margin: '0.35rem 0 0.6rem' }}>
            {t('notFound.title')}
          </h1>
          <p style={{ margin: '0 0 1.75rem', color: 'var(--text-secondary)', fontSize: '0.94rem' }}>
            {t('notFound.desc')}
          </p>
          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link to="/" className="btn-secondary">
              <ArrowLeft size={14} />
              {t('notFound.home')}
            </Link>
            <Link to="/workspace" className="btn-primary">
              {t('notFound.openWorkspace')}
            </Link>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
