"""Material browser and side-by-side comparison.

Reference values come only from the sourced catalogue (app/data/materials/) and are
labelled kind="reference" with their source, edition, table/page, basis and
temperature. The only calculated values are ratios of two reference values:

    Specific stiffness  E/ρ   (MN·m/kg = MJ/kg)
    Specific strength   σy/ρ  (kN·m/kg = kJ/kg)

Nothing here judges whether a material is suitable for a use.
"""

from app.domain.exceptions import InputValidationError
from app.repositories.materials_repository import (
    BASES, CATEGORIES, PROPERTIES, Material, MaterialCatalogue, PropertyValue, default_catalogue,
)
from app.schemas.common import Metric, Provenance, ResultEnvelope
from app.services.calculators.common import fmt, q, rounded
from app.services.engineering.common import eng_result

MIN_COMPARE, MAX_COMPARE = 2, 6
AWAITING_MESSAGE = (
    "Material data is awaiting verification. No material values have been added yet, because every "
    "value must come from a cited source (for example MIL-HDBK-5J or NIST) with its table, basis and "
    "temperature."
)

DERIVED = {
    "specific_stiffness": ("Specific stiffness E/ρ", "MN·m/kg", "elastic_modulus", 1e3),   # GPa/(kg/m³) × 1e3
    "specific_strength": ("Specific strength σy/ρ", "kN·m/kg", "yield_strength", 1e3),     # MPa/(kg/m³) × 1e3
}


def catalogue_status(catalogue: MaterialCatalogue | None = None) -> dict:
    cat = catalogue or default_catalogue()
    return {
        "status": "awaiting_verified_data" if cat.is_empty else "available",
        "message": AWAITING_MESSAGE if cat.is_empty else None,
        "material_count": len(cat.materials),
        "categories": list(CATEGORIES),
        "bases": list(BASES),
        "properties": [{"key": p.key, "label": p.label, "unit": p.unit} for p in PROPERTIES.values()],
        "sources": [vars(s) for s in cat.sources.values()],
    }


def _value_dict(v: PropertyValue) -> dict:
    return {"value": v.value, "unit": v.unit, "basis": v.basis, "temperature_c": v.temperature_c,
            "source_id": v.source_id, "table_page": v.table_page, "notes": v.notes}


def _material_dict(m: Material) -> dict:
    return {"id": m.id, "name": m.name, "designation": m.designation, "category": m.category,
            "condition": m.condition, "form": m.form, "notes": m.notes,
            "properties": {k: _value_dict(v) for k, v in m.properties.items()}}


def list_materials(
    *, category: str | None = None, search: str | None = None, catalogue: MaterialCatalogue | None = None,
) -> list[dict]:
    """Materials matching an optional category and free-text search (name, designation, condition, form)."""
    cat = catalogue or default_catalogue()
    if category and category not in CATEGORIES:
        raise InputValidationError(f"Unknown category '{category}'.", field="category")
    needle = (search or "").strip().lower()
    found = []
    for m in cat.materials.values():
        if category and m.category != category:
            continue
        haystack = " ".join(filter(None, [m.name, m.designation, m.condition, m.form])).lower()
        if needle and needle not in haystack:
            continue
        found.append(_material_dict(m))
    return sorted(found, key=lambda d: (d["category"], d["name"]))


def _display_name(m: Material) -> str:
    extra = ", ".join(filter(None, [m.condition, m.form]))
    return f"{m.name} ({extra})" if extra else m.name


def compare_materials(
    material_ids: list[str], properties: list[str] | None = None, *, catalogue: MaterialCatalogue | None = None,
) -> ResultEnvelope:
    cat = catalogue or default_catalogue()
    if cat.is_empty:
        raise InputValidationError(AWAITING_MESSAGE, field="material_ids")
    if len(material_ids) != len(set(material_ids)):
        raise InputValidationError("Each material can be selected only once.", field="material_ids")
    if not MIN_COMPARE <= len(material_ids) <= MAX_COMPARE:
        raise InputValidationError(f"Select between {MIN_COMPARE} and {MAX_COMPARE} materials to compare.", field="material_ids")
    unknown = [i for i in material_ids if i not in cat.materials]
    if unknown:
        raise InputValidationError(f"Unknown material: {', '.join(unknown)}.", field="material_ids")
    keys = properties or list(PROPERTIES)
    bad = [k for k in keys if k not in PROPERTIES]
    if bad:
        raise InputValidationError(f"Unknown property: {', '.join(bad)}.", field="properties")

    materials = [cat.materials[i] for i in material_ids]
    outputs: list[Metric] = []
    steps: list[str] = []
    warnings: list[str] = []
    used_sources: set[str] = set()

    for m in materials:
        group = _display_name(m)
        for key in keys:
            v = m.properties.get(key)
            if v is None:
                continue
            src = cat.sources[v.source_id]
            used_sources.add(src.id)
            outputs.append(Metric(
                key=f"{m.id}.{key}", label=PROPERTIES[key].label, value=v.value,
                unit=None if v.unit == "1" else v.unit, kind="reference", group=group,
                description=f"{v.basis}, {fmt(v.temperature_c)} °C — {src.title} ({src.edition}), {v.table_page}",
            ))
        for dkey, (label, unit, numerator, factor) in DERIVED.items():
            top, rho = m.properties.get(numerator), m.properties.get("density")
            if numerator not in keys or top is None or rho is None:
                continue
            ratio = top.value / rho.value * factor
            steps.append(f"{m.name}: {label} = {q(top.value, top.unit)} / {q(rho.value, rho.unit)} = {q(ratio, unit)}")
            outputs.append(Metric(key=f"{m.id}.{dkey}", label=label, value=rounded(ratio), unit=unit, kind="calculated",
                                  group=group, description="Calculated from the two reference values shown."))

    for key in keys:
        values = [m.properties[key] for m in materials if key in m.properties]
        if 0 < len(values) < len(materials):
            warnings.append(f"{PROPERTIES[key].label} is not available for every selected material.")
        if len({v.basis for v in values}) > 1:
            warnings.append(f"{PROPERTIES[key].label} values use different bases ({', '.join(sorted({v.basis for v in values}))}); they are not directly comparable.")
        if len({v.temperature_c for v in values}) > 1:
            warnings.append(f"{PROPERTIES[key].label} values apply at different temperatures.")
    if not any(m.kind == "reference" for m in outputs):
        raise InputValidationError("None of the selected materials has a value for the chosen properties.", field="properties")

    names = ", ".join(m.name for m in materials)
    provenance = [
        Provenance(source=s.title, detail=f"{s.publisher}, edition {s.edition} ({s.year}). {s.licence}.",
                   version=s.edition, kind="reference", url=s.url)
        for s in (cat.sources[i] for i in sorted(used_sources))
    ]
    return eng_result(
        calculator="material_comparison", title="Material comparison",
        summary=f"Reference property values for {names}, side by side.",
        formula="Specific stiffness = E / ρ; specific strength = σy / ρ",
        steps=steps or ["No ratios calculated: the selected properties do not include E or σy together with ρ."],
        inputs=[], outputs=outputs, warnings=warnings,
        assumptions=[
            "Values are reference data copied from the cited sources; MEDISCAN does not measure or verify them.",
            "Each value applies only to the stated condition, product form, basis and temperature.",
        ],
        limitations=[
            "Properties of real parts vary with processing, thickness, direction and temperature.",
            "A comparison of catalogue values does not show whether a material is suitable for any use.",
        ],
        extra_details={
            "materials": [_material_dict(m) for m in materials],
            "properties": [{"key": k, "label": PROPERTIES[k].label, "unit": PROPERTIES[k].unit} for k in keys],
        },
        extra_provenance=provenance,
    )
