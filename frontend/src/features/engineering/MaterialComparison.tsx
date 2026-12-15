// Side-by-side table and bar chart for a material-comparison result (shown inside ResultView).
import { BarChart3 } from "lucide-react";
import { useState } from "react";
import { SelectField } from "../../components/form/fields";
import { Card } from "../../components/ui/Card";
import type { ResultEnvelope } from "../../types/api";
import { isMaterialComparison } from "../../types/engineering";
import { formatValue } from "../../utils/format";
import { PropertyBarChart } from "./PropertyBarChart";

export function MaterialComparison({ result }: { result: ResultEnvelope }) {
  const details = isMaterialComparison(result) ? result.details : null;
  const charted = details?.properties.filter((p) => details.materials.some((m) => p.key in m.properties)) ?? [];
  const [chartKey, setChartKey] = useState(charted[0]?.key ?? "");
  if (!details || charted.length === 0) return null;
  const property = charted.find((p) => p.key === chartKey) ?? charted[0];

  return (
    <Card className="p-5 print:shadow-none">
      <h3 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wide text-ink-subtle">
        <BarChart3 className="size-4 text-teal" aria-hidden /> Side-by-side comparison
      </h3>
      <div className="mt-4 overflow-x-auto">
        <table className="w-full min-w-[32rem] text-left text-sm" data-testid="comparison-table">
          <thead>
            <tr className="border-b border-line text-xs uppercase tracking-wide text-ink-subtle">
              <th scope="col" className="py-2 pr-4 font-semibold">Property</th>
              {details.materials.map((m) => (
                <th key={m.id} scope="col" className="py-2 pr-4 font-semibold normal-case">
                  <span className="block text-ink">{m.name}</span>
                  <span className="block font-normal">{[m.designation, m.condition, m.form].filter(Boolean).join(" · ")}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {charted.map((p) => (
              <tr key={p.key} className="border-b border-line/60 align-top">
                <th scope="row" className="py-2 pr-4 font-medium text-ink">
                  {p.label}{p.unit !== "1" && <span className="font-normal text-ink-subtle"> ({p.unit})</span>}
                </th>
                {details.materials.map((m) => {
                  const v = m.properties[p.key];
                  return (
                    <td key={m.id} className="py-2 pr-4 tabular-nums">
                      {v ? (
                        <>
                          <span className="font-semibold text-ink">{formatValue(v.value)}</span>
                          <span className="block text-xs text-ink-subtle">{v.basis}, {v.temperature_c} °C · {v.source_id}, {v.table_page}</span>
                        </>
                      ) : <span className="text-ink-subtle">Not available</span>}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-6 max-w-xs print:hidden">
        <SelectField label="Chart property" value={property.key} onChange={setChartKey}
          options={charted.map((p) => ({ value: p.key, label: p.label }))} />
      </div>
      <div className="mt-4">
        <PropertyBarChart materials={details.materials} property={property} />
      </div>
    </Card>
  );
}
