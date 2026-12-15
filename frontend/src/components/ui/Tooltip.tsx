import { useId, useState, type ReactNode } from "react";

/** Accessible tooltip: appears on hover AND keyboard focus; Escape closes it. */
export function Tooltip({ label, children }: { label: string; children: ReactNode }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  return (
    <span
      className="relative inline-flex"
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
      onKeyDown={(event) => event.key === "Escape" && setOpen(false)}
    >
      <span aria-describedby={open ? id : undefined} className="inline-flex">
        {children}
      </span>
      {open && (
        <span
          role="tooltip"
          id={id}
          className="pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 w-max max-w-64 -translate-x-1/2 animate-rise rounded-lg bg-ink px-3 py-2 text-xs font-medium leading-snug text-ivory shadow-lg"
        >
          {label}
        </span>
      )}
    </span>
  );
}
