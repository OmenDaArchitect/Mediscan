// The chemistry-specific visuals shown inside a ResultView: the 2D structure image
// and the Lipinski Rule of Five table. Reads `details` from a chemistry result.
import { Check, X } from "lucide-react";
import type { ResultEnvelope } from "../../types/api";
import { isChemistryResult, type LipinskiRule } from "../../types/chemistry";
import { formatValue } from "../../utils/format";
import { Badge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";

function Structure({ svg, title }: { svg: string; title: string }) {
  return (
    <Card className="p-4 print:shadow-none">
      <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-ink-subtle">2D structure</h3>
      <div className="grid min-h-56 place-items-center rounded-xl bg-ivory/70 p-2 ring-1 ring-line/60">
        {/* Shown as an <img>, never inserted as HTML: an image cannot run scripts,
            even if text inside the SVG came from user input. */}
        <img
          src={`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`}
          alt={`Two-dimensional structure of ${title}`}
          className="h-auto w-full max-w-md"
        />
      </div>
    </Card>
  );
}

function RuleRow({ rule }: { rule: LipinskiRule }) {
  return (
    <li className="flex items-center justify-between gap-3 py-2">
      <span className="flex items-center gap-2 text-sm text-ink">
        <span
          className={`grid size-5 shrink-0 place-items-center rounded-full ${rule.passed ? "bg-teal-soft text-forest" : "bg-coral-soft text-coral"}`}
          aria-hidden
        >
          {rule.passed ? <Check className="size-3.5" /> : <X className="size-3.5" />}
        </span>
        {rule.label}
      </span>
      <span className="shrink-0 text-sm font-semibold tabular-nums text-ink-muted">
        {formatValue(rule.value)}{rule.unit ? ` ${rule.unit}` : ""}
        <span className="sr-only">{rule.passed ? " — passes" : " — exceeds the limit"}</span>
      </span>
    </li>
  );
}

function Lipinski({ violations, passes, rules }: { violations: number; passes: boolean; rules: LipinskiRule[] }) {
  return (
    <Card className="p-4 print:shadow-none">
      <div className="mb-2 flex items-center justify-between gap-3">
        <h3 className="text-sm font-bold uppercase tracking-wide text-ink-subtle">Lipinski Rule of Five</h3>
        <Badge tone={passes ? "success" : "danger"}>
          {passes ? "Meets the rule" : "Does not meet the rule"}
        </Badge>
      </div>
      <ul className="divide-y divide-line">
        {rules.map((rule) => <RuleRow key={rule.key} rule={rule} />)}
      </ul>
      <p className="mt-3 text-xs text-ink-subtle">
        {violations === 0
          ? "No limits exceeded."
          : `${violations} of 4 limits exceeded. The rule allows up to one.`}
      </p>
    </Card>
  );
}

export function StructureAndLipinski({ result }: { result: ResultEnvelope }) {
  if (!isChemistryResult(result)) return null;
  const { structure_svg, lipinski } = result.details;
  return (
    <div className="grid gap-4 md:grid-cols-2 print:grid-cols-2">
      <Structure svg={structure_svg} title={result.title} />
      <Lipinski violations={lipinski.violations} passes={lipinski.passes} rules={lipinski.rules} />
    </div>
  );
}
