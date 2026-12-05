export const STORAGE_KEY = 'briefready_forensic_workspace_v2';

export const DRAFT_BRIEF_FIELDS = [
  { key: 'project_goal', label: 'Project Goal' },
  { key: 'pages_or_screens', label: 'Pages / Screens' },
  { key: 'core_features', label: 'Core Features' },
  { key: 'constraints_and_budget', label: 'Constraints & Budget' },
  { key: 'timeline_and_deadline', label: 'Timeline & Deadline' },
  { key: 'content_and_responsibilities', label: 'Content & Responsibilities' },
  { key: 'definition_of_done', label: 'Definition of Done' },
];

export const INITIAL_BRIEF_STATE = {
  sessionId: 'veloce-409',
  projectTitle: 'Veloce Commerce & Member Portal',
  clientName: 'Maya Lin · Veloce Goods',
  activeTab: 'extracted',
  lastAuditedAt: '2026-12-05T09:42:00Z',
  rawMessages: [
    {
      id: 'msg-1',
      sender: 'Maya Lin <maya@velocegoods.co>',
      channel: 'Email Thread · Re: Q4 Storefront Rebuild',
      timestamp: 'Today, 09:14 AM',
      body: `Hey team! Exciting news — we finally got sign-off to rebuild our storefront. We need this live in 3 weeks before Black Friday traffic hits, no exceptions. Right now our total budget is capped at $6,000 all-in for design, backend, and QA.

Must-haves from leadership: customers should be able to subscribe to monthly coffee + gear boxes with Stripe, and everyone must create an account with SSO before they can even browse the catalog so we capture leads early. Also please include a sleek admin dashboard for order fulfillment.`,
    },
    {
      id: 'msg-2',
      sender: 'Maya Lin (@maya)',
      channel: 'Slack #veloce-rebuild',
      timestamp: 'Today, 09:31 AM',
      body: `Quick follow-up from our ops call — forgot to mention we also need custom NetSuite ERP inventory sync across 3 warehouses, tiered wholesale pricing, and a native iOS companion app in this same launch if possible.

Oh, and our growth lead just pushed back on the login wall: she wants zero-friction 1-click guest checkout so conversion doesn't tank. Let's figure out what makes sense! Maybe also some analytics?`,
    },
  ],
  quotes: [
    {
      id: 'Q-01',
      text: 'live in 3 weeks before Black Friday traffic hits, no exceptions',
      messageId: 'msg-1',
    },
    {
      id: 'Q-02',
      text: 'total budget is capped at $6,000 all-in for design, backend, and QA',
      messageId: 'msg-1',
    },
    {
      id: 'Q-03',
      text: 'subscribe to monthly coffee + gear boxes with Stripe',
      messageId: 'msg-1',
    },
    {
      id: 'Q-04',
      text: 'everyone must create an account with SSO before they can even browse the catalog',
      messageId: 'msg-1',
    },
    {
      id: 'Q-05',
      text: 'sleek admin dashboard for order fulfillment',
      messageId: 'msg-1',
    },
    {
      id: 'Q-06',
      text: 'custom NetSuite ERP inventory sync across 3 warehouses, tiered wholesale pricing, and a native iOS companion app',
      messageId: 'msg-2',
    },
    {
      id: 'Q-07',
      text: 'zero-friction 1-click guest checkout',
      messageId: 'msg-2',
    },
    {
      id: 'Q-08',
      text: 'Maybe also some analytics?',
      messageId: 'msg-2',
    },
  ],
  vague_terms: [
    {
      id: 'V-01',
      term: 'sleek',
      reason: 'Subjective aesthetic adjective with no measurable UI or layout criteria.',
      decision_needed: 'Confirm whether to use a minimal table/card layout or provide brand reference.',
    },
    {
      id: 'V-02',
      term: 'if possible',
      reason: 'Leaves iOS companion app scope optional rather than committed for Phase 1.',
      decision_needed: 'Confirm if native iOS app is deferred to Phase 2 or required at launch.',
    },
    {
      id: 'V-03',
      term: 'Maybe',
      reason: 'Uncertain phrasing that leaves analytics deliverables unconfirmed.',
      decision_needed: 'Confirm whether GA4 funnel + Stripe MRR tracking is in scope.',
    },
  ],
  requirements: [
    {
      id: 'REQ-01',
      title: 'Stripe Subscription & Recurring Box Billing',
      category: 'Feature',
      description: 'Support recurring monthly coffee & gear box subscriptions using Stripe Billing.',
      status: 'Confirmed',
      quoteIds: ['Q-03'],
      quote_id: 'Q-03',
      exact_quote: 'subscribe to monthly coffee + gear boxes with Stripe',
      clientResolution: null,
    },
    {
      id: 'REQ-02',
      title: 'Order Fulfillment Admin Dashboard',
      category: 'Deliverable',
      description: 'Internal dashboard for staff to view, pack, and fulfill incoming orders.',
      status: 'Confirmed',
      quoteIds: ['Q-05'],
      quote_id: 'Q-05',
      exact_quote: 'sleek admin dashboard for order fulfillment',
      clientResolution: null,
    },
    {
      id: 'REQ-03',
      title: 'Black Friday Launch Window (3 Weeks)',
      category: 'Timeline',
      description: 'Production launch targeted within 21 calendar days before Black Friday traffic.',
      status: 'Confirmed',
      quoteIds: ['Q-01'],
      quote_id: 'Q-01',
      exact_quote: 'live in 3 weeks before Black Friday traffic hits, no exceptions',
      clientResolution: null,
    },
    {
      id: 'REQ-04',
      title: 'NetSuite ERP, Multi-Warehouse & iOS App Scope',
      category: 'Constraint',
      description: 'Requested in Slack follow-up ("if possible") without confirmed API credentials or budget allocation.',
      status: 'Unclear',
      quoteIds: ['Q-06'],
      quote_id: 'Q-06',
      exact_quote: 'custom NetSuite ERP inventory sync across 3 warehouses, tiered wholesale pricing, and a native iOS companion app',
      clientResolution: null,
    },
    {
      id: 'REQ-05',
      title: 'Storefront Access & Checkout Flow',
      category: 'Feature',
      description: 'Contradictory instructions between gated SSO browsing and 1-click guest checkout.',
      status: 'Unclear',
      quoteIds: ['Q-04', 'Q-07'],
      quote_id: 'Q-04',
      exact_quote: 'everyone must create an account with SSO before they can even browse the catalog',
      clientResolution: null,
    },
    {
      id: 'REQ-06',
      title: 'Analytics & Reporting Deliverables',
      category: 'Deliverable',
      description: 'Client asked "Maybe also some analytics?" without specifying KPIs, events, or tooling.',
      status: 'Unclear',
      quoteIds: ['Q-08'],
      quote_id: 'Q-08',
      exact_quote: 'Maybe also some analytics?',
      clientResolution: null,
    },
    {
      id: 'REQ-07',
      title: 'Content Ownership, Product Copy & Brand Assets',
      category: 'Responsibility',
      description: 'No mention of who supplies product photography, copy, or Stripe/DNS credentials.',
      status: 'Missing',
      quoteIds: [],
      quote_id: null,
      exact_quote: null,
      clientResolution: null,
    },
  ],
  draft_brief: {
    project_goal: 'Rebuild the Veloce Goods storefront to support monthly coffee & gear box subscriptions.',
    pages_or_screens: 'Storefront catalog, subscription checkout, and internal order fulfillment admin dashboard.',
    core_features: 'Monthly recurring box subscriptions via Stripe; order fulfillment admin dashboard.',
    constraints_and_budget: 'Total budget capped at $6,000 all-in for design, backend, and QA.',
    timeline_and_deadline: 'Live in 3 weeks before Black Friday traffic hits, no exceptions.',
    content_and_responsibilities: 'To be confirmed',
    definition_of_done: 'To be confirmed',
  },
  deliverables_checklist: [
    {
      id: 'DEL-01',
      item: 'Stripe Monthly Box Subscription Checkout',
      status: 'Confirmed',
      quote_id: 'Q-03',
      completed: false,
    },
    {
      id: 'DEL-02',
      item: 'Order Fulfillment Admin Dashboard',
      status: 'Confirmed',
      quote_id: 'Q-05',
      completed: false,
    },
    {
      id: 'DEL-03',
      item: 'NetSuite ERP Sync & Native iOS Companion App (Phase 1 vs. Phase 2)',
      status: 'To be confirmed',
      quote_id: null,
      completed: false,
    },
    {
      id: 'DEL-04',
      item: 'Analytics & Conversion Tracking Setup',
      status: 'To be confirmed',
      quote_id: null,
      completed: false,
    },
  ],
  conflicts: [
    {
      id: 'CONF-01',
      title: 'Budget Cap vs. Enterprise Feature Scope',
      severity: 'HIGH',
      statementA: {
        quoteId: 'Q-02',
        label: 'Email · 09:14 AM',
        text: 'Total budget is capped at $6,000 all-in for design, backend, and QA.',
      },
      statementB: {
        quoteId: 'Q-06',
        label: 'Slack · 09:31 AM',
        text: 'Custom NetSuite ERP sync across 3 warehouses, tiered wholesale pricing, and a native iOS companion app.',
      },
      resolved: false,
      resolutionNote: null,
    },
    {
      id: 'CONF-02',
      title: 'Gated SSO Browsing vs. 1-Click Guest Checkout',
      severity: 'HIGH',
      statementA: {
        quoteId: 'Q-04',
        label: 'Email · 09:14 AM',
        text: 'Everyone must create an account with SSO before they can even browse the catalog.',
      },
      statementB: {
        quoteId: 'Q-07',
        label: 'Slack · 09:31 AM',
        text: 'Zero-friction 1-click guest checkout so conversion doesn’t tank.',
      },
      resolved: false,
      resolutionNote: null,
    },
    {
      id: 'CONF-03',
      title: '3-Week Hard Deadline vs. Unscoped Integrations',
      severity: 'MED',
      statementA: {
        quoteId: 'Q-01',
        label: 'Email · 09:14 AM',
        text: 'Live in 3 weeks before Black Friday traffic hits, no exceptions.',
      },
      statementB: {
        quoteId: 'Q-06',
        label: 'Slack · 09:31 AM',
        text: 'Custom NetSuite ERP inventory sync + wholesale tiers + native iOS app.',
      },
      resolved: false,
      resolutionNote: null,
    },
  ],
  questions: [
    {
      id: 'CQ-01',
      risk: 'HIGH',
      question:
        'For the 3-week Black Friday launch at $6,000, should we defer NetSuite ERP sync, wholesale tiers, and the iOS app to Phase 2?',
      whyItMatters:
        'NetSuite integration and a native iOS app exceed a 3-week timeline and $6k cap by 4–6x.',
      fieldType: 'choice',
      options: [
        'Yes — Launch Web Storefront + Stripe Subscriptions in Phase 1; defer ERP/iOS to Phase 2',
        'No — Keep ERP + iOS in Phase 1 and expand budget & timeline',
      ],
      suggestedAnswer:
        'Yes — Launch Web Storefront + Stripe Subscriptions in Phase 1; defer ERP/iOS to Phase 2',
      linkedQuoteIds: ['Q-01', 'Q-02', 'Q-06'],
      resolvesGapIds: ['REQ-04'],
      resolvesConflictIds: ['CONF-01', 'CONF-03'],
      draftBriefKey: 'constraints_and_budget',
      answer: '',
      resolved: false,
    },
    {
      id: 'CQ-02',
      risk: 'HIGH',
      question:
        'Which storefront checkout model should we build: open catalog with 1-click guest checkout, or mandatory SSO login before browsing?',
      whyItMatters:
        'Leadership requested SSO gating while growth requested guest checkout; both cannot be the default flow.',
      fieldType: 'choice',
      options: [
        'Open catalog + 1-click guest checkout (optional account after purchase)',
        'Mandatory SSO account wall before browsing',
      ],
      suggestedAnswer:
        'Open catalog + 1-click guest checkout (optional account after purchase)',
      linkedQuoteIds: ['Q-04', 'Q-07'],
      resolvesGapIds: ['REQ-05'],
      resolvesConflictIds: ['CONF-02'],
      draftBriefKey: 'core_features',
      answer: '',
      resolved: false,
    },
    {
      id: 'CQ-03',
      risk: 'LOW',
      question:
        'What specific analytics events or dashboard metrics do you need at launch, and who provides product assets?',
      whyItMatters:
        'Clarifies whether standard GA4/Stripe MRR tracking is sufficient and locks Definition of Done.',
      fieldType: 'text',
      options: [],
      suggestedAnswer:
        'GA4 e-commerce funnel tracking + Stripe subscription MRR & churn overview; Veloce provides product copy & brand assets.',
      linkedQuoteIds: ['Q-08'],
      resolvesGapIds: ['REQ-06', 'REQ-07'],
      resolvesConflictIds: [],
      draftBriefKey: 'definition_of_done',
      answer: '',
      resolved: false,
    },
  ],
};

export function computeReadinessScore(state) {
  const requirements = Array.isArray(state?.requirements) ? state.requirements : [];
  const draftBrief = state?.draft_brief && typeof state.draft_brief === 'object' ? state.draft_brief : {};
  const questions = Array.isArray(state?.questions) ? state.questions : [];

  const totalReqs = requirements.length;
  const confirmedReqs = requirements.filter(
    (r) => r.status === 'Confirmed' || r.status === 'Quote-Locked'
  ).length;

  const totalDraftFields = DRAFT_BRIEF_FIELDS.length;
  const filledDraftFields = DRAFT_BRIEF_FIELDS.filter(({ key }) => {
    const val = String(draftBrief[key] ?? '').trim();
    return Boolean(val) && val.toLowerCase() !== 'to be confirmed';
  }).length;

  const totalQuestions = questions.length;
  const answeredQuestions = questions.filter((q) => Boolean(q.resolved && String(q.answer || '').trim())).length;

  const totalItems = totalReqs + totalDraftFields + totalQuestions;
  if (totalItems === 0) return 0;

  const rawPct = Math.round(
    ((confirmedReqs + filledDraftFields + answeredQuestions) / totalItems) * 100
  );

  const hasUnconfirmedDraftField = filledDraftFields < totalDraftFields;
  const hasUnansweredHighRisk = questions.some(
    (q) => q.risk === 'HIGH' && !(q.resolved && String(q.answer || '').trim())
  );

  if (hasUnconfirmedDraftField || hasUnansweredHighRisk) {
    return Math.min(95, Math.max(0, rawPct));
  }

  return Math.min(100, Math.max(0, rawPct));
}
