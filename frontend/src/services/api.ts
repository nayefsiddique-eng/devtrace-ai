import type { ChangeReviewAnalysis, DecisionStudioOut, RepositorySummary } from '../types';

const API_BASE = '/api';

export function getOrgId(): string {
  return localStorage.getItem('devtrace_org_id') || 'org-acme-engineering';
}

export function setOrgId(orgId: string): void {
  localStorage.setItem('devtrace_org_id', orgId);
  localStorage.removeItem('devtrace_session_token');
}

export function getRole(): 'engineering_lead' | 'viewer' {
  const r = localStorage.getItem('devtrace_role');
  return r === 'viewer' ? 'viewer' : 'engineering_lead';
}

export function setRole(role: 'engineering_lead' | 'viewer'): void {
  localStorage.setItem('devtrace_role', role);
  localStorage.removeItem('devtrace_session_token');
}

async function ensureSessionToken(): Promise<string> {
  const existing = localStorage.getItem('devtrace_session_token');
  if (existing) return existing;

  const res = await fetch(`${API_BASE}/auth/session`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: 'maya-new-engineer',
      org_id: getOrgId(),
      role: getRole(),
    }),
  });
  if (!res.ok) throw new Error('Failed to obtain authenticated session token.');
  const data = await res.json();
  localStorage.setItem('devtrace_session_token', data.access_token);
  return data.access_token;
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers || {});
  if (path !== '/health' && path !== '/auth/session') {
    const token = await ensureSessionToken();
    headers.set('Authorization', `Bearer ${token}`);
    headers.set('X-Org-Id', getOrgId());
  }
  if (!(init?.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  let res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (res.status === 401 && path !== '/auth/session') {
    localStorage.removeItem('devtrace_session_token');
    const fresh = await ensureSessionToken();
    headers.set('Authorization', `Bearer ${fresh}`);
    res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  }
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errBody.detail || `Request failed (${res.status})`);
  }
  return res.json();
}

export const api = {
  health: () => apiFetch<any>('/health'),
  dashboard: () => apiFetch<any>('/dashboard'),
  listRepositories: () => apiFetch<RepositorySummary[]>('/repositories'),
  importGithubRepo: (repo_full_name: string) =>
    apiFetch<any>('/repositories/import-github', {
      method: 'POST',
      body: JSON.stringify({ repo_full_name, max_items: 5 }),
    }),
  listReviews: () => apiFetch<any[]>('/reviews'),
  createReview: (payload: {
    repo_id: string;
    title: string;
    pr_number: string;
    component_path: string;
    diff_content: string;
  }) => apiFetch<any>('/reviews', { method: 'POST', body: JSON.stringify(payload) }),
  uploadCodeDiff: (repoId: string, title: string, file: File) => {
    const fd = new FormData();
    fd.append('repo_id', repoId);
    fd.append('title', title);
    fd.append('file', file);
    return apiFetch<any>('/reviews/upload', { method: 'POST', body: fd });
  },
  analyzeReview: (reviewId: string) => apiFetch<ChangeReviewAnalysis>(`/reviews/${reviewId}/analyze`),
  approveReview: (
    reviewId: string,
    payload: { decision: 'approved' | 'changes_requested' | 'rejected'; actor: string; note: string }
  ) =>
    apiFetch<any>(`/reviews/${reviewId}/approve`, { method: 'POST', body: JSON.stringify(payload) }),
  listIncidents: () => apiFetch<any[]>('/incidents'),
  recordIncident: (payload: any) =>
    apiFetch<any>('/incidents', { method: 'POST', body: JSON.stringify(payload) }),
  adviseDecision: (payload: { repo_id: string; title: string; proposed_change: string; constraints: string }) =>
    apiFetch<DecisionStudioOut>('/decisions/advise', { method: 'POST', body: JSON.stringify(payload) }),
  exploreMemory: (q: string) => apiFetch<any>(`/memory/explore?q=${encodeURIComponent(q)}`),
  getBenchmarks: () => apiFetch<any>('/benchmarks/results'),
  runBenchmarks: (modes: string[]) =>
    apiFetch<any>('/benchmarks/run', { method: 'POST', body: JSON.stringify({ modes }) }),
  demoReset: () => apiFetch<any>('/demo/reset', { method: 'POST' }),
  getSettings: () => apiFetch<any>('/settings'),
};
