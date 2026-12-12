import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Clock, Loader2, Sparkles } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { StatusBadge } from '../components/common/StatusBadge';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { useLanguage } from '../context/LanguageContext';
import { SUPPORTED_LANGUAGES } from '../i18n/languages';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

const SAMPLE_BRIEFS = [
  {
    label: 'Jewelry Store',
    name: 'Handmade Jewelry Store',
    text: 'Build an e-commerce store to sell handmade jewelry online. Users must register with email. The platform must maintain 99.9% uptime. Make it modern and nice.',
  },
  {
    label: 'Yoga Studio',
    name: 'Yoga Studio Booking',
    text: 'We want a booking website for our yoga studio where members can reserve weekly classes and instructors can manage schedules.',
  },
];

export default function WorkspacePage() {
  const navigate = useNavigate();
  const { language, t } = useLanguage();

  const [projectName, setProjectName] = useState('');
  const [description, setDescription] = useState('');
  const [inputLanguage, setInputLanguage] = useState('auto');
  const [outputLanguage, setOutputLanguage] = useState(language || 'en');
  const [outputOverridden, setOutputOverridden] = useState(false);

  useEffect(() => {
    if (!outputOverridden) {
      setOutputLanguage(language || 'en');
    }
  }, [language, outputOverridden]);
  const [recentProjects, setRecentProjects] = useState([]);
  const [loadingRecent, setLoadingRecent] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    api
      .listProjects({ sort_by: 'updated_at', order: 'desc' })
      .then((list) => {
        if (active) setRecentProjects((list || []).slice(0, 5));
      })
      .catch(() => {
        if (active) setRecentProjects([]);
      })
      .finally(() => {
        if (active) setLoadingRecent(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const wordCount = description.trim() ? description.trim().split(/\s+/).length : 0;

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError('');

    const trimmed = description.trim();
    if (!trimmed) {
      setError(t('workspace.errEmpty'));
      return;
    }
    if (trimmed.length > 10000) {
      setError('Project description cannot exceed 10,000 characters.');
      return;
    }

    setIsSubmitting(true);
    try {
      const result = await api.analyzeProject(
        description,
        projectName.trim() || null,
        { input_language: inputLanguage, output_language: outputLanguage }
      );
      navigate(`/projects/${result.project_id}/analysis`, {
        state: { initialAnalysis: result },
      });
    } catch (err) {
      setError(err.message || 'Failed to analyze project description.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ marginBottom: '2.25rem' }}>
          <span className="eyebrow-label">
            {t('workspace.eyebrow')}
          </span>
          <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', lineHeight: 1.12, margin: '0.45rem 0 0.55rem' }}>
            {t('workspace.title')}
          </h1>
          <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.98rem', maxWidth: '600px' }}>
            {t('workspace.subtitle')}
          </p>
        </div>

        <ErrorBanner message={error} />

        <div className="grid-asym">
          {/* Left: Professional Writing & Analysis Sheet */}
          <form onSubmit={handleAnalyze} className="editorial-sheet" style={{ padding: 'clamp(1.15rem, 3vw, 2rem)', borderTop: '3px solid var(--accent-teal)' }}>
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '1rem',
                flexWrap: 'wrap',
                gap: '0.5rem',
                paddingBottom: '0.85rem',
                borderBottom: '1px solid var(--border-subtle)',
              }}
            >
              <span className="font-mono" style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                BRIEF CANVAS
              </span>
              <div style={{ display: 'flex', gap: '0.45rem', flexWrap: 'wrap' }}>
                {SAMPLE_BRIEFS.map((sample) => (
                  <button
                    key={sample.label}
                    type="button"
                    className="btn-secondary"
                    onClick={() => {
                      setProjectName(sample.name);
                      setDescription(sample.text);
                    }}
                    style={{ padding: '0.3rem 0.7rem', fontSize: '0.76rem' }}
                  >
                    <Sparkles size={12} color="var(--accent-coral)" />
                    {sample.label}
                  </button>
                ))}
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.85rem', marginBottom: '1rem' }}>
              <div>
                <label htmlFor="project-name" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
                  {t('workspace.projectName')}
                </label>
                <input
                  id="project-name"
                  type="text"
                  className="input-field"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder={t('workspace.projectNamePlaceholder')}
                  maxLength={200}
                />
              </div>

              <div>
                <label htmlFor="input-language" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
                  {t('workspace.inputLanguage')}
                </label>
                <select
                  id="input-language"
                  className="input-field"
                  value={inputLanguage}
                  onChange={(e) => setInputLanguage(e.target.value)}
                >
                  <option value="auto">{t('workspace.autoDetect')}</option>
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName} ({l.englishName})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="output-language" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
                  {t('workspace.outputLanguage')}
                </label>
                <select
                  id="output-language"
                  className="input-field"
                  value={outputLanguage}
                  onChange={(e) => {
                    setOutputLanguage(e.target.value);
                    setOutputOverridden(true);
                  }}
                >
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName} ({l.englishName})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <label htmlFor="project-description" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
              {t('workspace.briefLabel')}
            </label>
            <textarea
              id="project-description"
              rows={9}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder={t('workspace.briefPlaceholder')}
              style={{
                width: '100%',
                border: 'none',
                outline: 'none',
                resize: 'vertical',
                background: 'transparent',
                color: 'var(--text-primary)',
                fontSize: '1.02rem',
                lineHeight: 1.7,
                padding: '0.25rem 0',
              }}
            />

            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginTop: '1.25rem',
                paddingTop: '1rem',
                borderTop: '1px solid var(--border-subtle)',
                flexWrap: 'wrap',
                gap: '1rem',
              }}
            >
              <div className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                {wordCount} {t('workspace.wordCount')} · {description.length} / 10,000 {t('workspace.charCount')}
              </div>

              <MagneticButton type="submit" className="btn-primary" disabled={isSubmitting}>
                {isSubmitting ? (
                  <>
                    <Loader2 size={16} />
                    {t('workspace.analyzing')}
                  </>
                ) : (
                  <>
                    {t('workspace.analyze')}
                    <ArrowRight size={15} />
                  </>
                )}
              </MagneticButton>
            </div>
          </form>

          {/* Right: Live User-Specific Recent Projects from Backend */}
          <aside style={{ display: 'grid', gap: '1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                {t('workspace.recentTitle')}
              </span>
              <Link to="/projects" style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--accent-teal)' }}>
                {t('common.viewAll')}
              </Link>
            </div>

            {loadingRecent ? (
              <p style={{ margin: 0, fontSize: '0.86rem', color: 'var(--text-muted)' }}>
                {t('workspace.loadingRecent')}
              </p>
            ) : recentProjects.length === 0 ? (
              <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                {t('workspace.emptyRecent')}
              </p>
            ) : (
              <div style={{ borderTop: '1px solid var(--border-subtle)' }}>
                {recentProjects.map((proj) => (
                  <Link
                    key={proj.id}
                    to={proj.next_route}
                    className="hairline-row"
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      gap: '0.75rem',
                      padding: '0.85rem 0',
                    }}
                  >
                    <div style={{ minWidth: 0 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.2rem' }}>
                        <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-teal)' }}>
                          #{proj.id}
                        </span>
                        <StatusBadge status={proj.status} />
                      </div>
                      <div style={{ fontSize: '0.9rem', fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {proj.name}
                      </div>
                    </div>
                    <Clock size={14} color="var(--text-muted)" style={{ flexShrink: 0 }} />
                  </Link>
                ))}
              </div>
            )}
          </aside>
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
