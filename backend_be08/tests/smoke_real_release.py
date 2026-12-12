"""Run the API against the actual bundled Research Release (not a test fixture).

Run from backend_be08 with the project's Python environment:
    python tests/smoke_real_release.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.main import create_app  # noqa: E402

BASE = "/api/v1"
STORE = "CA_1"
ITEM = "HOBBIES_1_001"
DATE = "2016-03-28"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    with TestClient(create_app()) as client:
        health = client.get(f"{BASE}/health")
        require(health.status_code == 200, f"health: {health.text}")
        require(health.json()["data_mode"] == "historical_replay", "health mode")
        print("PASS health")

        overview = client.get(f"{BASE}/overview")
        require(overview.status_code == 200, f"overview: {overview.text}")
        overview_data = overview.json()
        require(overview_data["series_count"] == 30490, "series_count")
        require(overview_data["store_count"] == 10, "store_count")
        require(overview_data["product_count"] == 3049, "product_count")
        require(len(overview_data["metrics"]) == 2, "overview metrics")
        print("PASS overview")

        stores = client.get(f"{BASE}/stores")
        require(stores.status_code == 200 and len(stores.json()["stores"]) == 10, "stores")
        print("PASS stores")

        products = client.get(f"{BASE}/products", params={"store_id": STORE})
        require(products.status_code == 200, f"products: {products.text}")
        require(len(products.json()["products"]) == 3049, "products count")
        print("PASS products")

        forecast = client.get(
            f"{BASE}/forecast",
            params={"store_id": STORE, "item_id": ITEM},
        )
        require(forecast.status_code == 200, f"forecast: {forecast.text}")
        forecast_data = forecast.json()
        require(len(forecast_data["points"]) == 28, "forecast horizon")
        require(forecast_data["points"][0]["date"] == DATE, "forecast start date")
        print("PASS forecast")

        for params, expected_scope in (
            ({}, "all"),
            ({"store_id": STORE}, "store"),
            ({"store_id": STORE, "item_id": ITEM}, "sku"),
        ):
            comparison = client.get(f"{BASE}/models/comparison", params=params)
            require(comparison.status_code == 200, f"comparison: {comparison.text}")
            require(comparison.json()["scope"] == expected_scope, "comparison scope")
            require(len(comparison.json()["metrics"]) == 2, "comparison model count")
        print("PASS comparison (all/store/sku)")

        global_shap = client.get(f"{BASE}/explain/global")
        require(global_shap.status_code == 200, f"global SHAP: {global_shap.text}")
        require(len(global_shap.json()["features"]) == 22, "global SHAP feature count")
        print("PASS SHAP global")

        local_shap = client.get(
            f"{BASE}/explain/local",
            params={"store_id": STORE, "item_id": ITEM, "date": DATE},
        )
        require(local_shap.status_code == 200, f"local SHAP: {local_shap.text}")
        local = local_shap.json()
        require(len(local["contributions"]) == 22, "local SHAP feature count")
        shap_sum = local["base_value"] + sum(x["shap_value"] for x in local["contributions"])
        require(
            np.isclose(shap_sum, local["raw_prediction"], rtol=1e-7, atol=1e-7),
            "SHAP additivity",
        )
        require(
            np.isclose(local["prediction"], forecast_data["points"][0]["lightgbm"], rtol=1e-7, atol=1e-7),
            "SHAP/forecast prediction consistency",
        )
        print("PASS SHAP local (22 features, additivity, forecast match)")

        scenarios = client.get(f"{BASE}/inventory/scenarios")
        require(scenarios.status_code == 200, f"scenarios: {scenarios.text}")
        require(len(scenarios.json()["scenarios"]) == 7, "scenario count")
        print("PASS inventory scenarios")

        simulation = client.post(
            f"{BASE}/inventory/simulate",
            json={"store_id": STORE, "item_id": ITEM, "scenario_id": "Base"},
        )
        require(simulation.status_code == 200, f"simulation: {simulation.text}")
        simulation_data = simulation.json()
        require(len(simulation_data["results"]) == 2, "simulation model count")
        for result in simulation_data["results"]:
            require(
                np.isclose(
                    result["initial_inventory"] + result["order_qty"],
                    result["fulfilled"] + result["end_stock"],
                    atol=1e-8,
                ),
                f"inventory conservation: {result['model']}",
            )
            require(
                np.isclose(
                    result["demand_proxy"],
                    result["fulfilled"] + result["unmet"],
                    atol=1e-8,
                ),
                f"demand conservation: {result['model']}",
            )
        print("PASS inventory simulation (2 models, conservation)")

        invalid_scope = client.get(
            f"{BASE}/models/comparison", params={"item_id": ITEM}
        )
        require(invalid_scope.status_code == 422, "invalid scope status")
        require(invalid_scope.json()["detail"]["code"] == "INVALID_SCOPE", "invalid scope code")

        invalid_store = client.get(f"{BASE}/products", params={"store_id": "NO_STORE"})
        require(invalid_store.status_code == 404, "invalid store status")
        require(invalid_store.json()["detail"]["code"] == "STORE_NOT_FOUND", "invalid store code")
        print("PASS error contract")

    print("\nBE.08 REAL RELEASE API SMOKE TEST: PASS")


if __name__ == "__main__":
    main()
