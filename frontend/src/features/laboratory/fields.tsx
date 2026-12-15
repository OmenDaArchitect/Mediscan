// Moved to components/form/fields.tsx (shared by LAB and ENGINEER). Kept so existing imports work.
import type { CalculatorFormProps as SharedCalculatorFormProps } from "../../components/form/fields";
import type { UnitCatalogue } from "../../types/laboratory";

export { inputClass, NumberField, SelectField, SolveFor, toNumber } from "../../components/form/fields";

/** LAB calculator form props (the shared props with the LAB unit catalogue). */
export type CalculatorFormProps = SharedCalculatorFormProps<UnitCatalogue>;
