// The rule-of-thumb quality notes of an image-quality result. Status is shown as text and icon, not colour alone.
import { CheckCircle2, Info, SearchCheck } from "lucide-react";
import { Badge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";
import type { NoteStatus, QualityNote } from "../../types/health";

const STATUS: Record<NoteStatus, { label: string; tone: "success" | "warning" | "info"; Icon: typeof Info }> = {
  check: { label: "Check", tone: "warning", Icon: SearchCheck },
  ok: { label: "Within typical range", tone: "success", Icon: CheckCircle2 },
  info: { label: "Info", tone: "info", Icon: Info },
};
const ORDER: NoteStatus[] = ["check", "info", "ok"];

export function QualityNotes({ notes }: { notes: QualityNote[] }) {
  const sorted = [...notes].sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status));
  return (
    <Card className="p-5 break-inside-avoid print:shadow-none">
      <h3 className="text-sm font-bold uppercase tracking-wide text-ink-subtle">Image-quality notes</h3>
      <p className="mt-1 text-xs text-ink-subtle">General rules of thumb for photographs and scans; not validated for medical images.</p>
      <ul className="mt-4 divide-y divide-line/70" data-testid="quality-notes">
        {sorted.map((note) => {
          const { label, tone, Icon } = STATUS[note.status];
          return (
            <li key={note.key} className="flex flex-col gap-1 py-3 sm:flex-row sm:items-start sm:justify-between sm:gap-4">
              <div className="min-w-0">
                <p className="text-sm font-semibold text-ink">{note.label} <span className="font-normal text-ink-muted">· {note.value}</span></p>
                <p className="mt-0.5 text-xs text-ink-subtle">{note.explanation} Rule of thumb: {note.rule}.</p>
              </div>
              <Badge tone={tone} className="shrink-0 self-start"><Icon className="size-3.5" aria-hidden />{label}</Badge>
            </li>
          );
        })}
      </ul>
    </Card>
  );
}
