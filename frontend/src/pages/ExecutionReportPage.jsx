import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Download,
  FileText,
  Loader2,
  RefreshCw,
} from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader } from '@/components/ui/card';
import { Checkbox } from '@/components/ui/checkbox';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';
import { cn } from '@/lib/utils';

function normalizeReport(report) {
  if (!report) return null;

  const overview = report.project_overview || {};
  const confirmed = report.confirmed_requirements || {};
  const functional =
    confirmed.functional_requirements || report.functional_requirements || [];
  const nonFunctional = confirmed.non_functional_requirements || [];
  const technologies =
    confirmed.technology_requirements ||
    report.technical_specifications?.client_requested_technologies ||
    report.technical_requirements?.technologies ||
    [];

  const deliverables = report.deliverables || [];
  const developmentPlan = report.development_plan || [];
  const flatTasks = report.development_tasks || [];
  const techSpecs =
    report.technical_specifications || report.technical_requirements || {};
  const unresolved =
    report.remaining_unresolved_information || report.unresolved_decisions || {};
  const aiRecs = report.ai_recommendations || [];
  const checklist =
    report.final_implementation_checklist || report.implementation_checklist || [];

  return {
    overview,
    functional,
    nonFunctional,
    technologies,
    deliverables,
    developmentPlan,
    flatTasks,
    techSpecs,
    unresolved,
    aiRecs,
    checklist,
  };
}

function reportToMarkdown(reportData) {
  const norm = normalizeReport(reportData?.report);
  if (!norm) return '';
  const {
    overview,
    functional,
    nonFunctional,
    deliverables,
    developmentPlan,
    flatTasks,
    aiRecs,
  } = norm;

  const taskLines =
    developmentPlan.length > 0
      ? developmentPlan.flatMap((phase) => [
          `### ${phase.phase}`,
          ...(phase.tasks || []).map(
            (t) => `- [${t.task_id}] ${t.title}`
          ),
        ])
      : flatTasks.map((t) => `- [${t.task_id}] (${t.phase}) ${t.title}`);

  const lines = [
    `# ${overview.project_name || 'BriefReady Project Execution Specification'}`,
    '',
    '## 1. Project Overview',
    overview.project_description || overview.summary || '',
    '',
    '## 2. Confirmed Functional Requirements',
    ...functional.map((x) => `- ${x.statement} *(Evidence: ${x.evidence})*`),
    '',
    '## 3. Non-Functional Requirements',
    ...nonFunctional.map((x) => `- ${x.statement} *(Evidence: ${x.evidence})*`),
    '',
    '## 4. Deliverables',
    ...deliverables.map((d) => `- **${d.deliverable}**: ${d.description || d.scope || ''}`),
    '',
    '## 5. Development Plan',
    ...taskLines,
    '',
    '## 6. AI Recommendations (Advisory Only — Not Client-Confirmed)',
    ...aiRecs.map((a) => `- **${a.category}**: ${a.recommendation}`),
  ];
  return lines.join('\n');
}

export default function ExecutionReportPage() {
  const { projectId } = useParams();
  const [reportData, setReportData] = useState(null);
  const [projectName, setProjectName] = useState('');
  const [checkedItems, setCheckedItems] = useState({});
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
      toast.success(regenerate ? 'Execution report regenerated' : 'Execution report generated');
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
    toast.success('JSON report downloaded');
  };

  const handleCopyMarkdown = async () => {
    if (!reportData) return;
    await navigator.clipboard.writeText(reportToMarkdown(reportData));
    setCopiedMd(true);
    toast.success('Markdown copied to clipboard');
    setTimeout(() => setCopiedMd(false), 2000);
  };

  const norm = normalizeReport(reportData?.report);
  const unansweredQuestions =
    norm?.unresolved?.unanswered_or_unresolved_questions ||
    norm?.unresolved?.unanswered_questions ||
    [];
  const missingDecisions = norm?.unresolved?.missing_decisions || [];
  const unspecifiedDetails = norm?.techSpecs?.unspecified_technical_details || [];
  const integrations = norm?.techSpecs?.integrations_and_data_requirements || [];

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              DEVELOPER SPECIFICATION
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Project Execution Report
            </h1>
          </div>

          {reportData && (
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge status={`v${reportData.version} · ${reportData.report_status}`} />
              <Button type="button" size="sm" variant="outline" onClick={handleCopyMarkdown} className="bg-card">
                {copiedMd ? <Check className="size-3.5" /> : <Copy className="size-3.5" />}
                {copiedMd ? 'Copied Markdown' : 'Copy Markdown'}
              </Button>
              <Button type="button" size="sm" variant="outline" onClick={handleDownloadJson} className="bg-card">
                <Download className="size-3.5" />
                Export JSON
              </Button>
              <Button
                type="button"
                size="sm"
                disabled={generating}
                onClick={() => handleGenerate(true)}
              >
                {generating ? (
                  <Loader2 className="size-3.5 animate-spin" />
                ) : (
                  <RefreshCw className="size-3.5" />
                )}
                Regenerate
              </Button>
            </div>
          )}
        </div>

        <ErrorBanner message={error} />

        {loading ? (
          <SkeletonBlock lines={6} />
        ) : !norm ? (
          <Card className="max-w-[640px] border-border bg-card shadow-sm">
            <CardContent className="space-y-4">
              <FileText className="size-7 text-primary" />
              <div className="space-y-1.5">
                <h2 className="text-lg font-semibold">
                  Generate Developer Execution Specification
                </h2>
                <p className="text-sm leading-relaxed text-muted-foreground">
                  Compile confirmed features, functional requirements, technical
                  constraints, and ordered development tasks into a concise build plan.
                </p>
              </div>
              <div className="flex flex-wrap gap-3">
                <Input
                  type="text"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder="Project name (optional)"
                  className="min-w-[220px] flex-1 bg-white"
                />
                <Button
                  type="button"
                  disabled={generating}
                  onClick={() => handleGenerate(false)}
                >
                  {generating && <Loader2 className="size-4 animate-spin" />}
                  Generate Execution Report
                </Button>
              </div>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-5">
            {/* 1. Project Overview */}
            <Card className="border-border bg-card shadow-xs">
              <CardHeader className="pb-2">
                <span className="font-mono text-xs tracking-wider text-primary">
                  01 · PROJECT OVERVIEW
                </span>
                {norm.overview.project_name && (
                  <h2 className="font-display pt-1 text-2xl">
                    {norm.overview.project_name}
                  </h2>
                )}
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-sm leading-relaxed text-muted-foreground">
                  {norm.overview.project_description || norm.overview.summary}
                </p>
                {Array.isArray(norm.overview.project_objectives) &&
                  norm.overview.project_objectives.length > 0 && (
                    <div className="space-y-1.5 pt-1">
                      <span className="font-mono text-[0.7rem] tracking-wider text-muted-foreground">
                        KEY OBJECTIVES
                      </span>
                      <ul className="list-disc space-y-1 pl-4 text-sm text-foreground">
                        {norm.overview.project_objectives.map((obj, idx) => (
                          <li key={idx}>{obj}</li>
                        ))}
                      </ul>
                    </div>
                  )}
              </CardContent>
            </Card>

            {/* 2. Confirmed Requirements (Functional & Non-Functional) */}
            <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-xs tracking-wider text-foreground">
                    02 · FUNCTIONAL REQUIREMENTS ({norm.functional.length})
                  </span>
                </CardHeader>
                <CardContent className="grid gap-2.5">
                  {norm.functional.length === 0 ? (
                    <p className="text-sm text-muted-foreground">
                      No functional requirements recorded.
                    </p>
                  ) : (
                    norm.functional.map((r, i) => (
                      <div
                        key={i}
                        className="rounded-md border border-border bg-background p-3"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-medium text-foreground">
                            {r.statement}
                          </span>
                          {r.status && <StatusBadge status={r.status} />}
                        </div>
                        {r.evidence && (
                          <p className="mt-1 text-xs text-muted-foreground">
                            Evidence: {r.evidence}
                          </p>
                        )}
                      </div>
                    ))
                  )}
                </CardContent>
              </Card>

              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-xs tracking-wider text-foreground">
                    03 · NON-FUNCTIONAL REQUIREMENTS ({norm.nonFunctional.length})
                  </span>
                </CardHeader>
                <CardContent className="grid gap-2.5">
                  {norm.nonFunctional.length === 0 ? (
                    <p className="text-sm text-muted-foreground">
                      No explicit non-functional constraints specified.
                    </p>
                  ) : (
                    norm.nonFunctional.map((r, i) => (
                      <div
                        key={i}
                        className="rounded-md border border-border bg-background p-3"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-medium text-foreground">
                            {r.statement}
                          </span>
                          {r.status && <StatusBadge status={r.status} />}
                        </div>
                        {r.evidence && (
                          <p className="mt-1 text-xs text-muted-foreground">
                            Evidence: {r.evidence}
                          </p>
                        )}
                      </div>
                    ))
                  )}
                </CardContent>
              </Card>
            </section>

            {/* 4 & 5. Deliverables & Technical Specifications */}
            <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-xs tracking-wider text-primary">
                    04 · DELIVERABLES ({norm.deliverables.length})
                  </span>
                </CardHeader>
                <CardContent className="grid gap-3">
                  {norm.deliverables.map((d, i) => (
                    <div key={i} className="space-y-0.5">
                      <div className="text-sm font-semibold text-foreground">
                        {d.deliverable}
                      </div>
                      <p className="text-xs text-muted-foreground">
                        {d.description || d.scope}
                      </p>
                    </div>
                  ))}
                </CardContent>
              </Card>

              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-xs tracking-wider text-primary">
                    05 · TECHNICAL SPECIFICATIONS
                  </span>
                </CardHeader>
                <CardContent className="grid gap-2.5 text-sm">
                  <div>
                    <strong>Confirmed Technologies:</strong>{' '}
                    <span className="text-muted-foreground">
                      {norm.technologies.length === 0
                        ? 'Unspecified'
                        : norm.technologies.map((t) => t.technology).join(', ')}
                    </span>
                  </div>
                  <div>
                    <strong>Integration & Data Specs:</strong>{' '}
                    <span className="text-muted-foreground">{integrations.length}</span>
                  </div>
                  <div>
                    <strong>Unspecified Details:</strong>{' '}
                    <span className="text-muted-foreground">
                      {unspecifiedDetails.length === 0
                        ? 'None'
                        : unspecifiedDetails.map((u) => u.category).join(', ')}
                    </span>
                  </div>
                </CardContent>
              </Card>
            </section>

            {/* 6. Development Plan */}
            <Card className="border-border bg-card shadow-xs">
              <CardHeader className="pb-2">
                <span className="font-mono text-xs tracking-wider text-primary">
                  06 · DEVELOPMENT PLAN
                </span>
              </CardHeader>
              <CardContent className="grid gap-4">
                {norm.developmentPlan.length > 0 ? (
                  norm.developmentPlan.map((phaseGroup, pIdx) => (
                    <div key={pIdx} className="space-y-2">
                      <h3 className="text-sm font-semibold text-foreground">
                        {phaseGroup.phase}
                      </h3>
                      <div className="grid gap-2">
                        {(phaseGroup.tasks || []).map((task) => (
                          <div
                            key={task.task_id}
                            className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border bg-background px-3.5 py-2.5 text-sm"
                          >
                            <span>
                              <code className="font-mono font-semibold text-primary">
                                {task.task_id}
                              </code>{' '}
                              {task.title}
                            </span>
                            {Array.isArray(task.dependencies) &&
                              task.dependencies.length > 0 && (
                                <span className="font-mono text-xs text-muted-foreground">
                                  deps: {task.dependencies.join(', ')}
                                </span>
                              )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="grid gap-2">
                    {norm.flatTasks.map((task) => (
                      <div
                        key={task.task_id}
                        className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border bg-background px-3.5 py-2.5 text-sm"
                      >
                        <span className="flex flex-wrap items-center gap-2">
                          <code className="font-mono font-semibold text-primary">
                            {task.task_id}
                          </code>
                          <Badge variant="secondary" className="rounded-md">
                            {task.phase}
                          </Badge>
                          <span>{task.title}</span>
                        </span>
                        {Array.isArray(task.dependencies) &&
                          task.dependencies.length > 0 && (
                            <span className="font-mono text-xs text-muted-foreground">
                              deps: {task.dependencies.join(', ')}
                            </span>
                          )}
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* 7 & 8. Unresolved Information & Optional AI Recommendations */}
            <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-xs tracking-wider text-[#C85A3B]">
                    07 · REMAINING UNRESOLVED INFORMATION
                  </span>
                </CardHeader>
                <CardContent className="space-y-3 text-sm text-muted-foreground">
                  <p>
                    Unanswered Questions: <strong className="text-foreground">{unansweredQuestions.length}</strong>
                    {' · '}
                    Missing Decisions: <strong className="text-foreground">{missingDecisions.length}</strong>
                  </p>
                  {missingDecisions.length > 0 && (
                    <ul className="list-disc space-y-1 pl-4 text-xs">
                      {missingDecisions.map((m, i) => (
                        <li key={m.id || i}>
                          <strong className="text-foreground">{m.category}:</strong>{' '}
                          {m.description}
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>

              <Card className="border-[#F5C7B8] bg-[#FDF1ED] shadow-xs">
                <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 pb-2">
                  <span className="font-mono text-xs tracking-wider text-[#C85A3B]">
                    08 · AI RECOMMENDATIONS (ADVISORY)
                  </span>
                  <Button
                    type="button"
                    size="xs"
                    variant="outline"
                    onClick={() => setShowAi((v) => !v)}
                    className="border-[#F5C7B8] bg-white"
                  >
                    {showAi ? (
                      <ChevronUp className="size-3.5" />
                    ) : (
                      <ChevronDown className="size-3.5" />
                    )}
                    {showAi ? 'Hide' : 'Show'}
                  </Button>
                </CardHeader>
                {showAi && (
                  <CardContent className="grid gap-2 text-sm text-muted-foreground">
                    <StatusBadge status="AI Recommendation" />
                    {norm.aiRecs.map((rec, i) => (
                      <div key={i}>
                        • <strong className="text-foreground">{rec.category}:</strong>{' '}
                        {rec.recommendation}
                      </div>
                    ))}
                  </CardContent>
                )}
              </Card>
            </section>

            {/* Implementation Checklist */}
            <Card className="border-border bg-card shadow-xs">
              <CardHeader className="pb-2">
                <span className="font-mono text-xs tracking-wider text-primary">
                  IMPLEMENTATION CHECKLIST
                </span>
              </CardHeader>
              <CardContent className="grid gap-2.5">
                {norm.checklist.map((item, idx) => {
                  const isChecked = checkedItems[idx] ?? item.completed;
                  return (
                    <Label
                      key={idx}
                      className={cn(
                        'flex cursor-pointer items-center gap-2.5 text-sm font-normal',
                        isChecked ? 'text-muted-foreground line-through' : 'text-foreground'
                      )}
                    >
                      <Checkbox
                        checked={isChecked}
                        onCheckedChange={() =>
                          setCheckedItems((prev) => ({ ...prev, [idx]: !isChecked }))
                        }
                      />
                      <span>{item.item}</span>
                    </Label>
                  );
                })}
              </CardContent>
            </Card>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
