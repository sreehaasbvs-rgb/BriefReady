import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, CheckCircle2, Loader2, RefreshCw, Sparkles } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import { PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import {
  localizeAnswerDisplay,
  localizeEvidenceText,
  localizeQuestionCard,
  localizeQuestionReason,
} from '../i18n/localizeQuestion';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function ReanalysisPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [reanalysis, setReanalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  const loadLatest = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getLatestReanalysis(projectId);
      setReanalysis(data);
    } catch {
      setReanalysis(null);
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadLatest();
  }, [loadLatest]);

  const handleRunReanalysis = async () => {
    setRunning(true);
    setError('');
    try {
      const result = await api.runReanalysis(projectId);
      setReanalysis(result);
    } catch (err) {
      setError(err.message || 'Failed to run post-clarification reanalysis.');
    } finally {
      setRunning(false);
    }
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
          <div>
            <span className="eyebrow-label">
              {t('reanalysis.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', margin: '0.3rem 0 0' }}>
              {t('reanalysis.title')}
            </h1>
          </div>

          <div style={{ display: 'flex', gap: '0.7rem', flexWrap: 'wrap' }}>
            <button
              type="button"
              className="btn-secondary"
              disabled={running}
              onClick={handleRunReanalysis}
            >
              {running ? <Loader2 size={15} /> : <RefreshCw size={15} />}
              {running ? t('reanalysis.running') : reanalysis ? t('reanalysis.rerunBtn') : t('reanalysis.runBtn')}
            </button>
            <Link to={`/projects/${projectId}/report`} className="btn-primary">
              {t('reanalysis.generateReport')}
              <ArrowRight size={15} />
            </Link>
          </div>
        </div>

        <ErrorBanner message={error} />

        {loading ? (
          <SkeletonBlock lines={5} />
        ) : !reanalysis ? (
          <div className="surface-elevated" style={{ padding: '2rem', textAlign: 'center' }}>
            <h2 style={{ margin: '0 0 0.5rem', fontSize: '1.15rem', fontWeight: 600 }}>
              Ready to reanalyse with client clarifications
            </h2>
            <p style={{ margin: '0 0 1.4rem', color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              {t('reanalysis.empty')}
            </p>
            <button
              type="button"
              className="btn-primary"
              disabled={running}
              onClick={handleRunReanalysis}
            >
              {running ? <Loader2 size={16} /> : <Sparkles size={16} />}
              {running ? t('reanalysis.running') : t('reanalysis.runBtn')}
            </button>
          </div>
        ) : (
          <div style={{ display: 'grid', gap: '1.75rem' }}>
            {/* Newly Confirmed by Client */}
            <section>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem', marginBottom: '0.9rem' }}>
                <CheckCircle2 size={18} color="var(--accent-teal)" />
                <h2 style={{ margin: 0, fontSize: '1.12rem', fontWeight: 600 }}>
                  {t('reanalysis.newlyConfirmed')} ({reanalysis.newly_confirmed_requirements.length})
                </h2>
              </div>
              {reanalysis.newly_confirmed_requirements.length === 0 ? (
                <div className="surface-panel" style={{ padding: '1.1rem', color: 'var(--text-secondary)' }}>
                  No new substantive confirmations were extracted from client responses.
                </div>
              ) : (
                <div className="grid-2">
                  {reanalysis.newly_confirmed_requirements.map((item) => (
                    <div key={item.id} className="surface-panel" style={{ padding: '1.2rem', borderColor: 'var(--accent-teal-border)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                        <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
                          {item.id} · {t(`category.${item.category}`) === `category.${item.category}` ? item.category : t(`category.${item.category}`)}
                        </span>
                        <StatusBadge status={item.status} />
                      </div>
                      <p style={{ margin: '0 0 0.45rem', fontWeight: 500 }}>{item.statement}</p>
                      <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                        {t('requirements.evidence')}: {localizeEvidenceText(item.supporting_evidence, language)}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>

            {/* Resolved vs Remaining Missing Information */}
            <section className="grid-2">
              <div className="surface-panel" style={{ padding: '1.35rem' }}>
                <h3 style={{ margin: 0, fontSize: '1rem', color: 'var(--accent-teal)', fontWeight: 600 }}>
                  {t('reanalysis.resolvedGaps')} ({reanalysis.resolved_missing_information.length})
                </h3>
                {reanalysis.resolved_missing_information.length === 0 ? (
                  <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-muted)' }}>None resolved yet.</p>
                ) : (
                  <ul style={{ margin: 0, paddingLeft: '1.1rem', display: 'grid', gap: '0.45rem', fontSize: '0.9rem' }}>
                    {reanalysis.resolved_missing_information.map((m) => (
                      <li key={m.id}>
                        <strong>{m.category}:</strong> {m.description}
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="surface-panel" style={{ padding: '1.35rem' }}>
                <h3 style={{ margin: '0 0 0.85rem', fontSize: '1rem', color: 'var(--accent-coral-hover)', fontWeight: 600 }}>
                  {t('reanalysis.remainingGaps')} ({reanalysis.remaining_missing_information.length})
                </h3>
                {reanalysis.remaining_missing_information.length === 0 ? (
                  <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-muted)' }}>All tracked gaps addressed.</p>
                ) : (
                  <ul style={{ margin: 0, paddingLeft: '1.1rem', display: 'grid', gap: '0.45rem', fontSize: '0.9rem' }}>
                    {reanalysis.remaining_missing_information.map((m) => (
                      <li key={m.id}>
                        <strong>{m.category}:</strong> {m.description}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </section>

            {/* Updated Requirements */}
            <section>
              <h2 style={{ margin: '0 0 0.9rem', fontSize: '1.12rem', fontWeight: 600 }}>
                {t('reanalysis.updatedReqs')} ({reanalysis.updated_requirements.length})
              </h2>
              <div style={{ display: 'grid', gap: '0.85rem' }}>
                {reanalysis.updated_requirements.map((req) => (
                  <div key={req.id} className="surface-panel" style={{ padding: '1.15rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                      <span className="badge badge-neutral">
                        {t(`category.${req.category}`) === `category.${req.category}` ? req.category : t(`category.${req.category}`)}
                      </span>
                      <StatusBadge status={req.validation_status} />
                    </div>
                    <p style={{ margin: '0 0 0.4rem', fontWeight: 500 }}>{req.requirement_text}</p>
                    <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                      {t('requirements.evidence')}: “{localizeEvidenceText(req.supporting_evidence, language)}”
                    </div>
                    {req.validation_reason && (
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '0.3rem' }}>
                        {localizeQuestionReason(req.validation_reason, language)}
                      </div>
                    )}
                    {req.client_clarification && (
                      <div style={{ fontSize: '0.82rem', color: 'var(--accent-teal)', marginTop: '0.35rem', fontWeight: 500 }}>
                        {t('responses.answerLabel')}: {localizeAnswerDisplay(req.client_clarification, language)}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </section>

            {/* Follow-up Clarification Questions (if any remain after reanalysis) */}
            {Array.isArray(reanalysis.updated_clarification_questions) &&
              reanalysis.updated_clarification_questions.length > 0 && (
                <section>
                  <h2 style={{ margin: '0 0 0.9rem', fontSize: '1.12rem', fontWeight: 600 }}>
                    {t('analysis.clarificationQuestions')} ({reanalysis.updated_clarification_questions.length})
                  </h2>
                  <div style={{ display: 'grid', gap: '0.85rem' }}>
                    {reanalysis.updated_clarification_questions.map((q) => {
                      const localizedQ = localizeQuestionCard(q, language);
                      return (
                        <div key={q.id || localizedQ.questionText} className="surface-panel" style={{ padding: '1.15rem' }}>
                          <div style={{ fontWeight: 500, marginBottom: '0.35rem' }}>{localizedQ.questionText}</div>
                          {localizedQ.options.length > 0 && (
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginBottom: '0.4rem' }}>
                              {localizedQ.options.map((opt) => (
                                <span
                                  key={opt.value}
                                  data-value={opt.value}
                                  className="badge badge-neutral"
                                  style={{ fontSize: '0.72rem' }}
                                >
                                  {opt.label}
                                </span>
                              ))}
                            </div>
                          )}
                          {localizedQ.reason && (
                            <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
                              {t('common.reason')}: {localizedQ.reason}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </section>
              )}

            {/* AI Recommendations (Strictly Separated) */}
            <section
              className="surface-elevated"
              style={{
                padding: '1.5rem',
                borderColor: 'var(--accent-coral-border)',
                background: 'var(--accent-coral-dim)',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.9rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                <h2 style={{ margin: 0, fontSize: '1.08rem', color: 'var(--accent-coral-hover)', fontWeight: 600 }}>
                  {t('reanalysis.advisoryTitle')}
                </h2>
                <span className="badge badge-ai">{t('reanalysis.notConfirmed')}</span>
              </div>
              <div style={{ display: 'grid', gap: '0.6rem' }}>
                {reanalysis.ai_recommendations.map((rec, idx) => (
                  <div key={idx} style={{ fontSize: '0.92rem', color: 'var(--text-secondary)' }}>
                    • <strong style={{ color: 'var(--text-primary)' }}>{rec.category}:</strong>{' '}
                    {rec.recommendation}
                  </div>
                ))}
              </div>
            </section>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
