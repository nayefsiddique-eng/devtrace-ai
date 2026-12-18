import type { DecisionRecommendation, NegotiationStrategyOut, VendorSummary } from '../types';

const API_BASE = '/api';

export function getOrgId(): string {
  return localStorage.getItem('negotia_org_id') || 'org-acme-manufacturing';
}

export function setOrgId(orgId: string): void {
  localStorage.setItem('negotia_org_id', orgId);
  localStorage.removeItem('negotia_session_token');
}

export function getRole(): 'procurement_lead' | 'viewer' {
  const r = localStorage.getItem('negotia_role');
  return r === 'viewer' ? 'viewer' : 'procurement_lead';
}

export function setRole(role: 'procurement_lead' | 'viewer'): void {
  localStorage.setItem('negotia_role', role);
  localStorage.removeItem('negotia_session_token');
}

async function ensureSessionToken(): Promise<string> {
  const existing = localStorage.getItem('negotia_session_token');
  if (existing) return existing;

  const res = await fetch(`${API_BASE}/auth/session`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      user_id: 'rohan-new-lead',
      org_id: getOrgId(),
      role: getRole(),
    }),
  });
  if (!res.ok) {
    throw new Error('Failed to obtain authenticated session token.');
  }
  const data = await res.json();
  localStorage.setItem('negotia_session_token', data.access_token);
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
    localStorage.removeItem('negotia_session_token');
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
  listRequests: () => apiFetch<any[]>('/requests'),
  createRequest: (data: {
    title: string;
    category: string;
    quantity: number;
    budget_limit: number;
    delivery_deadline_days: number;
  }) => apiFetch<{ id: string }>('/requests', { method: 'POST', body: JSON.stringify(data) }),
  evaluateRequest: (requestId: string) =>
    apiFetch<DecisionRecommendation>(`/requests/${requestId}/evaluate`),
  runCounterfactual: (
    requestId: string,
    payload: {
      request_id: string;
      vendor_id: string;
      simulated_quoted_price?: number;
      simulated_delivery_days?: number;
      simulated_hidden_cost_override?: number;
      simulated_replacement_guarantee?: boolean;
    }
  ) =>
    apiFetch<DecisionRecommendation>(`/requests/${requestId}/counterfactual`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  approveRequest: (
    requestId: string,
    payload: { vendor_id: string; decision: 'approved' | 'rejected' | 'modified'; actor: string; note: string }
  ) =>
    apiFetch<any>(`/requests/${requestId}/approve`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  uploadQuotation: (requestId: string, file: File) => {
    const fd = new FormData();
    fd.append('request_id', requestId);
    fd.append('file', file);
    return apiFetch<any>('/quotations/upload', { method: 'POST', body: fd });
  },
  listVendors: () => apiFetch<VendorSummary[]>('/vendors'),
  getVendorDetail: (vendorId: string) => apiFetch<any>(`/vendors/${vendorId}`),
  listCommitments: () => apiFetch<any[]>('/commitments'),
  listOutcomes: () => apiFetch<any[]>('/outcomes'),
  recordOutcome: (payload: any) =>
    apiFetch<any>('/outcomes', { method: 'POST', body: JSON.stringify(payload) }),
  generateNegotiationStrategy: (payload: { request_id: string; vendor_id: string; objective: string }) =>
    apiFetch<NegotiationStrategyOut>('/negotiations/strategy', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  exploreMemory: (q: string) => apiFetch<any>(`/memory/explore?q=${encodeURIComponent(q)}`),
  getBenchmarks: () => apiFetch<any>('/benchmarks/results'),
  runBenchmarks: (modes: string[]) =>
    apiFetch<any>('/benchmarks/run', { method: 'POST', body: JSON.stringify({ modes }) }),
  demoSeed: () => apiFetch<any>('/demo/seed', { method: 'POST' }),
  demoRehabilitate: () => apiFetch<any>('/demo/rehabilitate', { method: 'POST' }),
  demoReset: () => apiFetch<any>('/demo/reset', { method: 'POST' }),
  getSettings: () => apiFetch<any>('/settings'),
};
