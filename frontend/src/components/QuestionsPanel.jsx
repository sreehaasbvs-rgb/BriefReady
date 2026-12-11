import { useEffect, useRef, useState } from 'react';
import { Check, CheckCircle2, Copy, MessageSquare } from 'lucide-react';
import { toast } from 'sonner';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { cn } from '@/lib/utils';

const RISK_STYLES = {
  HIGH: 'border-rose-200 bg-rose-50 text-rose-700',
  MED: 'border-[#F5C7B8] bg-[#FDF1ED] text-[#C85A3B]',
  LOW: 'border-[#0E5A54]/25 bg-[#0E5A54]/10 text-[#0E5A54]',
};

const RISK_ORDER = { HIGH: 0, MED: 1, LOW: 2 };

function formatQuestionsPlainText(questions) {
  const open = questions.filter((q) => !q.resolved);
  const target = open.length > 0 ? open : questions;
  const sorted = [...target].sort(
    (a, b) => (RISK_ORDER[a.risk] ?? 3) - (RISK_ORDER[b.risk] ?? 3)
  );

  const lines = [
    'Hi! Before we kick off development, could you quickly confirm these points?',
    '',
  ];

  sorted.forEach((q, idx) => {
    lines.push(`${idx + 1}. [${q.risk} PRIORITY] ${q.question}`);
    if (q.whyItMatters) {
      lines.push(`   Context: ${q.whyItMatters}`);
    }
    if (Array.isArray(q.options) && q.options.length > 0) {
      lines.push(`   Options: ${q.options.join(' / ')}`);
    }
    lines.push('');
  });

  return lines.join('\n').trim();
}

export function QuestionsPanel({
  questions = [],
  onHoverCard,
  onSelectCard,
  highlightedQuoteIds = [],
  activeCardId = null,
  pulseCardId = null,
  isLoading = false,
}) {
  const cardRefs = useRef({});
  const [copied, setCopied] = useState(false);
  const unresolvedCount = questions.filter((q) => !q.resolved).length;

  useEffect(() => {
    if (!pulseCardId) return;
    const el = cardRefs.current[pulseCardId];
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [pulseCardId]);

  const handleCopyQuestions = async () => {
    if (questions.length === 0) return;
    try {
      const text = formatQuestionsPlainText(questions);
      await navigator.clipboard.writeText(text);
      setCopied(true);
      toast.success('Prioritized questions copied for WhatsApp / Slack / Email');
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error('Unable to copy questions to clipboard');
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-3.5" aria-label="Loading clarification questions">
        {[1, 2].map((idx) => (
          <Card key={idx} className="border border-[#EAE6DC] bg-white py-4">
            <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 px-4 pb-2">
              <Skeleton className="h-4 w-24 bg-[#F3EFE6]" />
              <Skeleton className="h-4 w-16 bg-[#F3EFE6]" />
            </CardHeader>
            <CardContent className="space-y-2 px-4">
              <Skeleton className="h-4 w-full bg-[#F3EFE6]" />
              <Skeleton className="h-3.5 w-3/4 bg-[#F3EFE6]" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2.5 rounded-xl border border-[#EAE6DC] bg-white px-4 py-3 shadow-2xs">
        <div className="min-w-0">
          <div className="text-xs font-semibold text-[#30312E]">
            Client Clarification Queue
          </div>
          <div className="text-[11px] text-[#686862]">
            {questions.length === 0
              ? 'No open clarification questions.'
              : unresolvedCount === 0
                ? 'All risk-weighted questions have been answered.'
                : `${unresolvedCount} open question(s) — send link or copy for chat.`}
          </div>
        </div>

        <Button
          type="button"
          size="sm"
          variant="outline"
          disabled={questions.length === 0}
          onClick={handleCopyQuestions}
          className="min-h-[40px] w-full border-[#DCD6C8] bg-white text-xs font-medium text-[#30312E] hover:bg-[#F3EFE6] disabled:opacity-40 sm:w-auto"
        >
          {copied ? (
            <Check className="size-3.5 text-emerald-600" />
          ) : (
            <Copy className="size-3.5 text-[#686862]" />
          )}
          <span>{copied ? 'Copied!' : 'Copy Questions'}</span>
        </Button>
      </div>

      {questions.length === 0 ? (
        <Card className="border border-[#EAE6DC] bg-white py-8 text-center shadow-2xs">
          <CardContent className="space-y-2">
            <MessageSquare className="mx-auto size-6 text-[#91908A]" />
            <p className="text-xs font-medium text-[#30312E]">
              No clarification questions generated
            </p>
            <p className="text-[11px] text-[#686862]">
              Paste a client brief on the left and click Extract Brief to surface gaps.
            </p>
          </CardContent>
        </Card>
      ) : (
        questions.map((q) => {
          const isLinked = activeCardId === q.id;
          const isPulsing = pulseCardId === q.id;
          return (
            <Card
              key={q.id}
              ref={(el) => {
                if (el) cardRefs.current[q.id] = el;
              }}
              onMouseEnter={() => onHoverCard(q.id, q.linkedQuoteIds)}
              onMouseLeave={() => onHoverCard(null, [])}
              onClick={() => onSelectCard(q.id, q.linkedQuoteIds)}
              className={cn(
                'cursor-pointer border border-[#EAE6DC] bg-white py-4 shadow-2xs transition-all hover:border-[#DCD6C8]',
                q.resolved && 'border-l-4 border-l-emerald-500 border-emerald-200/80',
                isLinked && 'border-amber-500 bg-amber-50/40 ring-1 ring-amber-400',
                isPulsing && 'animate-pulse ring-2 ring-amber-400'
              )}
            >
              <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-2 space-y-0 px-4 pb-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-[11px] text-[#91908A]">{q.id}</span>
                  <Badge
                    variant="outline"
                    className={cn(
                      'font-mono text-[10px] font-semibold',
                      RISK_STYLES[q.risk] || RISK_STYLES.MED
                    )}
                  >
                    {q.risk} RISK
                  </Badge>
                </div>

                {q.resolved ? (
                  <Badge
                    variant="outline"
                    className="gap-1 border-emerald-600 bg-emerald-600 text-white"
                  >
                    <CheckCircle2 className="size-3" />
                    ✓ Answered
                  </Badge>
                ) : (
                  <Badge
                    variant="outline"
                    className="border-[#EAE6DC] bg-[#FAF8F3] font-mono text-[10px] text-[#686862]"
                  >
                    PENDING
                  </Badge>
                )}
              </CardHeader>

              <CardContent className="space-y-2.5 px-4">
                <CardTitle className="text-sm font-medium leading-snug text-[#30312E]">
                  {q.question}
                </CardTitle>
                <p className="text-xs text-[#686862]">{q.whyItMatters}</p>

                {q.resolved && q.answer && (
                  <div className="rounded-md border border-emerald-300 bg-emerald-100/70 px-3 py-2 text-xs text-emerald-950">
                    <span className="font-semibold text-emerald-900">Client Reply: </span>
                    {q.answer}
                  </div>
                )}

                <div className="flex flex-wrap gap-1.5">
                  {(q.linkedQuoteIds || []).map((qId) => (
                    <span
                      key={qId}
                      className={cn(
                        'rounded-xs border border-[#EAE6DC] bg-[#FAF8F3] px-1.5 py-0.5 font-mono text-[10px] text-[#686862]',
                        highlightedQuoteIds.includes(qId) &&
                          'border-[#0E5A54]/40 bg-[#0E5A54]/12 text-[#0E5A54] font-semibold'
                      )}
                    >
                      [{qId}]
                    </span>
                  ))}
                </div>
              </CardContent>
            </Card>
          );
        })
      )}
    </div>
  );
}
