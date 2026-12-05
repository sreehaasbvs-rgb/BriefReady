import { useEffect, useMemo, useRef, useState } from 'react';
import { AlertCircle, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { cn } from '@/lib/utils';

const STATUS_BADGE_MAP = {
  Confirmed: {
    className: 'border-emerald-200 bg-emerald-50 text-emerald-700',
    icon: CheckCircle2,
  },
  Unclear: {
    className: 'border-amber-200 bg-amber-50 text-amber-700',
    icon: AlertTriangle,
  },
  Missing: {
    className: 'border-rose-200 bg-rose-50 text-rose-700',
    icon: AlertCircle,
  },
};

export function BriefPanel({
  requirements,
  activeCardId,
  pulseCardId = null,
  highlightedQuoteIds,
  onHoverCard,
  onSelectCard,
  onSelectQuoteCitation,
  isLoading = false,
}) {
  const cardRefs = useRef({});
  const [statusFilter, setStatusFilter] = useState('All');

  useEffect(() => {
    if (!pulseCardId) return;
    const el = cardRefs.current[pulseCardId];
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [pulseCardId]);

  const counts = useMemo(
    () => ({
      All: requirements.length,
      Confirmed: requirements.filter((r) => r.status === 'Confirmed').length,
      Unclear: requirements.filter((r) => r.status === 'Unclear').length,
      Missing: requirements.filter((r) => r.status === 'Missing').length,
    }),
    [requirements]
  );

  const filtered = useMemo(() => {
    if (statusFilter === 'All') return requirements;
    return requirements.filter((r) => r.status === statusFilter);
  }, [requirements, statusFilter]);

  if (isLoading) {
    return (
      <div className="space-y-3" aria-label="Loading brief requirements">
        {[1, 2, 3].map((idx) => (
          <Card key={idx} className="border border-[#EAE6DC] bg-white py-4">
            <CardHeader className="flex flex-row items-start justify-between gap-3 space-y-0 px-4 pb-2">
              <div className="flex-1 space-y-2">
                <Skeleton className="h-3 w-28 bg-[#F3EFE6]" />
                <Skeleton className="h-4 w-3/4 bg-[#F3EFE6]" />
              </div>
              <Skeleton className="h-5 w-24 rounded-full bg-[#F3EFE6]" />
            </CardHeader>
            <CardContent className="space-y-2.5 px-4">
              <Skeleton className="h-3.5 w-full bg-[#F3EFE6]" />
              <Skeleton className="h-3.5 w-2/3 bg-[#F3EFE6]" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Compact Filter Bar */}
      <div className="flex flex-wrap items-center gap-1.5 rounded-lg border border-[#EAE6DC] bg-white p-1.5">
        {['All', 'Confirmed', 'Unclear', 'Missing'].map((tab) => {
          const active = statusFilter === tab;
          return (
            <Button
              key={tab}
              type="button"
              size="xs"
              variant={active ? 'default' : 'ghost'}
              onClick={() => setStatusFilter(tab)}
              className={cn(
                'h-7 gap-1.5 px-2.5 text-xs font-medium',
                active
                  ? 'bg-[#0E5A54] text-white hover:bg-[#0E5A54]/90'
                  : 'text-[#686862] hover:bg-[#F3EFE6] hover:text-[#30312E]'
              )}
            >
              <span>{tab}</span>
              <span
                className={cn(
                  'font-mono text-[10px]',
                  active ? 'text-white/80' : 'text-[#91908A]'
                )}
              >
                {counts[tab]}
              </span>
            </Button>
          );
        })}
      </div>

      {filtered.length === 0 ? (
        <Card className="border border-[#EAE6DC] bg-white py-6 text-center shadow-2xs">
          <CardContent className="text-xs text-[#686862]">
            No extracted items with status &ldquo;{statusFilter}&rdquo;.
          </CardContent>
        </Card>
      ) : (
        filtered.map((req) => {
          const quoteIds =
            req.status === 'Missing' ? [] : req.quoteIds || (req.quote_id ? [req.quote_id] : []);
          const isLinked =
            activeCardId === req.id ||
            quoteIds.some((qId) => highlightedQuoteIds.includes(qId));
          const isPulsing = pulseCardId === req.id;

          const badgeSpec = STATUS_BADGE_MAP[req.status] || STATUS_BADGE_MAP.Unclear;
          const StatusIcon = badgeSpec.icon;

          return (
            <Card
              key={req.id}
              ref={(el) => {
                if (el) cardRefs.current[req.id] = el;
              }}
              onMouseEnter={() => onHoverCard(req.id, quoteIds)}
              onMouseLeave={() => onHoverCard(null, [])}
              onClick={() => onSelectCard(req.id, quoteIds)}
              className={cn(
                'cursor-pointer border border-[#EAE6DC] bg-white py-4 shadow-2xs transition-all hover:border-[#DCD6C8]',
                isLinked && 'border-[#0E5A54] bg-[#0E5A54]/[0.03] ring-1 ring-[#0E5A54]',
                isPulsing && 'animate-pulse ring-2 ring-[#0E5A54]'
              )}
            >
              <CardHeader className="flex flex-row items-start justify-between gap-3 space-y-0 px-4 pb-2">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[11px] text-[#91908A]">
                      {req.id}
                    </span>
                    <span className="text-[11px] font-medium uppercase tracking-wider text-[#91908A]">
                      · {req.category}
                    </span>
                  </div>
                  <CardTitle className="text-sm font-semibold text-[#30312E]">
                    {req.title}
                  </CardTitle>
                </div>

                <Badge
                  variant="outline"
                  className={cn('shrink-0 gap-1', badgeSpec.className)}
                >
                  <StatusIcon className="size-3" />
                  {req.status}
                </Badge>
              </CardHeader>

              <CardContent className="space-y-2.5 px-4">
                <p className="text-xs leading-relaxed text-[#686862]">
                  {req.description || req.summary}
                </p>

                {req.clientResolution && (
                  <div className="flex items-start gap-2 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-800">
                    <CheckCircle2 className="mt-0.5 size-3.5 shrink-0 text-emerald-600" />
                    <div>
                      <span className="font-semibold">Client Confirmed: </span>
                      {req.clientResolution}
                    </div>
                  </div>
                )}

                {req.status !== 'Missing' && quoteIds.length > 0 && (
                  <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                    {quoteIds.map((qId) => (
                      <button
                        key={qId}
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          if (onSelectQuoteCitation) {
                            onSelectQuoteCitation(qId);
                          } else {
                            onSelectCard(req.id, [qId]);
                          }
                        }}
                        className={cn(
                          'rounded-xs border border-[#EAE6DC] bg-[#FAF8F3] px-1.5 py-0.5 font-mono text-[10px] text-[#686862] transition-colors hover:border-[#0E5A54]/40 hover:text-[#0E5A54]',
                          highlightedQuoteIds.includes(qId) &&
                            'border-[#0E5A54]/40 bg-[#0E5A54]/12 text-[#0E5A54] font-semibold'
                        )}
                      >
                        [{qId}]
                      </button>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })
      )}
    </div>
  );
}
