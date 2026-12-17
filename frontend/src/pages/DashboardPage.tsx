import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Code2,
  Database,
  GitCompare,
  Layers,
  Loader2,
  MinusCircle,
  Search,
} from 'lucide-react';
import { AppShell } from '../components/AppShell';
import { StatusBadge } from '../components/StatusBadge';
import { useAuth } from '../context/AuthContext';
import { api } from '../lib/api';
import type { DashboardStats } from '../types/api';

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .dashboardStats()
      .then((data) => {
        setStats(data);
        setError(null);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load dashboard metrics.'))
      .finally(() => setLoading(false));
  }, []);

  const totalMappings = stats?.total_mappings || 0;
  const pct = (val: number) => (totalMappings > 0 ? Math.round((val / totalMappings) * 100) : 0);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-navy-900">
              Interoperability Dashboard
            </h1>
            <p className="text-sm text-slate-600 mt-1">
              Welcome, <span className="font-semibold text-navy-900">{user?.full_name}</span> ({user?.organization}).
              Live statistics computed directly from the AYUBridge database.
            </p>
          </div>
          <div className="flex items-center gap-2.5">
            <Link
              to="/explorer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-navy-900 text-sm font-semibold"
            >
              <Search className="w-4 h-4 text-teal-600" />
              Search Terms
            </Link>
            <Link
              to="/mapping"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold shadow-sm"
            >
              <GitCompare className="w-4 h-4" />
              Compare Codes
            </Link>
          </div>
        </div>

        {loading && (
          <div className="bg-white rounded-2xl border border-slate-200 p-12 flex items-center justify-center gap-3 text-slate-600">
            <Loader2 className="w-5 h-5 animate-spin text-teal-600" />
            <span className="text-sm font-medium">Loading live database metrics...</span>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-4 flex items-center gap-3 text-sm text-red-800">
            <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
            <span>{error}</span>
          </div>
        )}

        {stats && !loading && (
          <>
            {/* KPI Grid */}
            <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Terminology Records
                  </span>
                  <Layers className="w-5 h-5 text-teal-600" />
                </div>
                <p className="text-3xl font-bold text-navy-900 mt-2">{stats.total_terminology_records}</p>
                <p className="text-xs text-slate-600 mt-1">
                  {stats.namaste_records} NAMASTE · {stats.icd11_tm2_records} ICD-11 TM2
                </p>
              </div>

              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Validated Mappings
                  </span>
                  <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                </div>
                <p className="text-3xl font-bold text-emerald-700 mt-2">{stats.validated_mappings}</p>
                <p className="text-xs text-slate-600 mt-1">
                  Out of {stats.total_mappings} tracked crosswalk relationships
                </p>
              </div>

              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Partial Mappings
                  </span>
                  <GitCompare className="w-5 h-5 text-amber-600" />
                </div>
                <p className="text-3xl font-bold text-amber-700 mt-2">{stats.partial_mappings}</p>
                <p className="text-xs text-slate-600 mt-1">
                  Broader / narrower semantic scope requiring review
                </p>
              </div>

              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Unmapped & Unverified
                  </span>
                  <MinusCircle className="w-5 h-5 text-slate-500" />
                </div>
                <p className="text-3xl font-bold text-navy-900 mt-2">
                  {stats.unmapped_terms + stats.unverified_mappings}
                </p>
                <p className="text-xs text-slate-600 mt-1">
                  {stats.unmapped_terms} unmapped · {stats.unverified_mappings} unverified
                </p>
              </div>
            </div>

            {/* Mapping Coverage Visualization */}
            <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h2 className="font-bold text-navy-900">Mapping Coverage & Transparency Breakdown</h2>
                  <p className="text-xs text-slate-600 mt-0.5">
                    Coverage includes validated and partial mappings ({stats.mapping_coverage_percent}% of tracked terms).
                  </p>
                </div>
                <span className="text-xs font-semibold px-3 py-1 rounded-full bg-teal-50 text-teal-800 border border-teal-200 self-start">
                  Mode: {stats.data_mode === 'demo' ? 'Illustrative Demo Dataset' : 'Live + Demo'}
                </span>
              </div>

              <div className="h-4 w-full rounded-full bg-slate-100 overflow-hidden flex">
                <div
                  style={{ width: `${pct(stats.validated_mappings)}%` }}
                  className="bg-emerald-500 h-full transition-all"
                  title={`Validated: ${stats.validated_mappings}`}
                />
                <div
                  style={{ width: `${pct(stats.partial_mappings)}%` }}
                  className="bg-amber-400 h-full transition-all"
                  title={`Partial: ${stats.partial_mappings}`}
                />
                <div
                  style={{ width: `${pct(stats.unverified_mappings)}%` }}
                  className="bg-indigo-400 h-full transition-all"
                  title={`Unverified: ${stats.unverified_mappings}`}
                />
                <div
                  style={{ width: `${pct(stats.unmapped_terms)}%` }}
                  className="bg-slate-400 h-full transition-all"
                  title={`Unmapped: ${stats.unmapped_terms}`}
                />
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-sm bg-emerald-500" />
                  <span className="text-slate-700 font-medium">Validated ({pct(stats.validated_mappings)}%)</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-sm bg-amber-400" />
                  <span className="text-slate-700 font-medium">Partial ({pct(stats.partial_mappings)}%)</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-sm bg-indigo-400" />
                  <span className="text-slate-700 font-medium">Unverified ({pct(stats.unverified_mappings)}%)</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-sm bg-slate-400" />
                  <span className="text-slate-700 font-medium">Unmapped ({pct(stats.unmapped_terms)}%)</span>
                </div>
              </div>
            </div>

            {/* Recent Searches & Recent Mapping Activities */}
            <div className="grid lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
                  <h2 className="font-bold text-navy-900 text-sm">Recent Terminology Searches</h2>
                  <Link to="/explorer" className="text-xs font-semibold text-teal-600 hover:underline">
                    Open Explorer
                  </Link>
                </div>
                <div className="divide-y divide-slate-100">
                  {stats.recent_searches.length === 0 ? (
                    <p className="p-6 text-xs text-slate-500 text-center">No recent searches logged yet.</p>
                  ) : (
                    stats.recent_searches.map((s) => (
                      <div key={s.id} className="px-5 py-3 flex items-center justify-between gap-3 text-sm">
                        <div className="min-w-0">
                          <p className="font-semibold text-navy-900 truncate">“{s.query_text}”</p>
                          <p className="text-xs text-slate-500">
                            System: {s.system_filter} · Status: {s.status_filter}
                          </p>
                        </div>
                        <span className="px-2.5 py-1 rounded-lg bg-slate-100 text-slate-700 text-xs font-semibold shrink-0">
                          {s.result_count} hits
                        </span>
                      </div>
                    ))
                  )}
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
                  <h2 className="font-bold text-navy-900 text-sm">Recent Mapping Activities</h2>
                  <Link to="/mapping" className="text-xs font-semibold text-teal-600 hover:underline">
                    Mapping Engine
                  </Link>
                </div>
                <div className="divide-y divide-slate-100">
                  {stats.recent_mapping_activities.length === 0 ? (
                    <p className="p-6 text-xs text-slate-500 text-center">No mapping activity recorded yet.</p>
                  ) : (
                    stats.recent_mapping_activities.map((m) => (
                      <div key={m.id} className="px-5 py-3 flex items-center justify-between gap-3">
                        <div className="min-w-0">
                          <p className="text-sm font-semibold text-navy-900 truncate">{m.medical_term}</p>
                          <p className="text-xs font-mono text-slate-500">
                            {m.terminology_code} → {m.mapped_code || 'No equivalent'}
                          </p>
                        </div>
                        <StatusBadge status={m.mapping_status} />
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>

            {/* Quick Navigation Cards */}
            <div className="grid sm:grid-cols-3 gap-4">
              <Link
                to="/integrations"
                className="bg-navy-900 text-white rounded-2xl p-5 hover:bg-navy-800 transition-colors flex items-center justify-between"
              >
                <div>
                  <Database className="w-5 h-5 text-teal-400 mb-2" />
                  <p className="font-bold text-sm">WHO ICD-11 & NAMASTE</p>
                  <p className="text-xs text-slate-300 mt-0.5">Live/Demo API & EMR simulator</p>
                </div>
                <ArrowRight className="w-4 h-4 text-teal-300" />
              </Link>
              <Link
                to="/mapping"
                className="bg-teal-600 text-white rounded-2xl p-5 hover:bg-teal-700 transition-colors flex items-center justify-between"
              >
                <div>
                  <GitCompare className="w-5 h-5 text-teal-100 mb-2" />
                  <p className="font-bold text-sm">Run Concept Comparison</p>
                  <p className="text-xs text-teal-100 mt-0.5">Verify equivalence & evidence</p>
                </div>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/developer"
                className="bg-white border border-slate-200 text-navy-900 rounded-2xl p-5 hover:border-teal-400 transition-colors flex items-center justify-between"
              >
                <div>
                  <Code2 className="w-5 h-5 text-teal-600 mb-2" />
                  <p className="font-bold text-sm">Developer Portal</p>
                  <p className="text-xs text-slate-600 mt-0.5">JSON specs & Swagger docs</p>
                </div>
                <ArrowRight className="w-4 h-4 text-teal-600" />
              </Link>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
};
