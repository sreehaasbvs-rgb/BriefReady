import { useMemo, useState } from 'react';
import { Check, Copy, Download, FileCode2 } from 'lucide-react';
import { toast } from 'sonner';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';

function buildDeveloperMarkdown(briefState, readinessScore) {
  const quoteMap = Object.fromEntries(
    (briefState.quotes || []).map((q) => [q.id, q.text])
  );

  const verifiedReqs = briefState.requirements.filter(
    (r) => r.status === 'Quote-Locked'
  );
  const gapReqs = briefState.requirements.filter(
    (r) => r.status !== 'Quote-Locked'
  );
  const resolvedConflicts = briefState.conflicts.filter((c) => c.resolved);
  const openConflicts = briefState.conflicts.filter((c) => !c.resolved);

  const lines = [
    `# ${briefState.projectTitle} — Developer Execution Report`,
    '',
    `- **Session ID:** \`${briefState.sessionId}\``,
    `- **Client:** ${briefState.clientName}`,
    `- **Project Readiness Score:** **${readinessScore}%**`,
    `- **Generated:** ${new Date().toISOString()}`,
    '',
    '---',
    '',
    `## 1. Verified Requirements (${verifiedReqs.length}/${briefState.requirements.length} Quote-Locked)`,
    '',
  ];

  if (verifiedReqs.length === 0) {
    lines.push('_No verified requirements yet._', '');
  } else {
    for (const req of verifiedReqs) {
      const lockedQuotes = req.quoteIds
        .map((id) => `\`[${id}]\` "${quoteMap[id] || id}"`)
        .join('; ');
      lines.push(`- **[${req.id}] ${req.title}** (${req.category})`);
      lines.push(`  - Scope: ${req.summary}`);
      lines.push(`  - Source Quotes: ${lockedQuotes}`);
      if (req.clientResolution) {
        lines.push(`  - Client Confirmed: ${req.clientResolution}`);
      }
    }
    lines.push('');
  }

  if (gapReqs.length > 0) {
    lines.push(`### Unconfirmed Gaps (${gapReqs.length})`, '');
    for (const req of gapReqs) {
      const refs = req.quoteIds.map((id) => `\`[${id}]\``).join(', ');
      lines.push(`- **[${req.id}] ${req.title}** — _${req.summary}_ (${refs})`);
    }
    lines.push('');
  }

  lines.push(
    '---',
    '',
    `## 2. Conflicts Summary (${resolvedConflicts.length} Resolved · ${openConflicts.length} Open)`,
    ''
  );

  if (resolvedConflicts.length > 0) {
    lines.push('### Resolved Conflicts', '');
    for (const c of resolvedConflicts) {
      lines.push(
        `- **[${c.id}] ${c.title}** — \`[${c.statementA.quoteId}]\` vs \`[${c.statementB.quoteId}]\``
      );
      if (c.resolutionNote) {
        lines.push(`  - Resolution: ${c.resolutionNote}`);
      }
    }
    lines.push('');
  }

  if (openConflicts.length > 0) {
    lines.push('### Open Conflicts', '');
    for (const c of openConflicts) {
      lines.push(`- **[${c.id}] (${c.severity}) ${c.title}**`);
      lines.push(`  - Statement A \`[${c.statementA.quoteId}]\`: "${c.statementA.text}"`);
      lines.push(`  - Statement B \`[${c.statementB.quoteId}]\`: "${c.statementB.text}"`);
    }
    lines.push('');
  }

  lines.push('---', '', '## 3. Client Clarification Answers', '');
  for (const q of briefState.questions) {
    lines.push(`- **[${q.id}] (${q.risk} RISK)** ${q.question}`);
    lines.push(
      `  - Answer: ${q.resolved && q.answer ? q.answer : '_Pending client response_'}`
    );
  }

  return lines.join('\n');
}

export function DeveloperReportDialog({
  open,
  onOpenChange,
  briefState,
  readinessScore,
}) {
  const [copied, setCopied] = useState(false);

  const markdown = useMemo(
    () => buildDeveloperMarkdown(briefState, readinessScore),
    [briefState, readinessScore]
  );

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(markdown);
      setCopied(true);
      toast.success('Developer report Markdown copied');
      setTimeout(() => setCopied(false), 1800);
    } catch {
      toast.error('Failed to copy to clipboard');
    }
  };

  const handleDownload = () => {
    const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `briefready-${briefState.sessionId}-developer-report.md`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success('Downloaded .md developer report');
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-3xl border-[#EAE6DC] bg-white text-[#30312E]">
        <DialogHeader>
          <div className="flex items-center gap-2">
            <FileCode2 className="size-4 text-[#0E5A54]" />
            <DialogTitle className="text-base font-semibold text-[#30312E]">
              Developer Execution Report
            </DialogTitle>
            <Badge
              variant="outline"
              className="border-[#0E5A54]/25 bg-[#0E5A54]/10 font-mono text-[10px] text-[#0E5A54]"
            >
              READINESS {readinessScore}%
            </Badge>
          </div>
          <DialogDescription className="text-xs text-[#686862]">
            Copyable Markdown summary of verified requirements, locked source quotes,
            conflict status, and client clarification answers.
          </DialogDescription>
        </DialogHeader>

        <ScrollArea className="h-[380px] rounded-md border border-[#EAE6DC] bg-[#FAF8F3] p-4">
          <pre className="whitespace-pre-wrap font-mono text-xs leading-relaxed text-[#30312E]">
            {markdown}
          </pre>
        </ScrollArea>

        <DialogFooter className="gap-2 sm:justify-between">
          <span className="hidden sm:inline font-mono text-[11px] text-[#91908A]">
            briefready-{briefState.sessionId}-developer-report.md
          </span>
          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleCopy}
              className="border-[#DCD6C8] bg-white text-[#30312E] hover:bg-[#F3EFE6]"
            >
              {copied ? (
                <Check className="size-3.5 text-[#0E5A54]" />
              ) : (
                <Copy className="size-3.5 text-[#686862]" />
              )}
              {copied ? 'Copied Markdown' : 'Copy Markdown'}
            </Button>
            <Button
              type="button"
              size="sm"
              onClick={handleDownload}
              className="bg-[#E77B5B] text-white hover:bg-[#D66949] font-semibold"
            >
              <Download className="size-3.5" />
              Download .md
            </Button>
          </div>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
