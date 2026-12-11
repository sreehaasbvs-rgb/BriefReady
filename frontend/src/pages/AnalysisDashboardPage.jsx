import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AlertTriangle, ArrowRight, CheckCircle2, HelpCircle } from 'lucide-react';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import {
  PageTransition,
  StaggerContainer,
  StaggerItem,
} from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

export default function AnalysisDashboardPage() {
  const { projectId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadAnalysis = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getProjectAnalysis(projectId);
      setData(res);
    } catch (err) {
      setError(err.message || 'Failed to load project analysis.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadAnalysis();
  }, [loadAnalysis]);

  const requirements = data?.requirements || [];
  const missingInfo = data?.missing_information || [];
  const questions = data?.clarification_questions || [];
  const supportedCount = requirements.filter(
    (r) => r.validation_status === 'Supported'
  ).length;
  const reviewCount = requirements.filter(
    (r) => r.validation_status !== 'Supported'
  ).length;

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              ANALYSIS OVERVIEW
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Initial Project Breakdown
            </h1>
          </div>

          <div className="flex flex-wrap gap-2.5">
            <Button variant="outline" asChild className="bg-card">
              <Link to={`/projects/${projectId}/requirements`}>
                Inspect Requirements
              </Link>
            </Button>
            <Button asChild>
              <Link to={`/projects/${projectId}/questions`}>
                Review Questions
                <ArrowRight className="size-4" />
              </Link>
            </Button>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadAnalysis} />

        {loading ? (
          <div className="grid gap-4">
            <SkeletonBlock lines={3} />
            <SkeletonBlock lines={4} />
          </div>
        ) : data ? (
          <>
            {/* Summary Metrics */}
            <StaggerContainer className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3" delay={0.05}>
              <StaggerItem>
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-muted-foreground">
                        Supported Requirements
                      </span>
                      <CheckCircle2 className="size-4.5 text-primary" />
                    </div>
                    <div className="font-display text-4xl">
                      {supportedCount}
                      <span className="ml-1.5 text-base font-normal text-muted-foreground">
                        / {requirements.length}
                      </span>
                    </div>
                  </CardContent>
                </Card>
              </StaggerItem>

              <StaggerItem>
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-muted-foreground">
                        Missing Details Detected
                      </span>
                      <AlertTriangle className="size-4.5 text-primary" />
                    </div>
                    <div className="font-display text-4xl">{missingInfo.length}</div>
                  </CardContent>
                </Card>
              </StaggerItem>

              <StaggerItem>
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-muted-foreground">
                        Clarification Questions
                      </span>
                      <HelpCircle className="size-4.5 text-primary" />
                    </div>
                    <div className="font-display text-4xl">{questions.length}</div>
                  </CardContent>
                </Card>
              </StaggerItem>
            </StaggerContainer>

            {/* Original Description */}
            <Card className="mt-6 border-border bg-card shadow-xs">
              <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 pb-2">
                <span className="font-mono text-xs tracking-wider text-muted-foreground">
                  ORIGINAL CLIENT BRIEF
                </span>
                {reviewCount > 0 && (
                  <Badge
                    variant="outline"
                    className="rounded-md border-[#F5C7B8] bg-[#FDF1ED] text-[#C85A3B]"
                  >
                    {reviewCount} Needs Review
                  </Badge>
                )}
              </CardHeader>
              <CardContent>
                <p className="text-[0.98rem] leading-relaxed text-foreground">
                  {data.project.original_description}
                </p>
              </CardContent>
            </Card>

            {/* Missing Information Gaps */}
            <section className="mt-8">
              <h2 className="mb-4 text-lg font-semibold">
                Missing Project Information ({missingInfo.length})
              </h2>
              {missingInfo.length === 0 ? (
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="text-sm text-muted-foreground">
                    No major missing project aspects were flagged.
                  </CardContent>
                </Card>
              ) : (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                  {missingInfo.map((item) => (
                    <Card key={item.id} className="border-border bg-card shadow-xs">
                      <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 pb-2">
                        <CardTitle className="text-sm font-semibold">{item.category}</CardTitle>
                        <StatusBadge status="Pending" />
                      </CardHeader>
                      <CardContent className="space-y-2">
                        <p className="text-sm leading-relaxed text-foreground">
                          {item.description}
                        </p>
                        <p className="text-xs leading-relaxed text-muted-foreground">
                          Suggested: “{item.suggested_question}”
                        </p>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </section>
          </>
        ) : null}
      </PageTransition>
    </WorkspaceLayout>
  );
}
