import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Pencil,
  Plus,
  Quote,
  ShieldCheck,
  Trash2,
  X,
} from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import { ExpandableSection, PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { localizeQuestionReason } from '../i18n/localizeQuestion';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

const TASK_TITLES = {
  'T-01': 'Project foundation and database',
  'T-02': 'Authentication and user management',
  'T-03': 'Core application features',
  'T-04': 'Domain-specific workflows',
  'T-05': 'Testing, security and deployment',
};

const CATEGORIES = [
  'Functional',
  'Non-functional',
  'UI/UX',
  'Technical',
  'Infrastructure',
  'Business',
  'Constraint',
  'Unclear',
];

export default function RequirementReviewPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [requirements, setRequirements] = useState([]);
  const [impactTracking, setImpactTracking] = useState(null);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');
  const [expandedIds, setExpandedIds] = useState({});
  const [editingId, setEditingId] = useState(null);
  const [editDraft, setEditDraft] = useState({ requirement_text: '', category: 'Functional', priority: 'Medium' });
  const [showAddForm, setShowAddForm] = useState(false);
  const [newReq, setNewReq] = useState({ requirement_text: '', category: 'Functional', priority: 'Medium' });
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getProjectAnalysis(projectId);
      setRequirements(res.requirements || []);
      setImpactTracking(res.impact_tracking || null);
    } catch (err) {
      setError(err.message || 'Failed to load requirements.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const diffByReqId = useMemo(() => {
    const map = {};
    if (!impactTracking?.diff) return map;
    for (const item of impactTracking.diff.modified || []) {
      map[item.requirement_id] = item;
    }
    for (const item of impactTracking.diff.added || []) {
      map[item.requirement_id] = item;
    }
    return map;
  }, [impactTracking]);

  const handleApproveBaseline = async () => {
    setSaving(true);
    setError('');
    try {
      const impact = await api.approveRequirementsBaseline(projectId);
      setImpactTracking(impact);
    } catch (err) {
      setError(err.message || 'Failed to approve baseline.');
    } finally {
      setSaving(false);
    }
  };

  const handleAddRequirement = async (e) => {
    e.preventDefault();
    if (!newReq.requirement_text.trim()) return;
    setSaving(true);
    setError('');
    try {
      const res = await api.addRequirement(projectId, newReq);
      setRequirements((prev) => [...prev, res.requirement]);
      setImpactTracking(res.impact_tracking);
      setNewReq({ requirement_text: '', category: 'Functional', priority: 'Medium' });
      setShowAddForm(false);
    } catch (err) {
      setError(err.message || 'Failed to add requirement.');
    } finally {
      setSaving(false);
    }
  };

  const startEdit = (req) => {
    setEditingId(req.id);
    setEditDraft({
      requirement_text: req.requirement_text,
      category: req.category || 'Functional',
      priority: req.priority || 'Medium',
    });
  };

  const handleSaveEdit = async (reqId) => {
    if (!editDraft.requirement_text.trim()) return;
    setSaving(true);
    setError('');
    try {
      const res = await api.updateRequirement(projectId, reqId, editDraft);
      setRequirements((prev) => prev.map((r) => (r.id === reqId ? res.requirement : r)));
      setImpactTracking(res.impact_tracking);
      setEditingId(null);
    } catch (err) {
      setError(err.message || 'Failed to update requirement.');
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteRequirement = async (reqId) => {
    setSaving(true);
    setError('');
    try {
      const res = await api.deleteRequirement(projectId, reqId);
      setRequirements((prev) => prev.filter((r) => r.id !== reqId));
      setImpactTracking(res.impact_tracking);
    } catch (err) {
      setError(err.message || 'Failed to delete requirement.');
    } finally {
      setSaving(false);
    }
  };

  const toggleExpand = (id) => {
    setExpandedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const filtered = requirements.filter((req) => {
    const matchCategory = categoryFilter === 'All' || req.category === categoryFilter;
    const matchStatus = statusFilter === 'All' || req.validation_status === statusFilter;
    return matchCategory && matchStatus;
  });

  const removedDiffs = impactTracking?.diff?.removed || [];
  const impactedTasks = impactTracking?.impacted_tasks || [];

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.25rem' }}>
          <div>
            <span className="eyebrow-label">
              {t('requirements.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', margin: '0.25rem 0 0' }}>
              {t('requirements.title')}
            </h1>
          </div>

          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', alignItems: 'center' }}>
            {impactTracking?.has_baseline && (
              <span className="badge badge-teal" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                <CheckCircle2 size={13} />
                {t('impact.baselineSignedOff')}
              </span>
            )}
            <button
              type="button"
              className="btn-secondary"
              disabled={saving || requirements.length === 0}
              onClick={handleApproveBaseline}
              style={{ fontSize: '0.84rem' }}
            >
              <ShieldCheck size={15} />
              {impactTracking?.has_baseline ? t('impact.reapproveBaseline') : t('impact.approveBaseline')}
            </button>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => setShowAddForm((v) => !v)}
              style={{ fontSize: '0.84rem' }}
            >
              <Plus size={15} />
              {t('impact.addRequirement')}
            </button>
            <Link to={`/projects/${projectId}/questions`} className="btn-primary">
              {t('requirements.reviewQuestions')}
              <ArrowRight size={15} />
            </Link>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadData} />

        {/* Post-Approval Impact Tracking Summary Panel */}
        {impactTracking?.has_post_approval_changes && (
          <div
            className="surface-panel"
            style={{
              padding: '1rem 1.25rem',
              marginBottom: '1.25rem',
              border: '1.5px solid var(--accent-coral)',
              background: 'rgba(224, 93, 68, 0.04)',
              display: 'grid',
              gap: '0.75rem',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 700, color: 'var(--accent-coral)' }}>
                <AlertTriangle size={16} />
                <span>
                  {t('impact.changesDetected')} ({impactTracking.total_changes})
                </span>
              </div>
              <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                {impactedTasks.map((task) => (
                  <span
                    key={task.task_id}
                    className="badge badge-coral font-mono"
                    title={task.reason}
                    style={{ fontSize: '0.74rem' }}
                  >
                    {task.task_id}: {task.title}
                  </span>
                ))}
              </div>
            </div>

            {removedDiffs.length > 0 && (
              <div style={{ display: 'grid', gap: '0.45rem', paddingTop: '0.5rem', borderTop: '1px solid var(--border-subtle)' }}>
                {removedDiffs.map((rem) => (
                  <div
                    key={`rem-${rem.requirement_id}`}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '0.5rem',
                      fontSize: '0.84rem',
                    }}
                  >
                    <div>
                      <span className="badge badge-coral" style={{ marginRight: '0.5rem', fontSize: '0.72rem' }}>
                        {t('impact.removedBadge')}
                      </span>
                      <span style={{ textDecoration: 'line-through', color: 'var(--text-secondary)' }}>
                        REQ-{String(rem.requirement_id).padStart(3, '0')}: {rem.before?.requirement_text}
                      </span>
                    </div>
                    <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                      {(rem.impacted_task_ids || []).map((tid) => (
                        <span key={tid} className="badge badge-neutral font-mono" style={{ fontSize: '0.72rem' }}>
                          {tid}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Inline Add Requirement Form */}
        {showAddForm && (
          <form
            onSubmit={handleAddRequirement}
            className="surface-panel"
            style={{
              padding: '1rem 1.25rem',
              marginBottom: '1.25rem',
              display: 'grid',
              gap: '0.75rem',
            }}
          >
            <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
              <input
                type="text"
                className="input-field"
                value={newReq.requirement_text}
                onChange={(e) => setNewReq((p) => ({ ...p, requirement_text: e.target.value }))}
                placeholder="Describe the new requirement..."
                style={{ flex: 2, minWidth: '240px' }}
                required
              />
              <select
                value={newReq.category}
                onChange={(e) => setNewReq((p) => ({ ...p, category: e.target.value }))}
                style={{ padding: '0.45rem 0.75rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-medium)' }}
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
              <select
                value={newReq.priority}
                onChange={(e) => setNewReq((p) => ({ ...p, priority: e.target.value }))}
                style={{ padding: '0.45rem 0.75rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-medium)' }}
              >
                <option value="High">{t('priority.High')}</option>
                <option value="Medium">{t('priority.Medium')}</option>
                <option value="Low">{t('priority.Low')}</option>
              </select>
              <button type="submit" className="btn-primary" disabled={saving}>
                <Check size={14} />
                Save
              </button>
            </div>
          </form>
        )}

        {/* Compact Filter Bar */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '1.25rem', alignItems: 'center' }}>
          {[
            'All',
            ...Array.from(
              new Set([
                ...CATEGORIES,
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
              const diffItem = diffByReqId[req.id];
              const isEditing = editingId === req.id;

              return (
                <div
                  key={req.id}
                  style={{
                    padding: '1rem 1.25rem',
                    borderBottom: idx < filtered.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                    background: diffItem ? 'rgba(224, 93, 68, 0.03)' : 'transparent',
                  }}
                >
                  {isEditing ? (
                    <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', alignItems: 'center' }}>
                      <input
                        type="text"
                        className="input-field"
                        value={editDraft.requirement_text}
                        onChange={(e) => setEditDraft((p) => ({ ...p, requirement_text: e.target.value }))}
                        style={{ flex: 2, minWidth: '240px' }}
                      />
                      <select
                        value={editDraft.category}
                        onChange={(e) => setEditDraft((p) => ({ ...p, category: e.target.value }))}
                        style={{ padding: '0.4rem 0.7rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-medium)' }}
                      >
                        {CATEGORIES.map((c) => (
                          <option key={c} value={c}>{c}</option>
                        ))}
                      </select>
                      <select
                        value={editDraft.priority}
                        onChange={(e) => setEditDraft((p) => ({ ...p, priority: e.target.value }))}
                        style={{ padding: '0.4rem 0.7rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-medium)' }}
                      >
                        <option value="High">{t('priority.High')}</option>
                        <option value="Medium">{t('priority.Medium')}</option>
                        <option value="Low">{t('priority.Low')}</option>
                      </select>
                      <button
                        type="button"
                        className="btn-primary"
                        disabled={saving}
                        onClick={() => handleSaveEdit(req.id)}
                        style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
                      >
                        <Check size={13} />
                        Save
                      </button>
                      <button
                        type="button"
                        className="btn-secondary"
                        onClick={() => setEditingId(null)}
                        style={{ padding: '0.35rem 0.65rem', fontSize: '0.8rem' }}
                      >
                        <X size={13} />
                      </button>
                    </div>
                  ) : (
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', minWidth: 0, flex: 1 }}>
                        <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                          REQ-{String(req.id).padStart(3, '0')}
                        </span>
                        <span style={{ fontSize: '0.94rem', fontWeight: 500 }}>
                          {req.requirement_text}
                        </span>
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', flexWrap: 'wrap' }}>
                        {diffItem && (
                          <span className="badge badge-coral" style={{ fontSize: '0.74rem' }}>
                            {diffItem.change_type === 'added' ? t('impact.addedBadge') : t('impact.modifiedBadge')}
                          </span>
                        )}
                        <span className="badge badge-neutral">
                          {t(`category.${req.category}`) === `category.${req.category}` ? req.category : t(`category.${req.category}`)}
                        </span>
                        {req.priority && (
                          <span className={req.priority === 'High' ? 'badge badge-coral' : 'badge badge-neutral'}>
                            {t(`priority.${req.priority}`) === `priority.${req.priority}` ? req.priority : t(`priority.${req.priority}`)}
                          </span>
                        )}
                        <StatusBadge status={req.validation_status} />
                        <button
                          type="button"
                          onClick={() => startEdit(req)}
                          className="btn-secondary"
                          title="Edit requirement"
                          style={{ padding: '0.26rem 0.5rem', fontSize: '0.74rem' }}
                        >
                          <Pencil size={13} />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDeleteRequirement(req.id)}
                          className="btn-secondary"
                          title="Delete requirement"
                          style={{ padding: '0.26rem 0.5rem', fontSize: '0.74rem' }}
                        >
                          <Trash2 size={13} />
                        </button>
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
                  )}

                  {/* Per-requirement Post-Approval Diff Details + Impacted T-01..T-05 Tags */}
                  {diffItem && (
                    <div
                      style={{
                        marginTop: '0.65rem',
                        padding: '0.65rem 0.9rem',
                        borderRadius: 'var(--radius-sm)',
                        border: '1px solid rgba(224, 93, 68, 0.3)',
                        background: '#FFFFFF',
                        fontSize: '0.82rem',
                        display: 'grid',
                        gap: '0.4rem',
                      }}
                    >
                      {diffItem.before && (
                        <div style={{ color: 'var(--text-secondary)' }}>
                          <strong style={{ color: 'var(--text-primary)' }}>{t('impact.before')}:</strong>{' '}
                          <span style={{ textDecoration: 'line-through' }}>
                            {diffItem.before.requirement_text}
                          </span>{' '}
                          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                            ({diffItem.before.category} · {diffItem.before.priority})
                          </span>
                        </div>
                      )}
                      {diffItem.after && (
                        <div style={{ color: 'var(--text-primary)' }}>
                          <strong>{t('impact.after')}:</strong> {diffItem.after.requirement_text}{' '}
                          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                            ({diffItem.after.category} · {diffItem.after.priority})
                          </span>
                        </div>
                      )}
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', flexWrap: 'wrap', marginTop: '0.15rem' }}>
                        <span style={{ fontWeight: 600, fontSize: '0.76rem', color: 'var(--accent-coral)' }}>
                          {t('impact.impactedTasks')}:
                        </span>
                        {(diffItem.impacted_task_ids || []).map((tid) => (
                          <span key={tid} className="badge badge-coral font-mono" style={{ fontSize: '0.72rem' }}>
                            {tid} · {TASK_TITLES[tid] || tid}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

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
                        {localizeQuestionReason(req.validation_reason, language)}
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
