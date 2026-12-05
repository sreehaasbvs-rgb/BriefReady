import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowRight,
  Check,
  Copy,
  ExternalLink,
  Link2,
  Loader2,
  ShieldOff,
} from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

export default function FormGenerationPage() {
  const { projectId } = useParams();
  const [form, setForm] = useState(null);
  const [linkData, setLinkData] = useState(null);
  const [approvedCount, setApprovedCount] = useState(0);

  const [title, setTitle] = useState('Project Clarification Form');
  const [introduction, setIntroduction] = useState(
    'Thank you for sharing your project idea. Please answer the questions below so we can clarify any missing details and prepare an accurate development plan.'
  );
  const [expiresInDays, setExpiresInDays] = useState('');
  const [copied, setCopied] = useState(false);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const loadFormState = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const approved = await api.getApprovedQuestions(projectId);
      setApprovedCount(approved.length);

      try {
        const existingForm = await api.getForm(projectId);
        setForm(existingForm);
        try {
          const existingLink = await api.getShareableLink(projectId);
          setLinkData(existingLink);
        } catch {
          setLinkData(null);
        }
      } catch {
        setForm(null);
      }
    } catch (err) {
      setError(err.message || 'Failed to load form state.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadFormState();
  }, [loadFormState]);

  const handleGenerateForm = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const created = await api.generateForm(projectId, {
        title: title.trim() || null,
        introduction: introduction.trim() || null,
      });
      setForm(created);
      toast.success('Client clarification form generated');
    } catch (err) {
      setError(err.message || 'Failed to generate client form.');
    } finally {
      setBusy(false);
    }
  };

  const handleGenerateLink = async () => {
    setBusy(true);
    setError('');
    try {
      const days = expiresInDays ? Number(expiresInDays) : null;
      const link = await api.generateShareableLink(projectId, days);
      setLinkData(link);
      toast.success('Shareable link created');
    } catch (err) {
      setError(err.message || 'Failed to generate shareable link.');
    } finally {
      setBusy(false);
    }
  };

  const handleDeactivateLink = async () => {
    setBusy(true);
    setError('');
    try {
      await api.deactivateShareableLink(projectId);
      setLinkData((prev) => (prev ? { ...prev, is_link_active: false } : null));
      toast.success('Shareable link deactivated');
    } catch (err) {
      setError(err.message || 'Failed to deactivate link.');
    } finally {
      setBusy(false);
    }
  };

  const clientFormUrl = linkData?.public_token
    ? `${window.location.origin}/client/form/${linkData.public_token}`
    : '';

  const handleCopy = async () => {
    if (!clientFormUrl) return;
    await navigator.clipboard.writeText(clientFormUrl);
    setCopied(true);
    toast.success('Link copied to clipboard');
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              CLIENT FORM & SHAREABLE LINK
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Clarification Form Builder
            </h1>
          </div>

          <Button variant="outline" asChild className="bg-card">
            <Link to={`/projects/${projectId}/responses`}>
              View Client Responses
              <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>

        <ErrorBanner message={error} onRetry={loadFormState} />

        {loading ? (
          <SkeletonBlock lines={5} />
        ) : !form ? (
          <Card className="border-border bg-card shadow-sm">
            <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 space-y-0">
              <CardTitle className="text-lg">Generate Client Form</CardTitle>
              <StatusBadge status={`${approvedCount} Approved Questions Ready`} />
            </CardHeader>
            <CardContent>
              <form onSubmit={handleGenerateForm} className="grid gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="form-title">Form Title</Label>
                  <Input
                    id="form-title"
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    className="bg-white"
                  />
                </div>

                <div className="grid gap-2">
                  <Label htmlFor="form-intro">Client Introduction</Label>
                  <Textarea
                    id="form-intro"
                    rows={3}
                    value={introduction}
                    onChange={(e) => setIntroduction(e.target.value)}
                    className="bg-white"
                  />
                </div>

                <div>
                  <Button type="submit" disabled={busy || approvedCount === 0}>
                    {busy && <Loader2 className="size-4 animate-spin" />}
                    Generate Client Form
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-6">
            {/* Shareable Link Box */}
            <Card className="border-border bg-card shadow-sm">
              <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-3 space-y-0">
                <div>
                  <CardTitle className="text-lg">Shareable Client Link</CardTitle>
                  <CardDescription className="mt-1">
                    Clients can open this URL and submit answers with zero login required.
                  </CardDescription>
                </div>
                {linkData && (
                  <StatusBadge status={linkData.is_link_active ? 'active' : 'inactive'} />
                )}
              </CardHeader>

              <CardContent>
                {linkData && linkData.is_link_active ? (
                  <div className="grid gap-3.5">
                    <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-input bg-background px-3.5 py-2.5">
                      <code className="font-mono text-xs break-all text-foreground sm:text-[0.82rem]">
                        {clientFormUrl}
                      </code>
                      <div className="flex flex-wrap gap-2">
                        <Button type="button" size="sm" onClick={handleCopy}>
                          {copied ? <Check className="size-3.5" /> : <Copy className="size-3.5" />}
                          {copied ? 'Copied' : 'Copy Link'}
                        </Button>
                        <Button type="button" size="sm" variant="outline" asChild className="bg-card">
                          <a href={clientFormUrl} target="_blank" rel="noreferrer">
                            <ExternalLink className="size-3.5" />
                            Open Form
                          </a>
                        </Button>
                      </div>
                    </div>

                    <div>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={handleDeactivateLink}
                        className="text-destructive hover:text-destructive"
                      >
                        <ShieldOff className="size-3.5" />
                        Deactivate Link
                      </Button>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-wrap items-center gap-3">
                    <Input
                      type="number"
                      min={1}
                      max={365}
                      value={expiresInDays}
                      onChange={(e) => setExpiresInDays(e.target.value)}
                      placeholder="Expires in days (optional)"
                      className="w-[220px] bg-white"
                    />
                    <Button type="button" disabled={busy} onClick={handleGenerateLink}>
                      <Link2 className="size-4" />
                      Generate Unique Shareable Link
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Generated Form Preview */}
            <Card className="border-border bg-card shadow-xs">
              <CardHeader className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs tracking-wider text-muted-foreground">
                    FORM #{form.form_id} PREVIEW
                  </span>
                  <StatusBadge status={form.status} />
                </div>
                <CardTitle className="font-display text-2xl">{form.title}</CardTitle>
                <CardDescription className="text-[0.94rem]">
                  {form.introduction}
                </CardDescription>
              </CardHeader>

              <CardContent className="grid gap-3">
                {form.questions.map((q) => (
                  <div
                    key={q.id}
                    className="rounded-md border border-border bg-background p-4"
                  >
                    <div className="mb-1.5 flex items-center justify-between">
                      <span className="font-mono text-xs text-primary">
                        Q{q.display_order}
                      </span>
                      <Badge variant="secondary" className="rounded-md">
                        {q.field_type}
                      </Badge>
                    </div>
                    <div className="text-[0.95rem] font-medium text-foreground">
                      {q.question_text}
                    </div>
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
