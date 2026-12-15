import { clsx } from "clsx";
import type { ReactNode } from "react";

type Tone = "neutral" | "success" | "warning" | "info" | "danger";

const TONES: Record<Tone, string> = {
  neutral: "bg-sand text-ink-muted ring-line",
  success: "bg-teal-soft text-forest ring-teal/25",
  warning: "bg-amber-soft text-[#8a4f12] ring-amber/30",
  info: "bg-teal-soft text-teal ring-teal/20",
  danger: "bg-coral-soft text-coral ring-coral/25",
};

export function Badge({ tone = "neutral", children, className }: { tone?: Tone; children: ReactNode; className?: string }) {
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset",
        TONES[tone],
        className,
      )}
    >
      {children}
    </span>
  );
}
