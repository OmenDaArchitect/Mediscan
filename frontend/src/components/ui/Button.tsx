import { clsx } from "clsx";
import type { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "accent" | "secondary" | "ghost";

const VARIANTS: Record<Variant, string> = {
  primary: "bg-forest text-white shadow-sm hover:bg-forest-deep active:translate-y-px",
  accent: "bg-[#F4B860] text-forest-deep shadow-sm hover:bg-amber-soft active:translate-y-px",
  secondary: "bg-surface text-ink ring-1 ring-line hover:bg-sand hover:ring-sand-deep",
  ghost: "text-ink-muted hover:bg-sand hover:text-ink",
};

export function buttonClasses(variant: Variant = "primary", className?: string): string {
  return clsx(
    "inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold",
    "transition-all duration-200 disabled:cursor-not-allowed disabled:opacity-50",
    VARIANTS[variant],
    className,
  );
}

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

export function Button({ variant = "primary", className, type = "button", ...props }: ButtonProps) {
  return <button type={type} className={buttonClasses(variant, className)} {...props} />;
}
