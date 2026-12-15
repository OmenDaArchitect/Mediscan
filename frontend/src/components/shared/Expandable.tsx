import { ChevronDown } from "lucide-react";
import { clsx } from "clsx";
import { useId, useState, type ReactNode } from "react";

/** Expandable information panel (accordion item) with proper ARIA attributes. */
export function Expandable({ title, icon, children, defaultOpen = false }: {
  title: string;
  icon?: ReactNode;
  children: ReactNode;
  defaultOpen?: boolean;
}) {
  const [open, setOpen] = useState(defaultOpen);
  const panelId = useId();
  return (
    <div className="rounded-2xl ring-1 ring-line bg-surface">
      <button
        type="button"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen((value) => !value)}
        className="flex w-full items-center gap-3 rounded-2xl px-5 py-4 text-left text-sm font-semibold text-ink transition-colors hover:bg-sand/60"
      >
        {icon}
        <span className="flex-1">{title}</span>
        <ChevronDown aria-hidden className={clsx("size-4 text-ink-muted transition-transform duration-200", open && "rotate-180")} />
      </button>
      <div id={panelId} hidden={!open} className="px-5 pb-5 text-sm leading-relaxed text-ink-muted">
        {children}
      </div>
    </div>
  );
}
