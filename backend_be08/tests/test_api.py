from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
from fastapi.testclient import TestClient
import pytest

from app.main import create_app


class FakeRepository:
    def __init__(self):
        self.manifest = {
            "research_release": "vietretail_research_v1_20261202",
            "origin": 1885,
            "horizon": 28,
            "start_date": "2016-03-28",
            "end_date": "2016-04-24",
        }
        self.catalog = pd.DataFrame(
            [
                {"store_id": "CA_1", "item_id": "HOBBIES_1_001", "cat_id": "HOBBIES", "dept_id": "HOBBIES_1"},
                {"store_id": "CA_2", "item_id": "HOBBIES_1_001", "cat_id": "HOBBIES", "dept_id": "HOBBIES_1"},
            ]
        )
        self.points = [
            {
                "date": (date(2016, 3, 28) + timedelta(days=i)).isoformat(),
                "day_number": 1886 + i,
                "actual_sales": 1.0,
                "mean28": 1.1,
                "lightgbm": 1.2,
            }
            for i in range(28)
        ]
        self.metrics = [
            {"model": "Mean28", "mae": 1.0, "rmse": 2.0, "wape_pct": 75.0, "bias": 0.1},
            {"model": "LightGBM_B_Price", "mae": 1.1, "rmse": 1.9, "wape_pct": 76.0, "bias": 0.2},
        ]
        self.scenarios = [
            {"scenario_id": "Base", "lead_time": 7, "safety_days": 2, "holding_cost": 0.1, "shortage_cost": 5},
            {"scenario_id": "Lead_0", "lead_time": 0, "safety_days": 2, "holding_cost": 0.1, "shortage_cost": 5},
            {"scenario_id": "Lead_14", "lead_time": 14, "safety_days": 2, "holding_cost": 0.1, "shortage_cost": 5},
            {"scenario_id": "Safety_0", "lead_time": 7, "safety_days": 0, "holding_cost": 0.1, "shortage_cost": 5},
            {"scenario_id": "Safety_4", "lead_time": 7, "safety_days": 4, "holding_cost": 0.1, "shortage_cost": 5},
            {"scenario_id": "Penalty_2", "lead_time": 7, "safety_days": 2, "holding_cost": 0.1, "shortage_cost": 2},
            {"scenario_id": "Penalty_10", "lead_time": 7, "safety_days": 2, "holding_cost": 0.1, "shortage_cost": 10},
        ]

    def get_stores(self):
        return ["CA_1", "CA_2"]

    def has_store(self, store_id):
        return store_id in self.get_stores()

    def has_product(self, store_id, item_id):
        return bool(((self.catalog.store_id == store_id) & (self.catalog.item_id == item_id)).any())

    def get_products(self, store_id):
        rows = self.catalog[self.catalog.store_id == store_id]
        return rows.to_dict("records")

    def get_forecast(self, store_id, item_id):
        if not self.has_product(store_id, item_id):
            return None
        return {"store_id": store_id, "item_id": item_id, "points": self.points}

    def get_comparison(self, store_id=None, item_id=None):
        if item_id is not None and store_id is None:
            return None
        if store_id is not None and not self.has_store(store_id):
            return None
        if item_id is not None and not self.has_product(store_id, item_id):
            return None
        return {
            "scope": "all" if store_id is None else ("store" if item_id is None else "sku"),
            "store_id": store_id,
            "item_id": item_id,
            "metrics": self.metrics,
        }

    def get_global_shap(self):
        return {
            "model": "LightGBM_B_Price",
            "scope": "all",
            "sample_size": 1400,
            "features": [
                {"feature": f"f{i}", "mean_abs_shap": float(22-i), "mean_signed_shap": 0.0}
                for i in range(22)
            ],
        }

    def get_local_explanation(self, store_id, item_id, day):
        return {
            "store_id": store_id,
            "item_id": item_id,
            "date": day,
            "model": "LightGBM_B_Price",
            "base_value": 1.0,
            "raw_prediction": 1.2,
            "prediction": 1.2,
            "contributions": [
                {"feature": f"f{i}", "input_value": 0.0, "shap_value": 0.0}
                for i in range(22)
            ],
        }

    def get_inventory_scenarios(self):
        return {"scenarios": self.scenarios}

    def simulate_inventory(self, store_id, item_id, scenario_id):
        scenario = next(s for s in self.scenarios if s["scenario_id"] == scenario_id)
        return {
            "store_id": store_id,
            "item_id": item_id,
            "parameters": scenario,
            "cost_unit": "assumed_cost_unit",
            "policy": "single_order",
            "results": [
                {
                    "model": model,
                    "initial_inventory": 7,
                    "order_qty": 20,
                    "demand_proxy": 28.0,
                    "fulfilled": 27.0,
                    "unmet": 1.0,
                    "end_stock": 0.0,
                    "stockout_days": 1,
                    "fill_rate_pct": 96.4285714286,
                    "holding_cost_total": 3.0,
                    "shortage_cost_total": 5.0,
                    "total_cost": 8.0,
                }
                for model in ("Mean28", "LightGBM_B_Price")
            ],
        }


@pytest.fixture(scope="module")
def client():
    with TestClient(create_app(repository=FakeRepository())) as test_client:
        yield test_client


BASE = "/api/v1"


def test_health_and_metadata(client):
    response = client.get(f"{BASE}/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "data_mode": "historical_replay",
        "contract_version": "1.1.0",
    }

    overview = client.get(f"{BASE}/overview").json()
    assert overview["data_mode"] == "historical_replay"
    assert overview["research_release"] == "vietretail_research_v1_20261202"
    assert overview["series_count"] == 2
    assert overview["product_count"] == 1
    assert len(overview["metrics"]) == 2


def test_catalog_and_forecast_endpoints(client):
    stores = client.get(f"{BASE}/stores")
    assert stores.status_code == 200
    assert [x["store_id"] for x in stores.json()["stores"]] == ["CA_1", "CA_2"]

    products = client.get(f"{BASE}/products", params={"store_id": "CA_1"})
    assert products.status_code == 200
    assert products.json()["products"][0]["item_id"] == "HOBBIES_1_001"

    forecast = client.get(
        f"{BASE}/forecast",
        params={"store_id": "CA_1", "item_id": "HOBBIES_1_001"},
    )
    assert forecast.status_code == 200
    assert len(forecast.json()["points"]) == 28


def test_comparison_scopes(client):
    for params, scope in [({}, "all"), ({"store_id": "CA_1"}, "store"), ({"store_id": "CA_1", "item_id": "HOBBIES_1_001"}, "sku")]:
        response = client.get(f"{BASE}/models/comparison", params=params)
        assert response.status_code == 200
        assert response.json()["scope"] == scope
        assert len(response.json()["metrics"]) == 2


def test_explainability_endpoints(client):
    global_result = client.get(f"{BASE}/explain/global")
    assert global_result.status_code == 200
    assert len(global_result.json()["features"]) == 22

    local_result = client.get(
        f"{BASE}/explain/local",
        params={"store_id": "CA_1", "item_id": "HOBBIES_1_001", "date": "2016-03-28"},
    )
    assert local_result.status_code == 200
    assert len(local_result.json()["contributions"]) == 22


def test_inventory_endpoints(client):
    scenarios = client.get(f"{BASE}/inventory/scenarios")
    assert scenarios.status_code == 200
    assert len(scenarios.json()["scenarios"]) == 7

    simulation = client.post(
        f"{BASE}/inventory/simulate",
        json={"store_id": "CA_1", "item_id": "HOBBIES_1_001"},
    )
    assert simulation.status_code == 200
    assert simulation.json()["parameters"]["scenario_id"] == "Base"
    assert len(simulation.json()["results"]) == 2


def test_error_contract(client):
    invalid_scope = client.get(
        f"{BASE}/models/comparison", params={"item_id": "HOBBIES_1_001"}
    )
    assert invalid_scope.status_code == 422
    assert invalid_scope.json()["detail"]["code"] == "INVALID_SCOPE"

    bad_store = client.get(f"{BASE}/products", params={"store_id": "NO_STORE"})
    assert bad_store.status_code == 404
    assert bad_store.json()["detail"]["code"] == "STORE_NOT_FOUND"

    bad_sku = client.get(
        f"{BASE}/forecast", params={"store_id": "CA_1", "item_id": "NO_SKU"}
    )
    assert bad_sku.status_code == 404
    assert bad_sku.json()["detail"]["code"] == "SKU_NOT_FOUND"

    bad_date = client.get(
        f"{BASE}/explain/local",
        params={"store_id": "CA_1", "item_id": "HOBBIES_1_001", "date": "03/28/2016"},
    )
    assert bad_date.status_code == 422
    assert bad_date.json()["detail"]["code"] == "VALIDATION_ERROR"

    unsupported_date = client.get(
        f"{BASE}/explain/local",
        params={"store_id": "CA_1", "item_id": "HOBBIES_1_001", "date": "2016-04-25"},
    )
    assert unsupported_date.status_code == 404
    assert unsupported_date.json()["detail"]["code"] == "DATE_NOT_SUPPORTED"

    invalid_scenario = client.post(
        f"{BASE}/inventory/simulate",
        json={"store_id": "CA_1", "item_id": "HOBBIES_1_001", "scenario_id": "FreeForm"},
    )
    assert invalid_scenario.status_code == 422
    assert invalid_scenario.json()["detail"]["code"] == "VALIDATION_ERROR"

    missing_query = client.get(f"{BASE}/forecast", params={"store_id": "CA_1"})
    assert missing_query.status_code == 422
    assert missing_query.json()["detail"]["code"] == "VALIDATION_ERROR"
    assert isinstance(missing_query.json()["detail"], dict)


def test_cors_for_vite_origin(client):
    response = client.options(
        f"{BASE}/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
