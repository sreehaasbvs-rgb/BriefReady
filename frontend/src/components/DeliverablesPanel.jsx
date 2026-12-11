import { CheckCircle2, Clock, Plus, Trash2 } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { cn } from '@/lib/utils';

export function DeliverablesPanel({
  deliverables = [],
  highlightedQuoteIds = [],
  onToggle,
  onUpdateTitle,
  onAdd,
  onDelete,
  onSelectQuote,
}) {
  return (
    <div className="space-y-2.5">
      {deliverables.map((del) => {
        const isConfirmed = del.status === 'Confirmed';
        const isQuoteHighlighted =
          del.quote_id && highlightedQuoteIds.includes(del.quote_id);

        return (
          <div
            key={del.id}
            className={cn(
              'group flex items-start gap-2.5 rounded-lg border border-[#EAE6DC] bg-white px-3.5 py-3 shadow-2xs transition-all hover:border-[#DCD6C8]',
              del.completed && 'bg-[#FAF8F3] opacity-80'
            )}
          >
            <Checkbox
              checked={Boolean(del.completed)}
              onCheckedChange={() => onToggle(del.id)}
              aria-label={`Mark ${del.item} completed`}
              className="mt-1 shrink-0 border-[#DCD6C8] data-[state=checked]:border-[#0E5A54] data-[state=checked]:bg-[#0E5A54] data-[state=checked]:text-white"
            />

            <div className="flex min-w-0 flex-1 flex-col gap-1.5 sm:flex-row sm:items-center sm:justify-between">
              <div className="min-w-0 flex-1">
                <textarea
                  rows={1}
                  value={del.item}
                  onChange={(e) => onUpdateTitle(del.id, e.target.value)}
                  className={cn(
                    'w-full resize-none overflow-hidden [field-sizing:content] rounded-md border border-transparent bg-transparent px-1.5 py-1 text-xs font-medium leading-snug text-[#30312E] shadow-none transition-colors focus-visible:border-[#DCD6C8] focus-visible:bg-[#FAF8F3] focus-visible:outline-none',
                    del.completed && 'line-through text-[#91908A]'
                  )}
                />
              </div>

              <div className="flex flex-wrap shrink-0 items-center gap-1.5">
                {isConfirmed ? (
                  <Badge
                    variant="outline"
                    className="gap-1 border-emerald-200 bg-emerald-50 px-2 py-0 text-[10px] text-emerald-700"
                  >
                    <CheckCircle2 className="size-2.5" />
                    Confirmed
                  </Badge>
                ) : (
                  <Badge
                    variant="outline"
                    className="gap-1 border-amber-200 bg-amber-50 px-2 py-0 text-[10px] text-amber-700"
                  >
                    <Clock className="size-2.5" />
                    To be confirmed
                  </Badge>
                )}

                {isConfirmed && del.quote_id && (
                  <button
                    type="button"
                    onClick={() => onSelectQuote && onSelectQuote(del.quote_id)}
                    className={cn(
                      'rounded-xs border border-[#EAE6DC] bg-[#FAF8F3] px-1.5 py-0.5 font-mono text-[10px] text-[#686862] hover:border-[#0E5A54]/40 hover:text-[#0E5A54]',
                      isQuoteHighlighted &&
                        'border-[#0E5A54]/40 bg-[#0E5A54]/12 font-semibold text-[#0E5A54]'
                    )}
                  >
                    [{del.quote_id}]
                  </button>
                )}

                <Button
                  type="button"
                  variant="ghost"
                  size="icon-xs"
                  onClick={() => onDelete(del.id)}
                  aria-label={`Delete ${del.item}`}
                  className="text-[#91908A] opacity-100 transition-opacity sm:opacity-0 sm:group-hover:opacity-100 hover:bg-rose-50 hover:text-rose-600"
                >
                  <Trash2 className="size-3.5" />
                </Button>
              </div>
            </div>
          </div>
        );
      })}

      <Button
        type="button"
        variant="outline"
        size="sm"
        onClick={onAdd}
        className="mt-2 min-h-[40px] w-full border-dashed border-[#DCD6C8] bg-white/70 text-xs font-medium text-[#686862] hover:bg-white hover:text-[#30312E]"
      >
        <Plus className="size-3.5" />
        Add Deliverable
      </Button>
    </div>
  );
}
