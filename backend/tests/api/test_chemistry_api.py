from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


def test_analyze_aspirin_returns_result_and_saves_history(client: TestClient, db: Session) -> None:
    response = client.post("/api/chemistry/analyze", json={"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["title"] == "Aspirin"
    metrics = {m["key"]: m for m in body["metrics"]}
    assert metrics["formula"]["value"] == "C9H8O4"
    assert metrics["molecular_weight"]["unit"] == "g/mol"
    assert metrics["h_bond_acceptors"]["value"] == 4

    # Saved: listed in history and retrievable with the same values and drawing.
    assert body["analysis_id"]
    listing = client.get("/api/history?module=chemistry").json()
    assert listing["total"] == 1
    assert listing["items"][0]["input_summary"] == {"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"}
    saved = client.get(f"/api/history/{body['analysis_id']}").json()
    assert saved["details"]["structure_svg"] == body["details"]["structure_svg"]


def test_analyze_caffeine_without_name_uses_canonical_smiles(client: TestClient, db: Session) -> None:
    body = client.post("/api/chemistry/analyze", json={"smiles": "Cn1c(=O)c2c(ncn2C)n(C)c1=O"}).json()
    assert body["title"] == body["details"]["canonical_smiles"]
    assert {m["key"]: m["value"] for m in body["metrics"]}["formula"] == "C8H10N4O2"


def test_invalid_smiles_returns_400_and_is_not_saved(client: TestClient, db: Session) -> None:
    response = client.post("/api/chemistry/analyze", json={"smiles": "C1CC"})
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "INVALID_SMILES"
    assert error["field"] == "smiles"
    assert "unclosed ring" in error["message"]
    assert client.get("/api/history").json()["total"] == 0


def test_missing_smiles_returns_validation_error(client: TestClient, db: Session) -> None:
    response = client.post("/api/chemistry/analyze", json={})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
