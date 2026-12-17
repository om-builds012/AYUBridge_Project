import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Building2,
  CheckCircle2,
  Code2,
  Database,
  FileJson,
  GitCompare,
  Globe,
  Layers,
  Leaf,
  Lock,
  Search,
  ShieldCheck,
  Stethoscope,
} from 'lucide-react';
import { BrandLogo } from '../components/BrandLogo';
import { useAuth } from '../context/AuthContext';

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-white text-slate-900 flex flex-col">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 bg-navy-900/95 backdrop-blur border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/">
            <BrandLogo size="sm" darkText={false} />
          </Link>
          <nav className="hidden md:flex items-center gap-6 text-sm text-slate-200">
            <a href="#problem" className="hover:text-teal-300 transition-colors">Problem</a>
            <a href="#architecture" className="hover:text-teal-300 transition-colors">Architecture</a>
            <a href="#modules" className="hover:text-teal-300 transition-colors">Modules</a>
            <a href="#benefits" className="hover:text-teal-300 transition-colors">Use Cases</a>
            <Link to="/developer" className="hover:text-teal-300 transition-colors">Developer Portal</Link>
          </nav>
          <div className="flex items-center gap-3">
            <Link
              to="/explorer"
              className="hidden sm:inline-flex items-center px-3.5 py-2 rounded-lg text-sm font-medium text-teal-200 hover:text-white hover:bg-white/10 transition-colors"
            >
              Explorer
            </Link>
            <Link
              to={user ? '/dashboard' : '/auth'}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-teal-500 hover:bg-teal-400 text-navy-950 font-semibold text-sm transition-colors shadow-sm"
            >
              {user ? 'Open Dashboard' : 'Launch Platform'}
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section (Slide 1) */}
      <section className="relative overflow-hidden bg-navy-900 text-white py-16 sm:py-24">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,_rgba(29,138,123,0.28),_transparent_55%)]" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-teal-500/20 border border-teal-400/30 text-teal-200 text-xs font-semibold tracking-wider uppercase">
              Yukti Hackathon 2026 · Team CodeVeda · AISSMS IOIT
            </div>
            <h1 className="font-serif text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight leading-tight">
              AYU<span className="text-teal-400">Bridge</span>
              <span className="block text-2xl sm:text-3xl font-sans font-medium text-slate-200 mt-3">
                Bridging Traditional Indian Medicine with Digital Healthcare
              </span>
            </h1>
            <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
              Make traditional medicine terminology easier to integrate, understand, and exchange across digital
              healthcare systems. AYUBridge acts as a non-invasive REST API interoperability layer connecting{' '}
              <span className="text-white font-semibold">NAMASTE</span> and{' '}
              <span className="text-white font-semibold">WHO ICD-11 TM2</span> with existing EMR/EHR workflows.
            </p>
            <div className="flex flex-wrap gap-3 pt-2">
              <Link
                to={user ? '/dashboard' : '/auth'}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-teal-500 hover:bg-teal-400 text-navy-950 font-bold text-sm transition-all shadow-lg shadow-teal-900/30"
              >
                {user ? 'Go to Dashboard' : 'Sign In / Demo Access'}
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/mapping"
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-white/10 hover:bg-white/15 border border-white/20 text-white font-semibold text-sm transition-colors"
              >
                <GitCompare className="w-4 h-4 text-teal-300" />
                Try Code Mapping Engine
              </Link>
              <Link
                to="/developer"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-navy-800 hover:bg-navy-700 border border-white/10 text-teal-200 font-semibold text-sm transition-colors"
              >
                <Code2 className="w-4 h-4" />
                Developer Portal
              </Link>
            </div>
          </div>

          {/* Hub Diagram matching Slide 1 */}
          <div className="lg:col-span-5">
            <div className="rounded-3xl bg-navy-800/70 border border-white/15 p-6 sm:p-8 shadow-2xl">
              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-2xl bg-navy-900/90 border border-teal-400/25 p-4 text-center space-y-2">
                  <div className="w-11 h-11 rounded-full bg-teal-500/20 text-teal-300 flex items-center justify-center mx-auto">
                    <Leaf className="w-5 h-5" />
                  </div>
                  <p className="text-sm font-bold text-white">NAMASTE</p>
                  <p className="text-xs text-slate-300">Ayurveda, Siddha & Unani Terms</p>
                </div>
                <div className="rounded-2xl bg-navy-900/90 border border-teal-400/25 p-4 text-center space-y-2">
                  <div className="w-11 h-11 rounded-full bg-teal-500/20 text-teal-300 flex items-center justify-center mx-auto">
                    <Building2 className="w-5 h-5" />
                  </div>
                  <p className="text-sm font-bold text-white">EMR / EHR</p>
                  <p className="text-xs text-slate-300">Existing Hospital Software</p>
                </div>
              </div>

              <div className="my-4 rounded-2xl bg-gradient-to-r from-teal-600 to-teal-500 p-4 text-center shadow-lg">
                <p className="text-xs uppercase tracking-widest text-teal-100 font-semibold">Central Interoperability Hub</p>
                <p className="text-lg font-bold text-white mt-0.5">AYUBridge REST API</p>
                <p className="text-xs text-teal-50 mt-1">Search · Transparent Status · Validation · Audit</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="rounded-2xl bg-navy-900/90 border border-teal-400/25 p-4 text-center space-y-2">
                  <div className="w-11 h-11 rounded-full bg-teal-500/20 text-teal-300 flex items-center justify-center mx-auto">
                    <Globe className="w-5 h-5" />
                  </div>
                  <p className="text-sm font-bold text-white">ICD-11 TM2</p>
                  <p className="text-xs text-slate-300">WHO Chapter 26 Classification</p>
                </div>
                <div className="rounded-2xl bg-navy-900/90 border border-teal-400/25 p-4 text-center space-y-2">
                  <div className="w-11 h-11 rounded-full bg-teal-500/20 text-teal-300 flex items-center justify-center mx-auto">
                    <Code2 className="w-5 h-5" />
                  </div>
                  <p className="text-sm font-bold text-white">Developer Apps</p>
                  <p className="text-xs text-slate-300">Standardized JSON & OpenAPI</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Problem Statement (Slide 2) */}
      <section id="problem" className="py-16 bg-slate-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-3xl">
            <p className="text-xs font-bold uppercase tracking-widest text-teal-600">02 · Problem Statement</p>
            <h2 className="font-serif text-3xl font-bold text-navy-900 mt-1">
              Terminology gaps complicate integration
            </h2>
            <p className="text-slate-600 mt-3">
              Integrating NAMASTE and WHO ICD-11 TM2 into existing EMR systems aligned with Indian EHR standards is
              blocked by fragmented vocabularies and duplicated engineering effort.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mt-10">
            {[
              {
                title: 'Consistency',
                desc: 'Traditional medicine terms and codes need one consistent, queryable representation.',
                icon: Layers,
              },
              {
                title: 'Varied Formats',
                desc: 'EMR A, EMR B, and reporting tools use incompatible schemas and local vocabularies.',
                icon: FileJson,
              },
              {
                title: 'Extra Effort',
                desc: 'Adding classifications separately inside every hospital EMR requires repeated custom builds.',
                icon: Database,
              },
              {
                title: 'Harder Exchange',
                desc: 'Inconsistent terms complicate clinical exchange, analytics, and public health reporting.',
                icon: GitCompare,
              },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.title} className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
                  <div className="w-10 h-10 rounded-xl bg-teal-50 text-teal-600 flex items-center justify-center mb-4">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="font-bold text-navy-900">{item.title}</h3>
                  <p className="text-sm text-slate-600 mt-2 leading-relaxed">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Architecture & Data Flow (Slides 3 & 4) */}
      <section id="architecture" className="py-16 bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-10 items-start">
          <div className="lg:col-span-6 space-y-5">
            <p className="text-xs font-bold uppercase tracking-widest text-teal-600">03 · Proposed Solution & Data Flow</p>
            <h2 className="font-serif text-3xl font-bold text-navy-900">
              An API-based interoperability layer
            </h2>
            <p className="text-slate-600 leading-relaxed">
              AYUBridge sits cleanly between clinicians/EMRs and terminology authorities. It never replaces hospital
              software and never fabricates official equivalences when a mapping is unverified or absent.
            </p>
            <div className="space-y-3">
              {[
                '1. Doctor / Existing EMR sends term or code query over HTTPS REST',
                '2. AYUBridge Auth, RBAC, Rate Limiter & Input Validator inspect request',
                '3. Terminology Search + Mapping Engine resolves NAMASTE & ICD-11 TM2 concepts',
                '4. Queries PostgreSQL cache, NAMASTE dataset, or live WHO ICD-11 API',
                '5. Returns standardized JSON with explicit mapping_status & source traceability',
              ].map((step) => (
                <div key={step} className="flex items-start gap-3 p-3 rounded-xl bg-teal-50/70 border border-teal-100">
                  <CheckCircle2 className="w-5 h-5 text-teal-600 shrink-0 mt-0.5" />
                  <span className="text-sm font-medium text-navy-900">{step}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-6 space-y-5">
            <div className="rounded-2xl bg-navy-900 text-slate-100 p-6 shadow-lg">
              <div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4">
                <span className="text-xs font-mono text-teal-300">GET /api/terminology/search?q=Jwara</span>
                <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 text-[11px] font-semibold">
                  Illustrative Payload
                </span>
              </div>
              <pre className="text-xs sm:text-sm font-mono text-teal-100 overflow-x-auto leading-relaxed">
{`{
  "terminology_name": "NAMASTE",
  "medical_term": "Jwara (Febrile Disorder Pattern)",
  "terminology_code": "DEMO-NAM-AYU-001",
  "mapped_code": "DEMO-TM2-DIS-101",
  "mapping_status": "validated",
  "source": "Illustrative NAMASTE Demonstration Dataset",
  "is_demo_data": true
}`}
              </pre>
            </div>
            <div className="rounded-2xl bg-amber-50 border border-amber-200 p-4 flex items-start gap-3">
              <ShieldCheck className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
              <div className="text-xs sm:text-sm text-amber-900 leading-relaxed">
                <strong>Standards & Transparency Guardrail:</strong> Mapping coverage depends on available official
                terminology data; not every term has an equivalent. AYUBridge evaluates Indian EHR Standards and HL7
                FHIR profiles without falsely claiming formal compliance.
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Core Modules (Slide 3) */}
      <section id="modules" className="py-16 bg-slate-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto">
            <p className="text-xs font-bold uppercase tracking-widest text-teal-600">04 · Core Platform Modules</p>
            <h2 className="font-serif text-3xl font-bold text-navy-900 mt-1">
              Full-stack modules built for live demonstration
            </h2>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-5 mt-10">
            {[
              {
                title: 'Terminology Explorer',
                desc: 'Full-text search across terms, codes, native scripts, branches, and mapping status with pagination.',
                icon: Search,
                to: '/explorer',
              },
              {
                title: 'Code Mapping Engine',
                desc: 'Compare source and target concepts with Validated, Partial, Unmapped, and Unverified status badges.',
                icon: GitCompare,
                to: '/mapping',
              },
              {
                title: 'WHO & NAMASTE Sync',
                desc: 'Configurable WHO ICD-11 OAuth2 client, NAMASTE CSV/JSON importer, and EMR JSON simulator.',
                icon: Database,
                to: '/integrations',
              },
              {
                title: 'Security & Dev Portal',
                desc: 'JWT auth, RBAC, rate limiting, audit logs, copyable code samples, and live Swagger/OpenAPI docs.',
                icon: Lock,
                to: '/developer',
              },
            ].map((mod) => {
              const Icon = mod.icon;
              return (
                <Link
                  key={mod.title}
                  to={mod.to}
                  className="group bg-white rounded-2xl p-6 border border-slate-200 hover:border-teal-400 hover:shadow-md transition-all flex flex-col justify-between"
                >
                  <div>
                    <div className="w-11 h-11 rounded-xl bg-navy-900 text-teal-300 flex items-center justify-center mb-4 group-hover:bg-teal-600 group-hover:text-white transition-colors">
                      <Icon className="w-5 h-5" />
                    </div>
                    <h3 className="font-bold text-navy-900">{mod.title}</h3>
                    <p className="text-sm text-slate-600 mt-2 leading-relaxed">{mod.desc}</p>
                  </div>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-teal-600 mt-4 group-hover:translate-x-0.5 transition-transform">
                    Open module <ArrowRight className="w-3.5 h-3.5" />
                  </span>
                </Link>
              );
            })}
          </div>
        </div>
      </section>

      {/* Who Benefits & Roadmap (Slides 5 & 6) */}
      <section id="benefits" className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-14">
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {[
              { title: 'Hospitals', desc: 'Teams running existing EMR/EHR systems without replacing core software.', icon: Building2 },
              { title: 'Practitioners', desc: 'Ayurveda, Siddha, and Unani practitioners documenting standardized codes.', icon: Stethoscope },
              { title: 'Developers', desc: 'Healthcare software teams integrating one reusable REST API instead of custom silos.', icon: Code2 },
              { title: 'Reporting & Research', desc: 'Consistent coding and transparent provenance for clinical data reporting.', icon: FileJson },
            ].map((b) => {
              const Icon = b.icon;
              return (
                <div key={b.title} className="rounded-2xl bg-teal-50/50 border border-teal-100 p-5">
                  <Icon className="w-5 h-5 text-teal-600 mb-3" />
                  <h3 className="font-bold text-navy-900 text-sm">{b.title}</h3>
                  <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{b.desc}</p>
                </div>
              );
            })}
          </div>

          <div className="rounded-3xl bg-navy-900 text-white p-8 sm:p-10">
            <p className="text-xs font-bold uppercase tracking-widest text-teal-400">Implementation Roadmap Delivered</p>
            <div className="grid sm:grid-cols-5 gap-4 mt-6">
              {[
                ['Phase 1', 'Study', 'Official terminology sources & requirements'],
                ['Phase 2', 'Build', 'FastAPI search API & PostgreSQL schema'],
                ['Phase 3', 'Map', 'Transparent status & evidence mapping'],
                ['Phase 4', 'Demo', 'React SaaS UI & EMR exchange simulator'],
                ['Phase 5', 'Test', 'Automated API, auth & validation tests'],
              ].map(([phase, title, desc]) => (
                <div key={phase} className="rounded-2xl bg-white/5 border border-white/10 p-4">
                  <span className="text-[11px] font-bold uppercase text-teal-300">{phase}</span>
                  <h4 className="font-bold text-white mt-1">{title}</h4>
                  <p className="text-xs text-slate-300 mt-1.5 leading-relaxed">{desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Footer (Team CodeVeda & AISSMS IOIT) */}
      <footer className="bg-navy-950 text-slate-300 py-10 mt-auto border-t border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2">
            <BrandLogo size="sm" darkText={false} />
            <p className="text-xs text-slate-400">
              AYUBridge — Connecting Systems. Standardizing Terminology. Enabling Interoperability.
            </p>
          </div>
          <div className="text-xs space-y-1 md:text-right">
            <p className="text-white font-semibold">Team CodeVeda · Yukti Hackathon 2026</p>
            <p>Leader: Vedika Shinde · Members: Om Tupere, Vedant Sasane, Poorva Gaikwad</p>
            <p className="text-teal-300">Institute: AISSMS Institute of Information Technology (AISSMS IOIT)</p>
          </div>
        </div>
      </footer>
    </div>
  );
};
