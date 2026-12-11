import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, MessageSquare, RefreshCw } from 'lucide-react';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import {
  PageTransition,
  StaggerContainer,
  StaggerItem,
} from '@/components/motion/MotionPrimitives';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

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
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              CLIENT CLARIFICATIONS
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Submitted Client Responses
            </h1>
          </div>

          <div className="flex flex-wrap gap-2.5">
            <Button type="button" variant="outline" onClick={loadResponses} className="bg-card">
              <RefreshCw className="size-4" />
              Refresh
            </Button>
            <Button asChild>
              <Link to={`/projects/${projectId}/reanalysis`}>
                Proceed to Reanalysis
                <ArrowRight className="size-4" />
              </Link>
            </Button>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadResponses} />

        {loading ? (
          <SkeletonBlock lines={4} />
        ) : responses.length === 0 ? (
          <Card className="border-border bg-card py-8 text-center shadow-sm">
            <CardContent className="space-y-3">
              <MessageSquare className="mx-auto size-7 text-muted-foreground" />
              <h2 className="text-lg font-semibold">No client responses submitted yet</h2>
              <p className="mx-auto max-w-[460px] text-sm text-muted-foreground">
                Share the public clarification link with your client, then refresh this
                page once they submit.
              </p>
              <div className="pt-1">
                <Button variant="outline" asChild>
                  <Link to={`/projects/${projectId}/form`}>Go to Shareable Link</Link>
                </Button>
              </div>
            </CardContent>
          </Card>
        ) : (
          <StaggerContainer className="grid gap-4">
            {responses.map((item) => (
              <StaggerItem key={item.id}>
                <Card className="border-border bg-card shadow-xs">
                  <CardContent className="space-y-2.5">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono text-xs text-primary">
                        RESPONSE #{item.id} · {item.field_type}
                      </span>
                      <span className="font-mono text-xs text-muted-foreground">
                        {new Date(item.submitted_at).toLocaleString()}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground">{item.question_text}</p>
                    <div className="rounded-md border border-input bg-background px-3.5 py-2.5 text-sm font-medium text-foreground">
                      {item.answer}
                    </div>
                  </CardContent>
                </Card>
              </StaggerItem>
            ))}
          </StaggerContainer>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
