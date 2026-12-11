import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  AlertTriangle,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Copy,
  Download,
  FileText,
  Loader2,
  RefreshCw,
} from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { ExpandableSection, PageTransition } from '../components/motion/MotionPrimitives';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

function reportToMarkdown(reportData) {
  const r = reportData.report;
  const lines = [
    `# ${r.project_overview.project_name || 'BriefReady Project Execution Specification'}`,
    '',
    '## 1. Project Overview',
    r.project_overview.summary,
    '',
    '## 2. Confirmed Features',
    ...r.features_to_implement.map((f) => `- ${f.feature} (${f.source})`),
    '',
    '## 3. Functional Requirements',
    ...r.functional_requirements.map((x) => `- ${x.statement} *(Evidence: ${x.evidence})*`),
    '',
    '## 4. UI/UX Requirements',
    ...(r.ui_and_design_requirements.length
      ? r.ui_and_design_requirements.map((u) => `- ${u.requirement}`)
      : ['- None explicitly specified by the client.']),
    '',
    '## 5. Technical Requirements',
    ...(r.technical_requirements.technologies.length
      ? r.technical_requirements.technologies.map((t) => `- ${t.technology} (${t.evidence})`)
      : ['- Technologies: Pending']),
    ...(r.technical_requirements.unspecified_technical_details || []).map(
      (u) => `- [Pending] ${u.category}: ${u.description}`
    ),
    '',
    '## 6. Deliverables',
    ...r.deliverables.map((d) => `- **${d.deliverable}**: ${d.scope}`),
    '',
    '## 7. Development Roadmap',
    ...r.development_tasks.map(
      (t) => `- [${t.task_id}] (${t.phase}${t.priority ? ` · ${t.priority}` : ''}) ${t.title}`
    ),
    '',
    '## 8. Dependencies and Constraints',
    ...(r.dependencies_and_constraints.length
      ? r.dependencies_and_constraints.map((c) => `- [${c.type}] ${c.description}`)
      : ['- None recorded.']),
    '',
    '## 9. Unresolved Client Decisions',
    ...(r.unresolved_decisions.missing_decisions || []).map(
      (m) => `- ${m.category}: ${m.description}`
    ),
    ...(r.unresolved_decisions.unanswered_questions || []).map(
      (q) => `- Unanswered: ${q.question || q.statement}`
    ),
    '',
    '## Advisory AI Recommendations (Not Client-Confirmed)',
    ...r.ai_recommendations.map((a) => `- **${a.category}**: ${a.recommendation}`),
  ];
  return lines.join('\n');
}

function SectionHeading({ number, title, count }) {
  return (
    <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: '1rem', marginBottom: '1.1rem', flexWrap: 'wrap' }}>
      <h2 style={{ margin: 0, display: 'flex', alignItems: 'baseline', gap: '0.65rem' }}>
        <span style={{ color: 'var(--accent-teal)', fontWeight: 800 }}>{number}.</span>
        <span>{title}</span>
      </h2>
      {typeof count === 'number' && (
        <span className="font-mono" style={{ fontSize: 'var(--text-meta)', color: 'var(--text-muted)', fontWeight: 600 }}>
          {count} {count === 1 ? 'item' : 'items'}
        </span>
      )}
    </div>
  );
}

export default function ExecutionReportPage() {
  const { projectId } = useParams();
  const [reportData, setReportData] = useState(null);
  const [projectName, setProjectName] = useState('');
  const [showAi, setShowAi] = useState(true);
  const [copiedMd, setCopiedMd] = useState(false);

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');

  const loadReport = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const existing = await api.getReport(projectId);
      setReportData(existing);
    } catch {
      setReportData(null);
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadReport();
  }, [loadReport]);

  const handleGenerate = async (regenerate = false) => {
    setGenerating(true);
    setError('');
    try {
      const res = await api.generateReport(projectId, {
        project_name: projectName.trim() || null,
        regenerate,
      });
      setReportData(res);
    } catch (err) {
      setError(err.message || 'Failed to generate execution report.');
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadJson = () => {
    if (!reportData) return;
    const blob = new Blob([JSON.stringify(reportData, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `briefready-project-${projectId}-report-v${reportData.version}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleCopyMarkdown = async () => {
    if (!reportData) return;
    await navigator.clipboard.writeText(reportToMarkdown(reportData));
    setCopiedMd(true);
    setTimeout(() => setCopiedMd(false), 2000);
  };

  const report = reportData?.report;

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div style={{ maxWidth: '940px' }}>
          {/* Specification Header */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-end',
              flexWrap: 'wrap',
              gap: '1.25rem',
              marginBottom: '2rem',
            }}
          >
            <div>
              <span
                style={{
                  display: 'inline-block',
                  fontSize: 'var(--text-meta)',
                  fontWeight: 700,
                  color: 'var(--accent-teal)',
                  letterSpacing: '0.04em',
                  textTransform: 'uppercase',
                  marginBottom: '0.35rem',
                }}
              >
                Development Specification
              </span>
              <h1 style={{ margin: 0 }}>
                Project Execution Report
              </h1>
            </div>

            {reportData && (
              <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap', alignItems: 'center' }}>
                <span className="badge badge-teal font-mono">
                  v{reportData.version} · {reportData.report_status}
                </span>
                <button type="button" className="btn-secondary" onClick={handleCopyMarkdown}>
                  {copiedMd ? <Check size={16} /> : <Copy size={16} />}
                  {copiedMd ? 'Copied Markdown' : 'Copy Markdown'}
                </button>
                <button type="button" className="btn-secondary" onClick={handleDownloadJson}>
                  <Download size={16} />
                  Export JSON
                </button>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={generating}
                  onClick={() => handleGenerate(true)}
                >
                  {generating ? <Loader2 size={16} /> : <RefreshCw size={16} />}
                  Regenerate
                </button>
              </div>
            )}
          </div>

          <ErrorBanner message={error} />

          {loading ? (
            <SkeletonBlock lines={6} />
          ) : !report ? (
            <div className="editorial-sheet" style={{ padding: '2.25rem', maxWidth: '680px' }}>
              <FileText size={28} color="var(--accent-teal)" style={{ marginBottom: '0.85rem' }} />
              <h2 style={{ margin: '0 0 0.5rem' }}>
                Generate Developer Execution Specification
              </h2>
              <p style={{ margin: '0 0 1.4rem', color: 'var(--text-secondary)', fontSize: '1.0625rem', lineHeight: 1.65 }}>
                Compile confirmed features, functional requirements, technical constraints, and an ordered development roadmap into a single-column build specification.
              </p>
              <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                <input
                  type="text"
                  className="input-field"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder="Project name (optional)"
                  style={{ flex: 1, minWidth: '240px', fontSize: '1rem' }}
                />
                <button
                  type="button"
                  className="btn-primary"
                  disabled={generating}
                  onClick={() => handleGenerate(false)}
                >
                  {generating ? <Loader2 size={16} /> : null}
                  Generate Execution Report
                </button>
              </div>
            </div>
          ) : (
            /* Authoritative Single-Column Specification Document */
            <div
              className="editorial-sheet"
              style={{
                padding: 'clamp(1.75rem, 3.5vw, 3rem)',
                display: 'grid',
                gap: '2.5rem',
              }}
            >
              {/* 1. Project Overview */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="1" title="Project Overview" />
                {report.project_overview.project_name && (
                  <h3 style={{ margin: '0 0 0.65rem', color: 'var(--text-primary)' }}>
                    {report.project_overview.project_name}
                  </h3>
                )}
                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '1.1rem', lineHeight: 1.75, maxWidth: '72ch', whiteSpace: 'pre-wrap' }}>
                  {report.project_overview.summary}
                </p>
              </section>

              {/* 2. Confirmed Features */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="2" title="Confirmed Features" count={report.features_to_implement.length} />
                {report.features_to_implement.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    No confirmed features recorded yet.
                  </p>
                ) : (
                  <div style={{ display: 'grid', gap: '0.75rem' }}>
                    {report.features_to_implement.map((f, i) => (
                      <div
                        key={i}
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          gap: '1rem',
                          flexWrap: 'wrap',
                          padding: '0.9rem 1.15rem',
                          borderRadius: 'var(--radius-sm)',
                          background: 'var(--bg-canvas)',
                          borderLeft: '4px solid var(--accent-teal)',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', fontWeight: 600, color: 'var(--text-primary)', fontSize: '1.0625rem' }}>
                          <CheckCircle2 size={18} color="var(--accent-teal)" style={{ flexShrink: 0 }} />
                          <span>{f.feature}</span>
                        </div>
                        <span className="badge badge-teal">{f.source}</span>
                      </div>
                    ))}
                  </div>
                )}
              </section>

              {/* 3. Functional Requirements */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="3" title="Functional Requirements" count={report.functional_requirements.length} />
                {report.functional_requirements.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    No confirmed functional requirements recorded.
                  </p>
                ) : (
                  <div style={{ border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', overflow: 'hidden' }}>
                    {report.functional_requirements.map((r, i) => (
                      <div
                        key={i}
                        style={{
                          padding: '1.05rem 1.25rem',
                          borderBottom: i < report.functional_requirements.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                          background: i % 2 === 1 ? 'var(--bg-canvas)' : '#FFFFFF',
                        }}
                      >
                        <div style={{ fontSize: '1.0625rem', fontWeight: 600, color: 'var(--text-primary)', lineHeight: 1.55 }}>
                          {r.statement}
                        </div>
                        <div style={{ fontSize: '0.9375rem', color: 'var(--text-secondary)', marginTop: '0.35rem' }}>
                          <strong style={{ color: 'var(--text-primary)' }}>Evidence:</strong> {r.evidence}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </section>

              {/* 4. UI/UX Requirements */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="4" title="UI/UX Requirements" />
                {report.ui_and_design_requirements.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    No explicit UI/UX preferences specified by the client (pending design confirmation).
                  </p>
                ) : (
                  <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.65rem', fontSize: '1.0625rem', lineHeight: 1.65 }}>
                    {report.ui_and_design_requirements.map((u, i) => (
                      <li key={i}>
                        <strong style={{ color: 'var(--text-primary)' }}>{u.requirement}</strong>{' '}
                        <span style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem' }}>({u.evidence})</span>
                      </li>
                    ))}
                  </ul>
                )}
              </section>

              {/* 5. Technical Requirements */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="5" title="Technical Requirements" />
                <div style={{ display: 'grid', gap: '1.1rem', fontSize: '1.0625rem' }}>
                  <div style={{ padding: '0.95rem 1.15rem', borderRadius: 'var(--radius-sm)', background: 'var(--bg-canvas)' }}>
                    <strong style={{ color: 'var(--text-primary)' }}>Confirmed Technologies:</strong>{' '}
                    {report.technical_requirements.technologies.length === 0 ? (
                      <span style={{ color: 'var(--text-secondary)' }}>Pending (none explicitly specified by client)</span>
                    ) : (
                      <span>
                        {report.technical_requirements.technologies.map((t) => t.technology).join(', ')}
                      </span>
                    )}
                  </div>

                  {report.technical_requirements.non_functional_requirements?.length > 0 && (
                    <div>
                      <h3 style={{ margin: '0 0 0.55rem' }}>Non-Functional Constraints</h3>
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-secondary)', display: 'grid', gap: '0.4rem' }}>
                        {report.technical_requirements.non_functional_requirements.map((n, i) => (
                          <li key={i}>{n.statement}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {report.technical_requirements.unspecified_technical_details?.length > 0 && (
                    <div>
                      <h3 style={{ margin: '0 0 0.65rem' }}>Pending Technical Decisions</h3>
                      <div style={{ display: 'grid', gap: '0.55rem' }}>
                        {report.technical_requirements.unspecified_technical_details.map((u, i) => (
                          <div
                            key={i}
                            style={{
                              display: 'flex',
                              justifyContent: 'space-between',
                              alignItems: 'center',
                              gap: '1rem',
                              flexWrap: 'wrap',
                              padding: '0.75rem 1rem',
                              borderRadius: 'var(--radius-sm)',
                              background: 'var(--bg-canvas)',
                              border: '1px solid var(--border-subtle)',
                            }}
                          >
                            <span style={{ fontSize: '1rem', color: 'var(--text-secondary)' }}>
                              <strong style={{ color: 'var(--text-primary)' }}>{u.category}:</strong> {u.description}
                            </span>
                            <span className="badge badge-coral">Pending</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </section>

              {/* 6. Deliverables */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="6" title="Deliverables" count={report.deliverables.length} />
                <div style={{ display: 'grid', gap: '0.65rem' }}>
                  {report.deliverables.map((d, i) => (
                    <div
                      key={i}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'baseline',
                        flexWrap: 'wrap',
                        gap: '0.75rem',
                        padding: '0.85rem 1.15rem',
                        borderRadius: 'var(--radius-sm)',
                        background: 'var(--bg-canvas)',
                      }}
                    >
                      <strong style={{ fontSize: '1.0625rem', color: 'var(--text-primary)' }}>{d.deliverable}</strong>
                      <span style={{ fontSize: '0.96rem', color: 'var(--text-secondary)' }}>{d.scope}</span>
                    </div>
                  ))}
                </div>
              </section>

              {/* 7. Development Roadmap */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="7" title="Development Roadmap" count={report.development_tasks.length} />
                <div style={{ border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', overflow: 'hidden' }}>
                  {report.development_tasks.map((task, idx) => (
                    <div
                      key={task.task_id}
                      style={{
                        padding: '1.1rem 1.25rem',
                        borderBottom: idx < report.development_tasks.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                        background: idx % 2 === 1 ? 'var(--bg-canvas)' : '#FFFFFF',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem', flexWrap: 'wrap' }}>
                          <span className="font-mono" style={{ fontSize: '0.875rem', color: 'var(--accent-teal)', fontWeight: 700 }}>
                            {task.task_id}
                          </span>
                          <span className="badge badge-neutral">{task.phase}</span>
                          {task.priority && (
                            <span className={task.priority === 'High' ? 'badge badge-coral' : 'badge badge-neutral'}>
                              {task.priority}
                            </span>
                          )}
                        </div>
                        {task.dependencies?.length > 0 && (
                          <span className="font-mono" style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
                            Depends on: {task.dependencies.join(', ')}
                          </span>
                        )}
                      </div>
                      <div style={{ fontSize: '1.08rem', fontWeight: 700, marginTop: '0.45rem', color: 'var(--text-primary)' }}>
                        {task.title}
                      </div>
                      {task.description && (
                        <div style={{ fontSize: '0.96rem', color: 'var(--text-secondary)', marginTop: '0.25rem', lineHeight: 1.55 }}>
                          {task.description}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </section>

              {/* 8. Dependencies and Constraints */}
              <section style={{ paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="8" title="Dependencies and Constraints" />
                {report.dependencies_and_constraints.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    No explicit dependencies or constraints recorded.
                  </p>
                ) : (
                  <div style={{ display: 'grid', gap: '0.65rem' }}>
                    {report.dependencies_and_constraints.map((c, i) => (
                      <div key={i} style={{ display: 'flex', alignItems: 'baseline', gap: '0.75rem', fontSize: '1.02rem', flexWrap: 'wrap' }}>
                        <span className={c.type.includes('Pending') ? 'badge badge-coral' : 'badge badge-teal'}>
                          {c.type}
                        </span>
                        <span style={{ color: 'var(--text-primary)' }}>{c.description}</span>
                      </div>
                    ))}
                  </div>
                )}
              </section>

              {/* 9. Unresolved Client Decisions & Advisory AI Recommendations */}
              <section style={{ display: 'grid', gap: '1.75rem' }}>
                <div>
                  <SectionHeading number="9" title="Unresolved Client Decisions" />
                  {(!report.unresolved_decisions.missing_decisions?.length &&
                    !report.unresolved_decisions.unanswered_questions?.length) ? (
                    <p style={{ margin: 0, color: 'var(--accent-teal)', fontWeight: 600 }}>
                      All tracked client decisions have been resolved.
                    </p>
                  ) : (
                    <div style={{ display: 'grid', gap: '0.65rem' }}>
                      {(report.unresolved_decisions.missing_decisions || []).map((m, i) => (
                        <div
                          key={`m-${i}`}
                          style={{
                            display: 'flex',
                            alignItems: 'flex-start',
                            gap: '0.65rem',
                            padding: '0.9rem 1.1rem',
                            borderRadius: 'var(--radius-sm)',
                            background: 'var(--accent-coral-dim)',
                            border: '1px solid var(--accent-coral-border)',
                            fontSize: '1.02rem',
                          }}
                        >
                          <AlertTriangle size={18} color="var(--accent-coral-hover)" style={{ flexShrink: 0, marginTop: '0.2rem' }} />
                          <div>
                            <strong>{m.category}:</strong> {m.description}
                          </div>
                        </div>
                      ))}
                      {(report.unresolved_decisions.unanswered_questions || []).map((q, i) => (
                        <div
                          key={`q-${i}`}
                          style={{
                            padding: '0.9rem 1.1rem',
                            borderRadius: 'var(--radius-sm)',
                            background: 'var(--bg-canvas)',
                            border: '1px solid var(--border-subtle)',
                            fontSize: '1.02rem',
                          }}
                        >
                          <strong>Unanswered:</strong> {q.question || q.statement}
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Separated Advisory AI Recommendations */}
                <div style={{ paddingTop: '1.25rem', borderTop: '1px solid var(--border-subtle)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <h3 style={{ margin: 0, color: 'var(--text-secondary)' }}>
                      Advisory AI Recommendations <span style={{ fontWeight: 500, fontSize: '0.9375rem' }}>(Not Client-Confirmed)</span>
                    </h3>
                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={() => setShowAi((v) => !v)}
                      style={{ padding: '0.4rem 0.85rem', fontSize: '0.9375rem' }}
                    >
                      {showAi ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
                      {showAi ? 'Hide' : 'Show'}
                    </button>
                  </div>
                  <ExpandableSection isOpen={showAi}>
                    <div style={{ display: 'grid', gap: '0.6rem' }}>
                      {report.ai_recommendations.map((rec, i) => (
                        <div
                          key={i}
                          style={{
                            padding: '0.85rem 1.05rem',
                            borderRadius: 'var(--radius-sm)',
                            background: 'var(--bg-canvas)',
                            border: '1px solid var(--border-subtle)',
                            fontSize: '1rem',
                            color: 'var(--text-secondary)',
                          }}
                        >
                          <strong style={{ color: 'var(--text-primary)' }}>{rec.category}:</strong> {rec.recommendation}
                        </div>
                      ))}
                    </div>
                  </ExpandableSection>
                </div>
              </section>
            </div>
          )}
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
