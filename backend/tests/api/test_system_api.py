from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)  # the database is configured in tests/conftest.py


def test_status_returns_ok() -> None:
    response = client.get("/api/system/status")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["app"] == "MEDISCAN API"
    assert body["python_version"].startswith("3.12")


def test_modules_lists_all_four_modules() -> None:
    response = client.get("/api/system/modules")
    assert response.status_code == 200
    ids = {module["id"] for module in response.json()}
    assert ids == {"health", "chemistry", "laboratory", "engineering"}


def test_every_module_has_scope_limits_and_disclaimer() -> None:
    for module in client.get("/api/system/modules").json():
        assert module["cannot_do"], module["id"]
        assert module["disclaimer"], module["id"]
        assert module["features"], module["id"]


# Modules whose features are implemented AND tested. Add a module here only when it is.
IMPLEMENTED_MODULES = {"chemistry", "laboratory", "engineering", "health"}
# Features of an implemented module that are still planned (e.g. data awaiting verification).
PLANNED_FEATURES = {("engineering", "Verified material dataset")}


def test_only_finished_modules_are_marked_implemented() -> None:
    # Guards against advertising analysis features before they exist and are tested.
    for module in client.get("/api/system/modules").json():
        for feature in module["features"]:
            implemented = module["id"] in IMPLEMENTED_MODULES and (module["id"], feature["name"]) not in PLANNED_FEATURES
            assert feature["status"] == ("implemented" if implemented else "planned"), (module["id"], feature["name"])


def test_engineering_material_dataset_is_planned_while_catalogue_is_empty() -> None:
    from app.repositories.materials_repository import default_catalogue

    engineering = next(m for m in client.get("/api/system/modules").json() if m["id"] == "engineering")
    dataset = next(f for f in engineering["features"] if f["name"] == "Verified material dataset")
    if default_catalogue().is_empty:
        assert dataset["status"] == "planned"


def test_unknown_route_returns_shared_error_shape() -> None:
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "NOT_FOUND"
