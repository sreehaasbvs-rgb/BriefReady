import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const CONFIRMED_STATUSES = new Set([
  'supported',
  'confirmed',
  'confirmed by client',
  'approved',
  'completed',
  'active',
]);

const REVIEW_STATUSES = new Set([
  'needs review',
  'pending',
  'unclear',
  'ai recommendation',
]);

export function StatusBadge({ status, className }) {
  const normalized = String(status || '').toLowerCase();

  if (CONFIRMED_STATUSES.has(normalized)) {
    return (
      <Badge
        className={cn(
          'rounded-md border border-[#30312E] bg-[#30312E] text-white hover:bg-[#30312E]',
          className
        )}
      >
        {status}
      </Badge>
    );
  }

  if (REVIEW_STATUSES.has(normalized)) {
    return (
      <Badge
        variant="outline"
        className={cn(
          'rounded-md border-[#F5C7B8] bg-[#FDF1ED] text-[#C85A3B]',
          className
        )}
      >
        {status}
      </Badge>
    );
  }

  return (
    <Badge
      variant="secondary"
      className={cn(
        'rounded-md border border-border bg-secondary text-muted-foreground',
        className
      )}
    >
      {status}
    </Badge>
  );
}
