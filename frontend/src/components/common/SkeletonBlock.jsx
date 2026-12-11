import { Card, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';

export function SkeletonBlock({ lines = 3 }) {
  return (
    <Card className="border-border bg-card shadow-xs">
      <CardContent className="space-y-3 pt-1">
        {Array.from({ length: lines }).map((_, index) => (
          <Skeleton
            key={index}
            className={
              index === 0
                ? 'h-5 w-1/2 bg-muted'
                : index === lines - 1
                  ? 'h-3.5 w-2/3 bg-muted'
                  : 'h-3.5 w-full bg-muted'
            }
          />
        ))}
      </CardContent>
    </Card>
  );
}
