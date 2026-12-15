// Plain-SVG horizontal bar chart of one material property (no chart library).
// One series in one colour, so no legend: each bar has its material name above it and its value
// at its end. Hovering a bar shows the value with its basis and temperature. The comparison
// table beside it is the accessible table view of the same numbers.
import type { Material, MaterialPropertyDef } from "../../types/engineering";
import { formatValue } from "../../utils/format";

const WIDTH = 640;
const ROW = 46;
const BAR = 16;
const VALUE_SPACE = 110; // room for the value label at the end of the longest bar

export function PropertyBarChart({ materials, property }: { materials: Material[]; property: MaterialPropertyDef }) {
  const rows = materials
    .map((m) => ({ material: m, value: m.properties[property.key] }))
    .filter((r): r is { material: Material; value: NonNullable<typeof r.value> } => r.value !== undefined);
  if (rows.length === 0) return <p className="text-sm text-ink-subtle">No values for {property.label}.</p>;

  const unit = property.unit === "1" ? "" : ` ${property.unit}`;
  const low = Math.min(0, ...rows.map((r) => r.value.value));
  const high = Math.max(0, ...rows.map((r) => r.value.value));
  const span = high - low || 1;
  const plot = WIDTH - VALUE_SPACE;
  const x = (v: number) => ((v - low) / span) * plot;
  const height = rows.length * ROW + 8;

  return (
    <figure className="break-inside-avoid">
      <svg viewBox={`0 0 ${WIDTH} ${height}`} className="h-auto w-full" role="img"
        aria-label={`${property.label} of the selected materials`} data-testid="property-chart">
        <line x1={x(0)} x2={x(0)} y1={0} y2={height} stroke="var(--color-line)" strokeWidth={1} />
        {rows.map(({ material, value }, i) => {
          const top = i * ROW;
          const start = Math.min(x(0), x(value.value));
          const barWidth = Math.max(Math.abs(x(value.value) - x(0)), 1);
          const label = `${formatValue(value.value)}${unit}`;
          return (
            <g key={material.id}>
              <title>{`${material.name}: ${label} (${value.basis}, ${value.temperature_c} °C)`}</title>
              <text x={0} y={top + 14} fontSize={13} fill="var(--color-ink-muted)">{material.name}</text>
              {/* Invisible taller hit area so the tooltip is easy to reach. */}
              <rect x={0} y={top} width={WIDTH} height={ROW} fill="transparent" />
              <rect x={start} y={top + 22} width={barWidth} height={BAR} rx={4} fill="var(--color-teal)" />
              <text x={start + barWidth + 6} y={top + 35} fontSize={13} fontWeight={600} fill="var(--color-ink)">{label}</text>
            </g>
          );
        })}
      </svg>
      <figcaption className="mt-2 text-xs text-ink-subtle">
        {property.label}{unit && ` (${property.unit})`}, reference values as published. Bars start at zero.
      </figcaption>
    </figure>
  );
}
