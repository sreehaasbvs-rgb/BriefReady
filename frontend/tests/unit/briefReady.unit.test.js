import { describe, expect, it } from 'vitest';
import {
  BRIEF_RESPONSE_SCHEMA,
  DRAFT_BRIEF_KEYS,
  verifyBriefPayload,
} from '../../api/_lib/geminiBrief.js';
import analyzeHandler from '../../api/analyze.js';
import {
  DRAFT_BRIEF_FIELDS,
  INITIAL_BRIEF_STATE,
  computeReadinessScore,
} from '../../src/data/mockBrief.js';
import {
  deriveBriefMetadata,
  runLocalForensicAnalysis,
} from '../../src/lib/localAnalyzer.js';

function createMockRes() {
  const res = {
    statusCode: 200,
    headers: {},
    body: null,
    setHeader(k, v) {
      this.headers[k] = v;
    },
    status(code) {
      this.statusCode = code;
      return this;
    },
    json(payload) {
      this.body = payload;
      return this;
    },
    end() {
      return this;
    },
  };
  return res;
}

describe('BriefReady Unit & API Tests', () => {
  it('Scenario 1: Minimal vague request flags vague_terms, avoids fabricated Confirmed items, and defaults draft_brief to To be confirmed', () => {
    const raw = 'Build a modern website quickly.';
    const result = runLocalForensicAnalysis([{ id: 'msg-1', body: raw }]);

    const terms = result.vague_terms.map((v) => v.term.toLowerCase());
    expect(terms).toContain('modern');
    expect(terms).toContain('quickly');

    const confirmed = result.requirements.filter((r) => r.status === 'Confirmed');
    expect(confirmed.length).toBe(0);

    expect(result.draft_brief.pages_or_screens).toBe('To be confirmed');
    expect(result.draft_brief.timeline_and_deadline).toBe('To be confirmed');
    expect(result.draft_brief.content_and_responsibilities).toBe('To be confirmed');
    expect(result.draft_brief.definition_of_done).toBe('To be confirmed');

    expect(result.questions.length).toBeGreaterThanOrEqual(3);

    const score = computeReadinessScore(result);
    expect(score).toBeLessThan(100);
  });

  it('Scenario 2: Contradictory & scope-creep request detects SSO vs guest checkout and budget/scope mismatch with HIGH risk questions first', () => {
    const raw =
      'Launch in 3 weeks with a $6,000 budget, must include mandatory SSO login before browsing, native iOS app, NetSuite ERP sync, and 1-click guest checkout without login.';
    const result = runLocalForensicAnalysis([{ id: 'msg-1', body: raw }]);

    const conflictTitles = result.conflicts.map((c) => c.title.toLowerCase());
    expect(conflictTitles.some((t) => t.includes('sso') && t.includes('guest checkout'))).toBe(
      true
    );
    expect(conflictTitles.some((t) => t.includes('budget') || t.includes('scope'))).toBe(true);

    expect(result.questions.length).toBeGreaterThan(0);
    expect(result.questions[0].risk).toBe('HIGH');
  });

  it('Scenario 3: Deterministic Quote-Lock Engine keeps valid verbatim quotes and downgrades hallucinated exact_quote to Unclear + null', () => {
    const raw = 'We need Stripe recurring billing and a sleek admin dashboard.';
    const mockGeminiOutput = {
      quotes: [
        { id: 'Q-01', text: 'Stripe recurring billing' },
        { id: 'Q-99', text: '99.99% SLA with GraphQL federation' },
      ],
      requirements: [
        {
          id: 'REQ-01',
          category: 'Feature',
          title: 'Stripe Billing',
          description: 'Recurring payments via Stripe',
          status: 'Confirmed',
          quote_id: 'Q-01',
          exact_quote: 'stripe recurring billing',
        },
        {
          id: 'REQ-02',
          category: 'Constraint',
          title: 'Hallucinated SLA',
          description: 'Invented SLA',
          status: 'Confirmed',
          quote_id: 'Q-99',
          exact_quote: '99.99% SLA with GraphQL federation',
        },
        {
          id: 'REQ-03',
          category: 'Timeline',
          title: 'Launch Date',
          description: 'No launch date provided',
          status: 'Missing',
          quote_id: 'Q-01',
          exact_quote: 'Stripe recurring billing',
        },
      ],
      vague_terms: [
        {
          id: 'V-01',
          term: 'sleek',
          reason: 'Subjective aesthetic term',
          decision_needed: 'Confirm layout style',
        },
        {
          id: 'V-02',
          term: 'nonexistent_phrase',
          reason: 'Should be filtered out',
          decision_needed: 'N/A',
        },
      ],
      draft_brief: {
        project_goal: 'Build Stripe recurring billing and admin dashboard',
        pages_or_screens: '',
        core_features: 'Stripe recurring billing',
      },
      deliverables_checklist: [
        {
          id: 'DEL-01',
          item: 'Stripe Recurring Billing',
          status: 'Confirmed',
          quote_id: 'Q-01',
          completed: false,
        },
      ],
      conflicts: [],
      questions: [],
    };

    const verified = verifyBriefPayload(mockGeminiOutput, raw);

    expect(verified.quotes.map((q) => q.id)).toEqual(['Q-01']);
    expect(verified.requirements[0].status).toBe('Confirmed');
    expect(verified.requirements[0].exact_quote).toBe('stripe recurring billing');

    // Hallucinated quote downgraded
    expect(verified.requirements[1].status).toBe('Unclear');
    expect(verified.requirements[1].exact_quote).toBeNull();

    // Missing item strictly nulls quote_id and exact_quote
    expect(verified.requirements[2].status).toBe('Missing');
    expect(verified.requirements[2].quote_id).toBeNull();
    expect(verified.requirements[2].exact_quote).toBeNull();

    // Vague terms filtered deterministically
    expect(verified.vague_terms).toHaveLength(1);
    expect(verified.vague_terms[0].term).toBe('sleek');

    // Draft brief enforces all 7 keys and "To be confirmed"
    expect(Object.keys(verified.draft_brief)).toEqual(DRAFT_BRIEF_KEYS);
    expect(verified.draft_brief.pages_or_screens).toBe('To be confirmed');
    expect(verified.draft_brief.timeline_and_deadline).toBe('To be confirmed');

    // JSON schema structure check
    expect(BRIEF_RESPONSE_SCHEMA.required).toContain('vague_terms');
    expect(BRIEF_RESPONSE_SCHEMA.required).toContain('draft_brief');
    expect(BRIEF_RESPONSE_SCHEMA.required).toContain('deliverables_checklist');
  });

  it('Scenario 7 (Unit): Readiness Score never hits 100% if any draft_brief field is To be confirmed or any HIGH risk question is unanswered', () => {
    const initialScore = computeReadinessScore(INITIAL_BRIEF_STATE);
    expect(initialScore).toBeGreaterThan(0);
    expect(initialScore).toBeLessThan(100);

    // Even if all requirements are Confirmed and all questions answered, 1 "To be confirmed" draft_brief field caps score <= 95
    const partialDraft = {
      ...INITIAL_BRIEF_STATE,
      requirements: INITIAL_BRIEF_STATE.requirements.map((r) => ({ ...r, status: 'Confirmed' })),
      questions: INITIAL_BRIEF_STATE.questions.map((q) => ({
        ...q,
        resolved: true,
        answer: 'Confirmed',
      })),
    };
    expect(computeReadinessScore(partialDraft)).toBeLessThanOrEqual(95);

    // Fill all 7 draft_brief fields -> 100%
    const fullDraft = { ...partialDraft, draft_brief: { ...partialDraft.draft_brief } };
    for (const { key } of DRAFT_BRIEF_FIELDS) {
      fullDraft.draft_brief[key] = 'Confirmed specification';
    }
    expect(computeReadinessScore(fullDraft)).toBe(100);
  });

  it('Scenario 8 (API & Boundary): /api/analyze rejects empty raw_text with 400 and handles very long & HTML/XSS strings safely', async () => {
    const reqEmpty = { method: 'POST', body: { raw_text: '   ' } };
    const resEmpty = createMockRes();
    await analyzeHandler(reqEmpty, resEmpty);
    expect(resEmpty.statusCode).toBe(400);

    const longInput = `${'<script>alert("xss")</script> '}Build a modern portal. `.repeat(200);
    expect(longInput.length).toBeGreaterThan(5000);
    const localOut = runLocalForensicAnalysis([{ id: 'msg-1', body: longInput }]);
    expect(localOut.requirements.length).toBeGreaterThan(0);
  });

  it('Filters greetings, sign-offs, and section headers from Confirmed requirements and avoids hardcoded demo text', () => {
    const raw = `Hi team,
Core requirements from today's call:
- Users can export PDF invoices.
Let's get started!`;
    const result = runLocalForensicAnalysis([{ id: 'msg-1', body: raw }]);
    const titles = result.requirements.map((r) => r.title.toLowerCase());

    expect(titles.some((t) => t.includes('hi team'))).toBe(false);
    expect(titles.some((t) => t.includes("today's call"))).toBe(false);
    expect(titles.some((t) => t.includes("let's get started"))).toBe(false);
    expect(titles.some((t) => t.includes('export pdf invoices'))).toBe(true);

    const allQuestionText = result.questions.map((q) => q.question).join(' ');
    expect(allQuestionText).not.toContain('NetSuite');
    expect(allQuestionText).not.toContain('$6,000');
    expect(allQuestionText).not.toContain('3-week');
  });

  it('Derives dynamic projectTitle and clientName for custom briefs instead of keeping Veloce defaults', () => {
    const raw = `Subject: Clinic Appointment Portal
From: Dr. Priya Nair <priya@careclinic.in>
We need online appointment booking and WhatsApp reminders.`;
    const meta = deriveBriefMetadata(raw, { project_goal: 'Build clinic booking portal' }, []);
    expect(meta.projectTitle).toBe('Clinic Appointment Portal');
    expect(meta.clientName).toBe('Dr. Priya Nair');
    expect(meta.projectTitle).not.toContain('Veloce');
    expect(meta.clientName).not.toContain('Maya Lin');
  });
});
