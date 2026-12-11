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
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function ClientResponsesPage() {
  const { projectId } = useParams();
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
            <span className="font-mono" style={{ fontSize: '0.76rem', color: 'var(--accent-primary)' }}>
              CLIENT CLARIFICATIONS
            </span>
            <h1 className="font-display" style={{ fontSize: 'clamp(1.85rem, 3.4vw, 2.55rem)', margin: '0.3rem 0 0' }}>
              Submitted Client Responses
            </h1>
          </div>

          <div style={{ display: 'flex', gap: '0.7rem', flexWrap: 'wrap' }}>
            <button type="button" className="btn-secondary" onClick={loadResponses}>
              <RefreshCw size={14} />
              Refresh
            </button>
            <Link to={`/projects/${projectId}/reanalysis`} className="btn-primary">
              Proceed to Reanalysis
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
              No client responses submitted yet
            </h2>
            <p style={{ margin: '0 0 1.25rem', color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              Share the public clarification link with your client, then refresh this page once they submit.
            </p>
            <Link to={`/projects/${projectId}/form`} className="btn-secondary">
              Go to Shareable Link
            </Link>
          </div>
        ) : (
          <StaggerContainer style={{ display: 'grid', gap: '1rem' }}>
            {responses.map((item) => (
              <StaggerItem key={item.id}>
                <div className="surface-panel" style={{ padding: '1.35rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
                      RESPONSE #{item.id} · {item.field_type}
                    </span>
                    <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                      {new Date(item.submitted_at).toLocaleString()}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.92rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                    {item.question_text}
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
                    {item.answer}
                  </div>
                </div>
              </StaggerItem>
            ))}
          </StaggerContainer>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
