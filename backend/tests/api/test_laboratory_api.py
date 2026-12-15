import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

VALID_REQUESTS = {
    "solution-preparation": ({"concentration": 0.1, "concentration_unit": "mol/L", "volume": 250, "volume_unit": "mL", "molar_mass": 58.44}, "mass", 1.461),
    "dilution": ({"c1": 1, "v1": 10, "c2": 0.1, "v2": None}, "v2", 100),
    "concentration-conversion": ({"value": 0.9, "from_quantity": "percent_wv", "to_quantity": "mass_concentration"}, "result", 9),
    "beer-lambert": ({"absorbance": None, "epsilon": 6220, "path_length": 1, "concentration": 0.1, "concentration_unit": "mmol/L"}, "absorbance", 0.622),
    "replicate-statistics": ({"values": [10.1, 10.3, 9.9, 10.2, 10.0], "unit": "mg"}, "mean", 10.1),
    "unit-conversion": ({"category": "pressure", "value": 1, "from_unit": "atm", "to_unit": "mmHg"}, "result", 760),
}


@pytest.mark.parametrize("calculator", VALID_REQUESTS)
def test_calculator_returns_result_with_steps_and_saves_history(client: TestClient, db: Session, calculator: str) -> None:
    body, key, expected = VALID_REQUESTS[calculator]
    response = client.post(f"/api/laboratory/{calculator}", json=body)
    assert response.status_code == 200, response.json()
    result = response.json()
    assert result["module"] == "laboratory"
    assert {m["key"]: m["value"] for m in result["metrics"]}[key] == pytest.approx(expected)
    assert result["details"]["formula"] and result["details"]["steps"]
    assert result["assumptions"] and result["limitations"]

    saved = client.get(f"/api/history/{result['analysis_id']}").json()
    assert saved["details"]["steps"] == result["details"]["steps"]
    listing = client.get("/api/history?module=laboratory").json()
    assert listing["total"] == 1
    report = client.get(f"/api/history/{result['analysis_id']}/report.json")
    assert report.status_code == 200 and report.json()["result"]["title"] == result["title"]


@pytest.mark.parametrize("calculator, body, field", [
    ("solution-preparation", {"concentration": 0.1, "volume": 0, "molar_mass": 58.44}, "volume"),
    ("dilution", {"c1": 0.1, "v1": 10, "c2": 1, "v2": None}, "c2"),
    ("concentration-conversion", {"value": 1, "from_quantity": "molarity", "to_quantity": "molality", "molar_mass": 58.44}, "density"),
    ("beer-lambert", {"absorbance": 0.5, "epsilon": 6220, "path_length": 1, "concentration": 1}, None),
    ("replicate-statistics", {"values": [4.2]}, "values"),
    ("unit-conversion", {"category": "temperature", "value": -500, "from_unit": "°C", "to_unit": "K"}, "value"),
])
def test_invalid_input_returns_400_and_is_not_saved(client: TestClient, db: Session, calculator, body, field) -> None:
    response = client.post(f"/api/laboratory/{calculator}", json=body)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "INVALID_INPUT"
    assert error["field"] == field
    assert client.get("/api/history").json()["total"] == 0


def test_unknown_quantity_is_a_validation_error(client: TestClient, db: Session) -> None:
    response = client.post("/api/laboratory/concentration-conversion", json={"value": 1, "from_quantity": "ppm", "to_quantity": "molarity"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unit_catalogue(client: TestClient) -> None:
    catalogue = client.get("/api/laboratory/units").json()
    assert set(catalogue) >= {"mass", "volume", "amount", "length", "molar_concentration", "mass_concentration", "pressure", "temperature"}
    assert {"symbol": "µL", "name": "microlitre"} in catalogue["volume"]["units"]
