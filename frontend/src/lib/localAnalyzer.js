import { INITIAL_BRIEF_STATE } from '../data/mockBrief.js';

const STOP_DEFAULT_BODY_1 = INITIAL_BRIEF_STATE.rawMessages[0].body.trim();
const STOP_DEFAULT_BODY_2 = INITIAL_BRIEF_STATE.rawMessages[1].body.trim();

const VAGUE_LEXICON = [
  { term: 'sleek', reason: 'Subjective aesthetic term without concrete design criteria.', decision_needed: 'Confirm layout style or share reference UI.' },
  { term: 'modern', reason: 'Subjective styling term without measurable UI requirements.', decision_needed: 'Confirm target design system or brand guidelines.' },
  { term: 'asap', reason: 'Unbounded urgency without a concrete calendar deadline.', decision_needed: 'Set an exact launch date or target sprint.' },
  { term: 'quickly', reason: 'Relative speed expectation without SLA or target date.', decision_needed: 'Define exact delivery milestone dates.' },
  { term: 'maybe', reason: 'Tentative phrasing that leaves feature scope unconfirmed.', decision_needed: 'Confirm yes/no whether this feature is in Phase 1.' },
  { term: 'simple', reason: 'Ambiguous complexity bound that varies by stakeholder.', decision_needed: 'List the exact workflows and fields required.' },
  { term: 'nice', reason: 'Subjective quality adjective with no acceptance criteria.', decision_needed: 'Define concrete visual and UX expectations.' },
  { term: 'some', reason: 'Unspecified quantity or scope boundary.', decision_needed: 'Specify exact items, metrics, or deliverables.' },
  { term: 'without', reason: 'Exclusion constraint that may impact data, auth, or compliance.', decision_needed: 'Confirm exact workflow and edge-case handling.' },
  { term: 'with out', reason: 'Exclusion constraint that may impact data, auth, or compliance.', decision_needed: 'Confirm exact workflow and edge-case handling.' },
];

function isNonRequirementLine(sentence) {
  const trimmed = sentence.trim();
  const lower = trimmed.toLowerCase();

  // Section headers or markdown headings
  if (/^#+\s*/.test(trimmed) || /:\s*$/.test(trimmed)) {
    return true;
  }

  // Greetings
  if (
    /^(hi|hey|hello|dear|greetings|good\s+(morning|afternoon|evening))\b/i.test(lower) &&
    trimmed.length < 60
  ) {
    return true;
  }

  // Sign-offs and conversational filler
  if (
    /^(thanks|thank you|best|regards|cheers|warmly|sincerely|let'?s get started|let'?s begin|looking forward|talk soon|let me know|hope this helps|exciting news)\b/i.test(
      lower
    ) &&
    trimmed.length < 75
  ) {
    return true;
  }

  return false;
}
export function deriveBriefMetadata(rawText, draftBrief = null, requirements = []) {
  const safeText = String(rawText || '');

  // 1. Project title: Subject/Project/Title header -> draft_brief.project_goal -> first requirement -> fallback
  let projectTitle = '';
  const subjectMatch = safeText.match(/^(?:subject|project|title)\s*:\s*(.+)$/im);
  if (subjectMatch?.[1]?.trim()) {
    projectTitle = subjectMatch[1].trim().replace(/^re:\s*/i, '');
  } else if (
    draftBrief?.project_goal &&
    draftBrief.project_goal.trim().toLowerCase() !== 'to be confirmed'
  ) {
    projectTitle = draftBrief.project_goal.trim();
  } else if (requirements?.[0]?.title) {
    projectTitle = requirements[0].title;
  } else {
    projectTitle = 'Custom Client Brief';
  }
  if (projectTitle.length > 64) {
    projectTitle = `${projectTitle.slice(0, 61).trim()}...`;
  }

  // 2. Client name: From header -> sign-off name -> neutral label
  let clientName = 'Client Brief Session';
  const fromMatch = safeText.match(/^from\s*:\s*(.+)$/im);
  if (fromMatch?.[1]?.trim()) {
    clientName = fromMatch[1].trim().replace(/<[^>]+>/g, '').trim() || 'Client Brief Session';
  } else {
    const signOffMatch = safeText.match(
      /(?:thanks|thank you|best|regards|cheers|sincerely)[,!\s]*\n+\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s*$/m
    );
    if (signOffMatch?.[1]?.trim()) {
      clientName = signOffMatch[1].trim();
    }
  }

  return { projectTitle, clientName };
}

export function isSampleTranscript(rawMessages) {
  if (!Array.isArray(rawMessages) || rawMessages.length < 2) return false;
  return (
    rawMessages[0]?.body?.trim() === STOP_DEFAULT_BODY_1 &&
    rawMessages[1]?.body?.trim() === STOP_DEFAULT_BODY_2
  );
}

export function runLocalForensicAnalysis(rawMessages) {
  const quotes = [];
  const requirements = [];
  const conflicts = [];
  const questions = [];
  const vague_terms = [];
  const deliverables_checklist = [];
  const seenVague = new Set();

  let qIndex = 1;
  let rIndex = 1;
  let dIndex = 1;

  for (const msg of rawMessages) {
    const bodyText = msg.body || '';
    const bodyLower = bodyText.toLowerCase();
    for (const entry of VAGUE_LEXICON) {
      const idx = bodyLower.indexOf(entry.term);
      if (idx !== -1 && !seenVague.has(entry.term)) {
        seenVague.add(entry.term);
        vague_terms.push({
          id: `V-${String(vague_terms.length + 1).padStart(2, '0')}`,
          term: bodyText.slice(idx, idx + entry.term.length),
          reason: entry.reason,
          decision_needed: entry.decision_needed,
        });
      }
    }

    const sentences = bodyText
      .split(/(?<=[.!?])\s+|\n+/)
      .map((s) => s.replace(/^[-*•]\s+|^\d+[.)]\s+/, '').trim())
      .filter((s) => s.length >= 6 && !isNonRequirementLine(s));

    for (const sentence of sentences) {
      const qId = `Q-${String(qIndex++).padStart(2, '0')}`;
      quotes.push({
        id: qId,
        text: sentence,
        messageId: msg.id,
      });

      const lower = sentence.toLowerCase();
      const matchedVague = VAGUE_LEXICON.filter((v) => lower.includes(v.term));
      const hasVagueOrNegative =
        matchedVague.length > 0 ||
        lower.includes('etc') ||
        lower.includes('tbd');

      const category = lower.includes('bill') || lower.includes('pay') || lower.includes('price') || lower.includes('budget')
        ? 'Constraint'
        : lower.includes('week') || lower.includes('day') || lower.includes('deadline') || lower.includes('launch')
          ? 'Timeline'
          : lower.includes('dashboard') || lower.includes('portal') || lower.includes('machine') || lower.includes('app')
            ? 'Deliverable'
            : 'Feature';

      const reqId = `REQ-${String(rIndex++).padStart(2, '0')}`;
      const status = hasVagueOrNegative ? 'Unclear' : 'Confirmed';

      requirements.push({
        id: reqId,
        title: sentence.length > 54 ? `${sentence.slice(0, 51)}...` : sentence,
        category,
        description: hasVagueOrNegative
          ? 'Extracted from client transcript, but contains ambiguous or restrictive constraints requiring confirmation.'
          : 'Directly supported by verbatim client quote.',
        status,
        quoteIds: [qId],
        quote_id: qId,
        exact_quote: sentence,
        clientResolution: null,
      });

      deliverables_checklist.push({
        id: `DEL-${String(dIndex++).padStart(2, '0')}`,
        item: sentence.length > 64 ? `${sentence.slice(0, 61)}...` : sentence,
        status: status === 'Confirmed' ? 'Confirmed' : 'To be confirmed',
        quote_id: status === 'Confirmed' ? qId : null,
        completed: false,
      });

      if (hasVagueOrNegative) {
        const vagueSummary =
          matchedVague.length > 0
            ? `Ambiguous terms detected (${matchedVague.map((v) => `"${v.term}"`).join(', ')}).`
            : 'Ambiguous phrasing or exclusions can cause rework during implementation.';
        const suggested =
          matchedVague.length > 0
            ? matchedVague.map((v) => v.decision_needed).join(' ')
            : 'Confirmed: exact scope, workflow, and acceptance criteria.';

        questions.push({
          id: `CQ-${String(questions.length + 1).padStart(2, '0')}`,
          risk: 'HIGH',
          question: `Regarding "${sentence}": can you clarify ${
            matchedVague.length > 0
              ? `what ${matchedVague.map((v) => `"${v.term}"`).join(' and ')} means in concrete deliverables`
              : 'the exact workflow and constraints'
          }?`,
          whyItMatters: vagueSummary,
          fieldType: 'text',
          options: [],
          suggestedAnswer: suggested,
          linkedQuoteIds: [qId],
          resolvesGapIds: [reqId],
          resolvesConflictIds: [],
          draftBriefKey: 'core_features',
          answer: '',
          resolved: false,
        });
      }
    }
  }

  const fullText = rawMessages.map((m) => m.body || '').join(' ').toLowerCase();

  if (!/(\$|budget|cost|price|usd|inr)/.test(fullText)) {
    const gapId = `REQ-${String(rIndex++).padStart(2, '0')}`;
    requirements.push({
      id: gapId,
      title: 'Budget & Commercial Cap Missing',
      category: 'Constraint',
      description: 'Client transcript does not specify a target budget or pricing tier.',
      status: 'Missing',
      quoteIds: [],
      quote_id: null,
      exact_quote: null,
      clientResolution: null,
    });
    questions.push({
      id: `CQ-${String(questions.length + 1).padStart(2, '0')}`,
      risk: 'MED',
      question: 'What is your target budget range and expected delivery timeline for this build?',
      whyItMatters: 'Prevents scope mismatch before architecture and implementation begin.',
      fieldType: 'choice',
      options: [
        'MVP in 2–3 weeks ($3k–$6k)',
        'Full release in 4–6 weeks ($6k–$12k)',
      ],
      suggestedAnswer: 'MVP in 2–3 weeks ($3k–$6k)',
      linkedQuoteIds: quotes[0] ? [quotes[0].id] : [],
      resolvesGapIds: [gapId],
      resolvesConflictIds: [],
      draftBriefKey: 'constraints_and_budget',
      answer: '',
      resolved: false,
    });
  }

  if (
    (fullText.includes('without') || fullText.includes('with out')) &&
    (fullText.includes('client') || fullText.includes('customer')) &&
    (fullText.includes('bill') || fullText.includes('pay') || fullText.includes('checkout'))
  ) {
    const firstQuote = quotes[0];
    const secondQuote = quotes[1] || quotes[0];
    if (firstQuote) {
      conflicts.push({
        id: `CONF-${String(conflicts.length + 1).padStart(2, '0')}`,
        title: 'Anonymous Billing vs. Payment & Receipt Compliance',
        severity: 'HIGH',
        statementA: {
          quoteId: firstQuote.id,
          label: 'Client Transcript',
          text: firstQuote.text,
        },
        statementB: {
          quoteId: secondQuote.id,
          label: 'Billing / Checkout Requirement',
          text: 'Payment gateways & tax receipts typically require customer identifiers or tax/invoice metadata.',
        },
        resolved: false,
        resolutionNote: null,
      });
      if (questions[0]) {
        questions[0].resolvesConflictIds = ['CONF-01'];
      }
    }
  }

  // Detect SSO / mandatory login vs. guest checkout contradiction
  if (
    (fullText.includes('sso') || fullText.includes('mandatory')) &&
    (fullText.includes('guest checkout') || fullText.includes('without login'))
  ) {
    const firstQuote = quotes[0] || { id: 'Q-01', text: fullText };
    const confId = `CONF-${String(conflicts.length + 1).padStart(2, '0')}`;
    conflicts.push({
      id: confId,
      title: 'Mandatory SSO Login vs. 1-Click Guest Checkout',
      severity: 'HIGH',
      statementA: {
        quoteId: firstQuote.id,
        label: 'Auth Constraint',
        text: 'Mandatory SSO login before browsing',
      },
      statementB: {
        quoteId: firstQuote.id,
        label: 'Checkout Requirement',
        text: '1-click guest checkout without login',
      },
      resolved: false,
      resolutionNote: null,
    });
    questions.unshift({
      id: `CQ-${String(questions.length + 1).padStart(2, '0')}`,
      risk: 'HIGH',
      question:
        'Should users be forced to log in with SSO before browsing, or allowed 1-click guest checkout without login?',
      whyItMatters: 'Mandatory SSO and anonymous guest checkout are mutually exclusive default flows.',
      fieldType: 'choice',
      options: ['1-click guest checkout (no login wall)', 'Mandatory SSO login before browsing'],
      suggestedAnswer: '1-click guest checkout (no login wall)',
      linkedQuoteIds: [firstQuote.id],
      resolvesGapIds: [],
      resolvesConflictIds: [confId],
      draftBriefKey: 'core_features',
      answer: '',
      resolved: false,
    });
  }

  // Detect scope / budget mismatch dynamically from actual pasted text
  const budgetMatch = fullText.match(/(\$[\d,]+(?:\.\d+)?|\b\d+\s*(?:k|usd|inr|eur)\b)/i);
  const timelineMatch = fullText.match(/\b(\d+\s*(?:days?|weeks?|months?))\b/i);
  const heavyScopes = [];
  if (fullText.includes('ios')) heavyScopes.push('iOS app');
  if (fullText.includes('android')) heavyScopes.push('Android app');
  if (fullText.includes('netsuite')) heavyScopes.push('NetSuite');
  else if (fullText.includes('erp')) heavyScopes.push('ERP integration');

  if ((budgetMatch || timelineMatch) && heavyScopes.length > 0) {
    const firstQuote = quotes[0] || { id: 'Q-01', text: fullText };
    const confId = `CONF-${String(conflicts.length + 1).padStart(2, '0')}`;
    const capParts = [timelineMatch?.[1], budgetMatch?.[1]].filter(Boolean).join(' / ');
    const scopeLabel = heavyScopes.join(' & ');

    conflicts.push({
      id: confId,
      title: `Budget & Timeline Cap vs. ${scopeLabel} Scope`,
      severity: 'HIGH',
      statementA: {
        quoteId: firstQuote.id,
        label: 'Commercial / Timeline Cap',
        text: capParts ? `Requested cap: ${capParts}` : 'Constrained timeline/budget in brief',
      },
      statementB: {
        quoteId: firstQuote.id,
        label: 'Complex Scope',
        text: scopeLabel,
      },
      resolved: false,
      resolutionNote: null,
    });
    questions.unshift({
      id: `CQ-${String(questions.length + 1).padStart(2, '0')}`,
      risk: 'HIGH',
      question: `Can ${scopeLabel} be deferred to Phase 2${capParts ? ` to fit within ${capParts}` : ''}?`,
      whyItMatters: `Complex integrations or native builds (${scopeLabel}) typically exceed tight Phase 1 constraints.`,
      fieldType: 'choice',
      options: [`Defer ${scopeLabel} to Phase 2`, 'Expand timeline & budget for Phase 1'],
      suggestedAnswer: `Defer ${scopeLabel} to Phase 2`,
      linkedQuoteIds: [firstQuote.id],
      resolvesGapIds: [],
      resolvesConflictIds: [confId],
      draftBriefKey: 'constraints_and_budget',
      answer: '',
      resolved: false,
    });
  }

  // Ensure at least 3 prioritized clarification questions when brief is minimal
  if (!fullText.includes('page') && !fullText.includes('screen') && questions.length < 3) {
    const gapId = `REQ-${String(rIndex++).padStart(2, '0')}`;
    requirements.push({
      id: gapId,
      title: 'Pages, Screens & Content Responsibilities Missing',
      category: 'Deliverable',
      description: 'Client brief does not specify required pages, screens, or who provides copy and brand assets.',
      status: 'Missing',
      quoteIds: [],
      quote_id: null,
      exact_quote: null,
      clientResolution: null,
    });
    questions.push({
      id: `CQ-${String(questions.length + 1).padStart(2, '0')}`,
      risk: 'MED',
      question: 'Which pages/screens are required, and who will provide the copy, imagery, and brand assets?',
      whyItMatters: 'Clarifies deliverables and content ownership before design and development start.',
      fieldType: 'text',
      options: [],
      suggestedAnswer: 'Landing, Pricing, and Contact pages; client provides logo and copy.',
      linkedQuoteIds: [],
      resolvesGapIds: [gapId],
      resolvesConflictIds: [],
      draftBriefKey: 'content_and_responsibilities',
      answer: '',
      resolved: false,
    });
  }

  // Sort questions HIGH -> MED -> LOW
  const riskOrder = { HIGH: 0, MED: 1, LOW: 2 };
  questions.sort((a, b) => (riskOrder[a.risk] ?? 3) - (riskOrder[b.risk] ?? 3));

  const confirmedSentences = requirements
    .filter((r) => r.status === 'Confirmed')
    .map((r) => r.title);

  const draft_brief = {
    project_goal: confirmedSentences[0] || 'To be confirmed',
    pages_or_screens: 'To be confirmed',
    core_features: confirmedSentences.join('; ') || 'To be confirmed',
    constraints_and_budget: 'To be confirmed',
    timeline_and_deadline: 'To be confirmed',
    content_and_responsibilities: 'To be confirmed',
    definition_of_done: 'To be confirmed',
  };

  return {
    quotes,
    vague_terms,
    requirements,
    draft_brief,
    deliverables_checklist,
    conflicts,
    questions,
  };
}
