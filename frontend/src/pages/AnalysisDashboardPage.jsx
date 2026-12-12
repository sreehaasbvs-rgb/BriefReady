import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, CheckCircle2, ChevronDown, ChevronUp, AlertCircle } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import {
  AnimatedCounter,
  ExpandableSection,
  PageTransition,
} from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function AnalysisDashboardPage() {
  const { projectId } = useParams();
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [expandedGaps, setExpandedGaps] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadAnalysis = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getProjectAnalysis(projectId);
      setData(res);
    } catch (err) {
      setError(err.message || 'Failed to load project analysis.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadAnalysis();
  }, [loadAnalysis]);

  const requirements = data?.requirements || [];
  const missingInfo = data?.missing_information || [];
  const questions = data?.clarification_questions || [];
  const supportedCount = requirements.filter(
    (r) => r.validation_status === 'Supported'
  ).length;
  const reviewCount = requirements.filter(
    (r) => r.validation_status !== 'Supported'
  ).length;
  const approvedQuestionsCount = questions.filter(
    (q) => String(q.status || '').toLowerCase() === 'approved'
  ).length;
  const readinessPct =
    requirements.length > 0
      ? Math.round((supportedCount / requirements.length) * 100)
      : 0;

  return (
    <WorkspaceLayout>
      <PageTransition>
        <ErrorBanner message={error} onRetry={loadAnalysis} />

        {loading ? (
          <div style={{ display: 'grid', gap: '1rem' }}>
            <SkeletonBlock lines={3} />
            <SkeletonBlock lines={4} />
          </div>
        ) : data ? (
          <>
            {/* Top Project Heading & Description */}
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-end',
                flexWrap: 'wrap',
                gap: '1rem',
                marginBottom: '1.4rem',
              }}
            >
              <div style={{ minWidth: '240px', flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.3rem' }}>
                  <span style={{ fontSize: 'var(--text-meta)', color: 'var(--accent-teal)', fontWeight: 700, letterSpacing: '0.04em', textTransform: 'uppercase' }}>
                    {t('analysis.eyebrow')}
                  </span>
                  {data.project.updated_at && (
                    <span style={{ fontSize: 'var(--text-meta)', color: 'var(--text-muted)' }}>
                      · {t('projects.updated')} {new Date(data.project.updated_at).toLocaleDateString()}
                    </span>
                  )}
                </div>
                <h1 style={{ margin: '0 0 0.4rem' }}>
                  {data.project.name || t('analysis.title')}
                </h1>
                <p style={{ margin: 0, fontSize: 'var(--text-body)', color: 'var(--text-secondary)' }}>
                  {t('analysis.subtitle')}
                </p>
              </div>

              <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                <Link to={`/projects/${projectId}/requirements`} className="btn-secondary">
                  {t('analysis.inspectRequirements')}
                </Link>
                <Link to={`/projects/${projectId}/questions`} className="btn-primary">
                  {t('analysis.reviewQuestions')}
                  <ArrowRight size={15} />
                </Link>
              </div>
            </div>

            {/* Three Compact Statistics */}
            <div
              className="grid-3"
              style={{
                padding: '1.15rem 0',
                borderTop: '1px solid var(--border-subtle)',
                borderBottom: '1px solid var(--border-subtle)',
                marginBottom: '2rem',
              }}
            >
              <div>
                <div style={{ fontSize: 'var(--text-meta)', fontWeight: 600, color: 'var(--text-muted)' }}>
                  {t('analysis.supportedReqs')}
                </div>
                <div className="font-display" style={{ fontSize: '2.25rem', lineHeight: 1.1, color: 'var(--accent-teal)', marginTop: '0.25rem' }}>
                  <AnimatedCounter value={supportedCount} />
                  <span style={{ fontSize: '1.15rem', color: 'var(--text-muted)', marginLeft: '0.3rem' }}>
                    / {requirements.length}
                  </span>
                </div>
              </div>

              <div>
                <div style={{ fontSize: 'var(--text-meta)', fontWeight: 600, color: 'var(--text-muted)' }}>
                  {t('analysis.missingDecisions')}
                </div>
                <div className="font-display" style={{ fontSize: '2.25rem', lineHeight: 1.1, color: 'var(--accent-coral)', marginTop: '0.25rem' }}>
                  <AnimatedCounter value={missingInfo.length} />
                </div>
              </div>

              <div>
                <div style={{ fontSize: 'var(--text-meta)', fontWeight: 600, color: 'var(--text-muted)' }}>
                  {t('analysis.clarificationQuestions')}
                </div>
                <div className="font-display" style={{ fontSize: '2.25rem', lineHeight: 1.1, color: 'var(--text-primary)', marginTop: '0.25rem' }}>
                  <AnimatedCounter value={questions.length} />
                </div>
              </div>
            </div>

            {/* Post-Approval Impact Alert Banner */}
            {data.impact_tracking?.has_post_approval_changes && (
              <div
                style={{
                  padding: '0.9rem 1.2rem',
                  marginBottom: '1.5rem',
                  borderRadius: 'var(--radius-md)',
                  border: '1.5px solid var(--accent-coral)',
                  background: 'rgba(224, 93, 68, 0.05)',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '0.75rem',
                }}
              >
                <div style={{ display: 'grid', gap: '0.25rem' }}>
                  <div style={{ fontWeight: 700, color: 'var(--accent-coral)', fontSize: '0.94rem' }}>
                    {t('impact.changesDetected')} ({data.impact_tracking.total_changes})
                  </div>
                  <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                    {(data.impact_tracking.impacted_tasks || []).map((task) => (
                      <span key={task.task_id} className="badge badge-coral font-mono" style={{ fontSize: '0.74rem' }}>
                        {task.task_id}: {task.title}
                      </span>
                    ))}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <Link to={`/projects/${projectId}/requirements`} className="btn-secondary" style={{ fontSize: '0.82rem' }}>
                    {t('analysis.inspectRequirements')}
                  </Link>
                  <Link to={`/projects/${projectId}/report`} className="btn-primary" style={{ fontSize: '0.82rem' }}>
                    {t('report.title')}
                  </Link>
                </div>
              </div>
            )}

            {/* Two-Column Section: Original Client Brief (Left) & Project Readiness (Right) */}
            <div className="grid-2" style={{ gap: '2rem', alignItems: 'start', marginBottom: '2.5rem' }}>
              <section style={{ minWidth: 0 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <h2 style={{ margin: 0 }}>{t('analysis.originalBrief')}</h2>
                  {reviewCount > 0 && (
                    <span className="badge badge-coral">{reviewCount} {t('analysis.needsReview')}</span>
                  )}
                </div>
                <div
                  style={{
                    padding: '1.35rem 1.5rem',
                    borderRadius: 'var(--radius-md)',
                    background: '#FFFFFF',
                    border: '1px solid var(--border-subtle)',
                  }}
                >
                  <p style={{ margin: 0, fontSize: 'var(--text-body)', lineHeight: 1.7, color: 'var(--text-primary)', whiteSpace: 'pre-wrap' }}>
                    {data.project.original_description}
                  </p>
                </div>
              </section>

              <section style={{ minWidth: 0 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem', gap: '0.5rem' }}>
                  <h2 style={{ margin: 0 }}>{t('analysis.projectReadiness')}</h2>
                  <span className="font-mono" style={{ fontSize: 'var(--text-meta)', color: 'var(--accent-teal)', fontWeight: 700 }}>
                    {readinessPct}{t('analysis.groundedPct')}
                  </span>
                </div>

                <div
                  style={{
                    padding: '1.25rem 1.35rem',
                    borderRadius: 'var(--radius-md)',
                    background: '#FFFFFF',
                    border: '1px solid var(--border-subtle)',
                    display: 'grid',
                    gap: '1rem',
                  }}
                >
                  <div>
                    <div style={{ height: '6px', borderRadius: '999px', background: 'var(--bg-subtle)', overflow: 'hidden' }}>
                      <div
                        style={{
                          width: `${readinessPct}%`,
                          height: '100%',
                          background: readinessPct >= 80 ? 'var(--accent-teal)' : 'var(--accent-coral)',
                          transition: 'width 0.4s var(--ease-editorial)',
                        }}
                      />
                    </div>
                  </div>

                  <div style={{ display: 'grid', gap: '0.65rem', fontSize: '1rem', color: 'var(--text-secondary)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
                      <CheckCircle2 size={17} color="var(--accent-teal)" />
                      <span>
                        <strong style={{ color: 'var(--text-primary)' }}>{supportedCount}</strong> {t('analysis.supportedLine')}
                      </span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
                      <AlertCircle size={17} color="var(--accent-coral)" />
                      <span>
                        <strong style={{ color: 'var(--text-primary)' }}>{reviewCount}</strong> {t('analysis.reviewLine')} ·{' '}
                        <strong style={{ color: 'var(--text-primary)' }}>{missingInfo.length}</strong> {t('analysis.missingLine')}
                      </span>
                    </div>
                    <div style={{ fontSize: 'var(--text-meta)', color: 'var(--text-muted)' }}>
                      {approvedQuestionsCount} / {questions.length} {t('analysis.approvedQuestionsLine')}
                    </div>
                  </div>

                  <div style={{ paddingTop: '0.65rem', borderTop: '1px solid var(--border-subtle)', display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
                    <Link to={`/projects/${projectId}/questions`} className="btn-teal">
                      {t('requirements.reviewQuestions')}
                      <ArrowRight size={15} />
                    </Link>
                    <Link to={`/projects/${projectId}/report`} className="btn-secondary">
                      {t('report.title')}
                    </Link>
                  </div>
                </div>
              </section>
            </div>

            {/* Full-Width Missing Project Information Section */}
            <section>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                <h2 style={{ margin: 0 }}>
                  {t('analysis.topMissing')} ({missingInfo.length})
                </h2>
                <Link to={`/projects/${projectId}/questions`} style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--accent-teal)' }}>
                  {t('analysis.reviewQuestions')} →
                </Link>
              </div>

              {missingInfo.length === 0 ? (
                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
                  {t('analysis.noMissing')}
                </p>
              ) : (
                <div style={{ borderTop: '1px solid var(--border-subtle)' }}>
                  {missingInfo.map((item) => {
                    const isOpen = Boolean(expandedGaps[item.id]);
                    return (
                      <div key={item.id} className="hairline-row">
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.75rem' }}>
                          <div style={{ minWidth: 0 }}>
                            <div style={{ fontWeight: 700, fontSize: '1.0625rem', color: 'var(--text-primary)' }}>
                              {item.category}
                            </div>
                            <div style={{ color: 'var(--text-secondary)', fontSize: '1rem', marginTop: '0.2rem' }}>
                              {item.description}
                            </div>
                          </div>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', flexShrink: 0 }}>
                            <StatusBadge status="Pending" />
                            <button
                              type="button"
                              className="btn-secondary"
                              onClick={() =>
                                setExpandedGaps((prev) => ({ ...prev, [item.id]: !isOpen }))
                              }
                              style={{ padding: '0.35rem 0.75rem', fontSize: 'var(--text-meta)' }}
                            >
                              {isOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                              {t('analysis.details')}
                            </button>
                          </div>
                        </div>

                        <ExpandableSection isOpen={isOpen}>
                          <div
                            style={{
                              marginTop: '0.75rem',
                              padding: '0.85rem 1rem',
                              borderRadius: 'var(--radius-sm)',
                              background: '#FFFFFF',
                              border: '1px solid var(--border-subtle)',
                              fontSize: '1rem',
                              color: 'var(--text-secondary)',
                            }}
                          >
                            <div><strong>{t('analysis.whyMatters')}</strong> {item.reason}</div>
                            <div style={{ marginTop: '0.35rem' }}>
                              <strong>{t('analysis.clientQuestion')}</strong> “{item.suggested_question}”
                            </div>
                          </div>
                        </ExpandableSection>
                      </div>
                    );
                  })}
                </div>
              )}
            </section>
          </>
        ) : null}
      </PageTransition>
    </WorkspaceLayout>
  );
}
