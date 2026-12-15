// Small form building blocks shared by the calculator modules (LAB, ENGINEER).
import { clsx } from "clsx";
import { useId, type ReactNode } from "react";
import type { UnitInfo } from "../../types/calculators";

const fieldBase =
  "rounded-xl bg-surface px-3 py-2.5 text-sm text-ink ring-1 ring-line placeholder:text-ink-subtle " +
  "focus:outline-none focus:ring-2 focus:ring-teal disabled:bg-sand/60 disabled:text-ink-subtle";
export const inputClass = `w-full ${fieldBase}`;

/** Text from a number input → number, or null when empty (the server then explains what is missing). */
export function toNumber(text: string): number | null {
  if (text.trim() === "") return null;
  const value = Number(text);
  return Number.isFinite(value) ? value : null;
}

export function NumberField({ label, value, onChange, unit, units, onUnitChange, disabled, placeholder, invalid, hint }: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  /** Selected unit symbol, shown as a drop-down when `units` is given, or as fixed text otherwise. */
  unit?: string;
  units?: UnitInfo[];
  onUnitChange?: (unit: string) => void;
  disabled?: boolean;
  placeholder?: string;
  invalid?: boolean;
  hint?: ReactNode;
}) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold text-ink">{label}</label>
      <div className="flex gap-2">
        <input
          id={id}
          type="number"
          step="any"
          inputMode="decimal"
          value={disabled ? "" : value}
          onChange={(event) => onChange(event.target.value)}
          disabled={disabled}
          placeholder={disabled ? "Solved for" : placeholder}
          aria-invalid={invalid || undefined}
          className={clsx(fieldBase, "min-w-0 flex-1 tabular-nums", invalid && "ring-2 ring-coral")}
        />
        {units && onUnitChange ? (
          <select
            aria-label={`${label} unit`}
            value={unit}
            onChange={(event) => onUnitChange(event.target.value)}
            className={clsx(fieldBase, "w-28 shrink-0")}
          >
            {units.map((u) => <option key={u.symbol} value={u.symbol}>{u.symbol}</option>)}
          </select>
        ) : unit ? (
          <span className="grid shrink-0 place-items-center rounded-xl bg-sand px-3 text-sm text-ink-muted ring-1 ring-line">{unit}</span>
        ) : null}
      </div>
      {hint && <p className="mt-1 text-xs text-ink-subtle">{hint}</p>}
    </div>
  );
}

export function SelectField<T extends string>({ label, value, onChange, options }: {
  label: string;
  value: T;
  onChange: (value: T) => void;
  options: { value: T; label: string }[];
}) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold text-ink">{label}</label>
      <select id={id} value={value} onChange={(event) => onChange(event.target.value as T)} className={inputClass}>
        {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    </div>
  );
}

/** Pill-style single choice: "Solve for" (dilution, Beer–Lambert) or a calculator's mode. */
export function SolveFor<T extends string>({ value, onChange, options, legend = "Solve for" }: {
  value: T;
  onChange: (value: T) => void;
  options: { value: T; label: string }[];
  legend?: string;
}) {
  const name = useId();
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-semibold text-ink">{legend}</legend>
      <div className="flex flex-wrap gap-2">
        {options.map((o) => (
          <label
            key={o.value}
            className={clsx(
              "cursor-pointer rounded-full px-3 py-1 text-sm font-semibold ring-1 transition-colors has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-teal",
              value === o.value ? "bg-forest text-white ring-forest" : "bg-surface text-ink-muted ring-line hover:bg-sand",
            )}
          >
            <input type="radio" name={name} className="sr-only" checked={value === o.value} onChange={() => onChange(o.value)} />
            {o.label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}

/** Shared props of every calculator form; `TUnits` is the module's unit catalogue. */
export interface CalculatorFormProps<TUnits> {
  units: TUnits;
  /** Field the server reported as invalid, to highlight it. */
  errorField: string | null;
  onRun: (body: Record<string, unknown>) => void;
  /** Report a problem found in the browser before sending (e.g. text that is not a number). */
  onClientError: (message: string, field: string) => void;
  children: ReactNode; // the submit button row
}
