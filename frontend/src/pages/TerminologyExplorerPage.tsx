import React, { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  Info,
  Loader2,
  Search,
  X,
} from 'lucide-react';
import { AppShell } from '../components/AppShell';
import { DataSourceBadge, StatusBadge } from '../components/StatusBadge';
import { api } from '../lib/api';
import type { PaginatedTerminologyResponse, TerminologyDetail } from '../types/api';

export const TerminologyExplorerPage: React.FC = () => {
  const [query, setQuery] = useState('');
  const [system, setSystem] = useState('ALL');
  const [mappingStatus, setMappingStatus] = useState('ALL');
  const [branch, setBranch] = useState('ALL');
  const [sortBy, setSortBy] = useState('medical_term');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc');
  const [page, setPage] = useState(1);

  const [data, setData] = useState<PaginatedTerminologyResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [detail, setDetail] = useState<TerminologyDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const fetchTerminology = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.searchTerminology({
        q: query,
        system,
        mapping_status: mappingStatus,
        branch,
        sort_by: sortBy,
        sort_dir: sortDir,
        page,
        page_size: 8,
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to search terminology.');
    } finally {
      setLoading(false);
    }
  }, [query, system, mappingStatus, branch, sortBy, sortDir, page]);

  useEffect(() => {
    fetchTerminology();
  }, [fetchTerminology]);

  const openDetail = async (id: number) => {
    setSelectedId(id);
    setDetailLoading(true);
    setDetail(null);
    try {
      const res = await api.getTerminologyDetail(id);
      setDetail(res);
    } catch {
      setDetail(null);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchTerminology();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-navy-900">Terminology Explorer</h1>
            <p className="text-sm text-slate-600 mt-1">
              Search medical terms, codes, native scripts, and descriptions across NAMASTE and ICD-11 TM2.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-amber-50 border border-amber-200 text-xs font-medium text-amber-900 self-start">
            <Info className="w-4 h-4 text-amber-700 shrink-0" />
            Sample records clearly marked as demo data
          </span>
        </div>

        {/* Filter & Search Bar */}
        <form onSubmit={handleSearchSubmit} className="bg-white rounded-2xl p-4 sm:p-5 border border-slate-200 shadow-sm space-y-4">
          <div className="flex flex-col md:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
              <input
                type="text"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setPage(1);
                }}
                placeholder="Search by term (e.g. Jwara, Madhumeha), code (DEMO-NAM-AYU-001), or description..."
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
              />
            </div>
            <button
              type="submit"
              className="px-5 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold transition-colors shrink-0"
            >
              Search
            </button>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div>
              <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                System
              </label>
              <select
                value={system}
                onChange={(e) => {
                  setSystem(e.target.value);
                  setPage(1);
                }}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="ALL">All Systems</option>
                <option value="NAMASTE">NAMASTE</option>
                <option value="ICD11-TM2">ICD-11 TM2</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                Mapping Status
              </label>
              <select
                value={mappingStatus}
                onChange={(e) => {
                  setMappingStatus(e.target.value);
                  setPage(1);
                }}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="ALL">All Statuses</option>
                <option value="validated">Validated</option>
                <option value="partial">Partial</option>
                <option value="unverified">Unverified</option>
                <option value="unmapped">Unmapped</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                Branch
              </label>
              <select
                value={branch}
                onChange={(e) => {
                  setBranch(e.target.value);
                  setPage(1);
                }}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="ALL">All Branches</option>
                <option value="Ayurveda">Ayurveda</option>
                <option value="Siddha">Siddha</option>
                <option value="Unani">Unani</option>
                <option value="TM2 Disorders">TM2 Disorders</option>
                <option value="TM2 Patterns">TM2 Patterns</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                Sort Order
              </label>
              <div className="flex gap-1.5">
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="flex-1 px-2.5 py-2 rounded-xl border border-slate-300 text-sm bg-white min-w-0"
                >
                  <option value="medical_term">Term</option>
                  <option value="terminology_code">Code</option>
                  <option value="system_branch">Branch</option>
                </select>
                <button
                  type="button"
                  onClick={() => setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))}
                  className="px-2.5 py-2 rounded-xl border border-slate-300 hover:bg-slate-50 text-slate-700"
                  title={`Sort direction: ${sortDir}`}
                >
                  <ArrowUpDown className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </form>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-4 flex items-center gap-3 text-sm text-red-800">
            <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
            <span>{error}</span>
          </div>
        )}

        {/* Results Table */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          {loading ? (
            <div className="p-12 flex items-center justify-center gap-3 text-slate-600">
              <Loader2 className="w-5 h-5 animate-spin text-teal-600" />
              <span className="text-sm">Searching terminology database...</span>
            </div>
          ) : !data || data.items.length === 0 ? (
            <div className="p-12 text-center space-y-2">
              <p className="font-semibold text-navy-900">No matching terminology records found</p>
              <p className="text-xs text-slate-500">
                Try clearing filters or searching for terms like “Jwara”, “Madhumeha”, or “TM2”.
              </p>
            </div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-200 text-[11px] font-bold uppercase tracking-wider text-slate-500">
                      <th className="py-3.5 px-4">Code & System</th>
                      <th className="py-3.5 px-4">Medical Term</th>
                      <th className="py-3.5 px-4">Branch</th>
                      <th className="py-3.5 px-4">Mapped Code</th>
                      <th className="py-3.5 px-4">Status</th>
                      <th className="py-3.5 px-4">Provenance</th>
                      <th className="py-3.5 px-4 text-right">Inspect</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-sm">
                    {data.items.map((item) => (
                      <tr
                        key={item.id}
                        onClick={() => openDetail(item.id)}
                        className="hover:bg-teal-50/40 cursor-pointer transition-colors"
                      >
                        <td className="py-3.5 px-4 align-top">
                          <span className="font-mono text-xs font-semibold text-navy-900 block">
                            {item.terminology_code}
                          </span>
                          <span className="text-[11px] font-semibold text-teal-700">{item.system_code}</span>
                        </td>
                        <td className="py-3.5 px-4 align-top">
                          <p className="font-semibold text-navy-900">{item.medical_term}</p>
                          {item.native_term && (
                            <p className="text-xs text-slate-500 mt-0.5">{item.native_term}</p>
                          )}
                        </td>
                        <td className="py-3.5 px-4 align-top text-xs font-medium text-slate-700">
                          {item.system_branch}
                        </td>
                        <td className="py-3.5 px-4 align-top font-mono text-xs text-slate-700">
                          {item.mapped_code || <span className="text-slate-400 italic">None</span>}
                        </td>
                        <td className="py-3.5 px-4 align-top">
                          <StatusBadge status={item.mapping_status} />
                        </td>
                        <td className="py-3.5 px-4 align-top">
                          <DataSourceBadge isDemo={item.is_demo_data} isLive={item.is_live_api} />
                        </td>
                        <td className="py-3.5 px-4 align-top text-right">
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              openDetail(item.id);
                            }}
                            className="px-3 py-1 rounded-lg bg-slate-100 hover:bg-teal-600 hover:text-white text-xs font-semibold text-navy-900 transition-colors"
                          >
                            Details
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div className="px-4 py-3 bg-slate-50 border-t border-slate-200 flex items-center justify-between text-xs text-slate-600">
                <span>
                  Showing page <strong>{data.page}</strong> of <strong>{data.total_pages}</strong> ({data.total} total records)
                </span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    disabled={page <= 1}
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-300 bg-white disabled:opacity-40 hover:bg-slate-50 font-semibold"
                  >
                    <ChevronLeft className="w-3.5 h-3.5" />
                    Prev
                  </button>
                  <button
                    type="button"
                    disabled={page >= data.total_pages}
                    onClick={() => setPage((p) => p + 1)}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-300 bg-white disabled:opacity-40 hover:bg-slate-50 font-semibold"
                  >
                    Next
                    <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Detail Modal */}
        {selectedId !== null && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-navy-950/60 backdrop-blur-sm">
            <div className="bg-white rounded-3xl max-w-2xl w-full max-h-[88vh] overflow-y-auto shadow-2xl border border-slate-200">
              <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between sticky top-0 bg-white">
                <h2 className="font-serif text-lg font-bold text-navy-900">Terminology Record Details</h2>
                <button
                  type="button"
                  onClick={() => setSelectedId(null)}
                  className="p-1.5 rounded-lg hover:bg-slate-100 text-slate-600"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="p-6">
                {detailLoading ? (
                  <div className="py-10 flex items-center justify-center gap-2 text-sm text-slate-600">
                    <Loader2 className="w-5 h-5 animate-spin text-teal-600" />
                    Loading details...
                  </div>
                ) : detail ? (
                  <div className="space-y-5">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold px-2.5 py-1 rounded-lg bg-navy-900 text-white">
                        {detail.terminology_code}
                      </span>
                      <StatusBadge status={detail.mapping_status} />
                      <DataSourceBadge isDemo={detail.is_demo_data} isLive={detail.is_live_api} />
                    </div>

                    <div>
                      <h3 className="text-xl font-bold text-navy-900">{detail.medical_term}</h3>
                      {detail.native_term && <p className="text-sm text-teal-700 mt-0.5">{detail.native_term}</p>}
                      <p className="text-sm text-slate-600 mt-2 leading-relaxed">{detail.description}</p>
                    </div>

                    <div className="grid sm:grid-cols-2 gap-3 bg-slate-50 p-4 rounded-2xl border border-slate-200 text-xs">
                      <div>
                        <span className="text-slate-500 block">System</span>
                        <span className="font-semibold text-navy-900">{detail.terminology_name}</span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Branch</span>
                        <span className="font-semibold text-navy-900">{detail.system_branch}</span>
                      </div>
                      <div className="sm:col-span-2">
                        <span className="text-slate-500 block">Source Traceability</span>
                        <span className="font-semibold text-navy-900">{detail.source}</span>
                        {detail.source_url && (
                          <a
                            href={detail.source_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-teal-600 hover:underline ml-2"
                          >
                            Reference <ExternalLink className="w-3 h-3" />
                          </a>
                        )}
                      </div>
                    </div>

                    {detail.synonyms.length > 0 && (
                      <div>
                        <p className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">Synonyms</p>
                        <div className="flex flex-wrap gap-2">
                          {detail.synonyms.map((syn) => (
                            <span
                              key={syn}
                              className="px-2.5 py-1 rounded-lg bg-teal-50 text-teal-800 border border-teal-200 text-xs font-medium"
                            >
                              {syn}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    <div>
                      <p className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                        Mapped Relationships ({detail.mappings.length})
                      </p>
                      {detail.mappings.length === 0 ? (
                        <p className="text-xs text-slate-500 italic">No explicit mapping relationship recorded.</p>
                      ) : (
                        <div className="space-y-2.5">
                          {detail.mappings.map((m) => (
                            <div key={m.id} className="rounded-xl border border-slate-200 p-3.5 space-y-1.5">
                              <div className="flex items-center justify-between gap-2">
                                <span className="font-mono text-xs font-semibold text-navy-900">
                                  {m.target_code ? `${m.target_system}: ${m.target_code}` : 'No target equivalent'}
                                </span>
                                <StatusBadge status={m.mapping_status} />
                              </div>
                              {m.target_term && <p className="text-xs font-semibold text-slate-800">{m.target_term}</p>}
                              <p className="text-xs text-slate-600">{m.explanation}</p>
                              <p className="text-[11px] text-slate-500">Evidence: {m.evidence_reference}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-900">
                      {detail.disclaimer}
                    </div>
                  </div>
                ) : (
                  <p className="text-sm text-red-700">Failed to load record details.</p>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};
