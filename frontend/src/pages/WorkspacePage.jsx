import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, FolderOpen, Loader2, Sparkles } from 'lucide-react';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { useProjectSession } from '@/hooks/useProjectSession';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

const SAMPLE_BRIEF =
  'Build an e-commerce store to sell handmade jewelry online. Users must register with email. The platform must maintain 99.9% uptime. Make it modern and nice.';

export default function WorkspacePage() {
  const navigate = useNavigate();
  const { activeProjectId, saveProjectId } = useProjectSession();

  const [description, setDescription] = useState('');
  const [lookupId, setLookupId] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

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
      const result = await api.analyzeProject(description);
      saveProjectId(result.project_id);
      navigate(`/projects/${result.project_id}/analysis`, {
        state: { initialAnalysis: result },
      });
    } catch (err) {
      setError(err.message || 'Failed to analyze project description.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOpenExisting = (e) => {
    e.preventDefault();
    setError('');
    const numericId = Number(lookupId.trim());
    if (!Number.isInteger(numericId) || numericId <= 0) {
      setError('Please enter a valid numeric project ID.');
      return;
    }
    saveProjectId(numericId);
    navigate(`/projects/${numericId}/analysis`);
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mx-auto max-w-[880px]">
          <div className="mb-8">
            <span className="font-mono text-xs tracking-wider text-primary">
              STEP 01 · PROJECT INTAKE
            </span>
            <h1 className="font-display mt-1.5 mb-2 text-3xl sm:text-4xl">
              Describe the client’s project in their own words.
            </h1>
            <p className="text-[0.96rem] leading-relaxed text-muted-foreground">
              Paste an informal email, call notes, or rough brief. BriefReady will extract
              requirements, verify evidence, detect missing decisions, and prepare
              clarification questions.
            </p>
          </div>

          <ErrorBanner message={error} />

          <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[1.35fr_0.75fr]">
            <Card className="border-border bg-card shadow-sm">
              <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 space-y-0">
                <div>
                  <CardTitle className="text-base">Client Project Description</CardTitle>
                  <CardDescription>
                    Raw notes, emails, or chat transcripts work best.
                  </CardDescription>
                </div>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => setDescription(SAMPLE_BRIEF)}
                  className="bg-card"
                >
                  <Sparkles className="size-3.5 text-primary" />
                  Insert Sample Brief
                </Button>
              </CardHeader>

              <CardContent>
                <form onSubmit={handleAnalyze} className="grid gap-4">
                  <div className="grid gap-2">
                    <Label htmlFor="project-description" className="sr-only">
                      Client Project Description
                    </Label>
                    <Textarea
                      id="project-description"
                      rows={9}
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      placeholder="e.g., Build a booking portal for a local yoga studio where members can book classes, pay online, and receive reminders..."
                      className="min-h-[210px] resize-y bg-white text-[0.94rem] leading-relaxed"
                    />
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span className="font-mono text-xs text-muted-foreground">
                      {description.length.toLocaleString()} / 10,000 chars
                    </span>

                    <Button type="submit" disabled={isSubmitting}>
                      {isSubmitting ? (
                        <>
                          <Loader2 className="size-4 animate-spin" />
                          Running Analysis...
                        </>
                      ) : (
                        <>
                          Run Initial Analysis
                          <ArrowRight className="size-4" />
                        </>
                      )}
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>

            {/* Right Column: Recent Workspace + Open by ID */}
            <div className="grid gap-4">
              {activeProjectId && (
                <Card className="border-border bg-card shadow-xs">
                  <CardHeader className="pb-2">
                    <span className="font-mono text-[0.7rem] tracking-wider text-muted-foreground">
                      RECENT WORKSPACE
                    </span>
                    <CardDescription className="pt-1 text-foreground">
                      Resume Project <strong>#{activeProjectId}</strong> where you left off.
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <Button variant="outline" size="sm" asChild className="w-full">
                      <Link to={`/projects/${activeProjectId}/analysis`}>
                        <FolderOpen className="size-4" />
                        Open Project #{activeProjectId}
                      </Link>
                    </Button>
                  </CardContent>
                </Card>
              )}

              <Card className="border-border bg-card shadow-xs">
                <CardHeader className="pb-2">
                  <span className="font-mono text-[0.7rem] tracking-wider text-muted-foreground">
                    OPEN BY PROJECT ID
                  </span>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handleOpenExisting} className="grid gap-2.5">
                    <Input
                      type="number"
                      min={1}
                      value={lookupId}
                      onChange={(e) => setLookupId(e.target.value)}
                      placeholder="Project ID (e.g. 1)"
                      className="bg-white"
                    />
                    <Button type="submit" variant="outline" size="sm" className="w-full">
                      Open Project
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
