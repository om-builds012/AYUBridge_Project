import React, { useState } from 'react';
import { Check, Code2, Copy, ExternalLink, KeyRound, ShieldCheck } from 'lucide-react';
import { AppShell } from '../components/AppShell';
import { API_BASE_URL } from '../lib/api';

const BASE_DISPLAY = API_BASE_URL || 'http://localhost:8000';

const SNIPPETS = {
  curl: `curl -X GET "${BASE_DISPLAY}/api/terminology/search?q=Jwara&system=NAMASTE" \\
  -H "Accept: application/json"`,
  python: `import httpx

resp = httpx.post(
    "${BASE_DISPLAY}/api/mappings/compare",
    json={
        "source_system": "NAMASTE",
        "target_system": "ICD11-TM2",
        "query": "Madhumeha"
    },
    timeout=10,
)
print(resp.json()["standardized_payload"])`,
  typescript: `const res = await fetch("${BASE_DISPLAY}/api/terminology/search?q=Jwara");
if (!res.ok) throw new Error(\`HTTP \${res.status}\`);
const data = await res.json();
console.log(data.items[0]);`,
};

const ENDPOINTS = [
  { method: 'GET', path: '/api/health', auth: 'Public', desc: 'Service, database, and integration status check.' },
  { method: 'POST', path: '/api/auth/register', auth: 'Public', desc: 'Register a practitioner/developer account and receive JWT.' },
  { method: 'POST', path: '/api/auth/login', auth: 'Public', desc: 'Authenticate credentials and receive Bearer JWT.' },
  { method: 'GET', path: '/api/terminology/search', auth: 'Optional JWT', desc: 'Search, filter, sort, and paginate terminology records.' },
  { method: 'GET', path: '/api/terminology/{id}', auth: 'Public', desc: 'Inspect single concept with source provenance & mappings.' },
  { method: 'GET', path: '/api/mappings/search', auth: 'Public', desc: 'Browse and filter tracked code mapping relationships.' },
  { method: 'GET', path: '/api/mappings/{id}', auth: 'Public', desc: 'Retrieve full details and evidence for a mapping ID.' },
  { method: 'POST', path: '/api/mappings/compare', auth: 'Optional JWT', desc: 'Compare source and target concepts transparently.' },
  { method: 'GET', path: '/api/integrations/who-icd11/search', auth: 'Optional JWT', desc: 'Query WHO ICD-11 API (or demo mode when unconfigured).' },
  { method: 'POST', path: '/api/integrations/emr/exchange', auth: 'Optional JWT', desc: 'Generate standardized zero-PHI EMR JSON payload.' },
  { method: 'POST', path: '/api/integrations/namaste/import', auth: 'Admin JWT', desc: 'Upload and validate CSV/JSON NAMASTE terminology dataset.' },
];

export const DeveloperPortalPage: React.FC = () => {
  const [activeLang, setActiveLang] = useState<'curl' | 'python' | 'typescript'>('curl');
  const [copied, setCopied] = useState(false);

  const copySnippet = async () => {
    await navigator.clipboard.writeText(SNIPPETS[activeLang]);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-serif text-2xl sm:text-3xl font-bold text-navy-900">Developer Portal</h1>
            <p className="text-sm text-slate-600 mt-1">
              Integrate AYUBridge REST/JSON endpoints into EMR, EHR, or clinical research applications.
            </p>
          </div>
          <div className="flex items-center gap-2.5">
            <a
              href={`${BASE_DISPLAY}/docs`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold"
            >
              Swagger UI
              <ExternalLink className="w-4 h-4 text-teal-400" />
            </a>
            <a
              href={`${BASE_DISPLAY}/redoc`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-slate-300 hover:bg-slate-50 text-navy-900 text-sm font-semibold"
            >
              ReDoc
              <ExternalLink className="w-4 h-4 text-teal-600" />
            </a>
          </div>
        </div>

        {/* Auth & Workflow */}
        <div className="grid md:grid-cols-2 gap-4">
          <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2.5">
            <div className="flex items-center gap-2 text-navy-900 font-bold">
              <KeyRound className="w-5 h-5 text-teal-600" />
              Authentication Instructions (JWT Bearer)
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Protected endpoints (dashboard analytics, curated mapping creation, NAMASTE dataset import, audit logs)
              require an <code className="font-mono bg-slate-100 px-1 rounded">Authorization: Bearer &lt;token&gt;</code>{' '}
              header obtained from <code className="font-mono bg-slate-100 px-1 rounded">POST /api/auth/login</code>.
            </p>
          </div>
          <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2.5">
            <div className="flex items-center gap-2 text-navy-900 font-bold">
              <ShieldCheck className="w-5 h-5 text-teal-600" />
              Standardized Error & Rate Limit Contract
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Errors return structured JSON with HTTP <code className="font-mono">401</code> (unauthorized),{' '}
              <code className="font-mono">403</code> (admin required), <code className="font-mono">404</code> (not found),{' '}
              <code className="font-mono">422</code> (validation error), and <code className="font-mono">429</code> (rate limit).
            </p>
          </div>
        </div>

        {/* Copyable Code Snippets */}
        <div className="bg-navy-900 text-slate-100 rounded-2xl p-5 sm:p-6 shadow-md space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-3">
            <div className="flex items-center gap-2">
              <Code2 className="w-5 h-5 text-teal-400" />
              <span className="font-bold text-sm">Quickstart Code Examples</span>
            </div>
            <div className="flex items-center gap-2">
              {(['curl', 'python', 'typescript'] as const).map((lang) => (
                <button
                  key={lang}
                  type="button"
                  onClick={() => setActiveLang(lang)}
                  className={`px-3 py-1 rounded-lg text-xs font-semibold uppercase ${
                    activeLang === lang ? 'bg-teal-500 text-navy-950' : 'bg-white/10 text-slate-300 hover:text-white'
                  }`}
                >
                  {lang}
                </button>
              ))}
              <button
                type="button"
                onClick={copySnippet}
                className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-white/10 hover:bg-white/20 text-xs font-semibold text-teal-200"
              >
                {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? 'Copied' : 'Copy'}
              </button>
            </div>
          </div>
          <pre className="text-xs sm:text-sm font-mono text-teal-100 overflow-x-auto leading-relaxed">
            {SNIPPETS[activeLang]}
          </pre>
        </div>

        {/* Endpoint Table */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200">
            <h2 className="font-bold text-navy-900 text-base">REST API Endpoint Reference</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                  <th className="py-3 px-4">Method</th>
                  <th className="py-3 px-4">Path</th>
                  <th className="py-3 px-4">Auth</th>
                  <th className="py-3 px-4">Description</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {ENDPOINTS.map((ep) => (
                  <tr key={`${ep.method}-${ep.path}`} className="hover:bg-slate-50">
                    <td className="py-3 px-4">
                      <span
                        className={`px-2 py-0.5 rounded font-mono font-bold ${
                          ep.method === 'GET' ? 'bg-teal-50 text-teal-800' : 'bg-navy-900 text-white'
                        }`}
                      >
                        {ep.method}
                      </span>
                    </td>
                    <td className="py-3 px-4 font-mono font-semibold text-navy-900">{ep.path}</td>
                    <td className="py-3 px-4 text-slate-600">{ep.auth}</td>
                    <td className="py-3 px-4 text-slate-700">{ep.desc}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Illustrative Response Example */}
        <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-2">
          <h3 className="font-bold text-navy-900 text-sm">Standardized Response Schema Example</h3>
          <p className="text-xs text-slate-600">
            Consistent JSON response shape for EMR/EHR ingestion. Unmapped concepts explicitly set{' '}
            <code className="font-mono">mapped_code: null</code>.
          </p>
          <pre className="bg-slate-900 text-teal-100 p-4 rounded-xl text-xs font-mono overflow-x-auto">
{`{
  "terminology_name": "Example terminology",
  "medical_term": "Example term",
  "terminology_code": "SAMPLE-001",
  "mapped_code": null,
  "mapping_status": "unmapped",
  "source": "Illustrative dataset"
}`}
          </pre>
        </div>
      </div>
    </AppShell>
  );
};
