const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '');

export const AUTH_TOKEN_KEY = 'briefready_auth_token';

export function getStoredToken() {
  return localStorage.getItem(AUTH_TOKEN_KEY);
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  } else {
    localStorage.removeItem(AUTH_TOKEN_KEY);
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

async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const token = options.skipAuth ? null : getStoredToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const response = await fetch(url, { ...options, headers });

  if (!response.ok) {
    let errorMessage = `Request failed (${response.status})`;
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
  signup: ({ full_name, email, password }) =>
    request('/api/v1/auth/signup', {
      method: 'POST',
      skipAuth: true,
      body: JSON.stringify({ full_name, email, password }),
    }),

  login: ({ email, password, remember_me = false }) =>
    request('/api/v1/auth/login', {
      method: 'POST',
      skipAuth: true,
      body: JSON.stringify({ email, password, remember_me }),
    }),

  logout: () =>
    request('/api/v1/auth/logout', {
      method: 'POST',
    }),

  getMe: () => request('/api/v1/auth/me'),

  updateMe: (full_name) =>
    request('/api/v1/auth/me', {
      method: 'PATCH',
      body: JSON.stringify({ full_name }),
    }),

  // Initial Analysis & Project Retrieval
  analyzeProject: (description) =>
    request('/api/v1/projects/analyze', {
      method: 'POST',
      body: JSON.stringify({ description }),
    }),

  getProjectAnalysis: (projectId) =>
    request(`/api/v1/projects/${projectId}`),

  // Question Review & Approval
  getQuestions: (projectId) =>
    request(`/api/v1/projects/${projectId}/questions`),

  getApprovedQuestions: (projectId) =>
    request(`/api/v1/projects/${projectId}/questions/approved`),

  addCustomQuestion: (projectId, { question_text, reason = 'Added by freelancer', related_requirement_id = null, field_type = 'Short text', options = null }) =>
    request(`/api/v1/projects/${projectId}/questions`, {
      method: 'POST',
      body: JSON.stringify({ question_text, reason, related_requirement_id, field_type, options }),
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
  getPublicForm: (token) =>
    request(`/api/v1/public/forms/${encodeURIComponent(token)}`, { skipAuth: true }),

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
    }),

  getLatestReanalysis: (projectId) =>
    request(`/api/v1/projects/${projectId}/reanalysis`),

  // Final Execution Report
  generateReport: (projectId, { project_name = null, regenerate = false } = {}) =>
    request(`/api/v1/projects/${projectId}/report`, {
      method: 'POST',
      body: JSON.stringify({ project_name, regenerate }),
    }),

  getReport: (projectId) =>
    request(`/api/v1/projects/${projectId}/report`),
};
