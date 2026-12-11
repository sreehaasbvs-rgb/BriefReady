import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Clock, Loader2, Sparkles } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { StatusBadge } from '../components/common/StatusBadge';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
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

  const [projectName, setProjectName] = useState('');
  const [description, setDescription] = useState('');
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
      setError('Please enter a client project description before analyzing.');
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
        projectName.trim() || null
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
          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
            NEW PROJECT STUDIO
          </span>
          <h1 className="font-display" style={{ fontSize: 'clamp(2rem, 3.6vw, 2.75rem)', lineHeight: 1.1, margin: '0.35rem 0 0.5rem' }}>
            Start from the client’s raw brief.
          </h1>
          <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.98rem', maxWidth: '600px' }}>
            Name your project and paste email notes or a rough client message. BriefReady
            persists everything to your account so you can resume anytime.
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

            <div style={{ marginBottom: '1rem' }}>
              <label htmlFor="project-name" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
                Project Name (optional)
              </label>
              <input
                id="project-name"
                type="text"
                className="input-field"
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                placeholder="e.g., Artisan Jewelry E-Commerce Store"
                maxLength={200}
              />
            </div>

            <label htmlFor="project-description" style={{ display: 'block', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.35rem', color: 'var(--text-secondary)' }}>
              Client Project Description
            </label>
            <textarea
              id="project-description"
              rows={9}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Write or paste the client’s project description here..."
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
                {wordCount} words · {description.length} / 10,000 chars
              </div>

              <MagneticButton type="submit" className="btn-primary" disabled={isSubmitting}>
                {isSubmitting ? (
                  <>
                    <Loader2 size={16} />
                    Analyzing Brief...
                  </>
                ) : (
                  <>
                    Analyze Brief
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
                YOUR RECENT PROJECTS
              </span>
              <Link to="/projects" style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--accent-teal)' }}>
                View all
              </Link>
            </div>

            {loadingRecent ? (
              <p style={{ margin: 0, fontSize: '0.86rem', color: 'var(--text-muted)' }}>
                Loading your projects...
              </p>
            ) : recentProjects.length === 0 ? (
              <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                Your analyzed projects will appear here automatically.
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
