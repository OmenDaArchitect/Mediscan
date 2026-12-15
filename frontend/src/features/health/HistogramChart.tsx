// Plain-SVG brightness histogram (no chart library). One series in one colour, so no legend;
// axis labels give the scale, each bar has a hover tooltip, and a table view lists every bin.
import { Card } from "../../components/ui/Card";

const WIDTH = 640;
const HEIGHT = 180;
const LEFT = 40;
const BOTTOM = 24;
const GAP = 1;

export function HistogramChart({ histogram }: { histogram: number[] }) {
  const bins = histogram.length;
  const step = 256 / bins;
  const top = Math.max(...histogram, 0.0001);
  const plotW = WIDTH - LEFT;
  const plotH = HEIGHT - BOTTOM - 8;
  const barW = plotW / bins;
  const y = (pct: number) => 8 + plotH - (pct / top) * plotH;
  const range = (i: number) => `${Math.round(i * step)}–${Math.round((i + 1) * step) - 1}`;

  return (
    <Card className="p-5 break-inside-avoid print:shadow-none">
      <h3 className="text-sm font-bold uppercase tracking-wide text-ink-subtle">Brightness histogram</h3>
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="mt-3 h-auto w-full" role="img" data-testid="histogram-chart"
        aria-label={`Share of pixels at each brightness level, in ${bins} bins from 0 (black) to 255 (white)`}>
        <line x1={LEFT} x2={WIDTH} y1={y(0)} y2={y(0)} stroke="var(--color-line)" />
        <text x={LEFT - 6} y={y(top) + 4} textAnchor="end" fontSize={11} fill="var(--color-ink-subtle)">{top.toFixed(1)} %</text>
        <text x={LEFT - 6} y={y(0)} textAnchor="end" fontSize={11} fill="var(--color-ink-subtle)">0</text>
        {histogram.map((pct, i) => (
          <g key={i}>
            <title>{`Brightness ${range(i)}: ${pct.toFixed(2)} % of pixels`}</title>
            {/* Full-height invisible hit area so the tooltip is easy to reach on thin bars. */}
            <rect x={LEFT + i * barW} y={8} width={barW} height={plotH} fill="transparent" />
            {pct > 0 && (
              <rect x={LEFT + i * barW + GAP / 2} y={y(pct)} width={Math.max(barW - GAP, 0.5)} height={y(0) - y(pct)}
                rx={1} fill="var(--color-teal)" />
            )}
          </g>
        ))}
        {[0, 64, 128, 192, 255].map((level) => (
          <text key={level} x={LEFT + (level / 256) * plotW} y={HEIGHT - 6} fontSize={11} fill="var(--color-ink-subtle)"
            textAnchor={level === 0 ? "start" : level === 255 ? "end" : "middle"}>{level}</text>
        ))}
      </svg>
      <p className="mt-1 text-xs text-ink-subtle">Brightness from 0 (black) to 255 (white); bar height is the share of pixels.</p>
      <details className="mt-3 print:hidden">
        <summary className="cursor-pointer text-xs font-semibold text-teal">Show histogram values</summary>
        <div className="mt-2 max-h-56 overflow-y-auto">
          <table className="w-full text-left text-xs tabular-nums">
            <thead><tr className="text-ink-subtle"><th scope="col" className="py-1">Brightness</th><th scope="col" className="py-1">Pixels</th></tr></thead>
            <tbody>
              {histogram.map((pct, i) => (
                <tr key={i} className="border-t border-line/60"><td className="py-1">{range(i)}</td><td className="py-1">{pct.toFixed(2)} %</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </Card>
  );
}
