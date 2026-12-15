# MEDISCAN ENGINEER material data

These three CSV files are the material catalogue used by the engineering
materials browser. **They are intentionally empty.** Until verified,
sourced values are added, the browser shows *"Awaiting verified data"* and
comparison is unavailable.

## Rules

1. **Never invent, estimate or copy a value from memory.** Every value must be
   read from a published source you can cite.
2. Prefer public-domain government sources, for example MIL-HDBK-5J
   (*Metallic Materials and Elements for Aerospace Vehicle Structures*,
   U.S. Department of Defense, 2003) and NIST Standard Reference Data.
3. Every property row must give the source, the table or page, the **basis**
   (for example `A-basis`, `B-basis`, `S-basis`, `typical`) and the
   temperature at which the value applies.
4. Use exactly the unit listed below for each property. Leave a property out
   rather than writing a blank, zero or guessed value.
5. Add the material's condition (temper / heat treatment) and product form,
   because the same alloy can have very different properties in each.

The files are checked when the backend starts and by the test suite
(`tests/unit/test_materials_repository.py`); a row that breaks a rule stops
the catalogue from loading, with a message naming the file and line.

## `sources.csv`

| column    | required | meaning                                                   |
|-----------|----------|-----------------------------------------------------------|
| id        | yes      | short unique key, e.g. `mil-hdbk-5j`                      |
| title     | yes      | full document title                                       |
| publisher | yes      | issuing body                                              |
| edition   | yes      | edition / revision, e.g. `J`                              |
| year      | yes      | publication year                                          |
| url       | no       | where the document can be obtained                        |
| licence   | yes      | e.g. `Public domain (U.S. Government work)`               |
| notes     | no       |                                                           |

## `materials.csv`

| column      | required | meaning                                                 |
|-------------|----------|---------------------------------------------------------|
| id          | yes      | unique key: lowercase letters, digits and `-`           |
| name        | yes      | display name                                            |
| designation | yes      | alloy / grade designation as written in the source      |
| category    | yes      | one of `aluminium alloy`, `steel`, `stainless steel`, `titanium alloy`, `copper alloy`, `nickel alloy`, `magnesium alloy`, `polymer`, `ceramic`, `composite`, `other` |
| condition   | no       | temper or heat treatment, e.g. `T6`                     |
| form        | no       | product form, e.g. `sheet`, `bar`                       |
| notes       | no       |                                                         |

## `material_properties.csv` (one row per value)

| column        | required | meaning                                              |
|---------------|----------|------------------------------------------------------|
| material_id   | yes      | an `id` from `materials.csv`                         |
| property      | yes      | a key from the table below                           |
| value         | yes      | number, in the unit below                            |
| unit          | yes      | must match the unit below exactly                    |
| basis         | yes      | `A-basis`, `B-basis`, `S-basis`, `typical`, `nominal` or `minimum` |
| temperature_c | yes      | temperature the value applies to, in °C              |
| source_id     | yes      | an `id` from `sources.csv`                           |
| table_page    | yes      | table and/or page in the source, e.g. `Table 3.2.4.0(b), p. 3-79` |
| notes         | no       | direction (L, LT), thickness range, etc.             |

| property            | unit    | plausible range checked |
|---------------------|---------|-------------------------|
| density             | kg/m³   | 1 – 25 000              |
| elastic_modulus     | GPa     | 0.001 – 1 200           |
| shear_modulus       | GPa     | 0.001 – 600             |
| poisson_ratio       | 1       | 0 – 0.5                 |
| tensile_strength    | MPa     | 0.1 – 6 000             |
| yield_strength      | MPa     | 0.1 – 6 000             |
| thermal_expansion   | 10⁻⁶/K  | −20 – 300               |
| thermal_conductivity| W/(m·K) | 0.01 – 2 500            |
| specific_heat       | J/(kg·K)| 10 – 5 000              |

The range check only catches typing and unit mistakes; it does not verify a value.
