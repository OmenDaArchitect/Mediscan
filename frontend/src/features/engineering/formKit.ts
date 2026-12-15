// Small helpers shared by the ENGINEER calculator forms.
import { useState } from "react";
import type { CalculatorFormProps } from "../../components/form/fields";
import type { EngUnitCatalogue } from "../../types/engineering";

export type EngFormProps = CalculatorFormProps<EngUnitCatalogue>;

/** Text state for a group of inputs (numbers or unit symbols) with one setter per key. */
export function useTextValues<K extends string>(initial: Record<K, string>) {
  const [values, setValues] = useState(initial);
  const set = (key: K) => (text: string) => setValues((current) => ({ ...current, [key]: text }));
  return [values, set] as const;
}
