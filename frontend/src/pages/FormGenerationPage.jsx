import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowRight,
  Check,
  Copy,
  ExternalLink,
  Link2,
  Loader2,
  ShieldOff,
} from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import { PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { localizeQuestionCard } from '../i18n/localizeQuestion';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function FormGenerationPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [form, setForm] = useState(null);
  const [linkData, setLinkData] = useState(null);
  const [approvedCount, setApprovedCount] = useState(0);

  const [title, setTitle] = useState('Project Clarification Form');
  const [introduction, setIntroduction] = useState(
    'Thank you for sharing your project idea. Please answer the questions below so we can clarify any missing details and prepare an accurate development plan.'
  );
  const [expiresInDays, setExpiresInDays] = useState('');
  const [copied, setCopied] = useState(false);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const loadFormState = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const approved = await api.getApprovedQuestions(projectId);
      setApprovedCount(approved.length);

      try {
        const existingForm = await api.getForm(projectId);
        setForm(existingForm);
        try {
          const existingLink = await api.getShareableLink(projectId);
          setLinkData(existingLink);
        } catch {
          setLinkData(null);
        }
      } catch {
        setForm(null);
      }
    } catch (err) {
      setError(err.message || 'Failed to load form state.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadFormState();
  }, [loadFormState]);

  const handleGenerateForm = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const created = await api.generateForm(projectId, {
        title: title.trim() || null,
        introduction: introduction.trim() || null,
      });
      setForm(created);
    } catch (err) {
      setError(err.message || 'Failed to generate client form.');
    } finally {
      setBusy(false);
    }
  };

  const handleGenerateLink = async () => {
    setBusy(true);
    setError('');
    try {
      const days = expiresInDays ? Number(expiresInDays) : null;
      const link = await api.generateShareableLink(projectId, days);
      setLinkData(link);
    } catch (err) {
      setError(err.message || 'Failed to generate shareable link.');
    } finally {
      setBusy(false);
    }
  };

  const handleDeactivateLink = async () => {
    setBusy(true);
    setError('');
    try {
      await api.deactivateShareableLink(projectId);
      setLinkData((prev) => (prev ? { ...prev, is_link_active: false } : null));
    } catch (err) {
      setError(err.message || 'Failed to deactivate link.');
    } finally {
      setBusy(false);
    }
  };

  const clientFormUrl = linkData?.public_token
    ? `${window.location.origin}/client/form/${linkData.public_token}`
    : '';

  const handleCopy = async () => {
    if (!clientFormUrl) return;
    await navigator.clipboard.writeText(clientFormUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
          <div>
            <span className="font-mono" style={{ fontSize: '0.76rem', color: 'var(--accent-primary)' }}>
              CLIENT FORM & SHAREABLE LINK
            </span>
            <h1 className="font-display" style={{ fontSize: 'clamp(1.85rem, 3.4vw, 2.55rem)', margin: '0.3rem 0 0' }}>
              Clarification Form Builder
            </h1>
          </div>

          <Link to={`/projects/${projectId}/responses`} className="btn-secondary">
            View Client Responses
            <ArrowRight size={15} />
          </Link>
        </div>

        <ErrorBanner message={error} onRetry={loadFormState} />

        {loading ? (
          <SkeletonBlock lines={5} />
        ) : !form ? (
          <form onSubmit={handleGenerateForm} className="surface-elevated" style={{ padding: '1.75rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <h2 style={{ margin: 0, fontSize: '1.12rem', fontWeight: 600 }}>{t('form.generateBtn')}</h2>
              <span className="badge badge-confirmed">{approvedCount} {t('questions.approvedCount')}</span>
            </div>

            <div style={{ display: 'grid', gap: '1rem', marginBottom: '1.5rem' }}>
              <div>
                <label htmlFor="form-title" style={{ display: 'block', fontSize: '0.86rem', fontWeight: 500, marginBottom: '0.4rem' }}>
                  {t('form.formTitleLabel')}
                </label>
                <input
                  id="form-title"
                  type="text"
                  className="input-field"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </div>

              <div>
                <label htmlFor="form-intro" style={{ display: 'block', fontSize: '0.86rem', fontWeight: 500, marginBottom: '0.4rem' }}>
                  {t('form.introLabel')}
                </label>
                <textarea
                  id="form-intro"
                  rows={3}
                  className="input-field"
                  value={introduction}
                  onChange={(e) => setIntroduction(e.target.value)}
                />
              </div>
            </div>

            <button
              type="submit"
              className="btn-primary"
              disabled={busy || approvedCount === 0}
            >
              {busy ? <Loader2 size={16} /> : null}
              {busy ? t('form.generating') : t('form.generateBtn')}
            </button>
          </form>
        ) : (
          <div style={{ display: 'grid', gap: '1.5rem' }}>
            {/* Shareable Link Box */}
            <section className="surface-elevated" style={{ padding: 'clamp(1.15rem, 3vw, 1.6rem)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '1rem' }}>
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.12rem', fontWeight: 600 }}>{t('form.shareableLink')}</h2>
                  <p style={{ margin: '0.25rem 0 0', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                    {t('form.subtitle')}
                  </p>
                </div>
                {linkData && (
                  <StatusBadge status={linkData.is_link_active ? 'Active' : 'Inactive'} />
                )}
              </div>

              {linkData && linkData.is_link_active ? (
                <div style={{ display: 'grid', gap: '0.9rem' }}>
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '0.75rem',
                      padding: '0.8rem 1rem',
                      borderRadius: 'var(--radius-sm)',
                      background: 'var(--bg-canvas)',
                      border: '1px solid var(--accent-teal-border)',
                      flexWrap: 'wrap',
                    }}
                  >
                    <code className="font-mono" style={{ fontSize: '0.82rem', wordBreak: 'break-all', color: 'var(--text-primary)' }}>
                      {clientFormUrl}
                    </code>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                      <button type="button" className="btn-primary" onClick={handleCopy} style={{ padding: '0.42rem 0.9rem', fontSize: '0.82rem' }}>
                        {copied ? <Check size={14} /> : <Copy size={14} />}
                        {copied ? t('form.copied') : t('form.copyLink')}
                      </button>
                      <a
                        href={clientFormUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="btn-secondary"
                        style={{ padding: '0.42rem 0.9rem', fontSize: '0.82rem' }}
                      >
                        <ExternalLink size={14} />
                        {t('form.openForm')}
                      </a>
                    </div>
                  </div>

                  <div>
                    <button
                      type="button"
                      className="btn-secondary"
                      disabled={busy}
                      onClick={handleDeactivateLink}
                      style={{ padding: '0.42rem 0.9rem', fontSize: '0.8rem', borderColor: 'var(--status-rejected-border)' }}
                    >
                      <ShieldOff size={14} color="var(--status-rejected)" />
                      {t('form.deactivateLink')}
                    </button>
                  </div>
                </div>
              ) : (
                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center', flexWrap: 'wrap' }}>
                  <input
                    type="number"
                    min={1}
                    max={365}
                    className="input-field"
                    value={expiresInDays}
                    onChange={(e) => setExpiresInDays(e.target.value)}
                    placeholder={t('form.expiresPlaceholder')}
                    style={{ width: '220px', fontSize: '0.88rem' }}
                  />
                  <button
                    type="button"
                    className="btn-primary"
                    disabled={busy}
                    onClick={handleGenerateLink}
                  >
                    <Link2 size={16} />
                    {t('form.generateLinkBtn')}
                  </button>
                </div>
              )}
            </section>

            {/* Generated Form Preview */}
            <section className="surface-panel" style={{ padding: '1.6rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                  {t('form.previewHeader')} · #{form.form_id}
                </span>
                <StatusBadge status={form.status} />
              </div>
              <h3 className="font-display" style={{ fontSize: '1.55rem', margin: '0 0 0.4rem' }}>
                {form.title}
              </h3>
              <p style={{ margin: '0 0 1.35rem', color: 'var(--text-secondary)', fontSize: '0.94rem' }}>
                {form.introduction}
              </p>

              <div style={{ display: 'grid', gap: '0.85rem' }}>
                {form.questions.map((q) => {
                  const localized = localizeQuestionCard(q, language);
                  return (
                    <div
                      key={q.id}
                      style={{
                        padding: '1rem',
                        borderRadius: 'var(--radius-sm)',
                        background: 'var(--bg-canvas)',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.35rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-primary)' }}>
                            Q{q.display_order}
                          </span>
                          <span className={q.priority === 'High' ? 'badge badge-coral' : 'badge badge-neutral'}>
                            {t(`priority.${q.priority || 'Medium'}Priority`)}
                          </span>
                        </div>
                        <span className="badge badge-neutral">
                          {t(`fieldType.${q.field_type}`) === `fieldType.${q.field_type}` ? q.field_type : t(`fieldType.${q.field_type}`)}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.95rem', fontWeight: 500 }}>{localized.questionText}</div>
                      {localized.options.length > 0 && (
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginTop: '0.55rem' }}>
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
                    </div>
                  );
                })}
              </div>
            </section>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
