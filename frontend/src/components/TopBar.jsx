import {
  Check,
  ChevronDown,
  Copy,
  Eye,
  FileCode2,
  FileText,
  MoreHorizontal,
  RefreshCw,
  Sparkles,
  Wrench,
} from 'lucide-react';
import { useState } from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';

export function TopBar({
  readinessScore,
  isClientView,
  onToggleClientView,
  onLoadSample,
  onSimulateReply,
  onReAudit,
  onOpenReport,
  isAuditing,
  sessionId,
  syncPulse = false,
  hasPendingClientAnswers = false,
}) {
  const [copied, setCopied] = useState(false);

  const handleCopyLink = async () => {
    const url = `${window.location.origin}/client/${sessionId}`;
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Fallback if clipboard is unavailable
    }
  };

  const scoreColor =
    readinessScore >= 90
      ? 'text-emerald-300'
      : readinessScore >= 75
        ? 'text-[#F5B09B]'
        : 'text-rose-300';

  const indicatorColor =
    readinessScore >= 90
      ? '[&_[data-slot=progress-indicator]]:bg-emerald-400'
      : readinessScore >= 75
        ? '[&_[data-slot=progress-indicator]]:bg-[#E77B5B]'
        : '[&_[data-slot=progress-indicator]]:bg-rose-400';

  return (
    <header className="sticky top-0 z-30 h-14 border-b border-white/15 bg-[#0E5A54] text-white">
      <div className="mx-auto flex h-full max-w-[1600px] items-center justify-between gap-2 px-3 sm:gap-3 sm:px-4">
        {/* Left: Coral Brand Badge + Wordmark + Frosted LIVE SYNC */}
        <div className="flex min-w-0 items-center gap-2 sm:gap-3">
          <div className="flex shrink-0 items-center gap-2">
            <span className="flex size-7 items-center justify-center rounded-md bg-[#E77B5B] text-white">
              <Sparkles className="size-3.5" />
            </span>
            <span className="truncate text-sm font-bold tracking-tight text-white sm:text-base">
              BriefReady
            </span>
          </div>

          <Badge
            variant="outline"
            className={cn(
              'hidden sm:inline-flex items-center gap-1.5 rounded-full border-white/20 bg-white/10 px-2.5 py-0.5 font-mono text-[10px] font-medium tracking-wider text-emerald-300 transition-all duration-300',
              syncPulse && 'ring-2 ring-emerald-300/60 bg-white/20 scale-105'
            )}
          >
            <span className="relative flex size-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex size-1.5 rounded-full bg-emerald-400" />
            </span>
            LIVE SYNC
          </Badge>
        </div>

        {/* Center: Frosted Readiness Score Pill */}
        <div className="hidden md:flex items-center gap-3 rounded-full border border-white/15 bg-white/[0.08] px-3.5 py-1.5 backdrop-blur-xs">
          <span className="font-mono text-[11px] uppercase tracking-wider text-white/75">
            Readiness
          </span>
          <Progress
            value={readinessScore}
            className={cn('h-1.5 w-28 bg-white/20', indicatorColor)}
          />
          <span className={cn('font-mono text-xs font-semibold tabular-nums', scoreColor)}>
            {readinessScore}%
          </span>
        </div>

        {/* Right: Actions */}
        <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
          {/* Mobile Readiness Pill (< md) */}
          <span
            aria-label={`Readiness ${readinessScore}%`}
            className={cn(
              'inline-flex md:hidden items-center rounded-full border border-white/15 bg-white/[0.08] px-2 py-1 font-mono text-[11px] font-semibold tabular-nums',
              scoreColor
            )}
          >
            {readinessScore}%
          </span>

          {/* Desktop Demo Tools */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                type="button"
                variant="outline"
                size="sm"
                className="hidden lg:inline-flex border-white/20 bg-white/10 text-white hover:bg-white/20 hover:text-white"
              >
                <Wrench className="size-3.5 text-white/80" />
                <span>Demo Tools</span>
                <ChevronDown className="size-3 text-white/70" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className="w-52 border-[#EAE6DC] bg-white text-[#30312E]"
            >
              <DropdownMenuLabel className="font-mono text-[10px] uppercase tracking-wider text-[#91908A]">
                Workspace Helpers
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={onLoadSample} className="cursor-pointer text-xs">
                <FileText className="size-3.5 text-[#686862]" />
                Load Sample Brief
              </DropdownMenuItem>
              <DropdownMenuItem onClick={onSimulateReply} className="cursor-pointer text-xs">
                <Sparkles className="size-3.5 text-[#E77B5B]" />
                Simulate Client Reply
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          {/* Mobile Overflow Menu (< sm) */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                type="button"
                variant="outline"
                size="icon"
                aria-label="More workspace actions"
                className="inline-flex sm:hidden size-10 border-white/20 bg-white/10 p-2 text-white hover:bg-white/20 hover:text-white"
              >
                <MoreHorizontal className="size-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className="w-56 border-[#EAE6DC] bg-white text-[#30312E]"
            >
              <DropdownMenuLabel className="font-mono text-[10px] uppercase tracking-wider text-[#91908A]">
                Actions
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={onToggleClientView} className="min-h-[40px] cursor-pointer text-xs">
                <Eye className="size-3.5 text-[#686862]" />
                {isClientView ? 'Switch to Agency View' : 'Switch to Client View'}
              </DropdownMenuItem>
              <DropdownMenuItem onClick={handleCopyLink} className="min-h-[40px] cursor-pointer text-xs">
                {copied ? (
                  <Check className="size-3.5 text-emerald-600" />
                ) : (
                  <Copy className="size-3.5 text-[#686862]" />
                )}
                {copied ? 'Client Link Copied' : 'Copy Client Link'}
              </DropdownMenuItem>
              <DropdownMenuItem onClick={onOpenReport} className="min-h-[40px] cursor-pointer text-xs">
                <FileCode2 className="size-3.5 text-[#E77B5B]" />
                Export Developer Report
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuLabel className="font-mono text-[10px] uppercase tracking-wider text-[#91908A]">
                Workspace Helpers
              </DropdownMenuLabel>
              <DropdownMenuItem onClick={onLoadSample} className="min-h-[40px] cursor-pointer text-xs">
                <FileText className="size-3.5 text-[#686862]" />
                Load Sample Brief
              </DropdownMenuItem>
              <DropdownMenuItem onClick={onSimulateReply} className="min-h-[40px] cursor-pointer text-xs">
                <Sparkles className="size-3.5 text-[#E77B5B]" />
                Simulate Client Reply
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          {/* Secondary Buttons (sm+ only) */}
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={onToggleClientView}
            className={cn(
              'hidden sm:inline-flex border-white/20 bg-white/10 text-white hover:bg-white/20 hover:text-white',
              isClientView && 'border-[#E77B5B] bg-[#E77B5B]/25 text-white'
            )}
          >
            <Eye className="size-3.5" />
            <span>{isClientView ? 'Agency View' : 'Client View'}</span>
          </Button>

          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={handleCopyLink}
            className="hidden sm:inline-flex border-white/20 bg-white/10 text-white hover:bg-white/20 hover:text-white"
          >
            {copied ? (
              <Check className="size-3.5 text-emerald-300" />
            ) : (
              <Copy className="size-3.5 text-white/80" />
            )}
            <span>{copied ? 'Copied' : 'Copy Client Link'}</span>
          </Button>

          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={onOpenReport}
            className="hidden sm:inline-flex border-white/20 bg-white/10 text-white hover:bg-white/20 hover:text-white"
          >
            <FileCode2 className="size-3.5 text-[#F5B09B]" />
            <span className="hidden xl:inline">Export Developer Report</span>
            <span className="xl:hidden">Report</span>
          </Button>

          <Button
            type="button"
            size="sm"
            onClick={onReAudit}
            disabled={isAuditing}
            aria-label={isAuditing ? 'Auditing brief' : 'Re-Audit brief'}
            className={cn(
              'relative min-h-[40px] sm:min-h-0 bg-[#E77B5B] px-2.5 sm:px-3 text-white hover:bg-[#D66949] font-semibold transition-all',
              hasPendingClientAnswers &&
                !isAuditing &&
                'ring-2 ring-emerald-400/90 ring-offset-2 ring-offset-[#0E5A54]'
            )}
          >
            <RefreshCw className={cn('size-3.5 shrink-0', isAuditing && 'animate-spin')} />
            <span className="hidden min-[380px]:inline">
              {isAuditing ? 'Auditing...' : 'Re-Audit'}
            </span>
            {hasPendingClientAnswers && !isAuditing && (
              <span className="absolute -top-1 -right-1 flex size-2.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-85" />
                <span className="relative inline-flex size-2.5 rounded-full border border-[#0E5A54] bg-emerald-400" />
              </span>
            )}
          </Button>
        </div>
      </div>
    </header>
  );
}
