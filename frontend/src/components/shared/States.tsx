import { AlertTriangle, Inbox, RotateCw } from "lucide-react";
import type { ReactNode } from "react";
import { Button } from "../ui/Button";

/** Skeleton placeholder shown while data loads. */
export function LoadingState({ label = "Loading…", rows = 3 }: { label?: string; rows?: number }) {
  return (
    <div role="status" aria-live="polite" className="space-y-3">
      <span className="sr-only">{label}</span>
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} className="h-24 animate-shimmer rounded-2xl bg-sand" />
      ))}
    </div>
  );
}

export function ErrorState({ title = "Something went wrong", message, onRetry }: {
  title?: string;
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div role="alert" className="flex flex-col items-start gap-4 rounded-2xl bg-coral-soft/60 p-6 ring-1 ring-coral/20 sm:flex-row sm:items-center">
      <AlertTriangle className="size-6 shrink-0 text-coral" aria-hidden />
      <div className="flex-1">
        <p className="font-semibold text-ink">{title}</p>
        <p className="text-sm text-ink-muted">{message}</p>
      </div>
      {onRetry && (
        <Button variant="secondary" onClick={onRetry}>
          <RotateCw className="size-4" aria-hidden /> Retry
        </Button>
      )}
    </div>
  );
}

export function EmptyState({ icon, title, children }: { icon?: ReactNode; title: string; children?: ReactNode }) {
  return (
    <div className="flex flex-col items-center rounded-2xl border-2 border-dashed border-line bg-ivory/60 px-6 py-12 text-center">
      <div className="mb-4 grid size-12 place-items-center rounded-2xl bg-sand text-ink-muted">
        {icon ?? <Inbox className="size-6" aria-hidden />}
      </div>
      <p className="text-base font-semibold text-ink">{title}</p>
      {children && <div className="mt-2 max-w-md text-sm text-ink-muted">{children}</div>}
    </div>
  );
}
