import { useState, type FormEvent } from "react";
import type { UnitCategoryKey } from "../../../types/laboratory";
import { NumberField, SelectField, toNumber, type CalculatorFormProps } from "../fields";

export function UnitConversionForm({ units, errorField, onRun, children }: CalculatorFormProps) {
  const [category, setCategory] = useState<UnitCategoryKey>("mass");
  const [value, setValue] = useState("");
  const [fromUnit, setFromUnit] = useState(units.mass.units[1]?.symbol ?? "");
  const [toUnit, setToUnit] = useState(units.mass.units[2]?.symbol ?? "");
  const available = units[category].units;
  const unitOptions = available.map((u) => ({ value: u.symbol, label: `${u.symbol} (${u.name})` }));

  function changeCategory(next: UnitCategoryKey) {
    setCategory(next);
    // Pick two different units of the new category so the form is always valid.
    setFromUnit(units[next].units[0].symbol);
    setToUnit(units[next].units[1]?.symbol ?? units[next].units[0].symbol);
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    onRun({ category, value: toNumber(value), from_unit: fromUnit, to_unit: toUnit });
  }

  const categories = (Object.keys(units) as UnitCategoryKey[]).map((key) => ({ value: key, label: units[key].label }));

  return (
    <form onSubmit={submit} noValidate aria-label="Unit conversion" className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <SelectField label="Quantity" value={category} onChange={changeCategory} options={categories} />
        <NumberField label="Value" value={value} onChange={setValue} placeholder="e.g. 250" invalid={errorField === "value"} />
        <SelectField label="From" value={fromUnit} onChange={setFromUnit} options={unitOptions} />
        <SelectField label="To" value={toUnit} onChange={setToUnit} options={unitOptions} />
      </div>
      {children}
    </form>
  );
}
