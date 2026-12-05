import { useMemo, useState } from 'react';
import { BrowserRouter, Navigate, Route, Routes, useNavigate } from 'react-router-dom';
import { AlertTriangle, Check, CheckCircle2, Copy, X } from 'lucide-react';
import { toast } from 'sonner';
import { BriefPanel } from '@/components/BriefPanel';
import { ClientForm } from '@/components/ClientForm';
import { ConflictsPanel } from '@/components/ConflictsPanel';
import { DeliverablesPanel } from '@/components/DeliverablesPanel';
import { DeveloperReportDialog } from '@/components/DeveloperReportDialog';
import { EditableBriefPanel } from '@/components/EditableBriefPanel';
import { EvidenceViewer } from '@/components/EvidenceViewer';
import { QuestionsPanel } from '@/components/QuestionsPanel';
import { TopBar } from '@/components/TopBar';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Toaster } from '@/components/ui/sonner';
import { TooltipProvider } from '@/components/ui/tooltip';
import { AuthProvider } from '@/context/AuthContext';
import { DRAFT_BRIEF_FIELDS } from '@/data/mockBrief';
import { useBriefWorkspace } from '@/hooks/useBriefWorkspace';
import LoginPage from '@/pages/LoginPage';
import SignupPage from '@/pages/SignupPage';

function compileBriefMarkdown(briefState, readinessScore) {
  const draft = briefState.draft_brief || {};
  const deliverables = briefState.deliverables_checklist || [];

  const lines = [
    `# ${briefState.projectTitle} — Project Brief`,
    '',
    `**Readiness Score:** ${readinessScore}%`,
    '',
    '## Editable Brief',
    '',
  ];

  for (const { key, label } of DRAFT_BRIEF_FIELDS) {
    const val = (draft[key] || '').trim() || 'To be confirmed';
    lines.push(`### ${label}`);
    lines.push(val);
    lines.push('');
  }

  lines.push('## Deliverables Checklist', '');
  if (deliverables.length === 0) {
    lines.push('- _No deliverables added yet._');
  } else {
    for (const del of deliverables) {
      const box = del.completed ? 'x' : ' ';
      const quoteTag = del.status === 'Confirmed' && del.quote_id ? ` [${del.quote_id}]` : '';
      lines.push(`- [${box}] ${del.item} — **${del.status}**${quoteTag}`);
    }
  }

  return lines.join('\n');
}

function ForensicWorkspace({ workspace }) {
  const {
    briefState,
    readinessScore,
    isAuditing,
    clientSyncNotice,
    dismissClientSyncNotice,
    hasPendingClientAnswers,
    syncPulse,
    loadSample,
    updateDraftBriefField,
    toggleDeliverable,
    updateDeliverableTitle,
    addDeliverable,
    deleteDeliverable,
    applyClientAnswers,
    simulateClientReply,
    reAudit,
  } = workspace;

  const [isClientView, setIsClientView] = useState(false);
  const [isReportOpen, setIsReportOpen] = useState(false);
  const [activeTab, setActiveTab] = useState('extracted');
  const [copiedBrief, setCopiedBrief] = useState(false);
  const [hoveredQuoteIds, setHoveredQuoteIds] = useState([]);
  const [selectedQuoteIds, setSelectedQuoteIds] = useState([]);
  const [activeCardId, setActiveCardId] = useState(null);
  const [pulseCardId, setPulseCardId] = useState(null);
  const [scrollTargetQuoteId, setScrollTargetQuoteId] = useState(null);

  const triggerPulseCard = (cardId) => {
    setPulseCardId(cardId);
    setTimeout(() => {
      setPulseCardId((curr) => (curr === cardId ? null : curr));
    }, 1600);
  };

  const highlightedQuoteIds = useMemo(() => {
    const merged = new Set([...selectedQuoteIds, ...hoveredQuoteIds]);
    return Array.from(merged);
  }, [selectedQuoteIds, hoveredQuoteIds]);

  const handleHoverCard = (cardId, quoteIds) => {
    setHoveredQuoteIds(quoteIds || []);
    if (cardId && quoteIds && quoteIds.length > 0) {
      setScrollTargetQuoteId(quoteIds[0]);
    }
  };

  const handleSelectCard = (cardId, quoteIds) => {
    if (activeCardId === cardId) {
      setActiveCardId(null);
      setSelectedQuoteIds([]);
      return;
    }
    setActiveCardId(cardId);
    setSelectedQuoteIds(quoteIds || []);
    if (quoteIds && quoteIds.length > 0) {
      setScrollTargetQuoteId(quoteIds[0]);
    }
  };

  const handleSelectQuote = (quoteId) => {
    setSelectedQuoteIds([quoteId]);
    setScrollTargetQuoteId(quoteId);

    const matchingReq = briefState.requirements.find((r) =>
      r.quoteIds.includes(quoteId)
    );
    if (matchingReq) {
      setActiveTab('extracted');
      setActiveCardId(matchingReq.id);
      triggerPulseCard(matchingReq.id);
      return;
    }

    const matchingConflict = briefState.conflicts.find(
      (c) => c.statementA.quoteId === quoteId || c.statementB.quoteId === quoteId
    );
    if (matchingConflict) {
      setActiveTab('conflicts');
      setActiveCardId(matchingConflict.id);
      triggerPulseCard(matchingConflict.id);
      return;
    }

    const matchingQuestion = briefState.questions.find((q) =>
      q.linkedQuoteIds.includes(quoteId)
    );
    if (matchingQuestion) {
      setActiveCardId(matchingQuestion.id);
      triggerPulseCard(matchingQuestion.id);
    }
  };

  const handleSelectVagueTerm = (vagueTerm, quoteId) => {
    const needle = (vagueTerm?.term || '').toLowerCase();
    if (quoteId) {
      setSelectedQuoteIds([quoteId]);
    }

    // 1. Find matching clarification question in Column 3
    const matchingQuestion =
      briefState.questions.find(
        (q) =>
          (quoteId && q.linkedQuoteIds.includes(quoteId)) ||
          q.question.toLowerCase().includes(needle) ||
          q.whyItMatters.toLowerCase().includes(needle)
      ) || briefState.questions[0];

    if (matchingQuestion) {
      setActiveCardId(matchingQuestion.id);
      triggerPulseCard(matchingQuestion.id);
      return;
    }

    // 2. Fallback to matching Unclear / Unconfirmed Gap card in Column 2
    const matchingUnclear = briefState.requirements.find(
      (r) =>
        (quoteId && r.quoteIds.includes(quoteId)) ||
        r.status === 'Unclear' ||
        r.status === 'Unconfirmed Gap'
    );
    if (matchingUnclear) {
      setActiveTab('extracted');
      setActiveCardId(matchingUnclear.id);
      triggerPulseCard(matchingUnclear.id);
    }
  };

  const handleCopyBrief = async () => {
    try {
      const md = compileBriefMarkdown(briefState, readinessScore);
      await navigator.clipboard.writeText(md);
      setCopiedBrief(true);
      toast.success('Editable Brief & Deliverables copied as Markdown');
      setTimeout(() => setCopiedBrief(false), 2000);
    } catch {
      toast.error('Unable to copy brief to clipboard');
    }
  };

  const handleLoadSample = () => {
    loadSample();
    setActiveCardId(null);
    setSelectedQuoteIds([]);
    setHoveredQuoteIds([]);
    toast.success('Sample brief reloaded (Readiness reset to 64%)');
  };

  const handleSimulateReply = () => {
    simulateClientReply();
    toast.success('Simulated client replies applied — gaps & conflicts resolved');
  };

  const unresolvedConflicts = briefState.conflicts.filter((c) => !c.resolved).length;
  const openQuestions = briefState.questions.filter((q) => !q.resolved).length;

  if (isClientView) {
    return (
      <div className="min-h-screen bg-zinc-50">
        <TopBar
          readinessScore={readinessScore}
          isClientView={isClientView}
          onToggleClientView={() => setIsClientView(false)}
          onLoadSample={handleLoadSample}
          onSimulateReply={handleSimulateReply}
          onReAudit={reAudit}
          onOpenReport={() => setIsReportOpen(true)}
          isAuditing={isAuditing}
          sessionId={briefState.sessionId}
          syncPulse={syncPulse}
          hasPendingClientAnswers={hasPendingClientAnswers}
        />
        <ClientForm
          projectTitle={briefState.projectTitle}
          clientName={briefState.clientName}
          questions={briefState.questions}
          onSubmitAnswers={async (answers) => {
            await applyClientAnswers(answers);
            toast.success('Client answers synced to workspace');
          }}
          onBackToWorkspace={() => setIsClientView(false)}
        />
        <DeveloperReportDialog
          open={isReportOpen}
          onOpenChange={setIsReportOpen}
          briefState={briefState}
          readinessScore={readinessScore}
        />
      </div>
    );
  }

  return (
    <div className="flex h-screen flex-col bg-[#FAF8F3] text-[#30312E]">
      <TopBar
        readinessScore={readinessScore}
        isClientView={isClientView}
        onToggleClientView={() => setIsClientView(true)}
        onLoadSample={handleLoadSample}
        onSimulateReply={handleSimulateReply}
        onReAudit={reAudit}
        onOpenReport={() => setIsReportOpen(true)}
        isAuditing={isAuditing}
        sessionId={briefState.sessionId}
        syncPulse={syncPulse}
        hasPendingClientAnswers={hasPendingClientAnswers}
      />

      {clientSyncNotice && (
        <div className="flex items-center justify-between gap-3 border-b border-emerald-200 bg-emerald-50 px-4 py-2 text-xs font-medium text-emerald-900">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="size-4 shrink-0 text-emerald-600" />
            <span>{clientSyncNotice}</span>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="icon-xs"
            onClick={dismissClientSyncNotice}
            aria-label="Dismiss client sync notice"
            className="text-emerald-800 hover:bg-emerald-100"
          >
            <X className="size-3.5" />
          </Button>
        </div>
      )}

      {/* 3-Column Workspace: Input (32%) | AI Extraction (38%) | Questions (30%) */}
      <main className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-[32%_38%_30%]">
        {/* Column 1: Client Brief Input & Indexed Evidence */}
        <EvidenceViewer
          messages={briefState.rawMessages}
          quotes={briefState.quotes}
          vagueTerms={briefState.vague_terms || []}
          highlightedQuoteIds={highlightedQuoteIds}
          scrollTargetQuoteId={scrollTargetQuoteId}
          onSelectQuote={handleSelectQuote}
          onSelectVagueTerm={handleSelectVagueTerm}
          onAnalyzeInput={(text) => reAudit(text)}
          isAuditing={isAuditing}
        />

        {/* Column 2: AI Extraction (4-Tab Workspace) */}
        <section className="flex min-h-0 flex-col border-b border-[#EAE6DC] bg-[#FAF8F3] lg:border-r lg:border-b-0">
          <Tabs
            value={activeTab}
            onValueChange={setActiveTab}
            className="flex min-h-0 flex-1 flex-col gap-0"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#EAE6DC] bg-white/70 px-4 py-2.5">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-[#30312E]">
                  2. AI Extraction
                </h2>
                <TabsList className="h-8 border border-[#EAE6DC] bg-[#F3EFE6] p-0.5">
                  <TabsTrigger
                    value="extracted"
                    className="h-7 px-2.5 text-xs text-[#686862] data-[state=active]:bg-white data-[state=active]:text-[#30312E] data-[state=active]:shadow-2xs"
                  >
                    Extracted
                    <Badge
                      variant="outline"
                      className="ml-1.5 border-[#DCD6C8] bg-[#FAF8F3] px-1.5 py-0 font-mono text-[10px] text-[#30312E]"
                    >
                      {briefState.requirements.length}
                    </Badge>
                  </TabsTrigger>
                  <TabsTrigger
                    value="editable-brief"
                    className="h-7 px-2.5 text-xs text-[#686862] data-[state=active]:bg-white data-[state=active]:text-[#30312E] data-[state=active]:shadow-2xs"
                  >
                    Editable Brief
                  </TabsTrigger>
                  <TabsTrigger
                    value="deliverables"
                    className="h-7 px-2.5 text-xs text-[#686862] data-[state=active]:bg-white data-[state=active]:text-[#30312E] data-[state=active]:shadow-2xs"
                  >
                    Deliverables
                    <Badge
                      variant="outline"
                      className="ml-1.5 border-[#DCD6C8] bg-[#FAF8F3] px-1.5 py-0 font-mono text-[10px] text-[#30312E]"
                    >
                      {(briefState.deliverables_checklist || []).length}
                    </Badge>
                  </TabsTrigger>
                  <TabsTrigger
                    value="conflicts"
                    className="h-7 px-2.5 text-xs text-[#686862] data-[state=active]:bg-white data-[state=active]:text-[#30312E] data-[state=active]:shadow-2xs"
                  >
                    Conflicts
                    <Badge
                      variant="outline"
                      className={
                        unresolvedConflicts > 0
                          ? 'ml-1.5 border-rose-200 bg-rose-50 px-1.5 py-0 font-mono text-[10px] text-rose-700'
                          : 'ml-1.5 border-[#0E5A54]/25 bg-[#0E5A54]/10 px-1.5 py-0 font-mono text-[10px] text-[#0E5A54]'
                      }
                    >
                      {unresolvedConflicts}
                    </Badge>
                  </TabsTrigger>
                </TabsList>
              </div>

              <Button
                type="button"
                size="xs"
                variant="outline"
                onClick={handleCopyBrief}
                className="h-7 border-[#DCD6C8] bg-white px-2.5 text-xs font-medium text-[#30312E] hover:bg-[#F3EFE6]"
              >
                {copiedBrief ? (
                  <Check className="size-3.5 text-emerald-600" />
                ) : (
                  <Copy className="size-3.5 text-[#686862]" />
                )}
                <span>{copiedBrief ? 'Copied!' : 'Copy Brief'}</span>
              </Button>
            </div>

            <ScrollArea className="flex-1 min-h-0">
              <div className="p-4">
                <TabsContent value="extracted" className="mt-0">
                  <BriefPanel
                    requirements={briefState.requirements}
                    activeCardId={activeCardId}
                    pulseCardId={pulseCardId}
                    highlightedQuoteIds={highlightedQuoteIds}
                    onHoverCard={handleHoverCard}
                    onSelectCard={handleSelectCard}
                    onSelectQuoteCitation={(qId) => {
                      setSelectedQuoteIds([qId]);
                      setScrollTargetQuoteId(qId);
                    }}
                    isLoading={isAuditing}
                  />
                </TabsContent>

                <TabsContent value="editable-brief" className="mt-0">
                  <EditableBriefPanel
                    draftBrief={briefState.draft_brief}
                    questions={briefState.questions}
                    onChangeField={updateDraftBriefField}
                  />
                </TabsContent>

                <TabsContent value="deliverables" className="mt-0">
                  <DeliverablesPanel
                    deliverables={briefState.deliverables_checklist || []}
                    highlightedQuoteIds={highlightedQuoteIds}
                    onToggle={toggleDeliverable}
                    onUpdateTitle={updateDeliverableTitle}
                    onAdd={addDeliverable}
                    onDelete={deleteDeliverable}
                    onSelectQuote={(qId) => {
                      setSelectedQuoteIds([qId]);
                      setScrollTargetQuoteId(qId);
                    }}
                  />
                </TabsContent>

                <TabsContent value="conflicts" className="mt-0">
                  <ConflictsPanel
                    conflicts={briefState.conflicts}
                    activeCardId={activeCardId}
                    pulseCardId={pulseCardId}
                    highlightedQuoteIds={highlightedQuoteIds}
                    onHoverCard={handleHoverCard}
                    onSelectCard={handleSelectCard}
                    isLoading={isAuditing}
                  />
                </TabsContent>
              </div>
            </ScrollArea>
          </Tabs>
        </section>

        {/* Column 3: Clarification Questions (Right End) */}
        <section className="flex min-h-0 flex-col bg-[#F3EFE6]/55">
          <div className="flex items-center justify-between border-b border-[#EAE6DC] bg-white/70 px-4 py-3">
            <div className="flex items-center gap-2">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-[#30312E]">
                3. Questions
              </h2>
              <Badge
                variant="outline"
                className={
                  openQuestions > 0
                    ? 'border-[#F5C7B8] bg-[#FDF1ED] px-1.5 py-0 font-mono text-[10px] text-[#C85A3B]'
                    : 'border-[#0E5A54]/25 bg-[#0E5A54]/10 px-1.5 py-0 font-mono text-[10px] text-[#0E5A54]'
                }
              >
                {openQuestions} OPEN
              </Badge>
            </div>
          </div>

          <ScrollArea className="flex-1 min-h-0">
            <div className="p-4">
              <QuestionsPanel
                questions={briefState.questions}
                onHoverCard={handleHoverCard}
                onSelectCard={handleSelectCard}
                highlightedQuoteIds={highlightedQuoteIds}
                activeCardId={activeCardId}
                pulseCardId={pulseCardId}
                isLoading={isAuditing}
              />
            </div>
          </ScrollArea>
        </section>
      </main>

      <DeveloperReportDialog
        open={isReportOpen}
        onOpenChange={setIsReportOpen}
        briefState={briefState}
        readinessScore={readinessScore}
      />
    </div>
  );
}

function ClientRoute({ workspace }) {
  const navigate = useNavigate();
  const { briefState, applyClientAnswers } = workspace;

  return (
    <ClientForm
      projectTitle={briefState.projectTitle}
      clientName={briefState.clientName}
      questions={briefState.questions}
      onSubmitAnswers={async (answers) => {
        await applyClientAnswers(answers);
        toast.success('Clarifications recorded');
      }}
      onBackToWorkspace={() => navigate('/')}
    />
  );
}

export default function App() {
  const workspace = useBriefWorkspace();

  return (
    <TooltipProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Navigate to="/login" replace />} />
            <Route path="/workspace" element={<ForensicWorkspace workspace={workspace} />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/signup" element={<SignupPage />} />
            <Route path="/client/:sessionId" element={<ClientRoute workspace={workspace} />} />
            <Route path="*" element={<Navigate to="/login" replace />} />
          </Routes>
          <Toaster position="bottom-right" theme="light" />
        </BrowserRouter>
      </AuthProvider>
    </TooltipProvider>
  );
}
