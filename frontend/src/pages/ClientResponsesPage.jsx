import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, MessageSquare, RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import {
  PageTransition,
  StaggerContainer,
  StaggerItem,
} from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { localizeAnswerDisplay, localizeQuestionCard } from '../i18n/localizeQuestion';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function ClientResponsesPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadResponses = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getFormResponses(projectId);
      setSummary(data);
    } catch (err) {
      setError(err.message || 'Failed to load client responses.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadResponses();
  }, [loadResponses]);

  const responses = summary?.responses || [];

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
          <div>
            <span className="eyebrow-label">
              {t('responses.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', margin: '0.3rem 0 0' }}>
              {t('responses.title')}
            </h1>
          </div>

          <div style={{ display: 'flex', gap: '0.7rem', flexWrap: 'wrap' }}>
            <button type="button" className="btn-secondary" onClick={loadResponses}>
              <RefreshCw size={14} />
              {t('common.refresh')}
            </button>
            <Link to={`/projects/${projectId}/reanalysis`} className="btn-primary">
              {t('responses.runReanalysis')}
              <ArrowRight size={15} />
            </Link>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadResponses} />

        {loading ? (
          <SkeletonBlock lines={4} />
        ) : responses.length === 0 ? (
          <div className="surface-elevated" style={{ padding: '2rem', textAlign: 'center' }}>
            <MessageSquare size={28} color="var(--text-muted)" style={{ marginBottom: '0.75rem' }} />
            <h2 style={{ margin: '0 0 0.4rem', fontSize: '1.1rem', fontWeight: 600 }}>
              {t('responses.emptyTitle')}
            </h2>
            <p style={{ margin: '0 0 1.25rem', color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              {t('responses.emptyDesc')}
            </p>
            <Link to={`/projects/${projectId}/form`} className="btn-secondary">
              {t('responses.goToForm')}
            </Link>
          </div>
        ) : (
          <StaggerContainer style={{ display: 'grid', gap: '1rem' }}>
            {responses.map((item) => {
              const localizedQ = localizeQuestionCard(item, language);
              const localizedAnswer = localizeAnswerDisplay(item.answer, language);
              const localizedFieldType =
                t(`fieldType.${item.field_type}`) === `fieldType.${item.field_type}`
                  ? item.field_type
                  : t(`fieldType.${item.field_type}`);
              return (
              <StaggerItem key={item.id}>
                <div className="surface-panel" style={{ padding: '1.35rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
                      {t('responses.responsePrefix')} #{item.id} · {localizedFieldType}
                    </span>
                    <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                      {new Date(item.submitted_at).toLocaleString()}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.92rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                    {localizedQ.questionText}
                  </div>
                  <div
                    style={{
                      padding: '0.8rem 1rem',
                      borderRadius: 'var(--radius-sm)',
                      background: 'var(--bg-canvas)',
                      border: '1px solid var(--accent-teal-border)',
                      color: 'var(--text-primary)',
                      fontWeight: 500,
                    }}
                  >
                    {localizedAnswer}
                  </div>
                </div>
              </StaggerItem>
              );
            })}
          </StaggerContainer>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
