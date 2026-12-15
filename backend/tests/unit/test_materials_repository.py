"""Material catalogue loading, validation and comparison.

The values below are FICTITIOUS test numbers written to a temporary folder. They
are not material data and are never shipped.
"""

from pathlib import Path

import pytest

from app.domain.exceptions import InputValidationError
from app.repositories.materials_repository import (
    DATA_DIR, MaterialDataError, default_catalogue, load_catalogue,
)
from app.services.engineering.materials import catalogue_status, compare_materials, list_materials

SOURCES = "id,title,publisher,edition,year,url,licence,notes\n" \
          "test-src,Test fixture source,Test publisher,1,2000,,Test only,FICTITIOUS\n"
MATERIALS = "id,name,designation,category,condition,form,notes\n" \
            "test-a,Test alloy A,TA-1,aluminium alloy,T1,sheet,FICTITIOUS\n" \
            "test-b,Test steel B,TB-2,steel,,bar,FICTITIOUS\n" \
            "test-c,Test polymer C,TC-3,polymer,,,FICTITIOUS\n"
PROPS_HEADER = "material_id,property,value,unit,basis,temperature_c,source_id,table_page,notes\n"
PROPS = PROPS_HEADER + \
    "test-a,density,2000,kg/m³,typical,20,test-src,T1 p.1,\n" \
    "test-a,elastic_modulus,50,GPa,typical,20,test-src,T1 p.1,\n" \
    "test-a,yield_strength,200,MPa,A-basis,20,test-src,T1 p.2,\n" \
    "test-b,density,8000,kg/m³,typical,20,test-src,T2 p.3,\n" \
    "test-b,elastic_modulus,200,GPa,typical,20,test-src,T2 p.3,\n" \
    "test-b,yield_strength,400,MPa,B-basis,20,test-src,T2 p.4,\n" \
    "test-c,density,1000,kg/m³,typical,23,test-src,T3,\n"


def write(folder: Path, sources=SOURCES, materials=MATERIALS, props=PROPS) -> Path:
    for name, text in (("sources.csv", sources), ("materials.csv", materials), ("material_properties.csv", props)):
        (folder / name).write_text(text, encoding="utf-8")
    return folder


@pytest.fixture
def catalogue(tmp_path):
    return load_catalogue(write(tmp_path))


# ---------------------------------------------------------------- shipped data
def test_shipped_catalogue_is_valid_and_awaiting_data():
    """The shipped files hold no values until verified, sourced data is added."""
    cat = load_catalogue(DATA_DIR)
    status = catalogue_status(cat)
    if cat.is_empty:
        assert status["status"] == "awaiting_verified_data"
        assert "awaiting verification" in status["message"]
    else:  # once data is added, every value must still trace to a source
        for m in cat.materials.values():
            for v in m.properties.values():
                assert v.source_id in cat.sources and v.table_page and v.basis


def test_compare_refuses_when_catalogue_is_empty(tmp_path):
    empty = load_catalogue(write(tmp_path, sources=SOURCES.splitlines()[0] + "\n",
                                 materials=MATERIALS.splitlines()[0] + "\n", props=PROPS_HEADER))
    assert empty.is_empty and list_materials(catalogue=empty) == []
    with pytest.raises(InputValidationError, match="awaiting verification"):
        compare_materials(["a", "b"], catalogue=empty)


def test_default_catalogue_loads():
    assert default_catalogue() is default_catalogue()


# ---------------------------------------------------------------- loading
def test_loads_materials_with_traceable_values(catalogue):
    a = catalogue.materials["test-a"]
    assert a.properties["density"].value == 2000
    assert a.properties["yield_strength"].basis == "A-basis"
    assert a.properties["elastic_modulus"].table_page == "T1 p.1"
    assert catalogue.sources["test-src"].edition == "1"


@pytest.mark.parametrize("bad_row, message", [
    ("test-a,density,2000,g/cm³,typical,20,test-src,T1,", "must be given in 'kg/m³'"),
    ("test-a,density,99999,kg/m³,typical,20,test-src,T1,", "outside the plausible range"),
    ("test-a,density,,kg/m³,typical,20,test-src,T1,", "'value' is required"),
    ("test-a,density,abc,kg/m³,typical,20,test-src,T1,", "must be a number"),
    ("test-a,density,2000,kg/m³,guess,20,test-src,T1,", "basis 'guess'"),
    ("test-a,density,2000,kg/m³,typical,,test-src,T1,", "'temperature_c' is required"),
    ("test-a,density,2000,kg/m³,typical,20,,T1,", "'source_id' is required"),
    ("test-a,density,2000,kg/m³,typical,20,nowhere,T1,", "unknown source_id"),
    ("test-a,density,2000,kg/m³,typical,20,test-src,,", "'table_page' is required"),
    ("test-z,density,2000,kg/m³,typical,20,test-src,T1,", "unknown material_id"),
    ("test-a,hardness,2000,HB,typical,20,test-src,T1,", "unknown property"),
])
def test_rejects_untraceable_or_implausible_values(tmp_path, bad_row, message):
    with pytest.raises(MaterialDataError, match=message) as err:
        load_catalogue(write(tmp_path, props=PROPS_HEADER + bad_row + "\n"))
    assert "material_properties.csv line 2" in str(err.value)


def test_rejects_duplicate_property_and_bad_materials(tmp_path):
    with pytest.raises(MaterialDataError, match="already has a density"):
        load_catalogue(write(tmp_path, props=PROPS + "test-a,density,2100,kg/m³,typical,20,test-src,T9,\n"))
    with pytest.raises(MaterialDataError, match="duplicate id"):
        load_catalogue(write(tmp_path, materials=MATERIALS + "test-a,Again,X,steel,,,\n", props=PROPS_HEADER))
    with pytest.raises(MaterialDataError, match="category 'metal'"):
        load_catalogue(write(tmp_path, materials=MATERIALS.splitlines()[0] + "\ntest-x,X,X,metal,,,\n", props=PROPS_HEADER))
    with pytest.raises(MaterialDataError, match="header must be exactly"):
        load_catalogue(write(tmp_path, sources="id,title\n"))
    with pytest.raises(MaterialDataError, match="'licence' is required"):
        load_catalogue(write(tmp_path, sources=SOURCES.replace("Test only", "")))


# ---------------------------------------------------------------- browsing
def test_list_and_filter(catalogue):
    assert [m["id"] for m in list_materials(catalogue=catalogue)] == ["test-a", "test-c", "test-b"]
    assert [m["id"] for m in list_materials(category="steel", catalogue=catalogue)] == ["test-b"]
    assert [m["id"] for m in list_materials(search="t1", catalogue=catalogue)] == ["test-a"]
    with pytest.raises(InputValidationError):
        list_materials(category="metal", catalogue=catalogue)


# ---------------------------------------------------------------- comparison
def test_compare_labels_reference_and_calculated(catalogue):
    r = compare_materials(["test-a", "test-b"], catalogue=catalogue)
    metrics = {m.key: m for m in r.metrics}
    assert metrics["test-a.density"].kind == "reference"
    assert metrics["test-a.density"].value == 2000
    assert "T1 p.1" in metrics["test-a.density"].description
    assert metrics["test-a.specific_stiffness"].kind == "calculated"
    assert metrics["test-a.specific_stiffness"].value == pytest.approx(25)     # 50 GPa / 2000 kg/m³ = 25 MJ/kg
    assert metrics["test-b.specific_strength"].value == pytest.approx(50)      # 400 MPa / 8000 kg/m³ = 50 kJ/kg
    assert any(p.kind == "reference" and p.version == "1" for p in r.provenance)
    assert any("different bases" in w for w in r.warnings)                     # A-basis vs B-basis
    assert r.details["materials"][0]["id"] == "test-a"
    assert any("not a structural safety assessment" in lim for lim in r.limitations)


def test_compare_flags_missing_values_and_temperatures(catalogue):
    r = compare_materials(["test-a", "test-c"], ["density", "elastic_modulus"], catalogue=catalogue)
    assert any("not available for every" in w for w in r.warnings)
    assert any("different temperatures" in w for w in r.warnings)
    assert "test-c.specific_stiffness" not in {m.key for m in r.metrics}


@pytest.mark.parametrize("ids, props, message", [
    (["test-a"], None, "between 2 and 6"),
    (["test-a", "test-a"], None, "only once"),
    (["test-a", "nope"], None, "Unknown material"),
    (["test-a", "test-b"], ["hardness"], "Unknown property"),
    (["test-a", "test-c"], ["thermal_conductivity"], "None of the selected"),
])
def test_compare_rejects_invalid(catalogue, ids, props, message):
    with pytest.raises(InputValidationError, match=message):
        compare_materials(ids, props, catalogue=catalogue)
