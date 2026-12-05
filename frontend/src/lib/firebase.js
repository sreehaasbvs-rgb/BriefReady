import { getApps, initializeApp } from 'firebase/app';
import {
  doc,
  getFirestore,
  onSnapshot,
  serverTimestamp,
  setDoc,
} from 'firebase/firestore';

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || '',
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || '',
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || '',
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || '',
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || '',
  appId: import.meta.env.VITE_FIREBASE_APP_ID || '',
};

export const isFirebaseConfigured = Boolean(
  firebaseConfig.apiKey && firebaseConfig.projectId
);

let app = null;
let db = null;

if (isFirebaseConfigured) {
  app = getApps().length > 0 ? getApps()[0] : initializeApp(firebaseConfig);
  db = getFirestore(app);
}

export { app, db };

export function subscribeToSession(sessionId, onUpdate, onError) {
  if (!db || !sessionId) {
    return () => {};
  }

  const sessionRef = doc(db, 'sessions', String(sessionId));
  return onSnapshot(
    sessionRef,
    (snapshot) => {
      if (snapshot.exists()) {
        onUpdate(snapshot.data());
      }
    },
    (err) => {
      if (onError) onError(err);
    }
  );
}

export async function syncSessionAnswersToFirestore(sessionId, answersByQuestionId, nextState = null) {
  if (!db || !sessionId) {
    return { synced: false, reason: 'firebase_not_configured' };
  }

  const sessionRef = doc(db, 'sessions', String(sessionId));
  await setDoc(
    sessionRef,
    {
      sessionId: String(sessionId),
      clientAnswers: answersByQuestionId,
      ...(nextState
        ? {
            requirements: nextState.requirements,
            conflicts: nextState.conflicts,
            questions: nextState.questions,
            ...(nextState.draft_brief ? { draft_brief: nextState.draft_brief } : {}),
            ...(nextState.deliverables_checklist
              ? { deliverables_checklist: nextState.deliverables_checklist }
              : {}),
          }
        : {}),
      updatedAt: serverTimestamp(),
      lastClientSubmissionAt: new Date().toISOString(),
    },
    { merge: true }
  );

  return { synced: true };
}
