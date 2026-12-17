import React, { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  ArrowRight,
  Check,
  Copy,
  GitCompare,
  Loader2,
  PlusCircle,
  ShieldAlert,
} from 'lucide-react';
import { AppShell } from '../components/AppShell';
import { DataSourceBadge, StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { api } from '../lib/api';
import type { MappingCompareResponse, PaginatedMappingResponse, TerminologyItem } from '../types/api';

const QUICK_EXAMPLES = [
  { label: 'Jwara (Validated)', query: 'Jwara', source: 'NAMASTE', target: 'ICD11-TM2' },
  { label: 'Amavata (Partial)', query: 'Amavata', source: 'NAMASTE', target: 'ICD11-TM2' },
  { label: 'Ardita (Unverified)', query: 'Ardita', source: 'NAMASTE', target: 'ICD11-TM2' },
  { label: 'Ojas Kshaya (Unmapped)', query: 'Ojas Kshaya', source: 'NAMASTE', target: 'ICD11-TM2' },
];

export const MappingEnginePage: React.FC = () => {
  const { user } = useAuth();
  const [sourceSystem, setSourceSystem] = useState('NAMASTE');
  const [targetSystem, setTargetSystem] = useState('ICD11-TM2');
  const [query, setQuery] = useState('Jwara');
  const [comparing, setComparing] = useState(false);
  const [compareResult, setCompareResult] = useState<MappingCompareResponse | null>(null);
  const [compareError, setCompareError] = useState<string | null>(null);
  const [copiedJson, setCopiedJson] = useState(false);

  // Mapping history table
  const [historyFilter, setHistoryFilter] = useState('ALL');
  const [historyQuery, setHistoryQuery] = useState('');
  const [historyPage, setHistoryPage] = useState(1);
  const [historyData, setHistoryData] = useState<PaginatedMappingResponse | null>(null);
  const [historyLoading, setHistoryLoading] = useState(true);

  // Admin create modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [allTerms, setAllTerms] = useState<TerminologyItem[]>([]);
  const [newSourceId, setNewSourceId] = useState<number>(0);
  const [newTargetId, setNewTargetId] = useState<string>('');
  const [newStatus, setNewStatus] = useState('unverified');
  const [newRelType, setNewRelType] = useState('related');
  const [newExplanation, setNewExplanation] = useState('');
  const [newEvidence, setNewEvidence] = useState('');
  const [createError, setCreateError] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);

  const runCompare = useCallback(async (src = sourceSystem, tgt = targetSystem, q = query) => {
    if (!q.trim()) return;
    setComparing(true);
    setCompareError(null);
    try {
      const res = await api.compareMapping({
        source_system: src,
        target_system: tgt,
        query: q,
      });
      setCompareResult(res);
    } catch (err) {
      setCompareError(err instanceof Error ? err.message : 'Comparison failed.');
    } finally {
      setComparing(false);
    }
  }, [sourceSystem, targetSystem, query]);

  const fetchHistory = useCallback(async () => {
    setHistoryLoading(true);
    try {
      const res = await api.searchMappings({
        q: historyQuery,
        status: historyFilter,
        page: historyPage,
        page_size: 8,
      });
      setHistoryData(res);
    } finally {
      setHistoryLoading(false);
    }
  }, [historyQuery, historyFilter, historyPage]);

  useEffect(() => {
    runCompare('NAMASTE', 'ICD11-TM2', 'Jwara');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const openAdminModal = async () => {
    setShowCreateModal(true);
    setCreateError(null);
    try {
      const res = await api.searchTerminology({ page: 1, page_size: 50 });
      setAllTerms(res.items);
      if (res.items.length > 0 && newSourceId === 0) {
        setNewSourceId(res.items[0].id);
      }
    } catch {
      setCreateError('Unable to load terminology records for selection.');
    }
  };

  const handleCreateMapping = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    setCreateError(null);
    try {
      await api.createMapping({
        source_record_id: newSourceId,
        target_record_id: newTargetId ? Number(newTargetId) : null,
        mapping_status: newStatus,
        relationship_type: newRelType,
        explanation: newExplanation,
        evidence_reference: newEvidence,
      });
      setShowCreateModal(false);
      setNewExplanation('');
      setNewEvidence('');
      fetchHistory();
    } catch (err) {
      setCreateError(err instanceof Error ? err.message : 'Could not create mapping.');
    } finally {
      setCreating(false);
    }
  };

  const handleCopyPayload = async () => {
    if (!compareResult) return;
    await navigator.clipboard.writeText(JSON.stringify(compareResult.standardized_payload, null, 2));
    setCopiedJson(true);
    setTimeout(() => setCopiedJson(false), 1800);
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-navy-900">Code Mapping Engine</h1>
            <p className="text-sm text-slate-600 mt-1">
              Transparent comparison between NAMASTE and WHO ICD-11 TM2 concepts. Unmapped terms are never fabricated.
            </p>
          </div>
          {user?.role === 'admin' && (
            <button
              type="button"
              onClick={openAdminModal}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold self-start"
            >
              <PlusCircle className="w-4 h-4 text-teal-400" />
              Add Curated Mapping
            </button>
          )}
        </div>

        {/* Comparison Form */}
        <div className="bg-white rounded-2xl p-5 sm:p-6 border border-slate-200 shadow-sm space-y-4">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              runCompare();
            }}
            className="grid md:grid-cols-12 gap-3 items-end"
          >
            <div className="md:col-span-3">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Source Terminology</label>
              <select
                value={sourceSystem}
                onChange={(e) => setSourceSystem(e.target.value)}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="NAMASTE">NAMASTE</option>
                <option value="ICD11-TM2">ICD-11 TM2</option>
              </select>
            </div>
            <div className="md:col-span-3">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Target Terminology</label>
              <select
                value={targetSystem}
                onChange={(e) => setTargetSystem(e.target.value)}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="ICD11-TM2">ICD-11 TM2</option>
                <option value="NAMASTE">NAMASTE</option>
              </select>
            </div>
            <div className="md:col-span-4">
              <label className="block text-xs font-semibold text-slate-700 mb-1">Medical Term or Code</label>
              <input
                type="text"
                required
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. Jwara, Madhumeha, Ojas Kshaya"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
              />
            </div>
            <div className="md:col-span-2">
              <button
                type="submit"
                disabled={comparing}
                className="w-full py-2.5 px-4 rounded-xl bg-teal-600 hover:bg-teal-700 disabled:opacity-60 text-white font-semibold text-sm flex items-center justify-center gap-2 transition-colors"
              >
                {comparing ? <Loader2 className="w-4 h-4 animate-spin" /> : <GitCompare className="w-4 h-4" />}
                Compare
              </button>
            </div>
          </form>

          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs font-semibold text-slate-500">Quick Examples:</span>
            {QUICK_EXAMPLES.map((ex) => (
              <button
                key={ex.label}
                type="button"
                onClick={() => {
                  setSourceSystem(ex.source);
                  setTargetSystem(ex.target);
                  setQuery(ex.query);
                  runCompare(ex.source, ex.target, ex.query);
                }}
                className="px-3 py-1 rounded-full bg-slate-100 hover:bg-teal-50 hover:text-teal-800 border border-slate-200 text-xs font-medium text-slate-700 transition-colors"
              >
                {ex.label}
              </button>
            ))}
          </div>
        </div>

        {compareError && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-4 flex items-center gap-2.5 text-sm text-red-800">
            <AlertCircle className="w-5 h-5 text-red-600 shrink-0" />
            <span>{compareError}</span>
          </div>
        )}

        {/* Comparison Output */}
        {compareResult && (
          <div className="space-y-4">
            <div className="grid lg:grid-cols-11 gap-4 items-stretch">
              {/* Source Card */}
              <div className="lg:col-span-5 bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-teal-700">
                    Source Concept ({compareResult.source_system})
                  </span>
                  <DataSourceBadge isDemo={compareResult.is_demo_data} />
                </div>
                {compareResult.matched_source ? (
                  <>
                    <p className="font-mono text-xs font-bold text-navy-900">
                      {compareResult.matched_source.terminology_code}
                    </p>
                    <h3 className="text-lg font-bold text-navy-900">{compareResult.matched_source.medical_term}</h3>
                    {compareResult.matched_source.native_term && (
                      <p className="text-xs text-teal-700">{compareResult.matched_source.native_term}</p>
                    )}
                    <p className="text-xs text-slate-600 leading-relaxed">{compareResult.matched_source.description}</p>
                    <p className="text-[11px] text-slate-500 pt-1">
                      Branch: {compareResult.matched_source.system_branch} · Source: {compareResult.matched_source.source_reference}
                    </p>
                  </>
                ) : (
                  <p className="text-sm text-slate-500 py-4">
                    No matching source term found for “{compareResult.query}” in {compareResult.source_system}.
                  </p>
                )}
              </div>

              {/* Bridge Center */}
              <div className="lg:col-span-1 flex flex-col items-center justify-center gap-2 py-2">
                <StatusBadge status={compareResult.mapping_status} />
                <div className="w-8 h-8 rounded-full bg-navy-900 text-white flex items-center justify-center">
                  <ArrowRight className="w-4 h-4" />
                </div>
                <span className="text-[11px] font-semibold text-slate-500 uppercase">
                  {compareResult.relationship_type.replace('_', ' ')}
                </span>
              </div>

              {/* Target Card */}
              <div className="lg:col-span-5 bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-navy-700 block">
                  Target Concept ({compareResult.target_system})
                </span>
                {compareResult.matched_target ? (
                  <>
                    <p className="font-mono text-xs font-bold text-navy-900">
                      {compareResult.matched_target.terminology_code}
                    </p>
                    <h3 className="text-lg font-bold text-navy-900">{compareResult.matched_target.medical_term}</h3>
                    <p className="text-xs text-slate-600 leading-relaxed">{compareResult.matched_target.description}</p>
                    <p className="text-[11px] text-slate-500 pt-1">
                      Branch: {compareResult.matched_target.system_branch} · Source: {compareResult.matched_target.source_reference}
                    </p>
                  </>
                ) : (
                  <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 mt-2 flex items-start gap-2.5">
                    <ShieldAlert className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                    <div className="text-xs text-slate-700 space-y-1">
                      <p className="font-bold text-navy-900">No Verified Equivalent Found</p>
                      <p>
                        AYUBridge does not fabricate target codes. This concept remains transparently marked as{' '}
                        <strong>{compareResult.mapping_status}</strong>.
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Explanation + JSON Exchange */}
            <div className="grid lg:grid-cols-2 gap-4">
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2.5">
                <h4 className="font-bold text-navy-900 text-sm">Mapping Rationale & Source Evidence</h4>
                <p className="text-sm text-slate-700 leading-relaxed">{compareResult.explanation}</p>
                <div className="text-xs text-slate-500 space-y-1 pt-2 border-t border-slate-100">
                  <p><strong>Evidence Reference:</strong> {compareResult.evidence_reference}</p>
                  <p><strong>Source:</strong> {compareResult.source}</p>
                  <p className="text-amber-800">{compareResult.disclaimer}</p>
                </div>
              </div>

              <div className="bg-navy-900 text-slate-100 rounded-2xl p-5 shadow-sm flex flex-col justify-between">
                <div className="flex items-center justify-between border-b border-white/10 pb-2.5 mb-3">
                  <span className="text-xs font-mono text-teal-300">Standardized API Response</span>
                  <button
                    type="button"
                    onClick={handleCopyPayload}
                    className="inline-flex items-center gap-1 text-xs text-teal-200 hover:text-white"
                  >
                    {copiedJson ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                    {copiedJson ? 'Copied' : 'Copy JSON'}
                  </button>
                </div>
                <pre className="text-xs font-mono text-teal-100 overflow-x-auto leading-relaxed">
                  {JSON.stringify(compareResult.standardized_payload, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}

        {/* Mapping History Table */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="font-bold text-navy-900 text-base">Mapping Repository & History</h2>
              <p className="text-xs text-slate-500">Filter all tracked relationships by status or term.</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <input
                type="text"
                value={historyQuery}
                onChange={(e) => {
                  setHistoryQuery(e.target.value);
                  setHistoryPage(1);
                }}
                placeholder="Filter mappings..."
                className="px-3 py-1.5 rounded-xl border border-slate-300 text-xs"
              />
              <select
                value={historyFilter}
                onChange={(e) => {
                  setHistoryFilter(e.target.value);
                  setHistoryPage(1);
                }}
                className="px-3 py-1.5 rounded-xl border border-slate-300 text-xs bg-white"
              >
                <option value="ALL">All Statuses</option>
                <option value="validated">Validated</option>
                <option value="partial">Partial</option>
                <option value="unverified">Unverified</option>
                <option value="unmapped">Unmapped</option>
              </select>
            </div>
          </div>

          {historyLoading ? (
            <div className="p-8 text-center text-xs text-slate-500">Loading mappings...</div>
          ) : !historyData || historyData.items.length === 0 ? (
            <div className="p-8 text-center text-xs text-slate-500">No mappings match your filter.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-50 border-b border-slate-200 text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    <th className="py-3 px-4">Source Concept</th>
                    <th className="py-3 px-4">Target Concept</th>
                    <th className="py-3 px-4">Relationship</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4">Evidence / Source</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {historyData.items.map((row) => (
                    <tr key={row.id} className="hover:bg-slate-50">
                      <td className="py-3 px-4">
                        <span className="font-mono font-semibold text-navy-900 block">{row.terminology_code}</span>
                        <span className="text-slate-700">{row.medical_term}</span>
                      </td>
                      <td className="py-3 px-4">
                        {row.mapped_code ? (
                          <>
                            <span className="font-mono font-semibold text-teal-700 block">{row.mapped_code}</span>
                            <span className="text-slate-700">{row.mapped_term}</span>
                          </>
                        ) : (
                          <span className="text-slate-400 italic">No verified equivalent</span>
                        )}
                      </td>
                      <td className="py-3 px-4 capitalize text-slate-700">{row.relationship_type.replace('_', ' ')}</td>
                      <td className="py-3 px-4"><StatusBadge status={row.mapping_status} /></td>
                      <td className="py-3 px-4 text-slate-600 max-w-xs">{row.evidence_reference}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Admin Create Mapping Modal */}
        {showCreateModal && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-navy-950/60">
            <div className="bg-white rounded-3xl max-w-lg w-full p-6 space-y-4 shadow-2xl">
              <h3 className="font-serif text-xl font-bold text-navy-900">Record Curated Mapping</h3>
              {createError && (
                <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-800">{createError}</div>
              )}
              <form onSubmit={handleCreateMapping} className="space-y-3 text-sm">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Source Record</label>
                  <select
                    value={newSourceId}
                    onChange={(e) => setNewSourceId(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white"
                  >
                    {allTerms.map((t) => (
                      <option key={t.id} value={t.id}>
                        [{t.system_code}] {t.terminology_code} — {t.medical_term}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">
                    Target Record (leave empty if Unmapped)
                  </label>
                  <select
                    value={newTargetId}
                    onChange={(e) => setNewTargetId(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white"
                  >
                    <option value="">-- No target equivalent --</option>
                    {allTerms.map((t) => (
                      <option key={t.id} value={t.id}>
                        [{t.system_code}] {t.terminology_code} — {t.medical_term}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Status</label>
                    <select
                      value={newStatus}
                      onChange={(e) => setNewStatus(e.target.value)}
                      className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white"
                    >
                      <option value="validated">Validated</option>
                      <option value="partial">Partial</option>
                      <option value="unverified">Unverified</option>
                      <option value="unmapped">Unmapped</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Relationship</label>
                    <select
                      value={newRelType}
                      onChange={(e) => setNewRelType(e.target.value)}
                      className="w-full px-3 py-2 rounded-xl border border-slate-300 bg-white"
                    >
                      <option value="equivalent">Equivalent</option>
                      <option value="broader">Broader</option>
                      <option value="narrower">Narrower</option>
                      <option value="related">Related</option>
                      <option value="no_equivalent">No Equivalent</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Explanation</label>
                  <textarea
                    required
                    minLength={10}
                    rows={3}
                    value={newExplanation}
                    onChange={(e) => setNewExplanation(e.target.value)}
                    placeholder="Document clinical or semantic evidence for this status..."
                    className="w-full px-3 py-2 rounded-xl border border-slate-300"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Evidence Reference</label>
                  <input
                    type="text"
                    required
                    minLength={3}
                    value={newEvidence}
                    onChange={(e) => setNewEvidence(e.target.value)}
                    placeholder="e.g. Curated Review #2026-01"
                    className="w-full px-3 py-2 rounded-xl border border-slate-300"
                  />
                </div>
                <div className="flex justify-end gap-2 pt-2">
                  <button
                    type="button"
                    onClick={() => setShowCreateModal(false)}
                    className="px-4 py-2 rounded-xl border border-slate-300 text-xs font-semibold"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={creating}
                    className="px-4 py-2 rounded-xl bg-teal-600 text-white text-xs font-semibold"
                  >
                    {creating ? 'Saving...' : 'Save Mapping'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};
