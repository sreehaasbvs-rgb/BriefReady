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
import { useLanguage } from '../context/LanguageContext';
import { SUPPORTED_LANGUAGES, getLanguageMeta } from '../i18n/languages';
import { translate } from '../i18n/translations';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

function reportToMarkdown(reportData, t = (_k) => _k) {
  const r = reportData.report;
  const tech = r.technical_requirements || {};
  const perf = tech.performance_and_reliability || tech.non_functional_requirements || [];
  const sec = tech.security_requirements || [];
  const infra = tech.infrastructure_and_deployment || [];
  const integ = tech.integrations_and_data || [];

  const lines = [
    `# ${r.project_overview.project_name || t('report.title')}`,
    '',
    `## 1. ${t('report.s1')}`,
    r.project_overview.summary,
    '',
    `## 2. ${t('report.s2')}`,
    ...(r.functional_requirements.length
      ? r.functional_requirements.map((x) => `- ${x.statement}`)
      : [`- ${t('report.noneSpecified')}`]),
    '',
    `## 3. ${t('report.s3')}`,
    ...(r.ui_and_design_requirements.length
      ? r.ui_and_design_requirements.map((u) => `- ${u.requirement}`)
      : [`- ${t('report.noneSpecified')}`]),
    '',
    `## 4. ${t('report.s4')}`,
    `### ${t('report.confirmedTech')}`,
    ...(tech.technologies?.length
      ? tech.technologies.map((item) => `- ${item.technology}`)
      : [`- ${t('report.noneSpecified')}`]),
    `### ${t('report.integrations')}`,
    ...(integ.length
      ? integ.map((i) => `- ${i.statement}`)
      : [`- ${t('report.noneSpecified')}`]),
    `### ${t('report.performance')}`,
    ...(perf.length ? perf.map((p) => `- ${p.statement}`) : [`- ${t('report.noneSpecified')}`]),
    `### ${t('report.security')}`,
    ...(sec.length ? sec.map((s) => `- ${s.statement}`) : [`- ${t('report.noneSpecified')}`]),
    `### ${t('report.infrastructure')}`,
    ...(infra.length ? infra.map((inf) => `- ${inf.statement}`) : [`- ${t('report.noneSpecified')}`]),
    '',
    `## 5. ${t('report.s5')}`,
    ...r.deliverables.map((d) => `- **${d.deliverable}**: ${d.scope}`),
    '',
    `## 6. ${t('report.s6')}`,
    ...r.development_tasks.map(
      (task) => `- [${task.task_id}]${task.is_impacted ? ` [${t('impact.taskBadge')}]` : ''} (${task.phase}${task.priority ? ` · ${task.priority}` : ''}) **${task.title}** — ${task.description}${task.impact_reason ? ` (${task.impact_reason})` : ''}`
    ),
    '',
    `## 7. ${t('report.s7')}`,
    ...(r.unresolved_decisions.missing_decisions || []).map(
      (m) => `- **${m.category}**: ${m.description}`
    ),
    ...(r.unresolved_decisions.unanswered_questions || []).map(
      (q) => `- ${q.question || q.statement}`
    ),
  ];
  return lines.join('\n');
}

function SectionHeading({ number, title, count, tr }) {
  return (
    <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: '1rem', marginBottom: '1.1rem', flexWrap: 'wrap' }}>
      <h2 style={{ margin: 0, display: 'flex', alignItems: 'baseline', gap: '0.65rem' }}>
        <span style={{ color: 'var(--accent-teal)', fontWeight: 800 }}>{number}.</span>
        <span>{title}</span>
      </h2>
      {typeof count === 'number' && (
        <span className="font-mono" style={{ fontSize: 'var(--text-meta)', color: 'var(--text-muted)', fontWeight: 600 }}>
          {count} {tr(count === 1 ? 'report.item' : 'report.items')}
        </span>
      )}
    </div>
  );
}

export default function ExecutionReportPage() {
  const { projectId } = useParams();
  const { language, t } = useLanguage();
  const [reportData, setReportData] = useState(null);
  const [projectName, setProjectName] = useState('');
  const [outputLanguage, setOutputLanguage] = useState(language || 'en');
  const [showAi, setShowAi] = useState(false);
  const [copiedMd, setCopiedMd] = useState(false);

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [switchingLang, setSwitchingLang] = useState(false);
  const [error, setError] = useState('');

  const loadReport = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const existing = await api.getReport(projectId);
      setReportData(existing);
      if (existing?.output_language) {
        setOutputLanguage(existing.output_language);
      }
    } catch {
      setReportData(null);
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadReport();
  }, [loadReport]);

  const handleOutputLanguageChange = async (nextLang) => {
    setOutputLanguage(nextLang);
    if (!reportData) return;
    setSwitchingLang(true);
    setError('');
    try {
      const localized = await api.getReport(projectId, nextLang);
      setReportData(localized);
      if (localized?.output_language) {
        setOutputLanguage(localized.output_language);
      }
    } catch (err) {
      setError(err.message || 'Failed to localize execution report.');
    } finally {
      setSwitchingLang(false);
    }
  };

  const handleGenerate = async (regenerate = false) => {
    setGenerating(true);
    setError('');
    try {
      const res = await api.generateReport(projectId, {
        project_name: projectName.trim() || null,
        regenerate,
        output_language: outputLanguage,
      });
      setReportData(res);
      if (res?.output_language) {
        setOutputLanguage(res.output_language);
      }
    } catch (err) {
      setError(err.message || 'Failed to generate execution report.');
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadJson = async () => {
    if (!reportData) return;
    let payload = reportData;
    if (payload.output_language !== outputLanguage) {
      try {
        payload = await api.getReport(projectId, outputLanguage);
        setReportData(payload);
      } catch (err) {
        setError(err.message || 'Failed to export execution report.');
        return;
      }
    }
    const blob = new Blob([JSON.stringify(payload, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `briefready-project-${projectId}-report-v${payload.version}-${payload.output_language || outputLanguage}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const reportLang = reportData?.output_language || outputLanguage || language || 'en';
  const tr = (key) => translate(reportLang, key);

  const handleCopyMarkdown = async () => {
    if (!reportData) return;
    await navigator.clipboard.writeText(reportToMarkdown(reportData, tr));
    setCopiedMd(true);
    setTimeout(() => setCopiedMd(false), 2000);
  };

  const report = reportData?.report;
  const impactTracking = reportData?.impact_tracking;
  const impactedTasks = impactTracking?.impacted_tasks || reportData?.impacted_tasks || [];
  const impactedById = Object.fromEntries(impactedTasks.map((item) => [item.task_id, item]));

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
              <span className="eyebrow-label" style={{ marginBottom: '0.35rem' }}>
                {t('report.eyebrow')}
              </span>
              <h1 style={{ margin: 0 }}>
                {t('report.title')}
              </h1>
            </div>

            {reportData && (
              <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap', alignItems: 'center' }}>
                <span className="badge badge-teal font-mono">
                  v{reportData.version} · {reportData.report_status}
                </span>
                <label
                  htmlFor="report-output-language"
                  style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
                >
                  <span>{t('report.outputLanguage')}: {getLanguageMeta(outputLanguage).nativeName}</span>
                </label>
                <select
                  id="report-output-language"
                  aria-label={t('report.outputLanguage')}
                  value={outputLanguage}
                  disabled={switchingLang || generating}
                  onChange={(e) => handleOutputLanguageChange(e.target.value)}
                  className="input-field"
                  style={{ width: 'auto', padding: '0.42rem 0.7rem', fontSize: '0.84rem', borderColor: 'var(--accent-teal-border)' }}
                >
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName} ({l.englishName})
                    </option>
                  ))}
                </select>
                {switchingLang && (
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.82rem', color: 'var(--accent-teal)', fontWeight: 600 }}>
                    <Loader2 size={14} className="spin" />
                    {t('common.loading')}
                  </span>
                )}
                <button type="button" className="btn-secondary" onClick={handleCopyMarkdown}>
                  {copiedMd ? <Check size={16} /> : <Copy size={16} />}
                  {copiedMd ? t('report.copiedMd') : t('report.copyMd')}
                </button>
                <button type="button" className="btn-secondary" onClick={handleDownloadJson}>
                  <Download size={16} />
                  {t('report.exportJson')}
                </button>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={generating}
                  onClick={() => handleGenerate(true)}
                >
                  {generating ? <Loader2 size={16} /> : <RefreshCw size={16} />}
                  {t('report.regenerate')}
                </button>
              </div>
            )}
          </div>

          <ErrorBanner message={error} />

          {loading || switchingLang ? (
            <SkeletonBlock lines={6} />
          ) : !report ? (
            <div className="editorial-sheet" style={{ padding: '2.25rem', maxWidth: '680px' }}>
              <FileText size={28} color="var(--accent-teal)" style={{ marginBottom: '0.85rem' }} />
              <h2 style={{ margin: '0 0 0.5rem' }}>
                {t('report.emptyTitle')}
              </h2>
              <p style={{ margin: '0 0 1.4rem', color: 'var(--text-secondary)', fontSize: '1.0625rem', lineHeight: 1.65 }}>
                {t('report.emptyDesc')}
              </p>
              <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
                <input
                  type="text"
                  className="input-field"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder={t('workspace.projectName')}
                  style={{ flex: 1, minWidth: '220px', fontSize: '1rem' }}
                />
                <select
                  id="report-initial-output-language"
                  aria-label={t('report.outputLanguage')}
                  value={outputLanguage}
                  disabled={generating}
                  onChange={(e) => handleOutputLanguageChange(e.target.value)}
                  className="input-field"
                  style={{ width: 'auto', padding: '0.58rem 0.8rem', fontSize: '0.9rem', borderColor: 'var(--accent-teal-border)' }}
                >
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName} ({l.englishName})
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={generating}
                  onClick={() => handleGenerate(false)}
                >
                  {generating ? <Loader2 size={16} /> : null}
                  {t('report.generate')}
                </button>
              </div>
            </div>
          ) : (
            /* Concise Developer Specification Document */
            <div
              className="editorial-sheet"
              style={{
                padding: 'clamp(1.15rem, 3vw, 2.5rem)',
                display: 'grid',
                gap: '1.75rem',
                overflowWrap: 'anywhere',
              }}
            >
              {/* 1. Project Overview */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="1" title={tr('report.s1')} tr={tr} />
                {report.project_overview.project_name && (
                  <h3 style={{ margin: '0 0 0.5rem', color: 'var(--text-primary)' }}>
                    {report.project_overview.project_name}
                  </h3>
                )}
                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '1.05rem', lineHeight: 1.65, maxWidth: '72ch' }}>
                  {report.project_overview.summary}
                </p>
              </section>

              {/* 2. Core Functional Requirements */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="2" title={tr('report.s2')} count={report.functional_requirements.length} tr={tr} />
                {report.functional_requirements.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    {tr('report.noneSpecified')}
                  </p>
                ) : (
                  <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.55rem', fontSize: '1.02rem', lineHeight: 1.55 }}>
                    {report.functional_requirements.map((r, i) => (
                      <li key={i} style={{ color: 'var(--text-primary)' }}>
                        <span style={{ fontWeight: 500 }}>{r.statement}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </section>

              {/* 3. UI/UX Requirements */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="3" title={tr('report.s3')} count={report.ui_and_design_requirements.length} tr={tr} />
                {report.ui_and_design_requirements.length === 0 ? (
                  <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                    {tr('report.noneSpecified')}
                  </p>
                ) : (
                  <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.5rem', fontSize: '1.02rem', lineHeight: 1.55 }}>
                    {report.ui_and_design_requirements.map((u, i) => (
                      <li key={i} style={{ color: 'var(--text-primary)' }}>
                        {u.requirement}
                      </li>
                    ))}
                  </ul>
                )}
              </section>

              {/* 4. Technical & Non-Functional Requirements */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="4" title={tr('report.s4')} tr={tr} />
                <div style={{ display: 'grid', gap: '1rem', fontSize: '1rem' }}>
                  <div>
                    <h3 style={{ margin: '0 0 0.4rem', fontSize: '0.98rem' }}>{tr('report.confirmedTech')}</h3>
                    {report.technical_requirements.technologies.length === 0 ? (
                      <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{tr('report.noneSpecified')}</p>
                    ) : (
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-primary)', display: 'grid', gap: '0.3rem' }}>
                        {report.technical_requirements.technologies.map((techItem, i) => (
                          <li key={i}>{techItem.technology}</li>
                        ))}
                      </ul>
                    )}
                  </div>

                  {report.technical_requirements.integrations_and_data?.length > 0 && (
                    <div>
                      <h3 style={{ margin: '0 0 0.4rem', fontSize: '0.98rem' }}>{tr('report.integrations')}</h3>
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-primary)', display: 'grid', gap: '0.3rem' }}>
                        {report.technical_requirements.integrations_and_data.map((item, i) => (
                          <li key={i}>{item.statement}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {(report.technical_requirements.performance_and_reliability?.length > 0 ||
                    (!report.technical_requirements.performance_and_reliability &&
                      report.technical_requirements.non_functional_requirements?.length > 0)) && (
                    <div>
                      <h3 style={{ margin: '0 0 0.4rem', fontSize: '0.98rem' }}>{tr('report.performance')}</h3>
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-primary)', display: 'grid', gap: '0.3rem' }}>
                        {(
                          report.technical_requirements.performance_and_reliability ||
                          report.technical_requirements.non_functional_requirements
                        ).map((n, i) => (
                          <li key={i}>{n.statement}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {report.technical_requirements.security_requirements?.length > 0 && (
                    <div>
                      <h3 style={{ margin: '0 0 0.4rem', fontSize: '0.98rem' }}>{tr('report.security')}</h3>
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-primary)', display: 'grid', gap: '0.3rem' }}>
                        {report.technical_requirements.security_requirements.map((s, i) => (
                          <li key={i}>{s.statement}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {report.technical_requirements.infrastructure_and_deployment?.length > 0 && (
                    <div>
                      <h3 style={{ margin: '0 0 0.4rem', fontSize: '0.98rem' }}>{tr('report.infrastructure')}</h3>
                      <ul style={{ margin: 0, paddingLeft: '1.35rem', color: 'var(--text-primary)', display: 'grid', gap: '0.3rem' }}>
                        {report.technical_requirements.infrastructure_and_deployment.map((inf, i) => (
                          <li key={i}>{inf.statement}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </section>

              {/* 5. Deliverables */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="5" title={tr('report.s5')} count={report.deliverables.length} tr={tr} />
                <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.45rem', fontSize: '1.02rem' }}>
                  {report.deliverables.map((d, i) => (
                    <li key={i} style={{ color: 'var(--text-primary)' }}>
                      <strong>{d.deliverable}:</strong>{' '}
                      <span style={{ color: 'var(--text-secondary)' }}>{d.scope}</span>
                    </li>
                  ))}
                </ul>
              </section>

              {/* 6. Development Roadmap */}
              <section style={{ paddingBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
                <SectionHeading number="6" title={tr('report.s6')} count={report.development_tasks.length} tr={tr} />
                {impactTracking?.has_post_approval_changes && (
                  <div
                    style={{
                      padding: '0.85rem 1.05rem',
                      marginBottom: '0.9rem',
                      borderRadius: 'var(--radius-sm)',
                      border: '1.5px solid var(--accent-coral)',
                      background: 'rgba(224, 93, 68, 0.05)',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '0.6rem',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', color: 'var(--accent-coral)', fontWeight: 700, fontSize: '0.92rem' }}>
                      <AlertTriangle size={16} />
                      <span>
                        {tr('impact.changesDetected')} ({impactTracking.total_changes})
                      </span>
                    </div>
                    <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                      {impactedTasks.map((it) => (
                        <span key={it.task_id} className="badge badge-coral font-mono" style={{ fontSize: '0.75rem' }}>
                          {it.task_id}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                <div style={{ display: 'grid', gap: '0.85rem' }}>
                  {report.development_tasks.map((task) => {
                    const fallbackImpact = impactedById[task.task_id];
                    const isImpacted = Boolean(task.is_impacted || fallbackImpact);
                    const impactReason = task.impact_reason || fallbackImpact?.reason;
                    const impactChanges = task.impact_changes?.length
                      ? task.impact_changes
                      : fallbackImpact?.changes || [];

                    return (
                      <div
                        key={task.task_id}
                        style={{
                          padding: '0.95rem 1.15rem',
                          borderRadius: 'var(--radius-sm)',
                          border: isImpacted
                            ? '1.5px solid var(--accent-coral)'
                            : '1px solid var(--border-subtle)',
                          background: isImpacted
                            ? 'rgba(224, 93, 68, 0.04)'
                            : 'var(--bg-canvas)',
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                            <span className="font-mono" style={{ fontSize: '0.85rem', color: isImpacted ? 'var(--accent-coral)' : 'var(--accent-teal)', fontWeight: 700 }}>
                              {task.task_id}
                            </span>
                            <strong style={{ fontSize: '1.02rem', color: 'var(--text-primary)' }}>{task.title}</strong>
                            {task.priority && (
                              <span className={task.priority === 'High' || task.priority === tr('priority.High') ? 'badge badge-coral' : 'badge badge-neutral'}>
                                {tr(`priority.${task.priority}`) === `priority.${task.priority}` ? task.priority : tr(`priority.${task.priority}`)}
                              </span>
                            )}
                            {isImpacted && (
                              <span className="badge badge-coral" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                                <AlertTriangle size={12} />
                                {tr('impact.taskBadge')}
                              </span>
                            )}
                          </div>
                          {task.dependencies?.length > 0 && (
                            <span className="font-mono" style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                              {tr('report.dependsOn')}: {task.dependencies.join(', ')}
                            </span>
                          )}
                        </div>
                        {task.description && (
                          <div style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', marginTop: '0.35rem', lineHeight: 1.5 }}>
                            {task.description}
                          </div>
                        )}
                        {isImpacted && (impactChanges.length > 0 || impactReason) && (
                          <div
                            style={{
                              marginTop: '0.55rem',
                              padding: '0.55rem 0.8rem',
                              borderRadius: 'var(--radius-sm)',
                              background: '#FFFFFF',
                              border: '1px solid rgba(224, 93, 68, 0.28)',
                              fontSize: '0.85rem',
                              color: 'var(--text-primary)',
                              display: 'grid',
                              gap: '0.25rem',
                            }}
                          >
                            {impactChanges.length > 0 ? (
                              impactChanges.map((chg, ci) => (
                                <div key={ci}>• {chg.summary}</div>
                              ))
                            ) : (
                              <div>• {impactReason}</div>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </section>

              {/* 7. Pending Client Decisions & Constraints */}
              <section style={{ display: 'grid', gap: '1.25rem' }}>
                <div>
                  <SectionHeading number="7" title={tr('report.s7')} tr={tr} />
                  {(!report.unresolved_decisions.missing_decisions?.length &&
                    !report.unresolved_decisions.unanswered_questions?.length) ? (
                    <p style={{ margin: 0, color: 'var(--accent-teal)', fontWeight: 600 }}>
                      {tr('report.noPending')}
                    </p>
                  ) : (
                    <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.45rem', fontSize: '1.02rem' }}>
                      {(report.unresolved_decisions.missing_decisions || []).map((m, i) => (
                        <li key={`m-${i}`} style={{ color: 'var(--text-primary)' }}>
                          <strong>{tr(`category.${m.category}`) === `category.${m.category}` ? m.category : tr(`category.${m.category}`)}:</strong> {m.description}
                        </li>
                      ))}
                      {(report.unresolved_decisions.unanswered_questions || []).map((q, i) => (
                        <li key={`q-${i}`} style={{ color: 'var(--text-primary)' }}>
                          {q.question || q.statement}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                {report.dependencies_and_constraints?.length > 0 && (
                  <div style={{ paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
                    <h3 style={{ margin: '0 0 0.5rem', fontSize: '0.98rem' }}>{tr('report.constraints')}</h3>
                    <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.35rem', color: 'var(--text-secondary)' }}>
                      {report.dependencies_and_constraints.map((c, i) => (
                        <li key={i}>{c.description}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Collapsed-by-default Advisory AI Recommendations */}
                <div style={{ paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <h3 style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
                      {tr('report.advisory')} <span style={{ fontWeight: 500 }}>({tr('reanalysis.notConfirmed')})</span>
                    </h3>
                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={() => setShowAi((v) => !v)}
                      style={{ padding: '0.35rem 0.75rem', fontSize: '0.88rem' }}
                    >
                      {showAi ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
                      {showAi ? tr('report.hide') : tr('report.show')}
                    </button>
                  </div>
                  <ExpandableSection isOpen={showAi}>
                    <ul style={{ margin: 0, paddingLeft: '1.35rem', display: 'grid', gap: '0.35rem', color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
                      {report.ai_recommendations.map((rec, i) => (
                        <li key={i}>
                          <strong style={{ color: 'var(--text-primary)' }}>{tr(`category.${rec.category}`) === `category.${rec.category}` ? rec.category : tr(`category.${rec.category}`)}:</strong> {rec.recommendation}
                        </li>
                      ))}
                    </ul>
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
