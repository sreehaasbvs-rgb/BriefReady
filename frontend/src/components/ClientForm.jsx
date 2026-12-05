import { useState } from 'react';
import { ArrowLeft, CheckCircle2, Send, ShieldCheck } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { Textarea } from '@/components/ui/textarea';
import { cn } from '@/lib/utils';

export function ClientForm({
  projectTitle,
  clientName,
  questions,
  onSubmitAnswers,
  onBackToWorkspace,
}) {
  const [drafts, setDrafts] = useState(() => {
    const initial = {};
    for (const q of questions) {
      initial[q.id] = q.answer || '';
    }
    return initial;
  });
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState('');

  const answeredCount = questions.filter((q) => (drafts[q.id] || '').trim().length > 0).length;
  const pct = questions.length ? Math.round((answeredCount / questions.length) * 100) : 100;

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');
    if (answeredCount < questions.length) {
      setError('Please answer all clarification questions before submitting.');
      return;
    }
    onSubmitAnswers(drafts);
    setSubmitted(true);
  };

  return (
    <div className="min-h-screen bg-zinc-50 px-4 py-10 text-zinc-950">
      <div className="mx-auto max-w-2xl">
        {/* Minimal Light-Mode Header */}
        <div className="mb-6 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="flex size-7 items-center justify-center rounded-md bg-zinc-950 text-white">
              <ShieldCheck className="size-4 text-emerald-400" />
            </span>
            <span className="text-sm font-semibold tracking-tight text-zinc-950">
              BriefReady
            </span>
            <Badge
              variant="outline"
              className="border-zinc-300 bg-white font-mono text-[10px] text-zinc-600"
            >
              CLIENT CLARIFICATION
            </Badge>
          </div>

          {onBackToWorkspace && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={onBackToWorkspace}
              className="border-zinc-300 bg-white text-zinc-800 hover:bg-zinc-100"
            >
              <ArrowLeft className="size-3.5" />
              Back to Agency View
            </Button>
          )}
        </div>

        <Card className="border-zinc-200 bg-white text-zinc-950 shadow-none">
          <CardHeader className="border-b border-zinc-100 pb-5">
            <div className="font-mono text-[11px] uppercase tracking-wider text-zinc-500">
              {clientName}
            </div>
            <CardTitle className="text-xl font-bold tracking-tight text-zinc-950">
              {projectTitle}
            </CardTitle>
            <CardDescription className="text-sm text-zinc-600">
              Please confirm these {questions.length} quick decisions so your team can
              lock scope and start building. No account required.
            </CardDescription>

            <div className="space-y-1.5 pt-2">
              <div className="flex items-center justify-between font-mono text-[11px] text-zinc-500">
                <span>Completion</span>
                <span>
                  {answeredCount} / {questions.length} ({pct}%)
                </span>
              </div>
              <Progress
                value={pct}
                className="h-1.5 bg-zinc-100 [&_[data-slot=progress-indicator]]:bg-zinc-950"
              />
            </div>
          </CardHeader>

          <CardContent className="pt-6">
            {submitted ? (
              <div className="space-y-4 py-6 text-center">
                <CheckCircle2 className="mx-auto size-10 text-emerald-600" />
                <h2 className="text-lg font-semibold text-zinc-950">
                  Clarifications Submitted
                </h2>
                <p className="mx-auto max-w-md text-sm text-zinc-600">
                  Your answers have synced directly to the BriefReady workspace, resolving
                  flagged gaps and updating the Readiness Score.
                </p>
                {onBackToWorkspace && (
                  <Button
                    type="button"
                    onClick={onBackToWorkspace}
                    className="bg-zinc-950 text-white hover:bg-zinc-800"
                  >
                    Return to Agency Workspace
                  </Button>
                )}
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-6">
                {error && (
                  <div className="rounded-md border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
                    {error}
                  </div>
                )}

                {questions.map((q, index) => {
                  const val = drafts[q.id] || '';
                  return (
                    <div
                      key={q.id}
                      className="space-y-2.5 border-b border-zinc-100 pb-5 last:border-b-0 last:pb-0"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-[11px] font-medium text-zinc-500">
                          QUESTION 0{index + 1}
                        </span>
                        <Badge
                          variant="outline"
                          className={cn(
                            'font-mono text-[10px]',
                            q.risk === 'HIGH'
                              ? 'border-rose-200 bg-rose-50 text-rose-700'
                              : q.risk === 'MED'
                                ? 'border-amber-200 bg-amber-50 text-amber-700'
                                : 'border-emerald-200 bg-emerald-50 text-emerald-700'
                          )}
                        >
                          {q.risk} PRIORITY
                        </Badge>
                      </div>

                      <Label className="block text-sm font-semibold leading-snug text-zinc-950">
                        {q.question}
                      </Label>

                      {q.fieldType === 'choice' && q.options.length > 0 ? (
                        <div className="grid gap-2">
                          {q.options.map((opt) => {
                            const selected = val === opt;
                            return (
                              <button
                                key={opt}
                                type="button"
                                onClick={() =>
                                  setDrafts((prev) => ({ ...prev, [q.id]: opt }))
                                }
                                className={cn(
                                  'rounded-md border px-3.5 py-2.5 text-left text-sm transition-colors',
                                  selected
                                    ? 'border-zinc-950 bg-zinc-950 font-medium text-white'
                                    : 'border-zinc-200 bg-zinc-50 text-zinc-800 hover:bg-zinc-100'
                                )}
                              >
                                {opt}
                              </button>
                            );
                          })}
                        </div>
                      ) : (
                        <Textarea
                          rows={3}
                          value={val}
                          onChange={(e) =>
                            setDrafts((prev) => ({ ...prev, [q.id]: e.target.value }))
                          }
                          placeholder="Type your response..."
                          className="border-zinc-300 bg-white text-sm text-zinc-950 placeholder:text-zinc-400"
                        />
                      )}
                    </div>
                  );
                })}

                <Button
                  type="submit"
                  className="w-full bg-zinc-950 text-white hover:bg-zinc-800"
                >
                  <Send className="size-4" />
                  Submit Clarifications
                </Button>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
