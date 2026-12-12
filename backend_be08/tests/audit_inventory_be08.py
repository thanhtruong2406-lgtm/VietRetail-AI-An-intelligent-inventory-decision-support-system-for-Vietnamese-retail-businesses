"""BE.08 Inventory audit: independent recomputation against frozen research results.

Use: python backend_be08/tests/audit_inventory_be08.py

Reads immutable Research Release artifacts and the notebook's original
reports/tables/inventory_scenarios.csv; writes only to backend_be08/audit/.
No training, no model inference, no modifications to Research Release.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


RELEASE_NAME = "vietretail_research_v1_20261202"
N_SERIES = 30_490
HORIZON = 28
MODELS = (("Mean28", "mean28"), ("LightGBM_B_Price", "lightgbm"))
SCENARIOS = (
    ("Base", 7, 2, 5.0),
    ("Lead_0", 0, 2, 5.0),
    ("Lead_14", 14, 2, 5.0),
    ("Safety_0", 7, 0, 5.0),
    ("Safety_4", 7, 4, 5.0),
    ("Penalty_2", 7, 2, 2.0),
    ("Penalty_10", 7, 2, 10.0),
)
HOLDING_COST = 0.1
COMPARE_RTOL = 1e-8
COMPARE_ATOL = 1e-8

COLS_TO_COMPARE = (
    "Lead time",
    "Safety days",
    "Shortage penalty",
    "Tổng lượng đặt",
    "Lượng đáp ứng",
    "Lượng thiếu giả định",
    "Fill Rate (%)",
    "Ngày thiếu hàng (chuỗi-ngày)",
    "Tồn cuối kỳ",
    "Chi phí lưu kho",
    "Chi phí thiếu hàng",
    "Tổng chi phí giả định",
)
KEY = ("Kịch bản", "Mô hình")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def simulate(
    demand: np.ndarray,
    prediction: np.ndarray,
    initial: np.ndarray,
    lead_time: int,
    safety_days: int,
    shortage_penalty: float,
) -> dict[str, float | int]:
    """Recompute exactly the fixed one-order policy used in notebook 5.3."""
    f = np.maximum(np.asarray(prediction, dtype=np.float64), 0.0)
    y = np.asarray(demand, dtype=np.float64)
    i0 = np.asarray(initial, dtype=np.float64)

    before = f[:, :lead_time].sum(axis=1)
    after = f[:, lead_time:].sum(axis=1)
    safety_stock = safety_days * f.mean(axis=1)
    expected_at_arrival = np.maximum(i0 - before, 0.0)
    order = np.ceil(np.maximum(after + safety_stock - expected_at_arrival, 0.0))

    stock = i0.copy()
    fulfilled = np.zeros(len(i0), dtype=np.float64)
    unmet = np.zeros(len(i0), dtype=np.float64)
    holding = np.zeros(len(i0), dtype=np.float64)
    stockout_days = np.zeros(len(i0), dtype=np.int32)

    for day in range(HORIZON):
        if day == lead_time:
            stock += order
        served = np.minimum(stock, y[:, day])
        short = y[:, day] - served
        stock -= served
        fulfilled += served
        unmet += short
        holding += stock * HOLDING_COST
        stockout_days += (short > 0).astype(np.int32)

    require(
        np.allclose(i0 + order, fulfilled + stock, rtol=0.0, atol=1e-8),
        "FAIL: Per-SKU inventory conservation",
    )
    require(
        np.allclose(y.sum(axis=1), fulfilled + unmet, rtol=0.0, atol=1e-8),
        "FAIL: Per-SKU demand conservation",
    )
    require(np.isfinite(order).all() and (order >= 0).all(), "Invalid order quantity")
    require((stock >= 0).all() and (unmet >= 0).all(), "Invalid stock or unmet")

    served_total = float(fulfilled.sum())
    demand_total = float(y.sum())
    holding_total = float(holding.sum())
    shortage_total = float((unmet * shortage_penalty).sum())

    return {
        "Tổng lượng đặt": float(order.sum()),
        "Lượng đáp ứng": served_total,
        "Lượng thiếu giả định": float(unmet.sum()),
        "Fill Rate (%)": (100 * served_total / demand_total) if demand_total else np.nan,
        "Ngày thiếu hàng (chuỗi-ngày)": int(stockout_days.sum()),
        "Tồn cuối kỳ": float(stock.sum()),
        "Chi phí lưu kho": holding_total,
        "Chi phí thiếu hàng": shortage_total,
        "Tổng chi phí giả định": float(holding_total + shortage_total),
    }


def compare_tables(computed: pd.DataFrame, reference: pd.DataFrame, label: str) -> None:
    for df, name in ((computed, "computed"), (reference, label)):
        missing = set((*KEY, *COLS_TO_COMPARE)) - set(df.columns)
        require(not missing, f"Missing columns in {name}: {sorted(missing)}")
        require(len(df) == 14, f"Expected 14 rows in {name}, got {len(df)}")
        require(not df.duplicated(list(KEY)).any(), f"Duplicate scenario/model keys in {name}")

    reference_indexed = reference.set_index(list(KEY))
    computed_indexed = computed.set_index(list(KEY))
    require(
        set(reference_indexed.index.tolist()) == set(computed_indexed.index.tolist()),
        f"Scenario/model keys mismatch against {label}",
    )

    mismatches = []
    for key, row in computed_indexed.iterrows():
        ref = reference_indexed.loc[key]
        for col in COLS_TO_COMPARE:
            got, want = float(row[col]), float(ref[col])
            if not np.isclose(got, want, rtol=COMPARE_RTOL, atol=COMPARE_ATOL, equal_nan=True):
                mismatches.append((key[0], key[1], col, got, want, got - want))

    if mismatches:
        for scenario, model, col, got, want, diff in mismatches[:25]:
            print(
                f"FAIL [{label}] {scenario} / {model} / {col}: "
                f"computed={got!r}, expected={want!r}, difference={diff!r}"
            )
        raise RuntimeError(
            f"Mismatch against {label}: {len(mismatches)} metric values. "
            "Do not change reference or tolerances to force PASS."
        )
    print(f"PASS: 14/14 scenarios x models match {label} ({len(COLS_TO_COMPARE)} columns)")


def main() -> None:
    # File should be placed at D:/DoAnThucTe/backend_be08/tests/.
    backend_dir = Path(__file__).resolve().parents[1]
    project_dir = backend_dir.parent
    release = backend_dir / "artifacts" / RELEASE_NAME
    source_reference = project_dir / "reports" / "tables" / "inventory_scenarios.csv"
    audit_dir = backend_dir / "audit"
    print(f"Backend: {backend_dir}")
    print(f"Release: {release}")

    manifest_path = release / "manifest.json"
    require(manifest_path.is_file(), "Research manifest missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest.get("research_release") == RELEASE_NAME, "Wrong release in manifest")
    require(manifest.get("training_performed") is False, "Release training flag is invalid")

    paths = {
        "forecast_final_test.parquet": release / "forecast_final_test.parquet",
        "inventory_inputs.parquet": release / "inventory_inputs.parquet",
        "inventory_reference.csv": release / "inventory_reference.csv",
    }
    for name, path in paths.items():
        info = manifest.get("artifacts", {}).get(name)
        require(path.is_file() and info is not None, f"Artifact missing from manifest: {name}")
        require(file_sha256(path) == info.get("sha256"), f"SHA-256 mismatch: {name}")
    require(source_reference.is_file(), f"Original notebook reference missing: {source_reference}")
    print("PASS: Manifest and selected artifact hashes")

    forecast = pd.read_parquet(
        paths["forecast_final_test.parquet"],
        columns=["store_id", "item_id", "day_number", "date", "actual_sales", "mean28", "lightgbm"],
    )
    inputs = pd.read_parquet(paths["inventory_inputs.parquet"])
    require(len(inputs) == N_SERIES and len(forecast) == N_SERIES * HORIZON, "Wrong row counts")
    require(not inputs.duplicated(["store_id", "item_id"]).any(), "Duplicate inventory keys")
    require(
        not forecast.duplicated(["store_id", "item_id", "day_number"]).any(),
        "Duplicate forecast keys",
    )
    require(
        forecast.groupby(["store_id", "item_id"]).size().eq(HORIZON).all(),
        "Not every SKU has 28 forecast days",
    )

    # Explicit join avoids any assumption about matching DataFrame row order.
    inputs = inputs.copy()
    inputs["_series_order"] = np.arange(len(inputs), dtype=np.int32)
    joined = forecast.merge(
        inputs,
        on=["store_id", "item_id"],
        how="left",
        validate="many_to_one",
        sort=False,
    )
    require(joined["initial_inventory"].notna().all(), "Forecast key without inventory")
    joined.sort_values(["_series_order", "day_number"], kind="stable", inplace=True)
    day_matrix = joined["day_number"].to_numpy().reshape(N_SERIES, HORIZON)
    require(
        np.array_equal(day_matrix, np.broadcast_to(np.arange(1886, 1914), day_matrix.shape)),
        "Day indices are not d_1886...d_1913 for every SKU",
    )
    demand = joined["actual_sales"].to_numpy(dtype=np.float64).reshape(N_SERIES, HORIZON)
    predictions = {
        name: joined[col].to_numpy(dtype=np.float64).reshape(N_SERIES, HORIZON)
        for name, col in MODELS
    }
    initial = inputs["initial_inventory"].to_numpy(dtype=np.float64)
    require(np.isfinite(demand).all() and (demand >= 0).all(), "Invalid actual_sales")
    require(np.isfinite(initial).all() and (initial >= 0).all(), "Invalid initial_inventory")
    for name, pred in predictions.items():
        require(np.isfinite(pred).all() and (pred >= 0).all(), f"Invalid forecast: {name}")
    print("PASS: Exact 30,490 Store/SKU keys and 28 replay days (explicit key join)")

    output_rows = []
    for scenario, lead, safety, penalty in SCENARIOS:
        for model, _ in MODELS:
            result = simulate(demand, predictions[model], initial, lead, safety, penalty)
            output_rows.append(
                {
                    "Kịch bản": scenario,
                    "Mô hình": model,
                    "Lead time": lead,
                    "Safety days": safety,
                    "Shortage penalty": penalty,
                    **result,
                }
            )
            print(
                f"RECOMPUTED {scenario:10s} {model:17s} "
                f"order={result['Tổng lượng đặt']:.0f} "
                f"cost={result['Tổng chi phí giả định']:.1f}"
            )

    computed = pd.DataFrame(output_rows)
    audit_dir.mkdir(parents=True, exist_ok=True)
    computed.to_csv(audit_dir / "inventory_audit_computed.csv", index=False, encoding="utf-8-sig")
    release_reference = pd.read_csv(paths["inventory_reference.csv"], encoding="utf-8-sig")
    notebook_reference = pd.read_csv(source_reference, encoding="utf-8-sig")
    compare_tables(computed, release_reference, "release inventory_reference.csv")
    compare_tables(computed, notebook_reference, "original reports/tables/inventory_scenarios.csv")

    report = {
        "status": "PASS",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "research_release": RELEASE_NAME,
        "series_count": N_SERIES,
        "horizon": HORIZON,
        "scenario_count": len(SCENARIOS),
        "model_count": len(MODELS),
        "aggregated_rows": len(computed),
        "tolerance": {"rtol": COMPARE_RTOL, "atol": COMPARE_ATOL},
        "reference_source_sha256": file_sha256(source_reference),
        "checks": [
            "parquet-hashes",
            "store-sku-join",
            "all-28-days",
            "per-sku-stock-conservation",
            "per-sku-demand-conservation",
            "all-metrics-versus-release-reference",
            "all-metrics-versus-original-notebook-reference",
        ],
        "training_performed": False,
    }
    (audit_dir / "inventory_audit_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("\n========================================")
    print("BE.08 INVENTORY FULL AUDIT: PASS")
    print("========================================")
    print(f"Audit output: {audit_dir}")


if __name__ == "__main__":
    main()
