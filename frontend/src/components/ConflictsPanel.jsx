import { useEffect, useRef } from 'react';
import { CheckCircle2, ShieldAlert } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { cn } from '@/lib/utils';

export function ConflictsPanel({
  conflicts,
  activeCardId,
  pulseCardId = null,
  highlightedQuoteIds,
  onHoverCard,
  onSelectCard,
  isLoading = false,
}) {
  const cardRefs = useRef({});

  useEffect(() => {
    if (!pulseCardId) return;
    const el = cardRefs.current[pulseCardId];
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [pulseCardId]);
  if (isLoading) {
    return (
      <div className="space-y-3.5" aria-label="Loading conflicts">
        {[1, 2].map((idx) => (
          <Card key={idx} className="border border-[#EAE6DC] bg-white py-4">
            <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 px-4 pb-3">
              <Skeleton className="h-4 w-1/2 bg-[#F3EFE6]" />
              <Skeleton className="h-5 w-24 rounded-full bg-[#F3EFE6]" />
            </CardHeader>
            <CardContent className="grid grid-cols-1 gap-2.5 px-4 md:grid-cols-[1fr_auto_1fr]">
              <Skeleton className="h-20 w-full rounded-md bg-[#F3EFE6]" />
              <Skeleton className="h-6 w-8 self-center rounded-md bg-[#F3EFE6]" />
              <Skeleton className="h-20 w-full rounded-md bg-[#F3EFE6]" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-3.5">
      {conflicts.map((conflict) => {
        const quoteIds = [conflict.statementA.quoteId, conflict.statementB.quoteId];
        const isLinked =
          activeCardId === conflict.id ||
          quoteIds.some((qId) => highlightedQuoteIds.includes(qId));

        const isPulsing = pulseCardId === conflict.id;

        return (
          <Card
            key={conflict.id}
            ref={(el) => {
              if (el) cardRefs.current[conflict.id] = el;
            }}
            onMouseEnter={() => onHoverCard(conflict.id, quoteIds)}
            onMouseLeave={() => onHoverCard(null, [])}
            onClick={() => onSelectCard(conflict.id, quoteIds)}
            className={cn(
              'cursor-pointer border border-[#EAE6DC] bg-white py-4 shadow-2xs transition-all hover:border-[#DCD6C8]',
              isLinked && 'border-[#0E5A54] bg-[#0E5A54]/[0.03] ring-1 ring-[#0E5A54]',
              isPulsing && 'animate-pulse ring-2 ring-[#0E5A54]'
            )}
          >
            <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0 px-4 pb-3">
              <div className="flex items-center gap-2">
                <span className="font-mono text-[11px] text-[#91908A]">
                  {conflict.id}
                </span>
                <CardTitle className="text-sm font-semibold text-[#30312E]">
                  {conflict.title}
                </CardTitle>
              </div>

              {conflict.resolved ? (
                <Badge
                  variant="outline"
                  className="gap-1 border-[#0E5A54]/25 bg-[#0E5A54]/10 text-[#0E5A54]"
                >
                  <CheckCircle2 className="size-3" />
                  Resolved
                </Badge>
              ) : (
                <Badge
                  variant="outline"
                  className="gap-1 border-rose-200 bg-rose-50 font-mono text-[10px] text-rose-700"
                >
                  <ShieldAlert className="size-3" />
                  {conflict.severity} CONFLICT
                </Badge>
              )}
            </CardHeader>

            <CardContent className="space-y-3 px-4">
              <div className="grid grid-cols-1 items-stretch gap-2.5 md:grid-cols-[1fr_auto_1fr]">
                {/* Statement A */}
                <div className="rounded-md border border-[#EAE6DC] bg-[#FAF8F3] p-3">
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="text-[11px] font-medium text-[#686862]">
                      {conflict.statementA.label}
                    </span>
                    <span className="font-mono text-[10px] font-semibold text-[#0E5A54]">
                      [{conflict.statementA.quoteId}]
                    </span>
                  </div>
                  <p className="font-mono text-xs leading-relaxed text-[#30312E]">
                    &ldquo;{conflict.statementA.text}&rdquo;
                  </p>
                </div>

                {/* Rose VS Divider */}
                <div className="flex items-center justify-center">
                  <span
                    className={cn(
                      'inline-flex items-center justify-center rounded-md border px-2 py-1 font-mono text-[10px] font-bold tracking-widest',
                      conflict.resolved
                        ? 'border-[#0E5A54]/25 bg-[#0E5A54]/10 text-[#0E5A54]'
                        : 'border-rose-200 bg-rose-50 text-rose-700'
                    )}
                  >
                    VS
                  </span>
                </div>

                {/* Statement B */}
                <div className="rounded-md border border-[#EAE6DC] bg-[#FAF8F3] p-3">
                  <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="text-[11px] font-medium text-[#686862]">
                      {conflict.statementB.label}
                    </span>
                    <span className="font-mono text-[10px] font-semibold text-[#0E5A54]">
                      [{conflict.statementB.quoteId}]
                    </span>
                  </div>
                  <p className="font-mono text-xs leading-relaxed text-[#30312E]">
                    &ldquo;{conflict.statementB.text}&rdquo;
                  </p>
                </div>
              </div>

              {conflict.resolved && conflict.resolutionNote && (
                <div className="flex items-start gap-2 rounded-md border border-[#0E5A54]/25 bg-[#0E5A54]/8 px-3 py-2 text-xs text-[#0E5A54]">
                  <CheckCircle2 className="mt-0.5 size-3.5 shrink-0 text-[#0E5A54]" />
                  <span>{conflict.resolutionNote}</span>
                </div>
              )}
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
