const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '');

const DEFAULT_TIMEOUT_MS = 45000;

export class BriefApiError extends Error {
  constructor(message, status = 0, isTimeout = false) {
    super(message);
    this.name = 'BriefApiError';
    this.status = status;
    this.isTimeout = isTimeout;
  }
}

async function postJson(path, body, timeoutMs = DEFAULT_TIMEOUT_MS) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
      signal: controller.signal,
    });

    if (!response.ok) {
      let detail = `API returned status ${response.status}`;
      try {
        const json = await response.json();
        if (typeof json?.detail === 'string') {
          detail = json.detail;
        }
      } catch {
        // Non-JSON error body
      }
      throw new BriefApiError(detail, response.status, false);
    }

    return await response.json();
  } catch (err) {
    if (err?.name === 'AbortError') {
      throw new BriefApiError(
        `Request to ${path} timed out after ${timeoutMs / 1000}s`,
        408,
        true
      );
    }
    if (err instanceof BriefApiError) {
      throw err;
    }
    throw new BriefApiError(
      err?.message || 'Unable to reach BriefReady backend',
      0,
      false
    );
  } finally {
    clearTimeout(timer);
  }
}

export async function analyzeBrief(rawText) {
  return postJson('/api/analyze', { raw_text: rawText });
}

export async function reAuditBrief(sessionId, clientAnswers = {}) {
  return postJson('/api/re-audit', {
    session_id: sessionId,
    client_answers: clientAnswers,
  });
}

export { API_BASE_URL };
