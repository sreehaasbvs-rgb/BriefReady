const GEMINI_MODELS = [
  'gemini-3.5-flash-lite',
  'gemini-2.5-flash-lite',
  'gemini-2.5-flash',
];

export const DRAFT_BRIEF_KEYS = [
  'project_goal',
  'pages_or_screens',
  'core_features',
  'constraints_and_budget',
  'timeline_and_deadline',
  'content_and_responsibilities',
  'definition_of_done',
];

export const BRIEF_RESPONSE_SCHEMA = {
  type: 'OBJECT',
  required: [
    'quotes',
    'requirements',
    'vague_terms',
    'draft_brief',
    'deliverables_checklist',
    'conflicts',
    'questions',
  ],
  properties: {
    quotes: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: ['id', 'text'],
        properties: {
          id: { type: 'STRING' },
          text: { type: 'STRING' },
        },
      },
    },
    requirements: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: [
          'id',
          'category',
          'title',
          'description',
          'status',
          'quote_id',
          'exact_quote',
        ],
        properties: {
          id: { type: 'STRING' },
          category: {
            type: 'STRING',
            enum: ['Deliverable', 'Feature', 'Constraint', 'Timeline', 'Responsibility'],
          },
          title: { type: 'STRING' },
          description: { type: 'STRING' },
          status: {
            type: 'STRING',
            enum: ['Confirmed', 'Unclear', 'Missing'],
          },
          quote_id: { type: 'STRING', nullable: true },
          exact_quote: { type: 'STRING', nullable: true },
        },
      },
    },
    vague_terms: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: ['id', 'term', 'reason', 'decision_needed'],
        properties: {
          id: { type: 'STRING' },
          term: { type: 'STRING' },
          reason: { type: 'STRING' },
          decision_needed: { type: 'STRING' },
        },
      },
    },
    draft_brief: {
      type: 'OBJECT',
      required: DRAFT_BRIEF_KEYS,
      properties: {
        project_goal: { type: 'STRING' },
        pages_or_screens: { type: 'STRING' },
        core_features: { type: 'STRING' },
        constraints_and_budget: { type: 'STRING' },
        timeline_and_deadline: { type: 'STRING' },
        content_and_responsibilities: { type: 'STRING' },
        definition_of_done: { type: 'STRING' },
      },
    },
    deliverables_checklist: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: ['id', 'item', 'status', 'quote_id', 'completed'],
        properties: {
          id: { type: 'STRING' },
          item: { type: 'STRING' },
          status: {
            type: 'STRING',
            enum: ['Confirmed', 'To be confirmed'],
          },
          quote_id: { type: 'STRING', nullable: true },
          completed: { type: 'BOOLEAN' },
        },
      },
    },
    conflicts: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: ['id', 'title', 'severity', 'statementA', 'statementB', 'resolved'],
        properties: {
          id: { type: 'STRING' },
          title: { type: 'STRING' },
          severity: { type: 'STRING', enum: ['HIGH', 'MED', 'LOW'] },
          statementA: {
            type: 'OBJECT',
            required: ['quoteId', 'label', 'text'],
            properties: {
              quoteId: { type: 'STRING' },
              label: { type: 'STRING' },
              text: { type: 'STRING' },
            },
          },
          statementB: {
            type: 'OBJECT',
            required: ['quoteId', 'label', 'text'],
            properties: {
              quoteId: { type: 'STRING' },
              label: { type: 'STRING' },
              text: { type: 'STRING' },
            },
          },
          resolved: { type: 'BOOLEAN' },
          resolutionNote: { type: 'STRING', nullable: true },
        },
      },
    },
    questions: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        required: [
          'id',
          'risk',
          'question',
          'whyItMatters',
          'fieldType',
          'options',
          'suggestedAnswer',
          'linkedQuoteIds',
          'resolvesGapIds',
          'resolvesConflictIds',
          'answer',
          'resolved',
        ],
        properties: {
          id: { type: 'STRING' },
          risk: { type: 'STRING', enum: ['HIGH', 'MED', 'LOW'] },
          question: { type: 'STRING' },
          whyItMatters: { type: 'STRING' },
          fieldType: { type: 'STRING', enum: ['choice', 'text'] },
          options: { type: 'ARRAY', items: { type: 'STRING' } },
          suggestedAnswer: { type: 'STRING' },
          linkedQuoteIds: { type: 'ARRAY', items: { type: 'STRING' } },
          resolvesGapIds: { type: 'ARRAY', items: { type: 'STRING' } },
          resolvesConflictIds: { type: 'ARRAY', items: { type: 'STRING' } },
          answer: { type: 'STRING' },
          resolved: { type: 'BOOLEAN' },
        },
      },
    },
  },
};

export function buildExtractionPrompt(rawText, clientAnswers = null) {
  const answersSection =
    clientAnswers && Object.keys(clientAnswers).length > 0
      ? `\n\nCLIENT CLARIFICATION ANSWERS SUBMITTED:\n${JSON.stringify(clientAnswers, null, 2)}\nIncorporate confirmed client answers into requirement statuses, resolve matching conflicts, and mark answered questions resolved=true.`
      : '';

  return `You are BriefReady's forensic requirement-intelligence engine. Analyze the raw client input below and return ONLY valid JSON matching the provided schema.

RAW CLIENT INPUT:
"""
${rawText}
"""${answersSection}

STRICT RULES:
1. STRICT STATUS CLASSIFICATION
  - Every extracted item in "requirements" (covering deliverables, features, constraints, dates, and responsibilities) MUST include:
    - id ("REQ-01", "REQ-02", ...)
    - category: "Deliverable" | "Feature" | "Constraint" | "Timeline" | "Responsibility"
    - title, description
    - status: "Confirmed" | "Unclear" | "Missing"
    - quote_id: e.g. "Q-01" for Confirmed/Unclear; strictly null for Missing
    - exact_quote: exact verbatim substring copied character-for-character from RAW CLIENT INPUT for Confirmed/Unclear; strictly null for Missing.
  - Mark "Confirmed" ONLY if the requirement is specific, unambiguous, and does NOT conflict with another requirement.
  - Mark "Unclear" if the requirement contains a vague term (e.g., "strict", "2 clicks", "modern", "ASAP"), lacks scope/technical details (e.g., "AI symptom checker" with no specs), OR contradicts another requirement.
  - Mark "Missing" (with quote_id: null, exact_quote: null) for EVERY critical brief dimension absent from the input — specifically check for missing: pages/screens, budget, deadline, content/asset ownership (who provides text/images/domain), and Definition of Done.

2. VAGUE TERM DETECTION
  - Extract ambiguous or subjective terms into "vague_terms" (e.g., "sleek", "modern", "ASAP", "quickly", "maybe", "simple", "nice", "some").
  - "term" MUST be an exact verbatim word/phrase from RAW CLIENT INPUT.
  - Include "reason" (one-line explanation of ambiguity) and "decision_needed" (concrete decision needed from the client).

3. DRAFT BRIEF (ZERO-ASSUMPTION RULE)
  - Populate "draft_brief" keys (project_goal, pages_or_screens, core_features, constraints_and_budget, timeline_and_deadline, content_and_responsibilities, definition_of_done) ONLY using details with status "Confirmed".
  - If a field has no confirmed information in RAW CLIENT INPUT, set its value strictly to the exact string "To be confirmed".

4. DELIVERABLES CHECKLIST
  - Populate "deliverables_checklist" with concrete deliverables (id: "DEL-01", item, status: "Confirmed" | "To be confirmed", quote_id, completed: false).

5. QUOTES, CONFLICTS & QUESTIONS
  - Keep "quotes" indexed as Q-01, Q-02, ... with exact verbatim substrings from RAW CLIENT INPUT.
  - Detect contradictions in "conflicts" (Statement A vs Statement B with quoteId references).
  - Generate risk-weighted clarification questions in "questions" (HIGH / MED / LOW) linked to quote IDs, gap IDs, and conflict IDs.`;
}

/**
 * Deterministic verification guard: ensures no hallucinated quotes or vague terms
 * reach the UI and enforces Zero-Assumption rules on draft_brief & deliverables_checklist.
 */
export function verifyBriefPayload(payload, rawText) {
  const safeRaw = String(rawText || '');
  const rawLower = safeRaw.toLowerCase();

  const containsVerbatim = (candidate) => {
    if (typeof candidate !== 'string') return false;
    const trimmed = candidate.trim();
    if (!trimmed) return false;
    return rawLower.includes(trimmed.toLowerCase());
  };

  // 1. Verify quotes
  const quotes = Array.isArray(payload?.quotes)
    ? payload.quotes.filter((q) => q && typeof q.id === 'string' && containsVerbatim(q.text))
    : [];

  // 2. Verify requirements & downgrade any unverified exact_quote
  const requirements = Array.isArray(payload?.requirements)
    ? payload.requirements.map((req, idx) => {
      const id = req?.id || `REQ-${String(idx + 1).padStart(2, '0')}`;
      const validCategories = [
        'Deliverable',
        'Feature',
        'Constraint',
        'Timeline',
        'Responsibility',
      ];
      const category = validCategories.includes(req?.category)
        ? req.category
        : 'Feature';

      if (req?.status === 'Missing') {
        return {
          id,
          category,
          title: String(req?.title || 'Missing Requirement'),
          description: String(req?.description || ''),
          status: 'Missing',
          quote_id: null,
          exact_quote: null,
        };
      }

      const quoteValid = containsVerbatim(req?.exact_quote);
      if (!quoteValid) {
        return {
          id,
          category,
          title: String(req?.title || 'Unverified Requirement'),
          description: String(req?.description || ''),
          status: 'Unclear',
          quote_id: req?.quote_id || null,
          exact_quote: null,
        };
      }

      const status = req?.status === 'Confirmed' ? 'Confirmed' : 'Unclear';
      return {
        id,
        category,
        title: String(req?.title || ''),
        description: String(req?.description || ''),
        status,
        quote_id: req?.quote_id || null,
        exact_quote: req.exact_quote,
      };
    })
    : [];

  // 3. Verify vague_terms[].term exists in raw input
  const vague_terms = Array.isArray(payload?.vague_terms)
    ? payload.vague_terms
      .filter((v) => v && containsVerbatim(v.term))
      .map((v, idx) => ({
        id: v.id || `V-${String(idx + 1).padStart(2, '0')}`,
        term: v.term,
        reason: String(v.reason || 'Subjective or ambiguous term.'),
        decision_needed: String(v.decision_needed || 'Clarify exact acceptance criteria.'),
      }))
    : [];

  // 4. Enforce Zero-Assumption rule on draft_brief
  const hasConfirmed = requirements.some((r) => r.status === 'Confirmed');
  const rawDraft =
    payload?.draft_brief && typeof payload.draft_brief === 'object'
      ? payload.draft_brief
      : {};
  const draft_brief = {};
  for (const key of DRAFT_BRIEF_KEYS) {
    const val = typeof rawDraft[key] === 'string' ? rawDraft[key].trim() : '';
    draft_brief[key] = !hasConfirmed || !val ? 'To be confirmed' : val;
  }

  // 5. Enforce deliverables_checklist shape
  const verifiedQuoteIds = new Set(quotes.map((q) => q.id));
  const deliverables_checklist = Array.isArray(payload?.deliverables_checklist)
    ? payload.deliverables_checklist.map((d, idx) => {
      const quoteId =
        d?.quote_id && verifiedQuoteIds.has(d.quote_id) ? d.quote_id : null;
      const status =
        d?.status === 'Confirmed' && quoteId !== null
          ? 'Confirmed'
          : 'To be confirmed';
      return {
        id: d?.id || `DEL-${String(idx + 1).padStart(2, '0')}`,
        item: String(d?.item || ''),
        status,
        quote_id: quoteId,
        completed: Boolean(d?.completed ?? false),
      };
    })
    : [];

  const conflicts = Array.isArray(payload?.conflicts) ? payload.conflicts : [];
  const questions = Array.isArray(payload?.questions) ? payload.questions : [];

  return {
    quotes,
    requirements,
    vague_terms,
    draft_brief,
    deliverables_checklist,
    conflicts,
    questions,
  };
}

export async function callGeminiBriefAnalyzer({ rawText, clientAnswers = null }) {
  const apiKey = process.env.GEMINI_API_KEY?.trim();
  if (!apiKey || apiKey === 'PASTE_YOUR_KEY_HERE') {
    throw new Error('GEMINI_API_KEY environment variable is not configured.');
  }

  const prompt = buildExtractionPrompt(rawText, clientAnswers);
  const body = JSON.stringify({
    contents: [{ role: 'user', parts: [{ text: prompt }] }],
    generationConfig: {
      temperature: 0,
      responseMimeType: 'application/json',
      responseSchema: BRIEF_RESPONSE_SCHEMA,
    },
  });

  let lastError = '';
  for (const model of GEMINI_MODELS) {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(apiKey)}`;
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body,
    });

    if (response.ok) {
      const data = await response.json();
      const rawJsonText = data?.candidates?.[0]?.content?.parts?.[0]?.text;
      if (!rawJsonText) throw new Error('Gemini API returned an empty response.');
      return verifyBriefPayload(JSON.parse(rawJsonText), rawText);
    }

    lastError = `Gemini API error (${response.status}): ${await response.text()}`;
    if (![404, 429, 503].includes(response.status)) break;
  }

  throw new Error(lastError);
}