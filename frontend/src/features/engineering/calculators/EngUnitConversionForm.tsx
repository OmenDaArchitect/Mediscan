import { useState, type FormEvent } from "react";
import { NumberField, SelectField, toNumber } from "../../../components/form/fields";
import type { EngUnitCategoryKey } from "../../../types/engineering";
import type { EngFormProps } from "../formKit";

export function EngUnitConversionForm({ units, errorField, onRun, children }: EngFormProps) {
  const [category, setCategory] = useState<EngUnitCategoryKey>("force");
  const [value, setValue] = useState("");
  const [fromUnit, setFromUnit] = useState(units.force.units[0]?.symbol ?? "");
  const [toUnit, setToUnit] = useState(units.force.units[3]?.symbol ?? units.force.units[1]?.symbol ?? "");
  const unitOptions = units[category].units.map((u) => ({ value: u.symbol, label: `${u.symbol} (${u.name})` }));

  function changeCategory(next: EngUnitCategoryKey) {
    setCategory(next);
    // Pick two different units of the new category so the form is always valid.
    setFromUnit(units[next].units[0].symbol);
    setToUnit(units[next].units[1]?.symbol ?? units[next].units[0].symbol);
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    onRun({ category, value: toNumber(value), from_unit: fromUnit, to_unit: toUnit });
  }

  const categories = (Object.keys(units) as EngUnitCategoryKey[]).map((key) => ({ value: key, label: units[key].label }));

  return (
    <form onSubmit={submit} noValidate aria-label="Engineering unit conversion" className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <SelectField label="Quantity" value={category} onChange={changeCategory} options={categories} />
        <NumberField label="Value" value={value} onChange={setValue} placeholder="e.g. 10" invalid={errorField === "value"} />
        <SelectField label="From" value={fromUnit} onChange={setFromUnit} options={unitOptions} />
        <SelectField label="To" value={toUnit} onChange={setToUnit} options={unitOptions} />
      </div>
      {children}
    </form>
  );
}
