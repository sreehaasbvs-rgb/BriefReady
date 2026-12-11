import { useEffect, useRef } from 'react';
import { AlertTriangle, CheckCircle2, Sparkles } from 'lucide-react';
import { DRAFT_BRIEF_FIELDS } from '@/data/mockBrief';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { cn } from '@/lib/utils';

function AutoResizeTextarea({ id, value, onChange, isUnconfirmed }) {
  const ref = useRef(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.max(56, el.scrollHeight)}px`;
  }, [value]);

  return (
    <textarea
      ref={ref}
      id={id}
      rows={2}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder="To be confirmed"
      className={cn(
        'w-full resize-none overflow-hidden rounded-md border px-3 py-2 text-xs leading-relaxed text-[#30312E] outline-none transition-colors',
        'focus:ring-2 focus:ring-[#0E5A54]/20',
        isUnconfirmed
          ? 'border-amber-300 bg-amber-50/40 text-amber-900 placeholder:text-amber-700/60 focus:border-amber-400'
          : 'border-[#DCD6C8] bg-white focus:border-[#0E5A54]'
      )}
    />
  );
}

export function EditableBriefPanel({
  draftBrief = {},
  questions = [],
  onChangeField,
}) {
  const resolvedAnswers = questions.filter((q) => q.resolved && q.answer);

  const findSuggestedAnswerForKey = (key) => {
    const direct = resolvedAnswers.find((q) => q.draftBriefKey === key);
    if (direct) return direct.answer;
    if (resolvedAnswers.length > 0) {
      return resolvedAnswers[resolvedAnswers.length - 1].answer;
    }
    return null;
  };

  return (
    <div className="space-y-3.5">
      {DRAFT_BRIEF_FIELDS.map(({ key, label }) => {
        const rawValue = draftBrief[key] ?? 'To be confirmed';
        const trimmed = String(rawValue).trim();
        const isUnconfirmed = !trimmed || trimmed.toLowerCase() === 'to be confirmed';
        const clientAnswer = isUnconfirmed ? findSuggestedAnswerForKey(key) : null;

        return (
          <div
            key={key}
            className={cn(
              'rounded-lg border bg-white p-3.5 shadow-2xs transition-colors',
              isUnconfirmed ? 'border-amber-300/80' : 'border-[#EAE6DC]'
            )}
          >
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Label
                  htmlFor={`draft-${key}`}
                  className="text-xs font-semibold text-[#30312E]"
                >
                  {label}
                </Label>
                {isUnconfirmed ? (
                  <Badge
                    variant="outline"
                    className="gap-1 border-amber-200 bg-amber-50 px-2 py-0 text-[10px] text-amber-700"
                  >
                    <AlertTriangle className="size-2.5" />
                    To be confirmed
                  </Badge>
                ) : (
                  <Badge
                    variant="outline"
                    className="gap-1 border-emerald-200 bg-emerald-50 px-2 py-0 text-[10px] text-emerald-700"
                  >
                    <CheckCircle2 className="size-2.5" />
                    Confirmed
                  </Badge>
                )}
              </div>

              {isUnconfirmed && clientAnswer && (
                <Button
                  type="button"
                  size="xs"
                  variant="outline"
                  onClick={() => onChangeField(key, clientAnswer)}
                  className="h-6 border-emerald-200 bg-emerald-50 px-2 text-[10px] font-medium text-emerald-700 hover:bg-emerald-100"
                >
                  <Sparkles className="size-2.5" />
                  Apply Client Answer
                </Button>
              )}
            </div>

            <AutoResizeTextarea
              id={`draft-${key}`}
              value={rawValue}
              isUnconfirmed={isUnconfirmed}
              onChange={(val) => onChangeField(key, val)}
            />
          </div>
        );
      })}
    </div>
  );
}
