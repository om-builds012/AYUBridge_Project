export type UserRole = 'admin' | 'user';

export interface User {
  id: number;
  email: string;
  full_name: string;
  organization: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: User;
}

export type MappingStatus = 'validated' | 'partial' | 'unmapped' | 'unverified';

export interface TerminologySystem {
  id: number;
  code: string;
  name: string;
  version: string;
  authority: string;
  description: string;
  source_url: string;
  is_demo_data: boolean;
}

export interface TerminologyItem {
  id: number;
  terminology_name: string;
  system_code: string;
  medical_term: string;
  native_term: string;
  system_branch: string;
  terminology_code: string;
  mapped_code: string | null;
  mapped_term: string | null;
  mapping_status: MappingStatus;
  source: string;
  source_url: string;
  description: string;
  synonyms: string[];
  is_demo_data: boolean;
  is_live_api: boolean;
  disclaimer: string;
}

export interface MappingSummary {
  id: number;
  mapping_status: MappingStatus;
  relationship_type: string;
  target_system: string | null;
  target_code: string | null;
  target_term: string | null;
  explanation: string;
  evidence_reference: string;
  source_name: string;
  is_demo_data: boolean;
}

export interface TerminologyDetail extends TerminologyItem {
  created_at: string;
  updated_at: string;
  mappings: MappingSummary[];
}

export interface PaginatedTerminologyResponse {
  items: TerminologyItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  data_mode: string;
  disclaimer: string;
}

export interface MappingConceptSummary {
  id: number;
  system_code: string;
  terminology_name: string;
  terminology_code: string;
  medical_term: string;
  native_term: string;
  system_branch: string;
  description: string;
  source_reference: string;
  is_demo_data: boolean;
}

export interface MappingItem {
  id: number;
  terminology_name: string;
  medical_term: string;
  terminology_code: string;
  mapped_code: string | null;
  mapped_term: string | null;
  target_system_code: string | null;
  mapping_status: MappingStatus;
  relationship_type: string;
  explanation: string;
  evidence_reference: string;
  source: string;
  source_type: string;
  is_official: boolean;
  is_demo_data: boolean;
  source_concept: MappingConceptSummary;
  target_concept: MappingConceptSummary | null;
  created_at: string;
  updated_at: string;
}

export interface PaginatedMappingResponse {
  items: MappingItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface MappingCompareResponse {
  query: string;
  source_system: string;
  target_system: string;
  matched_source: MappingConceptSummary | null;
  matched_target: MappingConceptSummary | null;
  mapping_status: MappingStatus;
  relationship_type: string;
  equivalent_found: boolean;
  explanation: string;
  evidence_reference: string;
  source: string;
  is_demo_data: boolean;
  disclaimer: string;
  standardized_payload: Record<string, string | boolean | null>;
}

export interface RecentSearchItem {
  id: number;
  query_text: string;
  system_filter: string;
  status_filter: string;
  result_count: number;
  data_mode: string;
  created_at: string;
}

export interface RecentActivityItem {
  id: number;
  terminology_code: string;
  medical_term: string;
  mapped_code: string | null;
  mapping_status: MappingStatus;
  source: string;
  updated_at: string;
}

export interface DashboardStats {
  total_terminology_records: number;
  namaste_records: number;
  icd11_tm2_records: number;
  total_mappings: number;
  validated_mappings: number;
  partial_mappings: number;
  unmapped_terms: number;
  unverified_mappings: number;
  mapping_coverage_percent: number;
  recent_searches: RecentSearchItem[];
  recent_mapping_activities: RecentActivityItem[];
  data_mode: string;
}

export interface IntegrationStatus {
  who_icd11: {
    configured: boolean;
    mode: string;
    api_base_url: string;
    release_id: string;
    linearization: string;
    configuration_instructions: string[];
  };
  namaste: {
    dataset_path_configured: boolean;
    dataset_path: string | null;
    allow_demo_dataset: boolean;
    total_namaste_records: number;
    mode: string;
    supported_formats: string[];
  };
  standards_notice: string;
}

export interface WhoSearchResultItem {
  terminology_name: string;
  terminology_code: string;
  medical_term: string;
  chapter: string;
  mapped_code: string | null;
  mapping_status: string;
  source: string;
  source_url: string;
  is_live_api: boolean;
  is_demo_data: boolean;
  score?: number | null;
}

export interface WhoSearchResponse {
  query: string;
  mode: string;
  is_live_api: boolean;
  cached: boolean;
  warning?: string | null;
  results: WhoSearchResultItem[];
}

export interface NamasteImportResult {
  imported_count: number;
  updated_count: number;
  skipped_duplicates: number;
  invalid_rows: string[];
  source_reference: string;
  is_demo_data: boolean;
}

export interface EmrExchangeResponse {
  emr_system_name: string;
  encounter_reference: string;
  phi_stored: boolean;
  exchange_timestamp: string;
  interoperability_payload: Record<string, unknown>;
  standards_disclaimer: string;
}

export interface HealthResponse {
  status: string;
  service: string;
  environment: string;
  timestamp: string;
  database: {
    connected: boolean;
    terminology_records: number;
    mapping_relationships: number;
  };
  integrations: {
    who_icd11_mode: string;
    namaste_mode: string;
  };
  phi_storage: string;
}
