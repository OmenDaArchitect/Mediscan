import { clsx } from "clsx";
import { ArrowLeft, CheckCircle2, Construction, FileInput, ShieldAlert, XCircle } from "lucide-react";
import { Link, useParams } from "react-router";
import { usePlatform } from "../app/ModulesContext";
import { Expandable } from "../components/shared/Expandable";
import { FeatureStatusBadge } from "../components/shared/FeatureStatusBadge";
import { EmptyState, ErrorState, LoadingState } from "../components/shared/States";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { Tooltip } from "../components/ui/Tooltip";
import { isModuleId, MODULE_META } from "../features/moduleMeta";
import { MODULE_WORKSPACES } from "../features/workspaces";
import { NotFoundPage } from "./NotFoundPage";

export function ModulePage() {
  const { moduleId } = useParams();
  const { modules } = usePlatform();

  if (!isModuleId(moduleId)) return <NotFoundPage />;
  const meta = MODULE_META[moduleId];
  const Icon = meta.icon;

  if (modules.loading) return <LoadingState label="Loading module…" rows={3} />;
  if (modules.error || !modules.data)
    return <ErrorState title="Could not load this module" message={modules.error?.message ?? "Unknown error"} onRetry={modules.reload} />;

  const module = modules.data.find((m) => m.id === moduleId);
  if (!module) return <NotFoundPage />;
  const implemented = module.features.filter((f) => f.status === "implemented").length;
  const Workspace = MODULE_WORKSPACES[moduleId];
  // When printing a result, only the workspace (the report) is printed.
  const printHidden = Workspace ? "print:hidden" : undefined;

  return (
    <article className="space-y-8" aria-labelledby="module-title">
      <Link to="/" className="inline-flex items-center gap-1.5 rounded-lg print:hidden text-sm font-medium text-ink-muted hover:text-ink">
        <ArrowLeft className="size-4" aria-hidden /> Dashboard
      </Link>

      <header className={clsx("animate-rise", printHidden)}>
        <div className="flex flex-wrap items-center gap-4">
          <span className={clsx("grid size-14 place-items-center rounded-2xl ring-1", meta.accent.bg, meta.accent.text, meta.accent.ring)}>
            <Icon className="size-7" aria-hidden />
          </span>
          <div className="min-w-0 flex-1">
            <p className={clsx("text-sm font-semibold", meta.accent.text)}>{module.tagline}</p>
            <h1 id="module-title" className="text-3xl font-extrabold tracking-tight sm:text-4xl">{module.name}</h1>
          </div>
          <Tooltip label="Modules are built one at a time and tested before they are marked available.">
            <span tabIndex={0} className="rounded-full">
              <Badge tone={implemented ? "success" : "warning"}>
                {implemented ? `${implemented}/${module.features.length} features available` : `In development · Phase ${module.planned_phase}`}
              </Badge>
            </span>
          </Tooltip>
        </div>
        <p className="mt-5 max-w-3xl text-base leading-relaxed text-ink-muted sm:text-lg">{module.description}</p>
      </header>

      <Card className="p-6 sm:p-8 print:p-0 print:shadow-none print:ring-0">
        <div className={clsx("flex items-center justify-between gap-3", printHidden)}>
          <h2 className="text-lg font-bold tracking-tight">Analysis workspace</h2>
          <span className="flex flex-wrap gap-2">
            {module.input_types.map((type) => (
              <Badge key={type} tone="info"><FileInput className="size-3.5" aria-hidden />{type}</Badge>
            ))}
          </span>
        </div>
        <div className="mt-5">
          {Workspace ? <Workspace /> : (
            <EmptyState icon={<Construction className="size-6" aria-hidden />} title="This workspace is not available yet">
              The {module.name} analysis engine is scheduled for <strong>Phase {module.planned_phase}</strong>.
              No results are simulated: inputs and real calculations will appear here once the
              backend service is implemented and tested.
            </EmptyState>
          )}
        </div>
      </Card>

      <section aria-labelledby="features-heading" className={printHidden}>
        <h2 id="features-heading" className="mb-4 text-lg font-bold tracking-tight">{implemented ? "Functionality" : "Planned functionality"}</h2>
        <ul className="grid gap-3 sm:grid-cols-2">
          {module.features.map((feature) => (
            <li key={feature.name} className="flex items-start justify-between gap-4 rounded-2xl bg-surface p-4 ring-1 ring-line transition-colors hover:ring-teal/30">
              <div>
                <p className="font-semibold text-ink">{feature.name}</p>
                <p className="mt-0.5 text-sm text-ink-muted">{feature.description}</p>
              </div>
              <FeatureStatusBadge status={feature.status} />
            </li>
          ))}
        </ul>
      </section>

      <section className={clsx("grid gap-4 md:grid-cols-2", printHidden)} aria-label="Scope">
        <Card className="p-6">
          <h2 className="flex items-center gap-2 font-bold"><CheckCircle2 className="size-5 text-teal" aria-hidden />What it does</h2>
          <ul className="mt-3 space-y-2 text-sm text-ink-muted">
            {module.can_do.map((item) => <li key={item} className="flex gap-2"><span aria-hidden className="mt-2 size-1.5 shrink-0 rounded-full bg-teal" />{item}</li>)}
          </ul>
        </Card>
        <Card className="p-6">
          <h2 className="flex items-center gap-2 font-bold"><XCircle className="size-5 text-coral" aria-hidden />What it does not do</h2>
          <ul className="mt-3 space-y-2 text-sm text-ink-muted">
            {module.cannot_do.map((item) => <li key={item} className="flex gap-2"><span aria-hidden className="mt-2 size-1.5 shrink-0 rounded-full bg-coral" />{item}</li>)}
          </ul>
        </Card>
      </section>

      <div className={printHidden}>
        <Expandable title="Limitations and disclaimer" icon={<ShieldAlert className="size-4 text-amber" aria-hidden />}>
          {module.disclaimer}
        </Expandable>
      </div>
    </article>
  );
}
