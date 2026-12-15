import { clsx } from "clsx";
import { usePlatform } from "../../app/ModulesContext";
import { Tooltip } from "../ui/Tooltip";

/** Small live indicator of the frontend → backend connection. Click to re-check. */
export function ApiStatusIndicator({ className }: { className?: string }) {
  const { status } = usePlatform();
  const state = status.loading ? "checking" : status.error ? "offline" : "online";
  const label = {
    checking: "Checking API connection…",
    offline: status.error?.message ?? "API unavailable",
    online: `Connected to ${status.data?.app} v${status.data?.version}${status.data?.python_version ? ` (Python ${status.data.python_version})` : ""}`,
  }[state];

  return (
    <Tooltip label={`${label} — click to re-check`}>
      <button
        type="button"
        onClick={status.reload}
        aria-label={`API status: ${state}. Click to re-check.`}
        className={clsx(
          "inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-xs font-semibold ring-1 transition-colors",
          state === "online" && "bg-teal-soft text-forest ring-teal/25 hover:bg-teal-soft/70",
          state === "offline" && "bg-coral-soft text-coral ring-coral/25",
          state === "checking" && "bg-sand text-ink-muted ring-line",
          className,
        )}
      >
        <span className="relative flex size-2">
          {state === "online" && <span className="absolute inline-flex size-full animate-ping rounded-full bg-teal opacity-50" />}
          <span className={clsx("relative inline-flex size-2 rounded-full",
            state === "online" ? "bg-teal" : state === "offline" ? "bg-coral" : "bg-ink-subtle")} />
        </span>
        {state === "online" ? "API online" : state === "offline" ? "API offline" : "Checking API"}
      </button>
    </Tooltip>
  );
}
