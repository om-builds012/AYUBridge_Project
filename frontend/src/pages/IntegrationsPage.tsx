import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  Globe,
  Loader2,
  Send,
  ShieldCheck,
  Upload,
} from 'lucide-react';
import { AppShell } from '../components/AppShell';
import { DataSourceBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { api } from '../lib/api';
import type {
  EmrExchangeResponse,
  IntegrationStatus,
  NamasteImportResult,
  WhoSearchResponse,
} from '../types/api';

export const IntegrationsPage: React.FC = () => {
  const { user } = useAuth();
  const [statusData, setStatusData] = useState<IntegrationStatus | null>(null);
  const [statusLoading, setStatusLoading] = useState(true);

  // WHO ICD-11 Search state
  const [whoQuery, setWhoQuery] = useState('febrile');
  const [whoChapter, setWhoChapter] = useState('26');
  const [whoLoading, setWhoLoading] = useState(false);
  const [whoResult, setWhoResult] = useState<WhoSearchResponse | null>(null);
  const [whoError, setWhoError] = useState<string | null>(null);

  // NAMASTE Upload state
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [sourceRef, setSourceRef] = useState('Uploaded NAMASTE Dataset');
  const [markAsDemo, setMarkAsDemo] = useState(true);
  const [importing, setImporting] = useState(false);
  const [importResult, setImportResult] = useState<NamasteImportResult | null>(null);
  const [importError, setImportError] = useState<string | null>(null);

  // EMR Exchange Simulator state
  const [emrName, setEmrName] = useState('Hospital Sandbox EMR v2');
  const [encounterRef, setEncounterRef] = useState('ENC-SYNTH-2026-001');
  const [termCode, setTermCode] = useState('DEMO-NAM-AYU-001');
  const [emrLoading, setEmrLoading] = useState(false);
  const [emrResult, setEmrResult] = useState<EmrExchangeResponse | null>(null);
  const [emrError, setEmrError] = useState<string | null>(null);

  // Admin Audit Logs
  const [auditItems, setAuditItems] = useState<
    Array<{ id: number; action: string; resource_type: string; resource_id: string; status: string; created_at: string }>
  >([]);

  const loadStatus = () => {
    setStatusLoading(true);
    api
      .integrationsStatus()
      .then(setStatusData)
      .finally(() => setStatusLoading(false));
  };

  useEffect(() => {
    loadStatus();
    if (user?.role === 'admin') {
      api
        .getAuditLogs(10)
        .then((res) => setAuditItems(res.items))
        .catch(() => setAuditItems([]));
    }
  }, [user]);

  const handleWhoSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!whoQuery.trim()) return;
    setWhoLoading(true);
    setWhoError(null);
    try {
      const res = await api.searchWhoIcd11(whoQuery, whoChapter);
      setWhoResult(res);
    } catch (err) {
      setWhoError(err instanceof Error ? err.message : 'WHO search failed.');
    } finally {
      setWhoLoading(false);
    }
  };

  const handleNamasteImport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    setImporting(true);
    setImportError(null);
    setImportResult(null);
    try {
      const res = await api.importNamasteDataset(uploadFile, sourceRef, markAsDemo);
      setImportResult(res);
      loadStatus();
    } catch (err) {
      setImportError(err instanceof Error ? err.message : 'NAMASTE dataset import failed.');
    } finally {
      setImporting(false);
    }
  };

  const handleEmrExchange = async (e: React.FormEvent) => {
    e.preventDefault();
    setEmrLoading(true);
    setEmrError(null);
    try {
      const res = await api.simulateEmrExchange({
        emr_system_name: emrName,
        encounter_reference: encounterRef,
        terminology_code: termCode,
        include_target_mapping: true,
      });
      setEmrResult(res);
    } catch (err) {
      setEmrError(err instanceof Error ? err.message : 'EMR exchange simulation failed.');
    } finally {
      setEmrLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="font-serif text-2xl sm:text-3xl font-bold text-navy-900">
            External Integrations & EMR Simulator
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Configure WHO ICD-11 API connectivity, import NAMASTE datasets, and test zero-PHI EMR JSON exchange.
          </p>
        </div>

        {/* Status Cards */}
        {statusLoading ? (
          <div className="p-6 bg-white rounded-2xl border border-slate-200 text-sm text-slate-600 flex items-center gap-2">
            <Loader2 className="w-4 h-4 animate-spin text-teal-600" />
            Checking integration status...
          </div>
        ) : (
          statusData && (
            <div className="grid md:grid-cols-2 gap-4">
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Globe className="w-5 h-5 text-teal-600" />
                    <h2 className="font-bold text-navy-900">WHO ICD-11 API Service</h2>
                  </div>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${
                      statusData.who_icd11.configured
                        ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                        : 'bg-amber-50 text-amber-800 border-amber-200'
                    }`}
                  >
                    {statusData.who_icd11.configured ? 'Live Credentials Set' : 'Demo Mode'}
                  </span>
                </div>
                <p className="text-xs text-slate-600">
                  Endpoint: <code className="font-mono">{statusData.who_icd11.api_base_url}</code> · Release{' '}
                  <strong>{statusData.who_icd11.release_id}</strong>
                </p>
                {!statusData.who_icd11.configured && (
                  <ul className="text-xs text-slate-600 space-y-1 bg-slate-50 p-3 rounded-xl border border-slate-200">
                    {statusData.who_icd11.configuration_instructions.map((line) => (
                      <li key={line}>{line}</li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Database className="w-5 h-5 text-teal-600" />
                    <h2 className="font-bold text-navy-900">NAMASTE Terminology Service</h2>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-teal-50 text-teal-800 border border-teal-200">
                    {statusData.namaste.total_namaste_records} Records Loaded
                  </span>
                </div>
                <p className="text-xs text-slate-600">
                  Mode: <strong>{statusData.namaste.mode}</strong> · Formats: {statusData.namaste.supported_formats.join(', ')}
                </p>
                <p className="text-xs text-slate-500 bg-slate-50 p-3 rounded-xl border border-slate-200">
                  {statusData.standards_notice}
                </p>
              </div>
            </div>
          )
        )}

        {/* WHO ICD-11 Search Console */}
        <div className="bg-white rounded-2xl p-5 sm:p-6 border border-slate-200 shadow-sm space-y-4">
          <h2 className="font-bold text-navy-900 text-base">WHO ICD-11 / TM2 Live or Demo Search</h2>
          <form onSubmit={handleWhoSearch} className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              required
              value={whoQuery}
              onChange={(e) => setWhoQuery(e.target.value)}
              placeholder="Search WHO ICD-11 TM2 (e.g., febrile, dyspnea, wasting)..."
              className="flex-1 px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
            <select
              value={whoChapter}
              onChange={(e) => setWhoChapter(e.target.value)}
              className="px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
            >
              <option value="26">Chapter 26 (TM2)</option>
              <option value="">All Chapters</option>
            </select>
            <button
              type="submit"
              disabled={whoLoading}
              className="px-5 py-2.5 rounded-xl bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold flex items-center justify-center gap-2"
            >
              {whoLoading && <Loader2 className="w-4 h-4 animate-spin" />}
              Query WHO Service
            </button>
          </form>

          {whoError && <p className="text-xs text-red-700">{whoError}</p>}

          {whoResult && (
            <div className="space-y-3">
              {whoResult.warning && (
                <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 flex items-start gap-2 text-xs text-amber-900">
                  <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
                  <span>{whoResult.warning}</span>
                </div>
              )}
              <div className="divide-y divide-slate-100 border border-slate-200 rounded-xl overflow-hidden">
                {whoResult.results.length === 0 ? (
                  <p className="p-4 text-xs text-slate-500">No concepts matched that query.</p>
                ) : (
                  whoResult.results.map((item) => (
                    <div key={`${item.terminology_code}-${item.medical_term}`} className="p-3.5 flex items-center justify-between gap-3 text-sm">
                      <div>
                        <p className="font-semibold text-navy-900">{item.medical_term}</p>
                        <p className="text-xs font-mono text-slate-500">
                          {item.terminology_code} · Chapter {item.chapter} · {item.source}
                        </p>
                      </div>
                      <DataSourceBadge isDemo={item.is_demo_data} isLive={item.is_live_api} />
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* EMR Simulator + NAMASTE Importer */}
        <div className="grid lg:grid-cols-2 gap-6">
          {/* EMR Exchange Simulator */}
          <div className="bg-white rounded-2xl p-5 sm:p-6 border border-slate-200 shadow-sm space-y-4">
            <div>
              <h2 className="font-bold text-navy-900 text-base">EMR / EHR Exchange Simulator (Zero-PHI)</h2>
              <p className="text-xs text-slate-600 mt-0.5">
                Simulate an existing EMR requesting a standardized JSON payload using synthetic encounter IDs.
              </p>
            </div>
            <form onSubmit={handleEmrExchange} className="space-y-3 text-sm">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">EMR Consumer Name</label>
                <input
                  type="text"
                  required
                  value={emrName}
                  onChange={(e) => setEmrName(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Synthetic Encounter ID</label>
                  <input
                    type="text"
                    required
                    value={encounterRef}
                    onChange={(e) => setEncounterRef(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 font-mono text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Terminology Code</label>
                  <input
                    type="text"
                    required
                    value={termCode}
                    onChange={(e) => setTermCode(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 font-mono text-xs"
                  />
                </div>
              </div>
              <button
                type="submit"
                disabled={emrLoading}
                className="w-full py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold text-sm flex items-center justify-center gap-2"
              >
                {emrLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                Generate EMR Payload
              </button>
            </form>

            {emrError && <p className="text-xs text-red-700">{emrError}</p>}

            {emrResult && (
              <div className="rounded-xl bg-navy-900 text-teal-100 p-4 text-xs font-mono overflow-x-auto space-y-2">
                <div className="flex items-center justify-between text-teal-300 font-sans font-semibold">
                  <span>Standardized EMR Exchange JSON</span>
                  <span>PHI Stored: {String(emrResult.phi_stored)}</span>
                </div>
                <pre>{JSON.stringify(emrResult.interoperability_payload, null, 2)}</pre>
              </div>
            )}
          </div>

          {/* NAMASTE Dataset Importer */}
          <div className="bg-white rounded-2xl p-5 sm:p-6 border border-slate-200 shadow-sm space-y-4">
            <div>
              <h2 className="font-bold text-navy-900 text-base">NAMASTE Dataset Importer (Admin)</h2>
              <p className="text-xs text-slate-600 mt-0.5">
                Import structured CSV or JSON terminology files with duplicate prevention and schema validation.
              </p>
            </div>

            {user?.role !== 'admin' ? (
              <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 text-xs text-slate-600 flex items-start gap-2.5">
                <ShieldCheck className="w-5 h-5 text-navy-900 shrink-0 mt-0.5" />
                <span>
                  Dataset ingestion requires an <strong>Administrator</strong> role. Sign in with the Demo Admin
                  account on the Auth page to test CSV/JSON import.
                </span>
              </div>
            ) : (
              <form onSubmit={handleNamasteImport} className="space-y-3 text-sm">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    CSV or JSON Dataset File
                  </label>
                  <input
                    type="file"
                    accept=".csv,.json"
                    required
                    onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                    className="w-full text-xs text-slate-600 file:mr-3 file:py-2 file:px-3 file:rounded-xl file:border-0 file:bg-teal-50 file:text-teal-800 file:font-semibold"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Source Citation</label>
                  <input
                    type="text"
                    required
                    value={sourceRef}
                    onChange={(e) => setSourceRef(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300"
                  />
                </div>
                <label className="flex items-center gap-2 text-xs text-slate-700">
                  <input
                    type="checkbox"
                    checked={markAsDemo}
                    onChange={(e) => setMarkAsDemo(e.target.checked)}
                    className="rounded border-slate-300 text-teal-600"
                  />
                  Mark imported records as demonstration dataset
                </label>
                <button
                  type="submit"
                  disabled={importing || !uploadFile}
                  className="w-full py-2.5 rounded-xl bg-navy-900 hover:bg-navy-800 disabled:opacity-50 text-white font-semibold text-sm flex items-center justify-center gap-2"
                >
                  {importing ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
                  Validate & Import Dataset
                </button>
              </form>
            )}

            {importError && <p className="text-xs text-red-700">{importError}</p>}

            {importResult && (
              <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 text-xs text-emerald-900 space-y-1">
                <div className="flex items-center gap-1.5 font-bold">
                  <CheckCircle2 className="w-4 h-4 text-emerald-700" />
                  Import Completed
                </div>
                <p>
                  Imported: <strong>{importResult.imported_count}</strong> · Updated:{' '}
                  <strong>{importResult.updated_count}</strong> · Skipped duplicates:{' '}
                  <strong>{importResult.skipped_duplicates}</strong>
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Admin Audit Log View */}
        {user?.role === 'admin' && auditItems.length > 0 && (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
            <div className="px-5 py-4 border-b border-slate-200">
              <h2 className="font-bold text-navy-900 text-sm">Recent Security Audit Trail (Admin)</h2>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                    <th className="py-2.5 px-4">Action</th>
                    <th className="py-2.5 px-4">Resource</th>
                    <th className="py-2.5 px-4">Status</th>
                    <th className="py-2.5 px-4">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {auditItems.map((log) => (
                    <tr key={log.id}>
                      <td className="py-2.5 px-4 font-mono font-semibold text-navy-900">{log.action}</td>
                      <td className="py-2.5 px-4 text-slate-700">
                        {log.resource_type} ({log.resource_id})
                      </td>
                      <td className="py-2.5 px-4 font-semibold text-teal-700">{log.status}</td>
                      <td className="py-2.5 px-4 text-slate-500">{new Date(log.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};
