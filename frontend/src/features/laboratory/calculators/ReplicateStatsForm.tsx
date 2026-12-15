import { useId, useState, type FormEvent } from "react";
import { clsx } from "clsx";
import { inputClass, NumberField, toNumber, type CalculatorFormProps } from "../fields";

/** Splits on commas, semicolons, spaces and new lines. Returns the numbers, or the first invalid entry. */
export function parseValues(text: string): { values: number[] } | { invalid: string } {
  const tokens = text.split(/[\s,;]+/).filter(Boolean);
  const values: number[] = [];
  for (const token of tokens) {
    const value = Number(token);
    if (!Number.isFinite(value)) return { invalid: token };
    values.push(value);
  }
  return { values };
}

export function ReplicateStatsForm({ errorField, onRun, onClientError, children }: CalculatorFormProps) {
  const [text, setText] = useState("");
  const [unit, setUnit] = useState("");
  const [reference, setReference] = useState("");
  const valuesId = useId();
  const unitId = useId();

  function submit(event: FormEvent) {
    event.preventDefault();
    const parsed = parseValues(text);
    if ("invalid" in parsed) {
      onClientError(`"${parsed.invalid}" is not a number. Use a dot as the decimal separator.`, "values");
      return;
    }
    onRun({ values: parsed.values, unit: unit.trim() || null, reference: toNumber(reference) });
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Replicate statistics" className="space-y-4">
      <div>
        <label htmlFor={valuesId} className="mb-1.5 block text-sm font-semibold text-ink">Replicate values</label>
        <textarea
          id={valuesId}
          value={text}
          onChange={(event) => setText(event.target.value)}
          rows={3}
          placeholder="e.g. 10.1, 10.3, 9.9, 10.2, 10.0"
          aria-invalid={errorField === "values" || undefined}
          className={clsx(inputClass, "font-mono tabular-nums", errorField === "values" && "ring-2 ring-coral")}
        />
        <p className="mt-1 text-xs text-ink-subtle">Separate values with commas, spaces or new lines. At least two values.</p>
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor={unitId} className="mb-1.5 block text-sm font-semibold text-ink">Unit label (optional)</label>
          <input id={unitId} value={unit} onChange={(event) => setUnit(event.target.value)} maxLength={20}
            placeholder="e.g. mg/L" className={inputClass} />
        </div>
        <NumberField label="Reference value (optional)" value={reference} onChange={setReference}
          placeholder="for % error" invalid={errorField === "reference"} hint="True or certified value, to calculate % error." />
      </div>
      {children}
    </form>
  );
}
