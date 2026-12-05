import { AlertCircle, RefreshCw } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';

export function ErrorBanner({ message, onRetry }) {
  if (!message) return null;

  return (
    <Alert
      variant="destructive"
      className="mb-5 flex items-center justify-between gap-4 border-[#F5C7B8] bg-[#FDF1ED] text-[#9E3E22]"
    >
      <div className="flex items-center gap-2.5">
        <AlertCircle className="size-4 shrink-0 text-[#C85A3B]" />
        <AlertDescription className="text-sm font-medium text-[#9E3E22]">
          {message}
        </AlertDescription>
      </div>
      {onRetry && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={onRetry}
          className="shrink-0 border-[#F5C7B8] bg-white text-foreground hover:bg-[#FAF8F3]"
        >
          <RefreshCw className="size-3.5" />
          Retry
        </Button>
      )}
    </Alert>
  );
}
