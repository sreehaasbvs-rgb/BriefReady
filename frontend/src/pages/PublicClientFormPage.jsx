import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle2, Globe, Loader2, Send, Sparkles } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { PageTransition, editorialEase } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { SUPPORTED_LANGUAGES } from '../i18n/languages';
import { localizeQuestionCard } from '../i18n/localizeQuestion';

export default function PublicClientFormPage() {
  const { token } = useParams();
  const { language, setLanguage, t } = useLanguage();
  const [form, setForm] = useState(null);
  const [answers, setAnswers] = useState({});
  const [otherTexts, setOtherTexts] = useState({});
  const [additionalDetails, setAdditionalDetails] = useState({});

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submittedInfo, setSubmittedInfo] = useState(null);
  const [error, setError] = useState('');

  const loadForm = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getPublicForm(token, language);
      setForm(data);
    } catch (err) {
      setError(err.message || 'This clarification form link is unavailable.');
    } finally {
      setLoading(false);
    }
  }, [token, language]);

  useEffect(() => {
    loadForm();
  }, [loadForm]);

  const setAnswer = (questionId, value) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const toggleMultiOption = (questionId, option) => {
    setAnswers((prev) => {
      const current = Array.isArray(prev[questionId]) ? prev[questionId] : [];
      const exists = current.includes(option);
      const next = exists
        ? current.filter((o) => o !== option)
        : [...current, option];
      return { ...prev, [questionId]: next };
    });
  };

  const questions = form?.questions || [];
  const isQuestionAnswered = (q) => {
    const val = answers[q.question_id];
    if (typeof val === 'boolean') return true;
    if (Array.isArray(val)) {
      if (val.length === 0) return false;
      if (val.includes('Other') && !(otherTexts[q.question_id] || '').trim()) return false;
      return true;
    }
    if (typeof val === 'string' && val.trim().length > 0) {
      if (val === 'Other' && !(otherTexts[q.question_id] || '').trim()) return false;
      return true;
    }
    return false;
  };

  const answeredCount = questions.filter(isQuestionAnswered).length;
  const progressPct = questions.length
    ? Math.round((answeredCount / questions.length) * 100)
    : 0;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (answeredCount < questions.length) {
      setError(t('publicForm.errCompleteAll'));
      return;
    }

    setSubmitting(true);
    try {
      const payload = questions.map((q) => ({
        question_id: q.question_id,
        answer: answers[q.question_id],
        other_text: otherTexts[q.question_id]?.trim() || null,
        additional_details: additionalDetails[q.question_id]?.trim() || null,
      }));
      const res = await api.submitPublicForm(token, payload);
      setSubmittedInfo(res);
    } catch (err) {
      setError(err.message || 'Failed to submit your responses.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageTransition>
      <div style={{ minHeight: '100vh', background: 'var(--bg-canvas)', padding: 'clamp(1.25rem, 4vw, 3rem) 0 3.5rem' }}>
        <div className="container-narrow">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '2rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem' }}>
              <span
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 'var(--radius-sm)',
                  background: 'var(--accent-teal)',
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#FFFFFF',
                }}
              >
                <Sparkles size={14} />
              </span>
              <span className="font-display" style={{ fontSize: '1.2rem' }}>
                BriefReady
              </span>
              <span className="badge badge-neutral" style={{ marginLeft: '0.4rem' }}>
                {t('publicForm.badge')}
              </span>
            </div>

            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}>
              <Globe size={15} color="var(--text-secondary)" />
              <select
                aria-label={t('publicForm.languageLabel')}
                value={language}
                onChange={(e) => setLanguage(e.target.value, { markSelected: false })}
                className="input-field"
                style={{ width: 'auto', padding: '0.38rem 0.75rem', fontSize: '0.88rem' }}
              >
                {SUPPORTED_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.nativeName} ({l.englishName})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <ErrorBanner message={error} />

          {loading ? (
            <div style={{ display: 'grid', gap: '1rem' }}>
              <SkeletonBlock lines={3} />
              <SkeletonBlock lines={4} />
            </div>
          ) : submittedInfo ? (
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.36, ease: editorialEase }}
              className="surface-elevated"
              style={{ padding: '2.5rem', textAlign: 'center' }}
            >
              <CheckCircle2 size={42} color="var(--accent-teal)" style={{ marginBottom: '1rem' }} />
              <h1 className="font-display" style={{ fontSize: '2rem', margin: '0 0 0.6rem' }}>
                {t('publicForm.submittedHeading')}
              </h1>
              <p style={{ margin: '0 auto', maxWidth: '460px', color: 'var(--text-secondary)' }}>
                {submittedInfo.message} ({submittedInfo.submitted_count} {t('publicForm.submittedSub')})
              </p>
            </motion.div>
          ) : form ? (
            <form onSubmit={handleSubmit}>
              <div className="surface-elevated" style={{ padding: '1.85rem', marginBottom: '1.5rem' }}>
                <h1 className="font-display" style={{ fontSize: 'clamp(1.85rem, 3.6vw, 2.5rem)', margin: '0 0 0.55rem' }}>
                  {!form.title || form.title.trim() === 'Project Clarification Form' ? t('publicForm.defaultTitle') : form.title}
                </h1>
                <p style={{ margin: '0 0 1.35rem', color: 'var(--text-secondary)', fontSize: '0.96rem' }}>
                  {!form.introduction || form.introduction.trim() === 'Thank you for sharing your project idea. Please answer the questions below so we can clarify any missing details and prepare an accurate development plan.' ? t('publicForm.defaultIntro') : form.introduction}
                </p>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                    <span>{t('publicForm.progress')}</span>
                    <span className="font-mono">{answeredCount} / {questions.length} ({progressPct}%)</span>
                  </div>
                  <div style={{ height: '6px', borderRadius: 'var(--radius-sm)', background: 'var(--border-subtle)', overflow: 'hidden' }}>
                    <motion.div
                      animate={{ width: `${progressPct}%` }}
                      transition={{ duration: 0.28, ease: editorialEase }}
                      style={{ height: '100%', background: 'var(--accent-teal)' }}
                    />
                  </div>
                </div>
              </div>

              <div style={{ display: 'grid', gap: '1rem', marginBottom: '1.75rem' }}>
                {questions.map((q) => {
                  const localized = localizeQuestionCard(q, language);
                  const currentVal = answers[q.question_id];
                  const hasOptions = localized.options.length > 0;
                  const showOtherInput =
                    currentVal === 'Other' ||
                    (Array.isArray(currentVal) && currentVal.includes('Other'));

                  return (
                    <motion.div
                      key={q.question_id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3, ease: editorialEase }}
                      className="surface-panel"
                      style={{ padding: '1.4rem' }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.45rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
                            {t('publicForm.questionPrefix')} {q.display_order}
                          </span>
                          {q.priority === 'High' && (
                            <span className="badge badge-coral">{t('priority.HighPriority')}</span>
                          )}
                        </div>
                        <span className="badge badge-neutral">
                          {t(`fieldType.${q.field_type}`) === `fieldType.${q.field_type}` ? q.field_type : t(`fieldType.${q.field_type}`)}
                        </span>
                      </div>

                      <label
                        htmlFor={`q-${q.question_id}`}
                        style={{ display: 'block', fontSize: '1.02rem', fontWeight: 500, marginBottom: '0.85rem' }}
                      >
                        {localized.questionText}
                      </label>

                      {q.field_type === 'Yes/No' ? (
                        <div style={{ display: 'flex', gap: '0.7rem' }}>
                          {[
                            { label: t('common.yes'), value: true },
                            { label: t('common.no'), value: false },
                          ].map((opt) => {
                            const selected = currentVal === opt.value;
                            return (
                              <button
                                key={opt.label}
                                type="button"
                                onClick={() => setAnswer(q.question_id, opt.value)}
                                className={selected ? 'btn-primary' : 'btn-secondary'}
                                style={{ padding: '0.52rem 1.25rem' }}
                              >
                                {opt.label}
                              </button>
                            );
                          })}
                        </div>
                      ) : q.field_type === 'Single choice' && hasOptions ? (
                        <div style={{ display: 'grid', gap: '0.5rem' }} role="radiogroup" aria-label={localized.questionText}>
                          {localized.options.map((opt) => {
                            const selected = currentVal === opt.value;
                            return (
                              <button
                                key={opt.value}
                                type="button"
                                role="radio"
                                aria-checked={selected}
                                value={opt.value}
                                onClick={() => setAnswer(q.question_id, opt.value)}
                                style={{
                                  textAlign: 'left',
                                  padding: '0.7rem 0.95rem',
                                  borderRadius: 'var(--radius-sm)',
                                  border: selected
                                    ? '1px solid var(--accent-teal)'
                                    : '1px solid var(--border-medium)',
                                  background: selected ? 'var(--accent-teal-dim)' : '#FFFFFF',
                                  color: 'var(--text-primary)',
                                  fontWeight: selected ? 600 : 400,
                                  cursor: 'pointer',
                                }}
                              >
                                {opt.label}
                              </button>
                            );
                          })}
                        </div>
                      ) : q.field_type === 'Multiple choice' && hasOptions ? (
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.55rem' }} role="group" aria-label={localized.questionText}>
                          {localized.options.map((opt) => {
                            const selected =
                              Array.isArray(currentVal) && currentVal.includes(opt.value);
                            return (
                              <button
                                key={opt.value}
                                type="button"
                                role="checkbox"
                                aria-checked={selected}
                                value={opt.value}
                                onClick={() => toggleMultiOption(q.question_id, opt.value)}
                                className={selected ? 'btn-primary' : 'btn-secondary'}
                                style={{ padding: '0.48rem 0.95rem', fontSize: '0.86rem' }}
                              >
                                {opt.label}
                              </button>
                            );
                          })}
                        </div>
                      ) : q.field_type === 'Long text' ? (
                        <textarea
                          id={`q-${q.question_id}`}
                          rows={4}
                          className="input-field"
                          value={typeof currentVal === 'string' ? currentVal : ''}
                          onChange={(e) => setAnswer(q.question_id, e.target.value)}
                          placeholder={t('publicForm.longPlaceholder')}
                        />
                      ) : (
                        <input
                          id={`q-${q.question_id}`}
                          type="text"
                          className="input-field"
                          value={typeof currentVal === 'string' ? currentVal : ''}
                          onChange={(e) => setAnswer(q.question_id, e.target.value)}
                          placeholder={t('publicForm.shortPlaceholder')}
                        />
                      )}

                      {showOtherInput && (
                        <div style={{ marginTop: '0.75rem' }}>
                          <input
                            type="text"
                            className="input-field"
                            value={otherTexts[q.question_id] || ''}
                            onChange={(e) =>
                              setOtherTexts((prev) => ({
                                ...prev,
                                [q.question_id]: e.target.value,
                              }))
                            }
                            placeholder={t('publicForm.otherPlaceholder')}
                          />
                        </div>
                      )}

                      <div style={{ marginTop: '0.75rem' }}>
                        <input
                          type="text"
                          className="input-field"
                          value={additionalDetails[q.question_id] || ''}
                          onChange={(e) =>
                            setAdditionalDetails((prev) => ({
                              ...prev,
                              [q.question_id]: e.target.value,
                            }))
                          }
                          placeholder={t('publicForm.notesPlaceholder')}
                          style={{ fontSize: '0.84rem', padding: '0.5rem 0.8rem', background: 'var(--bg-canvas)' }}
                        />
                      </div>
                    </motion.div>
                  );
                })}
              </div>

              <button type="submit" className="btn-primary" disabled={submitting}>
                {submitting ? <Loader2 size={16} /> : <Send size={15} />}
                {submitting ? t('publicForm.submitting') : t('publicForm.submit')}
              </button>
            </form>
          ) : null}
        </div>
      </div>
    </PageTransition>
  );
}
