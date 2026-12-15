import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api.routes.engineering import get_material_catalogue
from app.main import app
from app.repositories.materials_repository import load_catalogue
from tests.unit.test_materials_repository import write

VALID_REQUESTS = {
    "unit-conversion": ({"category": "stress", "value": 1, "from_unit": "ksi", "to_unit": "MPa"}, "result", 6.89476),
    "stress-strain": ({"mode": "stress", "force": 12, "force_unit": "kN", "section": "rectangle", "width": 20, "height": 30}, "stress", 20),
    "force-motion": ({"mode": "newton", "mass": 1200, "acceleration": 2.5}, "force", 3000),
    "work-power-torque": ({"mode": "rotational_power", "torque": 15, "angular_velocity": 3000}, "power", 4712.39),
    "thermal-expansion": ({"mode": "linear", "alpha": 12, "original_length": 1000, "t1": 20, "t2": 70}, "delta_length", 0.6),
}


@pytest.mark.parametrize("calculator", VALID_REQUESTS)
def test_calculator_returns_result_with_steps_and_saves_history(client: TestClient, db: Session, calculator: str) -> None:
    body, key, expected = VALID_REQUESTS[calculator]
    response = client.post(f"/api/engineering/{calculator}", json=body)
    assert response.status_code == 200, response.json()
    result = response.json()
    assert result["module"] == "engineering"
    outputs = {m["key"]: m["value"] for m in result["metrics"] if m["group"] != "Inputs"}
    assert outputs[key] == pytest.approx(expected, rel=1e-5)
    assert result["details"]["formula"] and result["details"]["steps"]
    assert any("not a structural safety assessment" in lim for lim in result["limitations"])

    saved = client.get(f"/api/history/{result['analysis_id']}").json()
    assert saved["details"]["steps"] == result["details"]["steps"]
    assert client.get("/api/history?module=engineering").json()["total"] == 1
    report = client.get(f"/api/history/{result['analysis_id']}/report.json")
    assert report.status_code == 200 and report.json()["result"]["title"] == result["title"]


@pytest.mark.parametrize("calculator, body, field", [
    ("unit-conversion", {"category": "temperature", "value": -500, "from_unit": "°C", "to_unit": "K"}, "value"),
    ("stress-strain", {"mode": "stress", "force": 10, "section": "circle", "diameter": 0}, "diameter"),
    ("force-motion", {"mode": "newton", "force": 10}, None),
    ("work-power-torque", {"mode": "work", "force": 10, "distance": 1, "angle": 270}, "angle"),
    ("thermal-expansion", {"mode": "linear", "alpha": 12, "original_length": 1000, "delta_t": 0}, "delta_t"),
])
def test_invalid_input_returns_400_and_is_not_saved(client: TestClient, db: Session, calculator, body, field) -> None:
    response = client.post(f"/api/engineering/{calculator}", json=body)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "INVALID_INPUT"
    if field:
        assert error["field"] == field
    assert client.get("/api/history").json()["total"] == 0


def test_unknown_mode_is_a_validation_error(client: TestClient, db: Session) -> None:
    response = client.post("/api/engineering/stress-strain", json={"mode": "bending"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unit_catalogue(client: TestClient) -> None:
    catalogue = client.get("/api/engineering/units").json()
    assert {"force", "stress", "energy", "power", "torque", "temperature", "expansion_coefficient"} <= set(catalogue)
    assert "ksi" in {u["symbol"] for u in catalogue["stress"]["units"]}


# ---------------------------------------------------------------- materials
def test_shipped_materials_await_verified_data(client: TestClient, db: Session) -> None:
    status = client.get("/api/engineering/materials/status").json()
    assert status["status"] == "awaiting_verified_data"
    assert status["material_count"] == 0
    assert {p["key"] for p in status["properties"]} >= {"density", "elastic_modulus"}
    assert client.get("/api/engineering/materials").json() == []
    response = client.post("/api/engineering/materials/compare", json={"material_ids": ["a", "b"]})
    assert response.status_code == 400
    assert "awaiting verification" in response.json()["error"]["message"]
    assert client.get("/api/history").json()["total"] == 0


@pytest.fixture
def test_catalogue(tmp_path):
    """FICTITIOUS test data (see tests/unit/test_materials_repository.py)."""
    app.dependency_overrides[get_material_catalogue] = lambda: load_catalogue(write(tmp_path))
    yield
    app.dependency_overrides.pop(get_material_catalogue, None)


def test_materials_browse_and_compare_with_test_catalogue(client: TestClient, db: Session, test_catalogue) -> None:
    assert client.get("/api/engineering/materials/status").json()["status"] == "available"
    assert [m["id"] for m in client.get("/api/engineering/materials", params={"category": "steel"}).json()] == ["test-b"]
    assert client.get("/api/engineering/materials", params={"category": "metal"}).status_code == 400

    response = client.post("/api/engineering/materials/compare", json={"material_ids": ["test-a", "test-b"]})
    assert response.status_code == 200, response.json()
    result = response.json()
    kinds = {m["key"]: m["kind"] for m in result["metrics"]}
    assert kinds["test-a.density"] == "reference" and kinds["test-a.specific_stiffness"] == "calculated"
    assert client.get(f"/api/history/{result['analysis_id']}/report.json").status_code == 200
