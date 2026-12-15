// A list of saved analyses. Used by the History page and the dashboard's "Recent analyses".
import { clsx } from "clsx";
import { ChevronRight, Trash2 } from "lucide-react";
import { Link } from "react-router";
import { MODULE_META } from "../../features/moduleMeta";
import type { HistoryItem } from "../../types/api";
import { formatDateTime } from "../../utils/format";

export function HistoryList({ items, onDelete, compact = false }: {
  items: HistoryItem[];
  /** When given, each row shows a delete button. */
  onDelete?: (item: HistoryItem) => void;
  compact?: boolean;
}) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-2xl bg-surface ring-1 ring-line">
      {items.map((item) => {
        const meta = MODULE_META[item.module];
        const Icon = meta.icon;
        return (
          <li key={item.id} className="flex items-center gap-2 pr-2">
            <Link
              to={`/history/${item.id}`}
              className="group flex min-w-0 flex-1 items-center gap-4 px-4 py-3 transition-colors hover:bg-sand/60"
            >
              <span className={clsx("grid size-9 shrink-0 place-items-center rounded-xl ring-1", meta.accent.bg, meta.accent.text, meta.accent.ring)}>
                <Icon className="size-4" aria-hidden />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block truncate font-semibold text-ink">{item.title}</span>
                {!compact && <span className="block truncate text-sm text-ink-muted">{item.summary}</span>}
                <span className="block text-xs text-ink-subtle">
                  MEDISCAN {meta.shortName.toUpperCase()} · {formatDateTime(item.created_at)}
                </span>
              </span>
              <ChevronRight className="size-4 shrink-0 text-ink-subtle transition-transform group-hover:translate-x-0.5" aria-hidden />
            </Link>
            {onDelete && (
              <button
                type="button"
                onClick={() => onDelete(item)}
                aria-label={`Delete analysis ${item.title}`}
                className="grid size-9 shrink-0 place-items-center rounded-lg text-ink-subtle hover:bg-coral-soft hover:text-coral"
              >
                <Trash2 className="size-4" aria-hidden />
              </button>
            )}
          </li>
        );
      })}
    </ul>
  );
}
