import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, CheckCircle2, Loader2, RefreshCw, Sparkles } from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

export default function ReanalysisPage() {
  const { projectId } = useParams();
  const [reanalysis, setReanalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  const loadLatest = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getLatestReanalysis(projectId);
      setReanalysis(data);
    } catch {
      setReanalysis(null);
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadLatest();
  }, [loadLatest]);

  const handleRunReanalysis = async () => {
    setRunning(true);
    setError('');
    try {
      const result = await api.runReanalysis(projectId);
      setReanalysis(result);
      toast.success('Post-clarification reanalysis complete');
    } catch (err) {
      setError(err.message || 'Failed to run post-clarification reanalysis.');
    } finally {
      setRunning(false);
    }
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              POST-CLARIFICATION REANALYSIS
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Updated Requirements & Gap Resolution
            </h1>
          </div>

          <div className="flex flex-wrap gap-2.5">
            <Button
              type="button"
              variant="outline"
              disabled={running}
              onClick={handleRunReanalysis}
              className="bg-card"
            >
              {running ? (
                <Loader2 className="size-4 animate-spin" />
              ) : (
                <RefreshCw className="size-4" />
              )}
              {reanalysis ? 'Re-run Reanalysis' : 'Run Post-Clarification Reanalysis'}
            </Button>
            <Button asChild>
              <Link to={`/projects/${projectId}/report`}>
                Generate Final Report
                <ArrowRight className="size-4" />
              </Link>
            </Button>
          </div>
        </div>

        <ErrorBanner message={error} />

        {loading ? (
          <SkeletonBlock lines={5} />
        ) : !reanalysis ? (
          <Card className="border-border bg-card py-8 text-center shadow-sm">
            <CardContent className="space-y-3">
              <h2 className="text-lg font-semibold">
                Ready to reanalyse with client clarifications
              </h2>
              <p className="mx-auto max-w-[520px] text-sm text-muted-foreground">
                Once the client has submitted their clarification answers, run reanalysis to
                update requirement statuses, resolve missing details, and preserve
                historical evidence.
              </p>
              <div className="pt-1">
                <Button type="button" disabled={running} onClick={handleRunReanalysis}>
                  {running ? (
                    <Loader2 className="size-4 animate-spin" />
                  ) : (
                    <Sparkles className="size-4" />
                  )}
                  Run Post-Clarification Reanalysis
                </Button>
              </div>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-7">
            {/* Newly Confirmed by Client */}
            <section>
              <div className="mb-3.5 flex items-center gap-2">
                <CheckCircle2 className="size-4.5 text-primary" />
                <h2 className="text-lg font-semibold">
                  Newly Confirmed by Client ({reanalysis.newly_confirmed_requirements.length})
                </h2>
              </div>
              {reanalysis.newly_confirmed_requirements.length === 0 ? (
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="text-sm text-muted-foreground">
                    No new substantive confirmations were extracted from client responses.
                  </CardContent>
                </Card>
              ) : (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                  {reanalysis.newly_confirmed_requirements.map((item) => (
                    <Card key={item.id} className="border-input bg-card shadow-xs">
                      <CardContent className="space-y-2">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono text-xs text-foreground">
                            {item.id} · {item.category}
                          </span>
                          <StatusBadge status={item.status} />
                        </div>
                        <p className="text-sm font-medium text-foreground">
                          {item.statement}
                        </p>
                        <p className="text-xs text-muted-foreground">
                          Evidence: {item.supporting_evidence}
                        </p>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </section>

            {/* Resolved vs Remaining Missing Information */}
            <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base text-foreground">
                    Resolved Missing Information ({reanalysis.resolved_missing_information.length})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {reanalysis.resolved_missing_information.length === 0 ? (
                    <p className="text-sm text-muted-foreground">None resolved yet.</p>
                  ) : (
                    <ul className="list-disc space-y-1.5 pl-4 text-sm">
                      {reanalysis.resolved_missing_information.map((m) => (
                        <li key={m.id}>
                          <strong>{m.category}:</strong> {m.description}
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>

              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base text-[#C85A3B]">
                    Remaining Missing Information ({reanalysis.remaining_missing_information.length})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {reanalysis.remaining_missing_information.length === 0 ? (
                    <p className="text-sm text-muted-foreground">
                      All tracked gaps addressed.
                    </p>
                  ) : (
                    <ul className="list-disc space-y-1.5 pl-4 text-sm">
                      {reanalysis.remaining_missing_information.map((m) => (
                        <li key={m.id}>
                          <strong>{m.category}:</strong> {m.description}
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>
            </section>

            {/* Updated Requirements */}
            <section>
              <h2 className="mb-3.5 text-lg font-semibold">
                Updated Requirements ({reanalysis.updated_requirements.length})
              </h2>
              <div className="grid gap-3">
                {reanalysis.updated_requirements.map((req) => (
                  <Card key={req.id} className="border-border bg-card shadow-xs">
                    <CardContent className="space-y-1.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <Badge variant="secondary" className="rounded-md">
                          {req.category}
                        </Badge>
                        <StatusBadge status={req.validation_status} />
                      </div>
                      <p className="text-sm font-medium text-foreground">
                        {req.requirement_text}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        Original Evidence: “{req.supporting_evidence}”
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </section>

            {/* AI Recommendations (Strictly Separated) */}
            <Card className="border-[#F5C7B8] bg-[#FDF1ED] shadow-xs">
              <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 space-y-0 pb-2">
                <CardTitle className="text-base text-[#C85A3B]">
                  AI Recommendations (Advisory Only)
                </CardTitle>
                <StatusBadge status="AI Recommendation" />
              </CardHeader>
              <CardContent className="grid gap-2">
                {reanalysis.ai_recommendations.map((rec, idx) => (
                  <div key={idx} className="text-sm text-muted-foreground">
                    • <strong className="text-foreground">{rec.category}:</strong>{' '}
                    {rec.recommendation}
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
