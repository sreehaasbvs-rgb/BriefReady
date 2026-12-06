import { useEffect, useMemo, useRef, useState } from 'react';
import { AlertTriangle, Sparkles, Upload } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip';
import { cn } from '@/lib/utils';

/**
 * Overlap-safe dual-layer tokenizer:
 * Preserves 100% of original wording without duplicating text when quotes
 * and vague_terms overlap or nest.
 */
function buildDualLayerRuns(body, quotes = [], vagueTerms = []) {
  const safeBody = String(body || '');
  const lower = safeBody.toLowerCase();

  const quoteRanges = [];
  for (const q of quotes) {
    if (!q?.text) continue;
    const idx = lower.indexOf(q.text.toLowerCase());
    if (idx !== -1) {
      quoteRanges.push({
        id: q.id,
        start: idx,
        end: idx + q.text.length,
      });
    }
  }

  const vagueRanges = [];
  for (const v of vagueTerms) {
    if (!v?.term) continue;
    const needle = v.term.toLowerCase();
    let searchFrom = 0;
    while (searchFrom < lower.length) {
      const idx = lower.indexOf(needle, searchFrom);
      if (idx === -1) break;
      vagueRanges.push({
        vague: v,
        start: idx,
        end: idx + v.term.length,
      });
      searchFrom = idx + Math.max(1, v.term.length);
    }
  }

  const boundaries = new Set([0, safeBody.length]);
  for (const r of quoteRanges) {
    boundaries.add(r.start);
    boundaries.add(r.end);
  }
  for (const r of vagueRanges) {
    boundaries.add(r.start);
    boundaries.add(r.end);
  }

  const sorted = Array.from(boundaries).sort((a, b) => a - b);
  const slices = [];

  for (let i = 0; i < sorted.length - 1; i += 1) {
    const start = sorted[i];
    const end = sorted[i + 1];
    if (start >= end) continue;

    const matchingQuote = quoteRanges.find(
      (r) => start >= r.start && end <= r.end
    );
    const matchingVague = vagueRanges.find(
      (r) => start >= r.start && end <= r.end
    );

    slices.push({
      start,
      end,
      text: safeBody.slice(start, end),
      quoteId: matchingQuote ? matchingQuote.id : null,
      isQuoteEnd: Boolean(matchingQuote && end === matchingQuote.end),
      vague: matchingVague ? matchingVague.vague : null,
      isVagueEnd: Boolean(matchingVague && end === matchingVague.end),
    });
  }

  return slices;
}

function VagueHighlight({
  text,
  vague,
  showBadge,
  quoteId,
  onSelectVagueTerm,
}) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span
          role="button"
          tabIndex={0}
          onClick={(e) => {
            e.stopPropagation();
            if (onSelectVagueTerm) onSelectVagueTerm(vague, quoteId);
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              e.stopPropagation();
              if (onSelectVagueTerm) onSelectVagueTerm(vague, quoteId);
            }
          }}
          className="cursor-pointer rounded-xs border-b border-amber-400 bg-amber-500/20 px-1 py-0.5 text-amber-300 transition-colors hover:bg-amber-500/30"
        >
          {text}
          {showBadge && (
            <sup className="ml-1 inline-flex items-center gap-0.5 rounded-xs border border-amber-400/40 bg-amber-500/25 px-1 py-0 font-mono text-[9px] font-bold tracking-wider text-amber-200 no-underline">
              VAGUE
            </sup>
          )}
        </span>
      </TooltipTrigger>
      <TooltipContent
        side="top"
        className="max-w-xs border border-zinc-800 bg-zinc-950 p-3 text-zinc-100 shadow-md"
      >
        <div className="space-y-1.5">
          <div className="flex items-center gap-1.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-amber-300">
            <AlertTriangle className="size-3" />
            Ambiguous Term: &ldquo;{vague.term}&rdquo;
          </div>
          <p className="text-xs leading-snug text-zinc-200">{vague.reason}</p>
          <p className="border-t border-zinc-800 pt-1.5 text-[11px] text-emerald-300">
            <span className="font-semibold">Decision needed: </span>
            {vague.decision_needed}
          </p>
        </div>
      </TooltipContent>
    </Tooltip>
  );
}

export function EvidenceViewer({
  className,
  messages,
  quotes,
  vagueTerms = [],
  highlightedQuoteIds,
  scrollTargetQuoteId,
  onSelectQuote,
  onSelectVagueTerm,
  onAnalyzeInput,
  isAuditing = false,
}) {
  const quoteRefs = useRef({});
  const combinedRawText = useMemo(
    () => messages.map((m) => m.body).join('\n\n'),
    [messages]
  );

  const [inputText, setInputText] = useState(combinedRawText);
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    setInputText(combinedRawText);
  }, [combinedRawText]);

  useEffect(() => {
    if (!scrollTargetQuoteId) return;
    const el = quoteRefs.current[scrollTargetQuoteId];
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [scrollTargetQuoteId]);

  const parsedMessages = useMemo(
    () =>
      messages.map((msg) => ({
        ...msg,
        slices: buildDualLayerRuns(
          msg.body,
          quotes.filter((q) => !q.messageId || q.messageId === msg.id),
          vagueTerms
        ),
      })),
    [messages, quotes, vagueTerms]
  );

  const handleDrop = async (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    if (file) {
      const text = await file.text();
      setInputText(text);
      onAnalyzeInput(text);
      return;
    }
    const droppedText = e.dataTransfer?.getData('text/plain');
    if (droppedText) {
      setInputText(droppedText);
      onAnalyzeInput(droppedText);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    onAnalyzeInput(inputText);
  };

  return (
    <section
      className={cn(
        'relative flex flex-col border-b border-white/15 bg-[#0E5A54] text-white lg:h-full lg:min-h-0 lg:overflow-hidden lg:border-r lg:border-b-0',
        className
      )}
    >
      {/* Subtle architectural curved lines */}
      <svg
        aria-hidden="true"
        viewBox="0 0 600 900"
        fill="none"
        className="pointer-events-none absolute inset-0 h-full w-full opacity-15"
        preserveAspectRatio="none"
      >
        <path
          d="M-80 180 C 120 120, 320 320, 660 210"
          stroke="white"
          strokeWidth="1.2"
        />
        <path
          d="M-60 660 C 180 510, 400 780, 680 560"
          stroke="white"
          strokeWidth="1.2"
        />
      </svg>

      {/* Column Header */}
      <div className="relative z-10 flex shrink-0 items-center justify-between border-b border-white/15 bg-black/10 px-4 py-2.5">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-white">
            1. Client Brief Input
          </h2>
          <Badge
            variant="outline"
            className="rounded-sm border-emerald-400/35 bg-emerald-500/15 font-mono text-[10px] text-emerald-200"
          >
            {quotes.length} QUOTES
          </Badge>
          {vagueTerms.length > 0 && (
            <Badge
              variant="outline"
              className="rounded-sm border-amber-400/40 bg-amber-500/20 font-mono text-[10px] text-amber-200"
            >
              {vagueTerms.length} VAGUE
            </Badge>
          )}
        </div>
      </div>

      {/* Equal 50/50 Vertical Split on Desktop; Full Breathing Room on Mobile */}
      <div className="relative z-10 flex min-h-[60vh] flex-1 flex-col lg:min-h-0 lg:overflow-hidden">
        {/* Top Half (50% on lg): Direct Input & Drop Box */}
        <form
          onSubmit={handleSubmit}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          className={cn(
            'flex flex-col border-b border-white/15 bg-black/10 p-3.5 transition-colors lg:flex-1 lg:basis-0 lg:min-h-0',
            isDragging && 'bg-white/10 ring-2 ring-inset ring-[#E77B5B]'
          )}
        >
          <Textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Write, paste, or drop a messy client email / chat brief here..."
            className="min-h-[200px] sm:min-h-[240px] resize-y overflow-y-auto [field-sizing:fixed] border-white/20 bg-black/20 font-mono text-xs leading-relaxed text-white placeholder:text-white/45 focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/30 lg:min-h-0 lg:flex-1 lg:resize-none"
          />
          <div className="mt-2.5 flex shrink-0 flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 font-mono text-[10px] text-white/60">
              <Upload className="size-3 shrink-0" />
              Drop .txt/.md or type directly
            </span>
            <Button
              type="submit"
              size="sm"
              disabled={isAuditing || !inputText.trim()}
              className="min-h-[40px] bg-[#E77B5B] px-3.5 text-white hover:bg-[#D66949] font-semibold lg:min-h-0"
            >
              <Sparkles className="size-3.5" />
              {isAuditing ? 'Extracting...' : 'Extract Brief'}
            </Button>
          </div>
        </form>

        {/* Bottom Half (50% on lg): Dual-Layer Evidence Preview */}
        <div className="flex flex-1 flex-col lg:basis-0 lg:min-h-0 lg:overflow-hidden">
          <div className="flex shrink-0 flex-wrap items-center justify-between gap-2 px-3.5 pt-3 pb-2">
            <span className="font-mono text-[10px] uppercase tracking-wider text-white/65">
              Original Source Wording (Dual-Layer Highlight)
            </span>
            <span className="font-mono text-[10px] text-white/55">
              <span className="text-emerald-300">[Q-XX]</span> Quote ·{' '}
              <span className="text-amber-300">VAGUE</span> Ambiguity
            </span>
          </div>

          <div className="min-h-[220px] flex-1 space-y-3 px-3.5 pb-3.5 lg:min-h-0 lg:overflow-y-auto">

          {parsedMessages.map((msg) => (
            <div
              key={msg.id}
              className="rounded-lg border border-white/15 bg-white/[0.07] p-3.5 backdrop-blur-xs"
            >
              <div className="mb-2 flex items-center justify-between gap-2 border-b border-white/10 pb-1.5">
                <span className="text-[11px] font-semibold text-white">
                  {msg.sender}
                </span>
                <span className="font-mono text-[10px] text-white/55">
                  {msg.channel}
                </span>
              </div>

              <div className="whitespace-pre-wrap font-mono text-[12px] leading-6 text-white/90">
                {msg.slices.map((slice, i) => {
                  const isQuoteActive =
                    slice.quoteId && highlightedQuoteIds.includes(slice.quoteId);

                  // Case 1: Inside a verified quote
                  if (slice.quoteId) {
                    return (
                      <span
                        key={`${slice.start}-${slice.end}-${i}`}
                        ref={(el) => {
                          if (el && slice.isQuoteEnd) {
                            quoteRefs.current[slice.quoteId] = el;
                          }
                        }}
                        role="button"
                        tabIndex={0}
                        onClick={() => onSelectQuote(slice.quoteId)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' || e.key === ' ') {
                            e.preventDefault();
                            onSelectQuote(slice.quoteId);
                          }
                        }}
                        className={cn(
                          'cursor-pointer rounded-xs px-0.5 py-0.5 transition-all',
                          'bg-emerald-500/15 text-emerald-100 underline decoration-dotted decoration-emerald-300/60 underline-offset-4 hover:bg-emerald-500/25',
                          isQuoteActive &&
                            'bg-emerald-400/25 text-white ring-1 ring-emerald-300'
                        )}
                      >
                        {slice.vague ? (
                          <VagueHighlight
                            text={slice.text}
                            vague={slice.vague}
                            showBadge={slice.isVagueEnd}
                            quoteId={slice.quoteId}
                            onSelectVagueTerm={onSelectVagueTerm}
                          />
                        ) : (
                          slice.text
                        )}
                        {slice.isQuoteEnd && (
                          <sup className="ml-1 inline-block rounded-xs border border-emerald-400/35 bg-emerald-500/20 px-1 py-0 font-mono text-[10px] font-semibold text-emerald-200 no-underline">
                            [{slice.quoteId}]
                          </sup>
                        )}
                      </span>
                    );
                  }

                  // Case 2: Standalone vague term outside any quote
                  if (slice.vague) {
                    return (
                      <VagueHighlight
                        key={`${slice.start}-${slice.end}-${i}`}
                        text={slice.text}
                        vague={slice.vague}
                        showBadge={slice.isVagueEnd}
                        quoteId={null}
                        onSelectVagueTerm={onSelectVagueTerm}
                      />
                    );
                  }

                  // Case 3: Plain verbatim text
                  return (
                    <span key={`${slice.start}-${slice.end}-${i}`}>
                      {slice.text}
                    </span>
                  );
                })}
              </div>
            </div>
          ))}
          </div>
        </div>
      </div>
    </section>
  );
}
