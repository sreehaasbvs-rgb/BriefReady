import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, ChevronDown, ChevronUp, Quote } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import { ExpandableSection, PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function RequirementReviewPage() {
  const { projectId } = useParams();
  const { t } = useLanguage();
  const [requirements, setRequirements] = useState([]);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');
  const [expandedIds, setExpandedIds] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getProjectAnalysis(projectId);
      setRequirements(res.requirements || []);
    } catch (err) {
      setError(err.message || 'Failed to load requirements.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const toggleExpand = (id) => {
    setExpandedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const filtered = requirements.filter((req) => {
    const matchCategory = categoryFilter === 'All' || req.category === categoryFilter;
    const matchStatus = statusFilter === 'All' || req.validation_status === statusFilter;
    return matchCategory && matchStatus;
  });

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
          <div>
            <span className="eyebrow-label">
              {t('requirements.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', margin: '0.25rem 0 0' }}>
              {t('requirements.title')}
            </h1>
          </div>

          <Link to={`/projects/${projectId}/questions`} className="btn-primary">
            {t('requirements.reviewQuestions')}
            <ArrowRight size={15} />
          </Link>
        </div>

        <ErrorBanner message={error} onRetry={loadData} />

        {/* Compact Filter Bar */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '1.25rem', alignItems: 'center' }}>
          {[
            'All',
            ...Array.from(
              new Set([
                'Functional',
                'Non-functional',
                'UI/UX',
                'Technical',
                'Infrastructure',
                'Business',
                'Constraint',
                'Unclear',
                ...requirements.map((r) => r.category).filter(Boolean),
              ])
            ),
          ].map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setCategoryFilter(cat)}
              className={categoryFilter === cat ? 'btn-primary' : 'btn-secondary'}
              style={{ padding: '0.38rem 0.85rem', fontSize: '0.8rem' }}
            >
              {cat === 'All'
                ? t('requirements.allCategories')
                : t(`category.${cat}`) === `category.${cat}`
                  ? cat
                  : t(`category.${cat}`)}
            </button>
          ))}

          <select
            aria-label="Filter by validation status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            style={{
              padding: '0.38rem 0.85rem',
              borderRadius: 'var(--radius-sm)',
              border: '1px solid var(--border-medium)',
              background: '#FFFFFF',
              color: 'var(--text-primary)',
              fontSize: '0.8rem',
            }}
          >
            <option value="All">{t('requirements.allStatuses')}</option>
            <option value="Supported">{t('status.Supported')}</option>
            <option value="Needs Review">{t('status.Needs Review')}</option>
            <option value="Unsupported">{t('status.Unsupported')}</option>
          </select>
        </div>

        {loading ? (
          <SkeletonBlock lines={4} />
        ) : filtered.length === 0 ? (
          <div className="surface-panel" style={{ padding: '1.5rem', color: 'var(--text-secondary)' }}>
            {t('requirements.empty')}
          </div>
        ) : (
          <div className="surface-panel" style={{ overflow: 'hidden' }}>
            {filtered.map((req, idx) => {
              const isExpanded = Boolean(expandedIds[req.id]);
              return (
                <div
                  key={req.id}
                  style={{
                    padding: '1rem 1.25rem',
                    borderBottom: idx < filtered.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', minWidth: 0, flex: 1 }}>
                      <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                        REQ-{String(req.id).padStart(3, '0')}
                      </span>
                      <span style={{ fontSize: '0.94rem', fontWeight: 500 }}>
                        {req.requirement_text}
                      </span>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <span className="badge badge-neutral">
                        {t(`category.${req.category}`) === `category.${req.category}` ? req.category : t(`category.${req.category}`)}
                      </span>
                      <StatusBadge status={req.validation_status} />
                      <button
                        type="button"
                        onClick={() => toggleExpand(req.id)}
                        className="btn-secondary"
                        style={{ padding: '0.26rem 0.55rem', fontSize: '0.74rem' }}
                      >
                        {isExpanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                        {t('requirements.evidence')}
                      </button>
                    </div>
                  </div>

                  <ExpandableSection isOpen={isExpanded}>
                    <div
                      style={{
                        marginTop: '0.75rem',
                        padding: '0.75rem 0.95rem',
                        borderRadius: 'var(--radius-sm)',
                        background: 'var(--bg-subtle)',
                        fontSize: '0.84rem',
                        color: 'var(--text-secondary)',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.35rem', color: 'var(--text-muted)', fontSize: '0.72rem', marginBottom: '0.25rem', flexWrap: 'wrap' }}>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                          <Quote size={12} />
                          <span className="font-mono">{t('requirements.evidence')}</span>
                        </span>
                        {req.source_language && (
                          <span className="badge badge-neutral" style={{ fontSize: '0.68rem' }}>
                            {t('requirements.sourceLanguage')}: {req.source_language}
                          </span>
                        )}
                      </div>
                      <div>“{req.supporting_evidence}”</div>
                      {req.normalized_text && req.normalized_text !== req.supporting_evidence && (
                        <div style={{ marginTop: '0.4rem', fontSize: '0.8rem', color: 'var(--text-primary)' }}>
                          <strong>{t('requirements.normalizedMeaning')}:</strong> {req.normalized_text}
                        </div>
                      )}
                      <div style={{ marginTop: '0.35rem', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
                        {req.validation_reason}
                      </div>
                    </div>
                  </ExpandableSection>
                </div>
              );
            })}
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
