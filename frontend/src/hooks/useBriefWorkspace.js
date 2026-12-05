import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { toast } from 'sonner';
import {
  INITIAL_BRIEF_STATE,
  STORAGE_KEY,
  computeReadinessScore,
} from '@/data/mockBrief';
import { analyzeBrief, reAuditBrief } from '@/lib/api';
import {
  deriveBriefMetadata,
  isSampleTranscript,
  runLocalForensicAnalysis,
} from '@/lib/localAnalyzer';
import {
  isFirebaseConfigured,
  subscribeToSession,
  syncSessionAnswersToFirestore,
} from '@/lib/firebase';

function loadInitialState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return INITIAL_BRIEF_STATE;
    const parsed = JSON.parse(raw);
    if (
      parsed &&
      Array.isArray(parsed.requirements) &&
      parsed.draft_brief &&
      Array.isArray(parsed.deliverables_checklist)
    ) {
      return parsed;
    }
  } catch {
    // Ignore malformed localStorage
  }
  return INITIAL_BRIEF_STATE;
}

function normalizeRequirements(reqs) {
  return (reqs || []).map((r) => {
    const quoteIds = Array.isArray(r.quoteIds)
      ? r.quoteIds
      : r.quote_id
        ? [r.quote_id]
        : [];
    return {
      ...r,
      description: r.description || r.summary || '',
      quoteIds: r.status === 'Missing' ? [] : quoteIds,
    };
  });
}

function mergeAnswersIntoState(prev, answersByQuestionId) {
  const gapResolutions = {};
  const conflictResolutions = {};
  const draftUpdates = {};

  const nextQuestions = prev.questions.map((q) => {
    const answer = (answersByQuestionId[q.id] || q.answer || '').trim();
    if (!answer) return q;

    for (const reqId of q.resolvesGapIds || []) {
      gapResolutions[reqId] = answer;
    }
    for (const confId of q.resolvesConflictIds || []) {
      conflictResolutions[confId] = answer;
    }
    if (q.draftBriefKey) {
      draftUpdates[q.draftBriefKey] = answer;
    }

    return {
      ...q,
      answer,
      resolved: true,
    };
  });

  const nextRequirements = prev.requirements.map((req) =>
    gapResolutions[req.id]
      ? {
          ...req,
          status: 'Confirmed',
          clientResolution: gapResolutions[req.id],
        }
      : req
  );

  const nextConflicts = prev.conflicts.map((conf) =>
    conflictResolutions[conf.id]
      ? {
          ...conf,
          resolved: true,
          resolutionNote: `Client confirmed: ${conflictResolutions[conf.id]}`,
        }
      : conf
  );

  const nextDraftBrief = { ...(prev.draft_brief || {}) };
  for (const [key, val] of Object.entries(draftUpdates)) {
    if (!nextDraftBrief[key] || nextDraftBrief[key] === 'To be confirmed') {
      nextDraftBrief[key] = val;
    }
  }

  const nextDeliverables = (prev.deliverables_checklist || []).map((d) => {
    if (d.status === 'To be confirmed' && Object.keys(answersByQuestionId).length > 0) {
      return {
        ...d,
        status: 'Confirmed',
      };
    }
    return d;
  });

  return {
    ...prev,
    questions: nextQuestions,
    requirements: nextRequirements,
    conflicts: nextConflicts,
    draft_brief: nextDraftBrief,
    deliverables_checklist: nextDeliverables,
    lastAuditedAt: new Date().toISOString(),
  };
}

export function useBriefWorkspace() {
  const [briefState, setBriefState] = useState(loadInitialState);
  const [isAuditing, setIsAuditing] = useState(false);
  const [apiFallbackMessage, setApiFallbackMessage] = useState('');
  const [clientSyncNotice, setClientSyncNotice] = useState('');
  const [hasPendingClientAnswers, setHasPendingClientAnswers] = useState(false);
  const [syncPulse, setSyncPulse] = useState(false);
  const pulseTimerRef = useRef(null);
  const lastSubmissionRef = useRef(null);

  const triggerSyncPulse = useCallback(() => {
    setSyncPulse(true);
    if (pulseTimerRef.current) clearTimeout(pulseTimerRef.current);
    pulseTimerRef.current = setTimeout(() => setSyncPulse(false), 2000);
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(briefState));
    } catch {
      // Ignore storage quota errors
    }
  }, [briefState]);

  useEffect(() => {
    const handleStorage = (e) => {
      if (e.key === STORAGE_KEY && e.newValue) {
        try {
          const next = JSON.parse(e.newValue);
          setBriefState(next);
          const answeredCount = (next.questions || []).filter((q) => q.resolved).length;
          if (answeredCount > 0) {
            const msg = `Client submitted ${answeredCount} clarification(s) — click Re-Audit to update the brief.`;
            setHasPendingClientAnswers(true);
            setClientSyncNotice(msg);
            toast.success(msg);
          }
          triggerSyncPulse();
        } catch {
          // Ignore
        }
      }
    };
    window.addEventListener('storage', handleStorage);
    return () => window.removeEventListener('storage', handleStorage);
  }, [triggerSyncPulse]);

  // Firestore real-time session subscription
  useEffect(() => {
    if (!isFirebaseConfigured || !briefState.sessionId) return undefined;

    const unsubscribe = subscribeToSession(
      briefState.sessionId,
      (remoteData) => {
        if (!remoteData) return;
        const remoteStamp = remoteData.lastClientSubmissionAt || null;
        if (remoteStamp && remoteStamp === lastSubmissionRef.current) {
          return;
        }
        let syncedCount = 0;
        setBriefState((prev) => {
          let next = prev;
          if (remoteData.clientAnswers && Object.keys(remoteData.clientAnswers).length > 0) {
            syncedCount = Object.keys(remoteData.clientAnswers).length;
            next = mergeAnswersIntoState(next, remoteData.clientAnswers);
          }
          if (remoteData.draft_brief) {
            next = { ...next, draft_brief: { ...next.draft_brief, ...remoteData.draft_brief } };
          }
          if (Array.isArray(remoteData.deliverables_checklist)) {
            next = { ...next, deliverables_checklist: remoteData.deliverables_checklist };
          }
          return next;
        });
        triggerSyncPulse();
        if (syncedCount > 0) {
          const msg = `Client submitted ${syncedCount} clarification(s) — click Re-Audit to update the brief.`;
          setHasPendingClientAnswers(true);
          setClientSyncNotice(msg);
          toast.success(msg);
        } else {
          toast.success('Live sync: workspace updated from Firestore');
        }
      },
      () => {
        // Non-fatal Firestore listener error
      }
    );

    return () => unsubscribe();
  }, [briefState.sessionId, triggerSyncPulse]);

  useEffect(() => {
    return () => {
      if (pulseTimerRef.current) clearTimeout(pulseTimerRef.current);
    };
  }, []);

  const readinessScore = useMemo(
    () => computeReadinessScore(briefState),
    [briefState]
  );

  const loadSample = useCallback(() => {
    setApiFallbackMessage('');
    setClientSyncNotice('');
    setHasPendingClientAnswers(false);
    setBriefState(INITIAL_BRIEF_STATE);
  }, []);

  const updateDraftBriefField = useCallback((key, value) => {
    setBriefState((prev) => ({
      ...prev,
      draft_brief: {
        ...(prev.draft_brief || {}),
        [key]: value,
      },
    }));
  }, []);

  const toggleDeliverable = useCallback((id) => {
    setBriefState((prev) => ({
      ...prev,
      deliverables_checklist: (prev.deliverables_checklist || []).map((d) =>
        d.id === id ? { ...d, completed: !d.completed } : d
      ),
    }));
  }, []);

  const updateDeliverableTitle = useCallback((id, item) => {
    setBriefState((prev) => ({
      ...prev,
      deliverables_checklist: (prev.deliverables_checklist || []).map((d) =>
        d.id === id ? { ...d, item } : d
      ),
    }));
  }, []);

  const addDeliverable = useCallback(() => {
    setBriefState((prev) => {
      const list = prev.deliverables_checklist || [];
      const nextId = `DEL-${String(list.length + 1).padStart(2, '0')}`;
      return {
        ...prev,
        deliverables_checklist: [
          ...list,
          {
            id: nextId,
            item: 'New deliverable item',
            status: 'To be confirmed',
            quote_id: null,
            completed: false,
          },
        ],
      };
    });
  }, []);

  const deleteDeliverable = useCallback((id) => {
    setBriefState((prev) => ({
      ...prev,
      deliverables_checklist: (prev.deliverables_checklist || []).filter(
        (d) => d.id !== id
      ),
    }));
  }, []);

  const applyClientAnswers = useCallback(
    async (answersByQuestionId) => {
      let computedNextState = null;
      const submittedCount = Object.values(answersByQuestionId || {}).filter((v) =>
        String(v || '').trim()
      ).length;

      setBriefState((prev) => {
        computedNextState = mergeAnswersIntoState(prev, answersByQuestionId);
        return computedNextState;
      });
      triggerSyncPulse();

      if (submittedCount > 0) {
        const msg = `Client submitted ${submittedCount} clarification(s) — click Re-Audit to update the brief.`;
        setHasPendingClientAnswers(true);
        setClientSyncNotice(msg);
        toast.success(msg);
      }

      try {
        if (isFirebaseConfigured) {
          lastSubmissionRef.current = new Date().toISOString();
          await syncSessionAnswersToFirestore(
            briefState.sessionId,
            answersByQuestionId,
            computedNextState
          );
        }
      } catch {
        toast.warning('Saved locally; Firestore sync unavailable right now.');
      }
    },
    [briefState.sessionId, triggerSyncPulse]
  );

  const simulateClientReply = useCallback(() => {
    const simulated = {};
    for (const q of briefState.questions) {
      if (!q.resolved) {
        simulated[q.id] = q.suggestedAnswer || q.options?.[0] || 'Confirmed by client.';
      }
    }
    if (Object.keys(simulated).length === 0) return;
    applyClientAnswers(simulated);
  }, [briefState.questions, applyClientAnswers]);

  const reAudit = useCallback(
    async (overrideRawText = null) => {
      setIsAuditing(true);
      setApiFallbackMessage('');

      const nextMessages =
        typeof overrideRawText === 'string'
          ? [
              {
                id: 'msg-1',
                sender: 'Client Brief Input',
                channel: 'Direct Input',
                timestamp: 'Just now',
                body: overrideRawText,
              },
            ]
          : briefState.rawMessages;

      if (typeof overrideRawText === 'string') {
        setBriefState((prev) => ({
          ...prev,
          rawMessages: nextMessages,
        }));
      }

      const rawText = nextMessages.map((m) => m.body).join('\n\n');
      const answersMap = {};
      if (typeof overrideRawText !== 'string') {
        for (const q of briefState.questions) {
          if (q.answer) answersMap[q.id] = q.answer;
        }
      }

      try {
        const hasAnswers = Object.keys(answersMap).length > 0;
        const result = hasAnswers
          ? await reAuditBrief(briefState.sessionId, answersMap)
          : await analyzeBrief(rawText);

        if (result && Array.isArray(result.requirements)) {
          const isSample = isSampleTranscript(nextMessages);
          const meta = !isSample
            ? deriveBriefMetadata(rawText, result.draft_brief, result.requirements)
            : null;

          setBriefState((prev) => ({
            ...prev,
            ...(meta ? meta : {}),
            rawMessages: nextMessages,
            requirements: normalizeRequirements(result.requirements),
            vague_terms: Array.isArray(result.vague_terms)
              ? result.vague_terms
              : prev.vague_terms || [],
            draft_brief: result.draft_brief || prev.draft_brief,
            deliverables_checklist: Array.isArray(result.deliverables_checklist)
              ? result.deliverables_checklist
              : prev.deliverables_checklist,
            conflicts: Array.isArray(result.conflicts) ? result.conflicts : prev.conflicts,
            questions: Array.isArray(result.questions) ? result.questions : prev.questions,
            quotes: Array.isArray(result.quotes) ? result.quotes : prev.quotes,
            lastAuditedAt: new Date().toISOString(),
          }));
          toast.success('Live backend extraction complete');
        } else {
          setBriefState((prev) => ({
            ...prev,
            rawMessages: nextMessages,
            lastAuditedAt: new Date().toISOString(),
          }));
          toast.success('Extraction complete');
        }
      } catch (err) {
        console.error('[BriefReady API Error]', {
          status: err?.status ?? 0,
          isTimeout: Boolean(err?.isTimeout),
          message: err?.message || String(err),
        });

        const isSample = isSampleTranscript(nextMessages);
        if (!isSample) {
          const localResult = runLocalForensicAnalysis(nextMessages);
          const normalizedReqs = normalizeRequirements(localResult.requirements);
          const meta = deriveBriefMetadata(rawText, localResult.draft_brief, normalizedReqs);
          setBriefState((prev) => ({
            ...prev,
            ...meta,
            rawMessages: nextMessages,
            quotes: localResult.quotes,
            vague_terms: localResult.vague_terms || [],
            requirements: normalizedReqs,
            draft_brief: localResult.draft_brief,
            deliverables_checklist: localResult.deliverables_checklist,
            conflicts: localResult.conflicts,
            questions: localResult.questions,
            lastAuditedAt: new Date().toISOString(),
          }));
        } else {
          setBriefState((prev) => ({
            ...prev,
            rawMessages: nextMessages,
            lastAuditedAt: new Date().toISOString(),
          }));
        }

        const reason = err?.isTimeout
          ? 'Backend timed out — ran local forensic analyzer fallback.'
          : err?.status
            ? `Backend error (${err.status}): ${err.message} — ran local forensic analyzer fallback.`
            : 'Backend offline — ran local forensic analyzer fallback.';
        console.warn('[BriefReady Fallback]', reason);
      } finally {
        setHasPendingClientAnswers(false);
        setClientSyncNotice('');
        setIsAuditing(false);
      }
    },
    [briefState.rawMessages, briefState.questions, briefState.sessionId]
  );

  return {
    briefState,
    readinessScore,
    isAuditing,
    apiFallbackMessage,
    dismissFallbackMessage: () => setApiFallbackMessage(''),
    clientSyncNotice,
    dismissClientSyncNotice: () => setClientSyncNotice(''),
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
  };
}
