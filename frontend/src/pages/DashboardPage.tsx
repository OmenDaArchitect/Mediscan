import { clsx } from "clsx";
import { ArrowRight, BookOpenCheck, Info, Layers, ShieldCheck, Sparkles } from "lucide-react";
import { Link } from "react-router";
import { usePlatform } from "../app/ModulesContext";
import { Expandable } from "../components/shared/Expandable";
import { EmptyState, ErrorState, LoadingState } from "../components/shared/States";
import { Badge } from "../components/ui/Badge";
import { buttonClasses } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { MODULE_META, MODULE_ORDER } from "../features/moduleMeta";
import type { ModuleInfo } from "../types/api";

function ModuleCard({ module, index }: { module: ModuleInfo; index: number }) {
  const meta = MODULE_META[module.id];
  const Icon = meta.icon;
  const available = module.features.filter((f) => f.status === "implemented").length;

  return (
    <Link
      to={meta.path}
      style={{ animationDelay: `${index * 70}ms` }}
      className="group relative flex animate-rise flex-col overflow-hidden rounded-card bg-surface p-6 shadow-card ring-1 ring-line/70 transition-all duration-300 hover:-translate-y-1 hover:shadow-lift hover:ring-teal/30"
    >
      <span className={clsx("absolute inset-x-0 top-0 h-1 origin-left scale-x-25 transition-transform duration-500 group-hover:scale-x-100", meta.accent.bar)} aria-hidden />
      <div className="flex items-start justify-between gap-4">
        <span className={clsx("grid size-12 place-items-center rounded-2xl ring-1", meta.accent.bg, meta.accent.text, meta.accent.ring)}>
          <Icon className="size-6" aria-hidden />
        </span>
        <Badge tone={available ? "success" : "neutral"}>
          {available ? `${available} features live` : `Planned · Phase ${module.planned_phase}`}
        </Badge>
      </div>
      <h3 className="mt-5 text-lg font-bold tracking-tight text-ink">{module.name}</h3>
      <p className={clsx("text-sm font-semibold", meta.accent.text)}>{module.tagline}</p>
      <p className="mt-3 flex-1 text-sm leading-relaxed text-ink-muted">{module.description}</p>
      <span className="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-forest">
        Open module
        <ArrowRight className="size-4 transition-transform duration-200 group-hover:translate-x-1" aria-hidden />
      </span>
    </Link>
  );
}

function Hero() {
  return (
    <section className="relative overflow-hidden rounded-[1.75rem] bg-forest px-6 py-10 text-white shadow-lift sm:px-10 sm:py-14">
      {/* Decorative molecular-grid motif */}
      <svg aria-hidden className="pointer-events-none absolute -right-16 -top-10 h-[130%] opacity-[0.13]" viewBox="0 0 400 400">
        <g fill="none" stroke="#F4B860" strokeWidth="1.5">
          <polygon points="200,60 270,100 270,180 200,220 130,180 130,100" />
          <polygon points="270,180 340,220 340,300 270,340 200,300 200,220" />
          <polygon points="130,180 200,220 200,300 130,340 60,300 60,220" />
          <line x1="200" y1="60" x2="200" y2="10" /><line x1="340" y1="220" x2="390" y2="190" />
        </g>
        <g fill="#F4B860">
          {[[200, 60], [270, 100], [270, 180], [130, 100], [130, 180], [200, 220], [340, 220], [340, 300], [270, 340], [200, 300], [60, 220], [60, 300], [130, 340]].map(([x, y]) => (
            <circle key={`${x}-${y}`} cx={x} cy={y} r="5" />
          ))}
        </g>
      </svg>
      <div className="relative max-w-2xl animate-rise">
        <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold tracking-wide text-amber-soft ring-1 ring-white/15">
          <Sparkles className="size-3.5" aria-hidden /> Educational prototype · v0.1
        </span>
        <h1 className="mt-5 text-4xl font-extrabold leading-[1.08] tracking-tight sm:text-5xl">
          One platform.<br />
          <span className="text-[#F4B860]">Four specialised</span> analysis engines.
        </h1>
        <p className="mt-5 max-w-xl text-base leading-relaxed text-white/80 sm:text-lg">
          MEDISCAN brings selected health, chemistry, laboratory and engineering workflows into one
          consistent experience — with clear units, assumptions, sources and limitations on every result.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link to={MODULE_META.chemistry.path} className={buttonClasses("accent")}>
            Explore MEDISCAN CHEM <ArrowRight className="size-4" aria-hidden />
          </Link>
          <a href="#modules" className={buttonClasses("ghost", "text-white/90 ring-1 ring-white/25 hover:bg-white/10 hover:text-white")}>
            View all modules
          </a>
        </div>
      </div>
    </section>
  );
}

const PRINCIPLES = [
  { icon: Layers, title: "Specialised engines", text: "Each domain uses its own validated method — one interface does not mean one model." },
  { icon: BookOpenCheck, title: "Evidence-aware", text: "Results show units, assumptions, data sources and whether values are calculated or reference." },
  { icon: ShieldCheck, title: "Safe by design", text: "No diagnosis, drug recommendation, lab certification or engineering safety approval." },
];

export function DashboardPage() {
  const { modules } = usePlatform();
  const ordered = modules.data
    ? MODULE_ORDER.map((id) => modules.data!.find((m) => m.id === id)).filter((m): m is ModuleInfo => Boolean(m))
    : [];

  return (
    <div className="space-y-14">
      <Hero />

      <section aria-labelledby="principles-heading">
        <h2 id="principles-heading" className="sr-only">Platform principles</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {PRINCIPLES.map(({ icon: Icon, title, text }) => (
            <div key={title} className="flex gap-4 rounded-2xl p-1">
              <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-amber-soft text-[#8a4f12]">
                <Icon className="size-5" aria-hidden />
              </span>
              <div>
                <p className="font-semibold text-ink">{title}</p>
                <p className="mt-1 text-sm leading-relaxed text-ink-muted">{text}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section id="modules" aria-labelledby="modules-heading" className="scroll-mt-24">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-teal">Modules</p>
            <h2 id="modules-heading" className="mt-1 text-2xl font-bold tracking-tight sm:text-3xl">Choose an analysis domain</h2>
          </div>
          <p className="max-w-sm text-sm text-ink-muted">Descriptions and feature status are loaded live from the MEDISCAN API.</p>
        </div>
        {modules.loading && <div className="grid gap-5 md:grid-cols-2"><LoadingState label="Loading modules…" rows={4} /></div>}
        {modules.error && (
          <ErrorState title="Could not load modules" message={modules.error.message} onRetry={modules.reload} />
        )}
        {!modules.loading && !modules.error && (
          <div className="grid gap-5 md:grid-cols-2">
            {ordered.map((module, index) => <ModuleCard key={module.id} module={module} index={index} />)}
          </div>
        )}
      </section>

      <section aria-labelledby="recent-heading" className="grid gap-6 lg:grid-cols-[1.3fr_1fr]">
        <Card className="p-6">
          <h2 id="recent-heading" className="text-lg font-bold tracking-tight">Recent analyses</h2>
          <p className="mt-1 text-sm text-ink-muted">Your analysis history will appear here.</p>
          <div className="mt-5">
            <EmptyState title="No analyses yet">
              Analysis history (stored locally in SQLite, never including uploaded images) arrives
              with the first working module in Phase 3.
            </EmptyState>
          </div>
        </Card>
        <div className="space-y-3">
          <h2 className="text-lg font-bold tracking-tight">Guidance</h2>
          <Expandable title="How MEDISCAN works" icon={<Info className="size-4 text-teal" aria-hidden />} defaultOpen>
            <ol className="list-decimal space-y-1 pl-5">
              <li>Choose a module and read what it can and cannot do.</li>
              <li>Enter text, upload a supported file or pick a sample input.</li>
              <li>Review validation feedback, then run the analysis.</li>
              <li>Read the result with its units, assumptions, sources and limitations.</li>
            </ol>
          </Expandable>
          <Expandable title="Important limitations" icon={<ShieldCheck className="size-4 text-amber" aria-hidden />}>
            MEDISCAN is an educational prototype. It does not diagnose disease, recommend medication,
            certify laboratory measurements or approve engineering designs, and it does not replace
            specialist tools such as PubChem, SwissADME, LIMS products or MatWeb.
          </Expandable>
          <Expandable title="Privacy" icon={<Layers className="size-4 text-teal" aria-hidden />}>
            Uploaded health images are processed in memory and never stored. No account or personal
            information is required.
          </Expandable>
        </div>
      </section>
    </div>
  );
}
