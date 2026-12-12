const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '');

export const AUTH_TOKEN_KEY = 'briefready_auth_token';
export const AUTH_EXPIRES_AT_KEY = 'briefready_auth_expires_at';

function _readValidToken(storage) {
  const token = storage.getItem(AUTH_TOKEN_KEY);
  if (!token || token === 'null' || token === 'undefined') return null;
  const trimmed = token.trim();
  if (!trimmed) return null;

  const expiresAt = storage.getItem(AUTH_EXPIRES_AT_KEY);
  if (expiresAt) {
    const parsed = Date.parse(expiresAt);
    if (!Number.isNaN(parsed) && Date.now() >= parsed) {
      storage.removeItem(AUTH_TOKEN_KEY);
      storage.removeItem(AUTH_EXPIRES_AT_KEY);
      return null;
    }
  }
  return trimmed;
}

export function getStoredToken() {
  return _readValidToken(sessionStorage) || _readValidToken(localStorage);
}

export function clearStoredAuth() {
  sessionStorage.removeItem(AUTH_TOKEN_KEY);
  sessionStorage.removeItem(AUTH_EXPIRES_AT_KEY);
  localStorage.removeItem(AUTH_TOKEN_KEY);
  localStorage.removeItem(AUTH_EXPIRES_AT_KEY);
}

export function setStoredToken(token, { rememberMe = false, expiresAt = null } = {}) {
  clearStoredAuth();
  if (!token) return;

  const targetStorage = rememberMe ? localStorage : sessionStorage;
  targetStorage.setItem(AUTH_TOKEN_KEY, token);
  if (expiresAt) {
    targetStorage.setItem(AUTH_EXPIRES_AT_KEY, String(expiresAt));
  }
}

export class ApiError extends Error {
  constructor(message, status, detail = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.detail = detail;
  }
}

const DEFAULT_TIMEOUT_MS = 12000;
const LONG_TIMEOUT_MS = 60000;

async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const token = options.skipAuth ? null : getStoredToken();
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  const headers = {
    'Content-Type': 'application/json',
    'X-Language': localStorage.getItem('briefready_language') || 'en',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  let response;
  try {
    response = await fetch(url, {
      ...options,
      headers,
      signal: options.signal || controller.signal,
    });
  } catch (err) {
    if (err?.name === 'AbortError') {
      throw new ApiError(
        `Request timed out after ${Math.round(timeoutMs / 1000)}s. Please check that the BriefReady backend at ${API_BASE_URL} is responsive and try again.`,
        408,
        'timeout'
      );
    }
    throw new ApiError(
      `Unable to reach the BriefReady API at ${API_BASE_URL}. Please ensure the FastAPI backend is running.`,
      0,
      err?.message || null
    );
  } finally {
    clearTimeout(timeoutId);
  }

  if (!response.ok) {
    let errorMessage =
      response.status >= 500
        ? `The BriefReady server encountered an error (${response.status}). Please try again.`
        : `Request failed (${response.status})`;
    let detail = null;
    try {
      const payload = await response.json();
      detail = payload?.detail ?? payload;
      if (typeof detail === 'string') {
        errorMessage = detail;
      } else if (Array.isArray(detail) && detail[0]?.msg) {
        errorMessage = detail[0].msg;
      }
    } catch {
      // Response body was not JSON
    }
    throw new ApiError(errorMessage, response.status, detail);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  // Health
  healthCheck: () => request('/', { skipAuth: true }),

  // Authentication
  signup: ({ full_name, email, password, preferred_language }) =>
    request('/api/v1/auth/signup', {
      method: 'POST',
      skipAuth: true,
      body: JSON.stringify({
        full_name,
        email,
        password,
        preferred_language: preferred_language || localStorage.getItem('briefready_language') || 'en',
      }),
    }),

  login: ({ email, password, remember_me = false, preferred_language = null }) =>
    request('/api/v1/auth/login', {
      method: 'POST',
      skipAuth: true,
      body: JSON.stringify({ email, password, remember_me, preferred_language }),
    }),

  logout: () =>
    request('/api/v1/auth/logout', {
      method: 'POST',
    }),

  getMe: () => request('/api/v1/auth/me'),

  updateMe: (payload) =>
    request('/api/v1/auth/me', {
      method: 'PATCH',
      body: JSON.stringify(
        typeof payload === 'string' ? { full_name: payload } : payload
      ),
    }),

  // Projects & Initial Analysis
  listProjects: ({ search = '', status = '', sort_by = 'updated_at', order = 'desc' } = {}) => {
    const params = new URLSearchParams();
    if (search.trim()) params.set('search', search.trim());
    if (status && status !== 'All') params.set('status', status);
    if (sort_by) params.set('sort_by', sort_by);
    if (order) params.set('order', order);
    const qs = params.toString();
    return request(`/api/v1/projects${qs ? `?${qs}` : ''}`);
  },

  analyzeProject: (description, project_name = null, { input_language = 'auto', output_language = null } = {}) =>
    request('/api/v1/projects/analyze', {
      method: 'POST',
      timeoutMs: LONG_TIMEOUT_MS,
      body: JSON.stringify({
        description,
        project_name,
        input_language,
        ...(output_language ? { output_language } : {}),
      }),
    }),

  updateProjectLanguages: (projectId, payload) =>
    request(`/api/v1/projects/${projectId}/languages`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  getProjectAnalysis: (projectId) =>
    request(`/api/v1/projects/${projectId}`),

  approveRequirementsBaseline: (projectId, signed_off_by = null) =>
    request(`/api/v1/projects/${projectId}/requirements/approve`, {
      method: 'POST',
      body: JSON.stringify({ signed_off_by }),
    }),

  getRequirementImpact: (projectId) =>
    request(`/api/v1/projects/${projectId}/requirements/impact`),

  addRequirement: (projectId, payload) =>
    request(`/api/v1/projects/${projectId}/requirements`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  updateRequirement: (projectId, requirementId, payload) =>
    request(`/api/v1/projects/${projectId}/requirements/${requirementId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  deleteRequirement: (projectId, requirementId) =>
    request(`/api/v1/projects/${projectId}/requirements/${requirementId}`, {
      method: 'DELETE',
    }),

  deleteProject: (projectId) =>
    request(`/api/v1/projects/${projectId}`, {
      method: 'DELETE',
    }),

  // Question Review & Approval
  getQuestions: (projectId) =>
    request(`/api/v1/projects/${projectId}/questions`),

  getApprovedQuestions: (projectId) =>
    request(`/api/v1/projects/${projectId}/questions/approved`),

  addCustomQuestion: (projectId, { question_text, reason = 'Added by freelancer', related_requirement_id = null, field_type = 'Short text', options = null, priority = 'Medium' }) =>
    request(`/api/v1/projects/${projectId}/questions`, {
      method: 'POST',
      body: JSON.stringify({ question_text, reason, related_requirement_id, field_type, options, priority }),
    }),

  editQuestion: (projectId, questionId, payload) =>
    request(`/api/v1/projects/${projectId}/questions/${questionId}`, {
      method: 'PATCH',
      body: JSON.stringify(typeof payload === 'string' ? { question_text: payload } : payload),
    }),

  updateQuestionStatus: (projectId, questionId, status) =>
    request(`/api/v1/projects/${projectId}/questions/${questionId}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),

  updateQuestionPriority: (projectId, questionId, priority) =>
    request(`/api/v1/projects/${projectId}/questions/${questionId}/priority`, {
      method: 'PATCH',
      body: JSON.stringify({ priority }),
    }),

  updateAllQuestionStatuses: (projectId, status) =>
    request(`/api/v1/projects/${projectId}/questions/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),

  deleteQuestion: (projectId, questionId) =>
    request(`/api/v1/projects/${projectId}/questions/${questionId}`, {
      method: 'DELETE',
    }),

  // Form Generation & Shareable Links
  generateForm: (projectId, payload = null) =>
    request(`/api/v1/projects/${projectId}/form`, {
      method: 'POST',
      body: payload ? JSON.stringify(payload) : undefined,
    }),

  getForm: (projectId) =>
    request(`/api/v1/projects/${projectId}/form`),

  generateShareableLink: (projectId, expires_in_days = null) =>
    request(`/api/v1/projects/${projectId}/form/link`, {
      method: 'POST',
      body: expires_in_days ? JSON.stringify({ expires_in_days }) : undefined,
    }),

  getShareableLink: (projectId) =>
    request(`/api/v1/projects/${projectId}/form/link`),

  deactivateShareableLink: (projectId) =>
    request(`/api/v1/projects/${projectId}/form/link/deactivate`, {
      method: 'PATCH',
    }),

  getFormResponses: (projectId) =>
    request(`/api/v1/projects/${projectId}/form/responses`),

  // Public Client Form (Unauthenticated)
  getPublicForm: (token, lang = null) =>
    request(
      `/api/v1/public/forms/${encodeURIComponent(token)}${lang ? `?lang=${encodeURIComponent(lang)}` : ''}`,
      { skipAuth: true }
    ),

  submitPublicForm: (token, answers) =>
    request(`/api/v1/public/forms/${encodeURIComponent(token)}/submit`, {
      method: 'POST',
      skipAuth: true,
      body: JSON.stringify({ answers }),
    }),

  // Post-Clarification Reanalysis
  runReanalysis: (projectId) =>
    request(`/api/v1/projects/${projectId}/reanalyze`, {
      method: 'POST',
      timeoutMs: LONG_TIMEOUT_MS,
    }),

  getLatestReanalysis: (projectId) =>
    request(`/api/v1/projects/${projectId}/reanalysis`),

  // Final Execution Report
  generateReport: (projectId, { project_name = null, regenerate = false, output_language = null } = {}) =>
    request(`/api/v1/projects/${projectId}/report`, {
      method: 'POST',
      timeoutMs: LONG_TIMEOUT_MS,
      body: JSON.stringify({
        project_name,
        regenerate,
        ...(output_language ? { output_language } : {}),
      }),
    }),

  getReport: (projectId, lang = null) =>
    request(
      `/api/v1/projects/${projectId}/report${lang ? `?lang=${encodeURIComponent(lang)}` : ''}`
    ),
};
