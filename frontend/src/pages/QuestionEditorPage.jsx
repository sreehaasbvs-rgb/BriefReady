import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import {
  ArrowRight,
  Check,
  CheckCheck,
  Edit3,
  Plus,
  Trash2,
  X,
} from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import { PageTransition, editorialEase } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { localizeQuestionCard } from '../i18n/localizeQuestion';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

const FIELD_TYPES = [
  'Short text',
  'Long text',
  'Single choice',
  'Multiple choice',
  'Yes/No',
];

const PRIORITIES = ['High', 'Medium', 'Low'];
const PRIORITY_RANK = { High: 0, Medium: 1, Low: 2 };

const sortByPriority = (items) =>
  [...items].sort(
    (a, b) =>
      (PRIORITY_RANK[a.priority] ?? 1) - (PRIORITY_RANK[b.priority] ?? 1) ||
      a.id - b.id
  );

const priorityBadgeClass = (priority) =>
  priority === 'High' ? 'badge badge-coral' : 'badge badge-neutral';

export default function QuestionEditorPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [editingId, setEditingId] = useState(null);
  const [editingText, setEditingText] = useState('');
  const [editingType, setEditingType] = useState('Short text');
  const [editingOptionsText, setEditingOptionsText] = useState('');
  const [editingPriority, setEditingPriority] = useState('Medium');

  const [newQuestionText, setNewQuestionText] = useState('');
  const [newQuestionReason, setNewQuestionReason] = useState('');
  const [newQuestionType, setNewQuestionType] = useState('Short text');
  const [newQuestionPriority, setNewQuestionPriority] = useState('Medium');
  const [newOptionsText, setNewOptionsText] = useState('');
  const [busyId, setBusyId] = useState(null);
  const [savedNotice, setSavedNotice] = useState('');

  const flashSaved = (msg = 'Saved') => {
    setSavedNotice(msg);
    setTimeout(() => setSavedNotice(''), 2200);
  };

  const loadQuestions = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getQuestions(projectId);
      setQuestions(sortByPriority(res || []));
    } catch (err) {
      setError(err.message || 'Failed to load clarification questions.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadQuestions();
  }, [loadQuestions]);

  const parseOptions = (raw) =>
    raw
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

  const handleStatusChange = async (questionId, status) => {
    setBusyId(questionId);
    setError('');
    try {
      const updated = await api.updateQuestionStatus(projectId, questionId, status);
      setQuestions((prev) => prev.map((q) => (q.id === questionId ? updated : q)));
      flashSaved(`Marked ${status}`);
    } catch (err) {
      setError(err.message || 'Failed to update question status.');
    } finally {
      setBusyId(null);
    }
  };

  const handleApproveAll = async () => {
    if (questions.length === 0 || approvedCount === questions.length) return;
    setBusyId('all');
    setError('');
    try {
      const updated = await api.updateAllQuestionStatuses(projectId, 'Approved');
      setQuestions(sortByPriority(updated || []));
      flashSaved('All questions approved');
    } catch (err) {
      setError(err.message || 'Failed to approve all questions.');
    } finally {
      setBusyId(null);
    }
  };

  const handlePriorityChange = async (questionId, priority) => {
    setBusyId(questionId);
    setError('');
    try {
      const updated = await api.updateQuestionPriority(projectId, questionId, priority);
      setQuestions((prev) =>
        sortByPriority(prev.map((q) => (q.id === questionId ? updated : q)))
      );
      flashSaved(`Priority set to ${priority}`);
    } catch (err) {
      setError(err.message || 'Failed to update question priority.');
    } finally {
      setBusyId(null);
    }
  };

  const handleSaveEdit = async (questionId) => {
    const trimmed = editingText.trim();
    if (!trimmed) {
      setError('Question text cannot be empty.');
      return;
    }
    const isChoice = editingType === 'Single choice' || editingType === 'Multiple choice';
    const parsedOptions = isChoice ? parseOptions(editingOptionsText) : null;
    if (isChoice && (!parsedOptions || parsedOptions.length === 0)) {
      setError('Please provide at least one comma-separated option for choice questions.');
      return;
    }

    setBusyId(questionId);
    setError('');
    try {
      const updated = await api.editQuestion(projectId, questionId, {
        question_text: trimmed,
        field_type: editingType,
        options: parsedOptions,
        priority: editingPriority,
      });
      setQuestions((prev) =>
        sortByPriority(prev.map((q) => (q.id === questionId ? updated : q)))
      );
      setEditingId(null);
      flashSaved('Question saved');
    } catch (err) {
      setError(err.message || 'Failed to save question edit.');
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (questionId) => {
    setBusyId(questionId);
    setError('');
    try {
      await api.deleteQuestion(projectId, questionId);
      setQuestions((prev) => prev.filter((q) => q.id !== questionId));
    } catch (err) {
      setError(err.message || 'Failed to delete question.');
    } finally {
      setBusyId(null);
    }
  };

  const handleAddCustom = async (e) => {
    e.preventDefault();
    const trimmed = newQuestionText.trim();
    if (!trimmed) {
      setError('Please enter question text before adding.');
      return;
    }
    const isChoice = newQuestionType === 'Single choice' || newQuestionType === 'Multiple choice';
    const parsedOptions = isChoice ? parseOptions(newOptionsText) : null;
    if (isChoice && (!parsedOptions || parsedOptions.length === 0)) {
      setError('Please provide comma-separated options for choice questions.');
      return;
    }

    setBusyId('new');
    setError('');
    try {
      const created = await api.addCustomQuestion(projectId, {
        question_text: trimmed,
        reason: newQuestionReason.trim() || 'Added by freelancer',
        field_type: newQuestionType,
        options: parsedOptions,
        priority: newQuestionPriority,
      });
      setQuestions((prev) => sortByPriority([...prev, created]));
      setNewQuestionText('');
      setNewQuestionReason('');
      setNewQuestionPriority('Medium');
      setNewOptionsText('');
      flashSaved('Question added');
    } catch (err) {
      setError(err.message || 'Failed to add custom question.');
    } finally {
      setBusyId(null);
    }
  };

  const approvedCount = questions.filter((q) => q.status === 'Approved').length;

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
          <div>
            <span className="font-mono" style={{ fontSize: '0.76rem', color: 'var(--accent-primary)' }}>
              {t('questions.curationEyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: 'clamp(1.85rem, 3.4vw, 2.55rem)', margin: '0.3rem 0 0' }}>
              {t('questions.title')}
            </h1>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', flexWrap: 'wrap' }}>
            <AnimatePresence>
              {savedNotice && (
                <motion.span
                  initial={{ opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="badge badge-teal"
                >
                  <Check size={12} />
                  {savedNotice}
                </motion.span>
              )}
            </AnimatePresence>
            <span className="badge badge-teal">{approvedCount} {t('questions.approvedCount')}</span>
            <button
              type="button"
              className="btn-secondary"
              disabled={loading || busyId !== null || questions.length === 0 || approvedCount === questions.length}
              onClick={handleApproveAll}
              style={{ padding: '0.58rem 1rem', fontSize: '0.84rem', borderColor: 'var(--accent-teal-border)' }}
            >
              <CheckCheck size={15} color="var(--accent-teal)" />
              {busyId === 'all' ? t('questions.approving') : t('questions.approveAll')}
            </button>
            <Link to={`/projects/${projectId}/form`} className="btn-primary">
              {t('questions.buildForm')}
              <ArrowRight size={15} />
            </Link>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadQuestions} />

        {/* Add Custom Question */}
        <form
          onSubmit={handleAddCustom}
          className="surface-elevated"
          style={{ padding: '1.35rem', marginBottom: '1.75rem' }}
        >
          <div style={{ fontWeight: 600, fontSize: '0.92rem', marginBottom: '0.75rem' }}>
            {t('questions.addCustom')}
          </div>
          <div style={{ display: 'grid', gap: '0.75rem' }}>
            <input
              type="text"
              className="input-field"
              value={newQuestionText}
              onChange={(e) => setNewQuestionText(e.target.value)}
              placeholder={t('questions.customPlaceholder')}
            />
            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
              <select
                aria-label="New question field type"
                value={newQuestionType}
                onChange={(e) => setNewQuestionType(e.target.value)}
                className="input-field"
                style={{ width: 'auto', minWidth: '190px', flex: '0 0 auto' }}
              >
                {FIELD_TYPES.map((ft) => (
                  <option key={ft} value={ft}>{t(`fieldType.${ft}`) === `fieldType.${ft}` ? ft : t(`fieldType.${ft}`)}</option>
                ))}
              </select>
              <select
                aria-label="New question priority"
                value={newQuestionPriority}
                onChange={(e) => setNewQuestionPriority(e.target.value)}
                className="input-field"
                style={{ width: 'auto', minWidth: '180px', flex: '0 0 auto', paddingRight: '2rem' }}
              >
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>{t(`priority.${p}Priority`) === `priority.${p}Priority` ? `${p} priority` : t(`priority.${p}Priority`)}</option>
                ))}
              </select>
              <input
                type="text"
                className="input-field"
                value={newQuestionReason}
                onChange={(e) => setNewQuestionReason(e.target.value)}
                placeholder={t('questions.reasonPlaceholder')}
                style={{ flex: '1 1 220px', minWidth: '200px', fontSize: '0.88rem' }}
              />
              <button type="submit" className="btn-secondary" disabled={busyId === 'new'}>
                <Plus size={15} />
                {t('questions.addBtn')}
              </button>
            </div>
            {(newQuestionType === 'Single choice' || newQuestionType === 'Multiple choice') && (
              <input
                type="text"
                className="input-field"
                value={newOptionsText}
                onChange={(e) => setNewOptionsText(e.target.value)}
                placeholder={t('questions.optionsPlaceholder')}
              />
            )}
          </div>
        </form>

        {loading ? (
          <div style={{ display: 'grid', gap: '1rem' }}>
            <SkeletonBlock lines={3} />
            <SkeletonBlock lines={3} />
          </div>
        ) : (
          <div style={{ display: 'grid', gap: '0.95rem' }}>
            <AnimatePresence>
              {questions.map((q) => {
                const isEditing = editingId === q.id;
                const isBusy = busyId === q.id || busyId === 'all';
                const localized = localizeQuestionCard(q, language);
                return (
                  <motion.div
                    key={q.id}
                    layout
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -6 }}
                    transition={{ duration: 0.25, ease: editorialEase }}
                    className="surface-panel"
                    style={{ padding: '1.25rem' }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.6rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                        <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                          Q#{q.id}
                        </span>
                        <span className="badge badge-neutral">
                          {t(`fieldType.${q.field_type || 'Short text'}`) === `fieldType.${q.field_type || 'Short text'}`
                            ? (q.field_type || 'Short text')
                            : t(`fieldType.${q.field_type || 'Short text'}`)}
                        </span>
                        <span className={priorityBadgeClass(q.priority || 'Medium')}>
                          {t(`priority.${q.priority || 'Medium'}Priority`)}
                        </span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <select
                          aria-label={`Priority for question ${q.id}`}
                          value={q.priority || 'Medium'}
                          disabled={isBusy}
                          onChange={(e) => handlePriorityChange(q.id, e.target.value)}
                          className="input-field"
                          style={{ width: 'auto', padding: '0.24rem 0.55rem', fontSize: '0.76rem' }}
                        >
                          {PRIORITIES.map((p) => (
                            <option key={p} value={p}>{t(`priority.${p}`)}</option>
                          ))}
                        </select>
                        <StatusBadge status={q.status} />
                      </div>
                    </div>

                    {isEditing ? (
                      <div style={{ display: 'grid', gap: '0.65rem', marginBottom: '0.85rem' }}>
                        <input
                          type="text"
                          className="input-field"
                          value={editingText}
                          onChange={(e) => setEditingText(e.target.value)}
                        />
                        <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap', alignItems: 'center' }}>
                          <select
                            value={editingType}
                            onChange={(e) => setEditingType(e.target.value)}
                            className="input-field"
                            style={{ width: 'auto', minWidth: '190px', flex: '0 0 auto' }}
                          >
                            {FIELD_TYPES.map((ft) => (
                              <option key={ft} value={ft}>{t(`fieldType.${ft}`) === `fieldType.${ft}` ? ft : t(`fieldType.${ft}`)}</option>
                            ))}
                          </select>
                          <select
                            value={editingPriority}
                            onChange={(e) => setEditingPriority(e.target.value)}
                            className="input-field"
                            style={{ width: 'auto', minWidth: '180px', flex: '0 0 auto', paddingRight: '2rem' }}
                          >
                            {PRIORITIES.map((p) => (
                              <option key={p} value={p}>{t(`priority.${p}Priority`)}</option>
                            ))}
                          </select>
                          {(editingType === 'Single choice' || editingType === 'Multiple choice') && (
                            <input
                              type="text"
                              className="input-field"
                              value={editingOptionsText}
                              onChange={(e) => setEditingOptionsText(e.target.value)}
                              placeholder="Comma-separated options"
                              style={{ flex: 1, minWidth: '220px' }}
                            />
                          )}
                        </div>
                        <div style={{ display: 'flex', gap: '0.5rem' }}>
                          <button
                            type="button"
                            className="btn-primary"
                            disabled={isBusy}
                            onClick={() => handleSaveEdit(q.id)}
                            style={{ padding: '0.42rem 0.95rem', fontSize: '0.82rem' }}
                          >
                            {t('common.save')}
                          </button>
                          <button
                            type="button"
                            className="btn-secondary"
                            onClick={() => setEditingId(null)}
                            style={{ padding: '0.42rem 0.95rem', fontSize: '0.82rem' }}
                          >
                            {t('common.cancel')}
                          </button>
                        </div>
                      </div>
                    ) : (
                      <>
                        <p style={{ margin: '0 0 0.45rem', fontSize: '0.98rem', fontWeight: 500 }}>
                          {localized.questionText}
                        </p>
                        {localized.options.length > 0 && (
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginBottom: '0.55rem' }}>
                            {localized.options.map((opt) => (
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
                      </>
                    )}

                    <p style={{ margin: '0 0 1rem', fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                      {t('common.reason')}: {localized.reason}
                    </p>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                      <button
                        type="button"
                        className="btn-secondary"
                        disabled={isBusy}
                        onClick={() => handleStatusChange(q.id, 'Approved')}
                        style={{ padding: '0.38rem 0.85rem', fontSize: '0.8rem', borderColor: 'var(--accent-teal-border)' }}
                      >
                        <Check size={14} color="var(--accent-teal)" />
                        {t('questions.approve')}
                      </button>

                      <button
                        type="button"
                        className="btn-secondary"
                        disabled={isBusy}
                        onClick={() => handleStatusChange(q.id, 'Rejected')}
                        style={{ padding: '0.38rem 0.85rem', fontSize: '0.8rem', borderColor: 'var(--accent-coral-border)' }}
                      >
                        <X size={14} color="var(--accent-coral)" />
                        {t('questions.reject')}
                      </button>

                      <button
                        type="button"
                        className="btn-secondary"
                        disabled={isBusy}
                        onClick={() => {
                          setEditingId(q.id);
                          setEditingText(q.question_text);
                          setEditingType(q.field_type || 'Short text');
                          setEditingPriority(q.priority || 'Medium');
                          setEditingOptionsText((q.options || []).join(', '));
                        }}
                        style={{ padding: '0.38rem 0.85rem', fontSize: '0.8rem' }}
                      >
                        <Edit3 size={13} />
                        {t('common.edit')}
                      </button>

                      <button
                        type="button"
                        className="btn-secondary"
                        disabled={isBusy}
                        onClick={() => handleDelete(q.id)}
                        style={{ padding: '0.38rem 0.85rem', fontSize: '0.8rem' }}
                      >
                        <Trash2 size={13} />
                        {t('common.delete')}
                      </button>
                    </div>
                  </motion.div>
                );
              })}
            </AnimatePresence>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
