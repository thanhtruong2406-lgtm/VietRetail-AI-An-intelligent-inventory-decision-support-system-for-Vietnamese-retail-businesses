
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import lightgbm as lgb
import numpy as np
import pandas as pd


RELEASE_NAME = "vietretail_research_v1_20261202"

MODELS = ("Mean28", "LightGBM_B_Price")

FEATURES = [
    "lag_28", "lag_35", "lag_56",
    "rolling_mean_7", "rolling_mean_28",
    "rolling_std_28",
    "day_of_week", "month", "is_weekend",
    "event_flag_1", "event_flag_2", "snap",
    "item_id", "dept_id", "cat_id",
    "store_id", "state_id",
    "price_lag_28", "price_lag_56",
    "price_change_28_56",
    "price_lag_28_missing",
    "price_lag_56_missing",
]

SCENARIOS = [
    {
        "scenario_id": "Base",
        "lead_time": 7,
        "safety_days": 2,
        "holding_cost": 0.1,
        "shortage_cost": 5,
    },
    {
        "scenario_id": "Lead_0",
        "lead_time": 0,
        "safety_days": 2,
        "holding_cost": 0.1,
        "shortage_cost": 5,
    },
    {
        "scenario_id": "Lead_14",
        "lead_time": 14,
        "safety_days": 2,
        "holding_cost": 0.1,
        "shortage_cost": 5,
    },
    {
        "scenario_id": "Safety_0",
        "lead_time": 7,
        "safety_days": 0,
        "holding_cost": 0.1,
        "shortage_cost": 5,
    },
    {
        "scenario_id": "Safety_4",
        "lead_time": 7,
        "safety_days": 4,
        "holding_cost": 0.1,
        "shortage_cost": 5,
    },
    {
        "scenario_id": "Penalty_2",
        "lead_time": 7,
        "safety_days": 2,
        "holding_cost": 0.1,
        "shortage_cost": 2,
    },
    {
        "scenario_id": "Penalty_10",
        "lead_time": 7,
        "safety_days": 2,
        "holding_cost": 0.1,
        "shortage_cost": 10,
    },
]


class ResearchDataError(RuntimeError):
    """Research artifacts are unavailable or invalid."""


class ResearchRepository:

    def __init__(
        self,
        release_dir: str | Path | None = None,
        verify_hashes: bool = True,
    ):

        backend_root = Path(__file__).resolve().parents[2]

        self.release_dir = Path(
            release_dir
            or backend_root / "artifacts" / RELEASE_NAME
        ).resolve()

        self.manifest: dict[str, Any] = {}
        self._booster = None

        if not self.release_dir.is_dir():
            raise ResearchDataError(
                f"Research Release not found: {self.release_dir}"
            )

        self._load_manifest()

        if verify_hashes:
            self._verify_artifacts()

        self._load_artifacts()
        self._build_feature_id_maps()
        self._validate_artifacts()

    # --------------------------------------------------
    # INTEGRITY
    # --------------------------------------------------

    @staticmethod
    def _sha256(path: Path) -> str:

        digest = hashlib.sha256()

        with path.open("rb") as f:
            for chunk in iter(
                lambda: f.read(4 * 1024 * 1024),
                b"",
            ):
                digest.update(chunk)

        return digest.hexdigest()

    def _load_manifest(self):

        path = self.release_dir / "manifest.json"

        if not path.is_file():
            raise ResearchDataError(
                "manifest.json is missing"
            )

        try:
            self.manifest = json.loads(
                path.read_text(encoding="utf-8")
            )
        except Exception as exc:
            raise ResearchDataError(
                "Cannot read manifest.json"
            ) from exc

        if (
            self.manifest.get("research_release")
            != RELEASE_NAME
        ):
            raise ResearchDataError(
                "Unexpected research release"
            )

    def _verify_artifacts(self):

        entries = self.manifest.get("artifacts", {})

        if not entries:
            raise ResearchDataError(
                "Manifest contains no artifact hashes"
            )

        for relative_name, info in entries.items():

            path = (
                self.release_dir / relative_name
            ).resolve()

            if self.release_dir not in path.parents:
                raise ResearchDataError(
                    f"Invalid artifact path: {relative_name}"
                )

            if not path.is_file():
                raise ResearchDataError(
                    f"Missing artifact: {relative_name}"
                )

            actual_hash = self._sha256(path)

            if actual_hash != info.get("sha256"):
                raise ResearchDataError(
                    f"SHA-256 mismatch: {relative_name}"
                )

    # --------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------

    def _load_artifacts(self):

        root = self.release_dir

        try:

            self.catalog = pd.read_parquet(
                root / "catalog.parquet"
            )

            self.forecast = pd.read_parquet(
                root / "forecast_final_test.parquet"
            )

            self.features = pd.read_parquet(
                root / "features_final_test.parquet"
            )

            self.inventory_inputs = pd.read_parquet(
                root / "inventory_inputs.parquet"
            )

            self.comparison_by_store = pd.read_parquet(
                root / "comparison_by_store.parquet"
            )

            self.shap_global = pd.read_parquet(
                root / "shap_global.parquet"
            )

            self.comparison_all = json.loads(
                (root / "comparison_all.json").read_text(
                    encoding="utf-8"
                )
            )

            self.inventory_reference = pd.read_csv(
                root / "inventory_reference.csv"
            )

        except Exception as exc:

            raise ResearchDataError(
                "Failed to load research artifacts"
            ) from exc

    # --------------------------------------------------
    # FEATURE ID MAPPING
    # --------------------------------------------------

    def _build_feature_id_maps(self):

        # Match exactly the categorical encoding used
        # by the research Builder.

        store_categories = pd.Categorical(
            self.catalog["store_id"].astype(str)
        ).categories

        item_categories = pd.Categorical(
            self.catalog["item_id"].astype(str)
        ).categories

        self._store_code = {
            str(value): int(index)
            for index, value in enumerate(store_categories)
        }

        self._item_code = {
            str(value): int(index)
            for index, value in enumerate(item_categories)
        }

        if len(self._store_code) != 10:
            raise ResearchDataError(
                "Store categorical mapping mismatch"
            )

        if len(self._item_code) != 3049:
            raise ResearchDataError(
                "Item categorical mapping mismatch"
            )

        # Validate known mapping from research artifacts.

        if self._store_code.get("CA_1") != 0:
            raise ResearchDataError(
                "CA_1 encoding mismatch"
            )

        if self._item_code.get("HOBBIES_1_001") != 1437:
            raise ResearchDataError(
                "HOBBIES_1_001 encoding mismatch"
            )

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    def _validate_artifacts(self):

        catalog_columns = {
            "store_id", "item_id", "cat_id", "dept_id"
        }

        forecast_columns = {
            "store_id", "item_id", "date",
            "day_number", "actual_sales",
            "mean28", "lightgbm",
        }

        feature_columns = {
            "store_id", "item_id", "date",
            "day_number", *FEATURES
        }

        if not catalog_columns.issubset(
            self.catalog.columns
        ):
            raise ResearchDataError(
                "Invalid catalog schema"
            )

        if not forecast_columns.issubset(
            self.forecast.columns
        ):
            raise ResearchDataError(
                "Invalid forecast schema"
            )

        if not feature_columns.issubset(
            self.features.columns
        ):
            raise ResearchDataError(
                "Invalid feature schema"
            )

        if len(self.catalog) != 30490:
            raise ResearchDataError(
                "Catalog row count mismatch"
            )

        if len(self.forecast) != 853720:
            raise ResearchDataError(
                "Forecast row count mismatch"
            )

        if len(self.features) != 853720:
            raise ResearchDataError(
                "Feature row count mismatch"
            )

        if self.catalog.duplicated(
            ["store_id", "item_id"]
        ).any():
            raise ResearchDataError(
                "Duplicate catalog key"
            )

        forecast_key = [
            "store_id", "item_id", "date"
        ]

        if self.forecast.duplicated(
            forecast_key
        ).any():
            raise ResearchDataError(
                "Duplicate forecast key"
            )

        if self.features.duplicated(
            forecast_key
        ).any():
            raise ResearchDataError(
                "Duplicate feature key"
            )

        counts = self.forecast.groupby(
            ["store_id", "item_id"]
        ).size()

        if len(counts) != 30490 or not counts.eq(28).all():
            raise ResearchDataError(
                "Forecast must contain 28 dates per series"
            )

        values = self.forecast[
            ["actual_sales", "mean28", "lightgbm"]
        ].to_numpy(dtype=np.float64)

        if not np.isfinite(values).all():
            raise ResearchDataError(
                "Forecast contains NaN or Infinity"
            )

        if (values < 0).any():
            raise ResearchDataError(
                "Forecast or actual contains negative values"
            )

        if set(self.features.columns) < feature_columns:
            raise ResearchDataError(
                "Feature matrix schema mismatch"
            )

        if len(self.shap_global) != 22:
            raise ResearchDataError(
                "SHAP Global must contain 22 features"
            )

        if len(self.comparison_by_store) != 20:
            raise ResearchDataError(
                "Store comparison must contain 20 rows"
            )

        if len(self.inventory_reference) != 14:
            raise ResearchDataError(
                "Inventory reference must contain 14 rows"
            )

        if len(self.comparison_all) != 2:
            raise ResearchDataError(
                "Overall comparison must contain 2 models"
            )

        if self.manifest.get("training_performed") is not False:
            raise ResearchDataError(
                "Research release training flag mismatch"
            )

    # --------------------------------------------------
    # CATALOG
    # --------------------------------------------------

    def get_stores(self) -> list[str]:

        return sorted(
            self.catalog["store_id"]
            .astype(str)
            .unique()
            .tolist()
        )

    def has_store(self, store_id: str) -> bool:

        return store_id in self.get_stores()

    def has_product(
        self,
        store_id: str,
        item_id: str,
    ) -> bool:

        mask = (
            (self.catalog["store_id"] == store_id)
            & (self.catalog["item_id"] == item_id)
        )

        return bool(mask.any())

    def get_products(
        self,
        store_id: str,
    ) -> list[dict]:

        rows = self.catalog.loc[
            self.catalog["store_id"] == store_id
        ].sort_values("item_id")

        return [
            {
                "item_id": str(row.item_id),
                "store_id": str(row.store_id),
                "cat_id": str(row.cat_id),
                "dept_id": str(row.dept_id),
            }
            for row in rows.itertuples(index=False)
        ]

    # --------------------------------------------------
    # FORECAST
    # --------------------------------------------------

    def get_forecast(
        self,
        store_id: str,
        item_id: str,
    ) -> dict | None:

        rows = self.forecast.loc[
            (self.forecast["store_id"] == store_id)
            & (self.forecast["item_id"] == item_id)
        ].sort_values("day_number")

        if rows.empty:
            return None

        if len(rows) != 28:
            raise ResearchDataError(
                "Forecast series is incomplete"
            )

        points = []

        for row in rows.itertuples(index=False):

            points.append({
                "date": str(row.date),
                "day_number": int(row.day_number),
                "actual_sales": float(row.actual_sales),
                "mean28": float(row.mean28),
                "lightgbm": float(row.lightgbm),
            })

        return {
            "store_id": store_id,
            "item_id": item_id,
            "points": points,
        }

    # --------------------------------------------------
    # MODEL COMPARISON
    # --------------------------------------------------

    @staticmethod
    def _calculate_metrics(
        actual: np.ndarray,
        prediction: np.ndarray,
    ) -> dict:

        error = prediction - actual

        denominator = float(actual.sum())

        wape = (
            float(100 * np.abs(error).sum() / denominator)
            if denominator != 0
            else None
        )

        return {
            "mae": float(np.abs(error).mean()),
            "rmse": float(
                np.sqrt(np.mean(error ** 2))
            ),
            "wape_pct": wape,
            "bias": float(error.mean()),
        }

    def get_comparison(
        self,
        store_id: str | None = None,
        item_id: str | None = None,
    ) -> dict | None:

        if item_id is not None and store_id is None:
            return None

        if store_id is None:

            return {
                "scope": "all",
                "store_id": None,
                "item_id": None,
                "metrics": [
                    self._comparison_row(row)
                    for row in self.comparison_all
                ],
            }

        if not self.has_store(store_id):
            return None

        if item_id is None:

            rows = self.comparison_by_store.loc[
                self.comparison_by_store["store_id"]
                == store_id
            ]

            metrics = [
                self._comparison_row(row)
                for row in rows.to_dict("records")
            ]

            metrics.sort(
                key=lambda x: MODELS.index(x["model"])
            )

            return {
                "scope": "store",
                "store_id": store_id,
                "item_id": None,
                "metrics": metrics,
            }

        forecast = self.get_forecast(
            store_id, item_id
        )

        if forecast is None:
            return None

        frame = pd.DataFrame(forecast["points"])

        actual = frame[
            "actual_sales"
        ].to_numpy(dtype=np.float64)

        metrics = []

        for model, column in [
            ("Mean28", "mean28"),
            ("LightGBM_B_Price", "lightgbm"),
        ]:

            prediction = frame[
                column
            ].to_numpy(dtype=np.float64)

            metrics.append({
                "model": model,
                **self._calculate_metrics(
                    actual, prediction
                ),
            })

        return {
            "scope": "sku",
            "store_id": store_id,
            "item_id": item_id,
            "metrics": metrics,
        }

    @staticmethod
    def _comparison_row(row: dict) -> dict:

        return {
            "model": row["model"],
            "mae": float(row["MAE"]),
            "rmse": float(row["RMSE"]),
            "wape_pct": (
                None
                if pd.isna(row["wape_pct"])
                else float(row["wape_pct"])
            ),
            "bias": float(row["Bias"]),
        }

    # --------------------------------------------------
    # SHAP GLOBAL
    # --------------------------------------------------

    def get_global_shap(self) -> dict:

        rows = self.shap_global.sort_values(
            ["mean_abs_shap", "feature"],
            ascending=[False, True],
        )

        return {
            "model": "LightGBM_B_Price",
            "scope": "all",
            "sample_size": 1400,
            "features": [
                {
                    "feature": str(row.feature),
                    "mean_abs_shap": float(
                        row.mean_abs_shap
                    ),
                    "mean_signed_shap": float(
                        row.mean_signed_shap
                    ),
                }
                for row in rows.itertuples(index=False)
            ],
        }

    # --------------------------------------------------
    # SHAP LOCAL
    # --------------------------------------------------

    def _get_booster(self):

        if self._booster is None:

            model_path = (
                self.release_dir
                / "models"
                / "lightgbm_B_final_d1885.txt"
            )

            if not model_path.is_file():
                raise ResearchDataError(
                    "LightGBM Booster is missing"
                )

            self._booster = lgb.Booster(
                model_file=str(model_path)
            )

            if (
                self._booster.num_feature() != 22
                or self._booster.num_trees() != 180
                or self._booster.feature_name() != FEATURES
            ):
                raise ResearchDataError(
                    "Booster metadata mismatch"
                )

        return self._booster

    @staticmethod
    def _json_value(value):

        if pd.isna(value):
            return None

        if isinstance(value, np.generic):
            return value.item()

        return value


    def get_local_explanation(
        self,
        store_id: str,
        item_id: str,
        date: str,
    ) -> dict | None:

        # 1. Normalize requested date

        try:
            date_key = pd.Timestamp(date).strftime(
                "%Y-%m-%d"
            )
        except Exception as exc:
            raise ValueError(
                "Invalid forecast date"
            ) from exc

        # 2. Map original IDs to encoded feature IDs

        store_code = self._store_code.get(store_id)
        item_code = self._item_code.get(item_id)

        if store_code is None or item_code is None:
            return None

        # 3. Find the exact encoded feature row

        key_mask = (
            self.features["store_id"].eq(store_code)
            & self.features["item_id"].eq(item_code)
            & self.features["date"].astype(str).eq(date_key)
        )

        rows = self.features.loc[key_mask]

        if rows.empty:
            return None

        if len(rows) != 1:
            raise ResearchDataError(
                "Duplicate local feature row"
            )

        feature_row = rows.iloc[[0]]

        X = feature_row[FEATURES]

        # 4. Load original Booster

        booster = self._get_booster()

        # 5. Calculate exact SHAP contributions

        contributions = booster.predict(
            X,
            pred_contrib=True,
            validate_features=True,
        )

        contributions = np.asarray(
            contributions,
            dtype=np.float64,
        ).reshape(-1)

        if len(contributions) != 23:
            raise ResearchDataError(
                "Unexpected SHAP contribution count"
            )

        base_value = float(contributions[-1])

        shap_values = contributions[:-1]

        raw_prediction = float(
            base_value + shap_values.sum()
        )

        prediction = max(0.0, raw_prediction)

        # 6. Match original Forecast using original IDs

        forecast_row = self.forecast.loc[
            (self.forecast["store_id"] == store_id)
            & (self.forecast["item_id"] == item_id)
            & (self.forecast["date"].astype(str) == date_key)
        ]

        if len(forecast_row) != 1:
            raise ResearchDataError(
                "Matching forecast row is missing"
            )

        expected = float(
            forecast_row.iloc[0]["lightgbm"]
        )

        if not np.isclose(
            prediction,
            expected,
            rtol=1e-7,
            atol=1e-7,
        ):
            raise ResearchDataError(
                "SHAP prediction does not match forecast"
            )

        # 7. Build feature explanations

        entries = []

        for feature, value in zip(
            FEATURES,
            shap_values
        ):

            entries.append({
                "feature": feature,
                "input_value": self._json_value(
                    feature_row.iloc[0][feature]
                ),
                "shap_value": float(value),
            })

        entries.sort(
            key=lambda x: (
                -abs(x["shap_value"]),
                x["feature"],
            )
        )

        return {
            "store_id": store_id,
            "item_id": item_id,
            "date": date_key,
            "model": "LightGBM_B_Price",
            "base_value": base_value,
            "raw_prediction": raw_prediction,
            "prediction": prediction,
            "contributions": entries,
        }


    # --------------------------------------------------
    # INVENTORY
    # --------------------------------------------------

    def get_inventory_scenarios(self) -> dict:

        return {
            "scenarios": [
                dict(scenario)
                for scenario in SCENARIOS
            ]
        }

    def simulate_inventory(
        self,
        store_id: str,
        item_id: str,
        scenario_id: str = "Base",
    ) -> dict | None:

        scenario = next(
            (
                s for s in SCENARIOS
                if s["scenario_id"] == scenario_id
            ),
            None,
        )

        if scenario is None:
            raise ValueError(
                "Unsupported scenario_id"
            )

        forecast = self.get_forecast(
            store_id, item_id
        )

        if forecast is None:
            return None

        inventory_row = self.inventory_inputs.loc[
            (self.inventory_inputs["store_id"] == store_id)
            & (self.inventory_inputs["item_id"] == item_id)
        ]

        if len(inventory_row) != 1:
            raise ResearchDataError(
                "Initial inventory is unavailable"
            )

        initial = int(
            inventory_row.iloc[0]["initial_inventory"]
        )

        frame = pd.DataFrame(
            forecast["points"]
        )

        actual = frame[
            "actual_sales"
        ].to_numpy(dtype=np.float64)

        demand_proxy = float(actual.sum())

        lead = scenario["lead_time"]
        safety = scenario["safety_days"]
        holding_cost = scenario["holding_cost"]
        shortage_cost = scenario["shortage_cost"]

        results = []

        for model, column in [
            ("Mean28", "mean28"),
            ("LightGBM_B_Price", "lightgbm"),
        ]:

            f = np.maximum(
                frame[column].to_numpy(dtype=np.float64),
                0,
            )

            before = float(f[:lead].sum())
            after = float(f[lead:].sum())

            safety_stock = safety * float(f.mean())

            expected_at_arrival = max(
                initial - before,
                0,
            )

            order_qty = int(np.ceil(
                max(
                    after + safety_stock
                    - expected_at_arrival,
                    0,
                )
            ))

            stock = float(initial)

            fulfilled = 0.0
            unmet = 0.0
            holding_total = 0.0
            stockout_days = 0

            for day in range(28):

                if day == lead:
                    stock += order_qty

                served = min(
                    stock,
                    float(actual[day]),
                )

                short = float(actual[day]) - served

                stock -= served

                fulfilled += served
                unmet += short

                holding_total += (
                    stock * holding_cost
                )

                if short > 0:
                    stockout_days += 1

            shortage_total = (
                unmet * shortage_cost
            )

            if not np.isclose(
                initial + order_qty,
                fulfilled + stock,
                atol=1e-8,
            ):
                raise ResearchDataError(
                    "Inventory conservation failed"
                )

            if not np.isclose(
                demand_proxy,
                fulfilled + unmet,
                atol=1e-8,
            ):
                raise ResearchDataError(
                    "Demand conservation failed"
                )

            results.append({

                "model": model,

                "initial_inventory": initial,

                "order_qty": order_qty,

                "demand_proxy": demand_proxy,

                "fulfilled": float(fulfilled),

                "unmet": float(unmet),

                "end_stock": float(stock),

                "stockout_days": stockout_days,

                "fill_rate_pct": (
                    100 * fulfilled / demand_proxy
                    if demand_proxy > 0
                    else None
                ),

                "holding_cost_total": float(
                    holding_total
                ),

                "shortage_cost_total": float(
                    shortage_total
                ),

                "total_cost": float(
                    holding_total + shortage_total
                ),
            })

        return {
            "store_id": store_id,
            "item_id": item_id,

            "parameters": {
                "scenario_id": scenario_id,
                "lead_time": lead,
                "safety_days": safety,
                "holding_cost": holding_cost,
                "shortage_cost": shortage_cost,
            },

            "cost_unit": "assumed_cost_unit",

            "policy": "single_order",

            "results": results,
        }
