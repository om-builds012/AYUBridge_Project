import type {
  DashboardStats,
  EmrExchangeResponse,
  HealthResponse,
  IntegrationStatus,
  MappingCompareResponse,
  MappingItem,
  NamasteImportResult,
  PaginatedMappingResponse,
  PaginatedTerminologyResponse,
  TerminologyDetail,
  TerminologySystem,
  TokenResponse,
  User,
  WhoSearchResponse,
} from '../types/api';

const TOKEN_KEY = 'ayubridge_access_token';
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '') || '';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      if (typeof data.detail === 'string') {
        message = data.detail;
      } else if (Array.isArray(data.errors) && data.errors.length > 0) {
        message = data.errors.map((e: { msg?: string }) => e.msg).filter(Boolean).join('; ') || message;
      }
    } catch {
      // ignore non-json error body
    }
    throw new ApiError(message, response.status);
  }

  return (await response.json()) as T;
}

export const api = {
  health: () => request<HealthResponse>('/api/health'),

  register: (payload: { email: string; full_name: string; organization: string; password: string }) =>
    request<TokenResponse>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  login: (payload: { email: string; password: string }) =>
    request<TokenResponse>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  me: () => request<User>('/api/auth/me'),

  logout: () => request<{ message: string }>('/api/auth/logout', { method: 'POST' }),

  dashboardStats: () => request<DashboardStats>('/api/dashboard/stats'),

  listSystems: () => request<TerminologySystem[]>('/api/terminology/systems'),

  searchTerminology: (params: {
    q?: string;
    system?: string;
    mapping_status?: string;
    branch?: string;
    sort_by?: string;
    sort_dir?: string;
    page?: number;
    page_size?: number;
  }) => {
    const sp = new URLSearchParams();
    if (params.q) sp.set('q', params.q);
    if (params.system) sp.set('system', params.system);
    if (params.mapping_status) sp.set('mapping_status', params.mapping_status);
    if (params.branch) sp.set('branch', params.branch);
    if (params.sort_by) sp.set('sort_by', params.sort_by);
    if (params.sort_dir) sp.set('sort_dir', params.sort_dir);
    if (params.page) sp.set('page', String(params.page));
    if (params.page_size) sp.set('page_size', String(params.page_size));
    return request<PaginatedTerminologyResponse>(`/api/terminology/search?${sp.toString()}`);
  },

  getTerminologyDetail: (id: number) => request<TerminologyDetail>(`/api/terminology/${id}`),

  searchMappings: (params: {
    q?: string;
    status?: string;
    source_system?: string;
    page?: number;
    page_size?: number;
  }) => {
    const sp = new URLSearchParams();
    if (params.q) sp.set('q', params.q);
    if (params.status) sp.set('status', params.status);
    if (params.source_system) sp.set('source_system', params.source_system);
    if (params.page) sp.set('page', String(params.page));
    if (params.page_size) sp.set('page_size', String(params.page_size));
    return request<PaginatedMappingResponse>(`/api/mappings/search?${sp.toString()}`);
  },

  compareMapping: (payload: {
    source_system: string;
    target_system: string;
    query: string;
    source_code?: string;
  }) =>
    request<MappingCompareResponse>('/api/mappings/compare', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  createMapping: (payload: {
    source_record_id: number;
    target_record_id: number | null;
    mapping_status: string;
    relationship_type: string;
    explanation: string;
    evidence_reference: string;
  }) =>
    request<MappingItem>('/api/mappings', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  integrationsStatus: () => request<IntegrationStatus>('/api/integrations/status'),

  searchWhoIcd11: (q: string, chapter = '26') => {
    const sp = new URLSearchParams({ q, chapter });
    return request<WhoSearchResponse>(`/api/integrations/who-icd11/search?${sp.toString()}`);
  },

  importNamasteDataset: (file: File, sourceReference: string, markAsDemo: boolean) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('source_reference', sourceReference);
    formData.append('mark_as_demo', String(markAsDemo));
    return request<NamasteImportResult>('/api/integrations/namaste/import', {
      method: 'POST',
      body: formData,
    });
  },

  simulateEmrExchange: (payload: {
    emr_system_name: string;
    encounter_reference: string;
    terminology_code: string;
    include_target_mapping: boolean;
  }) =>
    request<EmrExchangeResponse>('/api/integrations/emr/exchange', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getAuditLogs: (limit = 25) =>
    request<{
      items: Array<{
        id: number;
        user_id: number | null;
        action: string;
        resource_type: string;
        resource_id: string;
        status: string;
        ip_address: string;
        details: Record<string, unknown>;
        created_at: string;
      }>;
      total: number;
    }>(`/api/admin/audit-logs?limit=${limit}`),
};
