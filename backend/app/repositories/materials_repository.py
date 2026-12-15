"""Read-only material catalogue loaded from the CSV files in app/data/materials/.

Beginner note: every value in the catalogue must be traceable to a published
source, table/page, basis and temperature (see app/data/materials/README.md).
`load_catalogue` refuses the whole catalogue if any row breaks a rule, so a bad
value can never reach a user silently.
"""

import csv
import math
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "materials"

CATEGORIES = (
    "aluminium alloy", "steel", "stainless steel", "titanium alloy", "copper alloy",
    "nickel alloy", "magnesium alloy", "polymer", "ceramic", "composite", "other",
)
BASES = ("A-basis", "B-basis", "S-basis", "typical", "nominal", "minimum")


@dataclass(frozen=True)
class PropertySpec:
    key: str
    label: str
    unit: str
    low: float
    high: float


PROPERTIES: dict[str, PropertySpec] = {p.key: p for p in (
    PropertySpec("density", "Density ρ", "kg/m³", 1, 25_000),
    PropertySpec("elastic_modulus", "Young's modulus E", "GPa", 0.001, 1_200),
    PropertySpec("shear_modulus", "Shear modulus G", "GPa", 0.001, 600),
    PropertySpec("poisson_ratio", "Poisson's ratio ν", "1", 0, 0.5),
    PropertySpec("tensile_strength", "Ultimate tensile strength", "MPa", 0.1, 6_000),
    PropertySpec("yield_strength", "Yield strength", "MPa", 0.1, 6_000),
    PropertySpec("thermal_expansion", "Thermal expansion coefficient α", "10⁻⁶/K", -20, 300),
    PropertySpec("thermal_conductivity", "Thermal conductivity k", "W/(m·K)", 0.01, 2_500),
    PropertySpec("specific_heat", "Specific heat capacity c", "J/(kg·K)", 10, 5_000),
)}

_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class MaterialDataError(ValueError):
    """A catalogue file breaks a rule; the message names the file and line."""


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    publisher: str
    edition: str
    year: int
    url: str | None
    licence: str
    notes: str | None


@dataclass(frozen=True)
class PropertyValue:
    property: str
    value: float
    unit: str
    basis: str
    temperature_c: float
    source_id: str
    table_page: str
    notes: str | None


@dataclass(frozen=True)
class Material:
    id: str
    name: str
    designation: str
    category: str
    condition: str | None
    form: str | None
    notes: str | None
    properties: dict[str, PropertyValue] = field(default_factory=dict)


@dataclass(frozen=True)
class MaterialCatalogue:
    sources: dict[str, Source]
    materials: dict[str, Material]

    @property
    def is_empty(self) -> bool:
        return not self.materials


# --------------------------------------------------------------------------- reading
def _rows(path: Path, columns: list[str]) -> list[tuple[int, dict[str, str | None]]]:
    if not path.exists():
        raise MaterialDataError(f"{path.name}: file is missing.")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != columns:
            raise MaterialDataError(f"{path.name}: header must be exactly {','.join(columns)}.")
        rows = []
        for row in reader:
            if None in row:
                raise MaterialDataError(f"{path.name} line {reader.line_num}: too many columns.")
            cleaned = {k: (v.strip() or None) if v is not None else None for k, v in row.items()}
            if any(cleaned.values()):  # skip fully blank lines
                rows.append((reader.line_num, cleaned))
        return rows


def _required(row: dict[str, str | None], key: str, where: str) -> str:
    text = row.get(key)
    if not text:
        raise MaterialDataError(f"{where}: '{key}' is required.")
    return text


def _number(text: str, key: str, where: str) -> float:
    try:
        x = float(text)
    except ValueError:
        raise MaterialDataError(f"{where}: '{key}' must be a number, got '{text}'.") from None
    if not math.isfinite(x):
        raise MaterialDataError(f"{where}: '{key}' must be a finite number.")
    return x


def _unique_id(row: dict, seen: set[str], where: str) -> str:
    key = _required(row, "id", where)
    if not _ID.match(key):
        raise MaterialDataError(f"{where}: id '{key}' must use lowercase letters, digits and '-'.")
    if key in seen:
        raise MaterialDataError(f"{where}: duplicate id '{key}'.")
    seen.add(key)
    return key


def load_catalogue(directory: Path = DATA_DIR) -> MaterialCatalogue:
    """Load and validate the three CSV files. Raises MaterialDataError on any problem."""
    sources: dict[str, Source] = {}
    seen: set[str] = set()
    for line, row in _rows(directory / "sources.csv",
                           ["id", "title", "publisher", "edition", "year", "url", "licence", "notes"]):
        where = f"sources.csv line {line}"
        sid = _unique_id(row, seen, where)
        year = _number(_required(row, "year", where), "year", where)
        if year != int(year) or not 1800 <= year <= 2100:
            raise MaterialDataError(f"{where}: 'year' must be a four-digit year.")
        sources[sid] = Source(sid, _required(row, "title", where), _required(row, "publisher", where),
                              _required(row, "edition", where), int(year), row["url"],
                              _required(row, "licence", where), row["notes"])

    materials: dict[str, Material] = {}
    seen = set()
    for line, row in _rows(directory / "materials.csv",
                           ["id", "name", "designation", "category", "condition", "form", "notes"]):
        where = f"materials.csv line {line}"
        mid = _unique_id(row, seen, where)
        category = _required(row, "category", where)
        if category not in CATEGORIES:
            raise MaterialDataError(f"{where}: category '{category}' must be one of: {', '.join(CATEGORIES)}.")
        materials[mid] = Material(mid, _required(row, "name", where), _required(row, "designation", where),
                                  category, row["condition"], row["form"], row["notes"])

    for line, row in _rows(directory / "material_properties.csv",
                           ["material_id", "property", "value", "unit", "basis", "temperature_c",
                            "source_id", "table_page", "notes"]):
        where = f"material_properties.csv line {line}"
        mid = _required(row, "material_id", where)
        if mid not in materials:
            raise MaterialDataError(f"{where}: unknown material_id '{mid}'.")
        key = _required(row, "property", where)
        spec = PROPERTIES.get(key)
        if spec is None:
            raise MaterialDataError(f"{where}: unknown property '{key}'.")
        unit = _required(row, "unit", where)
        if unit != spec.unit:
            raise MaterialDataError(f"{where}: {key} must be given in '{spec.unit}', got '{unit}'.")
        x = _number(_required(row, "value", where), "value", where)
        if not spec.low <= x <= spec.high:
            raise MaterialDataError(
                f"{where}: {key} = {x} {unit} is outside the plausible range {spec.low}–{spec.high} {unit}; check the value and unit.")
        basis = _required(row, "basis", where)
        if basis not in BASES:
            raise MaterialDataError(f"{where}: basis '{basis}' must be one of: {', '.join(BASES)}.")
        temperature = _number(_required(row, "temperature_c", where), "temperature_c", where)
        if temperature < -273.15:
            raise MaterialDataError(f"{where}: temperature_c is below absolute zero.")
        sid = _required(row, "source_id", where)
        if sid not in sources:
            raise MaterialDataError(f"{where}: unknown source_id '{sid}'.")
        props = materials[mid].properties
        if key in props:
            raise MaterialDataError(f"{where}: {mid} already has a {key} value; give one value per property.")
        props[key] = PropertyValue(key, x, unit, basis, temperature, sid,
                                   _required(row, "table_page", where), row["notes"])

    return MaterialCatalogue(sources=sources, materials=materials)


@lru_cache
def default_catalogue() -> MaterialCatalogue:
    """The shipped catalogue, loaded once."""
    return load_catalogue(DATA_DIR)
