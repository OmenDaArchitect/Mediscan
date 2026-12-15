// Material browser: filter the sourced catalogue and pick 2–6 materials to compare.
// While no verified data has been added, it explains why the catalogue is empty instead.
import { clsx } from "clsx";
import { BarChart3, Database, Loader2 } from "lucide-react";
import { useState } from "react";
import { inputClass, SelectField } from "../../components/form/fields";
import { EmptyState, ErrorState, LoadingState } from "../../components/shared/States";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";
import { useApiResource } from "../../hooks/useApiResource";
import { fetchMaterials, fetchMaterialsStatus } from "../../services/engineeringApi";
import type { Material, MaterialsStatus } from "../../types/engineering";

const MAX_SELECTED = 6;

export function MaterialsBrowser({ running, onCompare }: { running: boolean; onCompare: (ids: string[]) => void }) {
  const status = useApiResource(fetchMaterialsStatus);
  if (status.loading && !status.data) return <LoadingState label="Loading material catalogue…" rows={2} />;
  if (status.error || !status.data)
    return <ErrorState title="Could not load the material catalogue" message={status.error?.message ?? "Unknown error"} onRetry={status.reload} />;
  if (status.data.status === "awaiting_verified_data") return <AwaitingData status={status.data} />;
  return <Catalogue status={status.data} running={running} onCompare={onCompare} />;
}

function AwaitingData({ status }: { status: MaterialsStatus }) {
  return (
    <div className="space-y-6" data-testid="materials-awaiting">
      <EmptyState icon={<Database className="size-6" aria-hidden />} title="Awaiting verified data">
        <p>{status.message}</p>
        <p className="mt-2">The calculators above work without it: enter the property values for your own material.</p>
      </EmptyState>
      <div>
        <h3 className="text-sm font-bold text-ink">Each value will show</h3>
        <ul className="mt-2 flex flex-wrap gap-2">
          {["Source and edition", "Table / page", "Basis (e.g. A-basis, typical)", "Temperature", "Units"].map((item) => (
            <li key={item}><Badge>{item}</Badge></li>
          ))}
        </ul>
        <h3 className="mt-4 text-sm font-bold text-ink">Properties the catalogue supports</h3>
        <p className="mt-1 text-sm text-ink-muted">{status.properties.map((p) => p.label).join(" · ")}</p>
      </div>
    </div>
  );
}

function Catalogue({ status, running, onCompare }: { status: MaterialsStatus; running: boolean; onCompare: (ids: string[]) => void }) {
  const materials = useApiResource(fetchMaterials);
  const [category, setCategory] = useState("all");
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<string[]>([]);

  if (materials.loading && !materials.data) return <LoadingState label="Loading materials…" rows={2} />;
  if (materials.error || !materials.data)
    return <ErrorState title="Could not load materials" message={materials.error?.message ?? "Unknown error"} onRetry={materials.reload} />;

  const needle = search.trim().toLowerCase();
  const visible = materials.data.filter((m: Material) =>
    (category === "all" || m.category === category)
    && (!needle || [m.name, m.designation, m.condition, m.form].filter(Boolean).join(" ").toLowerCase().includes(needle)));
  const toggle = (id: string) =>
    setSelected((current) => current.includes(id) ? current.filter((x) => x !== id) : current.length < MAX_SELECTED ? [...current, id] : current);
  const used = new Set(materials.data.map((m) => m.category));

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <SelectField label="Category" value={category} onChange={setCategory}
          options={[{ value: "all", label: "All categories" }, ...status.categories.filter((c) => used.has(c)).map((c) => ({ value: c, label: c }))]} />
        <div>
          <label htmlFor="material-search" className="mb-1.5 block text-sm font-semibold text-ink">Search</label>
          <input id="material-search" type="search" value={search} onChange={(e) => setSearch(e.target.value)}
            placeholder="Name, designation, condition…" className={inputClass} />
        </div>
      </div>
      <fieldset>
        <legend className="mb-2 text-sm font-semibold text-ink">Select 2–{MAX_SELECTED} materials ({selected.length} selected)</legend>
        {visible.length === 0 ? <p className="text-sm text-ink-subtle">No materials match.</p> : (
          <ul className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            {visible.map((m) => {
              const checked = selected.includes(m.id);
              return (
                <li key={m.id}>
                  <label className={clsx("flex cursor-pointer items-start gap-3 rounded-xl px-3 py-2.5 ring-1 transition-colors",
                    checked ? "bg-teal-soft ring-teal" : "bg-surface ring-line hover:bg-sand")}>
                    <input type="checkbox" className="mt-1 accent-[var(--color-teal)]" checked={checked} onChange={() => toggle(m.id)}
                      disabled={!checked && selected.length >= MAX_SELECTED} />
                    <span className="min-w-0">
                      <span className="block text-sm font-semibold text-ink">{m.name}</span>
                      <span className="block text-xs text-ink-subtle">
                        {[m.designation, m.condition, m.form, m.category].filter(Boolean).join(" · ")} · {Object.keys(m.properties).length} values
                      </span>
                    </span>
                  </label>
                </li>
              );
            })}
          </ul>
        )}
      </fieldset>
      <div className="flex justify-end">
        <Button type="button" disabled={running || selected.length < 2} onClick={() => onCompare(selected)}>
          {running ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <BarChart3 className="size-4" aria-hidden />}
          {running ? "Comparing…" : "Compare"}
        </Button>
      </div>
    </div>
  );
}
