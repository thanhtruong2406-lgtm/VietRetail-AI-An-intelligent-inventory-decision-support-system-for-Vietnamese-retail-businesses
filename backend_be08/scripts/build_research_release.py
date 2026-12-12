
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import lightgbm as lgb
import numpy as np
from openai import files
import pandas as pd

try:
    import pyarrow
except ImportError as exc:
    raise SystemExit(
        "Missing pyarrow. Run: python -m pip install pyarrow"
    ) from exc


# ============================================================
# 1. LOCKED RESEARCH CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

RELEASE = "vietretail_research_v1_20261202"

NOTEBOOK_SHA = (
    "013eafb8d83614b48e18fbd9e9cd6db5858a4e84"
    "c087b35c7074e6f46d495e29"
)

ORIGIN = 1885
HORIZON = 28
N_SERIES = 30490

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
    "price_lag_56_missing"
]

META = [
    "id", "item_id", "dept_id",
    "cat_id", "store_id", "state_id"
]

CATS = [
    "item_id", "dept_id",
    "cat_id", "store_id", "state_id"
]

SCENARIOS = [
    ("Base", 7, 2, 5.0),
    ("Lead_0", 0, 2, 5.0),
    ("Lead_14", 14, 2, 5.0),
    ("Safety_0", 7, 0, 5.0),
    ("Safety_4", 7, 4, 5.0),
    ("Penalty_2", 7, 2, 2.0),
    ("Penalty_10", 7, 2, 10.0)
]


# ============================================================
# 2. INTEGRITY AND METRIC FUNCTIONS
# ============================================================

def sha256(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:

        for chunk in iter(
            lambda: f.read(4 * 1024 * 1024), b""
        ):
            h.update(chunk)

    return h.hexdigest()


def metric(y, p):

    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)

    e = p - y

    return {
        "MAE": float(np.abs(e).mean()),

        "RMSE": float(
            np.sqrt(np.mean(e ** 2))
        ),

        "WAPE (%)": float(
            100 * np.abs(e).sum() / y.sum()
        ),

        "Bias": float(e.mean())
    }


def close(a, b, label, rtol=1e-8, atol=1e-8):

    if not np.isclose(
        float(a), float(b),
        rtol=rtol, atol=atol
    ):

        raise AssertionError(
            f"{label}: computed={a}, "
            f"reference={b}, "
            f"rtol={rtol}, atol={atol}"
        )


def compare_reference(
    rows, path, keys, model_col, metrics,
    rtol=1e-8, atol=1e-8
):

    ref = pd.read_csv(
        path, encoding="utf-8-sig"
    )

    lookup = {}

    for _, r in ref.iterrows():

        k = tuple(
            str(r[c])
            for c in keys + [model_col]
        )

        if k in lookup:
            raise AssertionError(
                f"Duplicate reference key: {k}"
            )

        lookup[k] = r

    for row in rows:

        k = tuple(
            str(row[c])
            for c in keys + [model_col]
        )

        if k not in lookup:
            raise AssertionError(
                f"Missing reference row: {k}"
            )

        for col in metrics:

            close(
                row[col],
                lookup[k][col],
                f"{path.name} {k} {col}",
                rtol, atol
            )

    if len(rows) != len(lookup):

        raise AssertionError(
            f"Row count mismatch: {path.name}"
        )

    return {
        "status": "PASS",
        "rows": len(rows)
    }


# ============================================================
# 3. FEATURE ENGINEERING - NOTEBOOK 4.4
# ============================================================

def build_features(
    days,
    sales,
    meta,
    cat_codes,
    cal,
    state,
    price,
    week_to_col
):

    days = np.asarray(days, dtype=np.int32)

    n = len(meta)
    m = len(days)

    if days.min() <= 56:
        raise ValueError("Insufficient history")

    if days.max() - 28 > ORIGIN:
        raise ValueError("Feature leakage detected")

    f = {}

    # A. Lag

    for lag in (28, 35, 56):

        f[f"lag_{lag}"] = (
            sales[:, days - lag - 1]
            .reshape(-1)
            .astype(np.float32)
        )

    # B. Rolling

    s7 = np.zeros((n, m), np.float32)
    s28 = np.zeros((n, m), np.float32)
    ss28 = np.zeros((n, m), np.float32)

    for lag in range(28, 56):

        v = sales[:, days - lag - 1].astype(
            np.float32
        )

        s28 += v
        ss28 += v * v

        if lag < 35:
            s7 += v

    f["rolling_mean_7"] = (
        s7 / 7
    ).reshape(-1)

    f["rolling_mean_28"] = (
        s28 / 28
    ).reshape(-1)

    variance = (
        ss28 - s28 * s28 / 28
    ) / 27

    f["rolling_std_28"] = (
        np.sqrt(np.maximum(variance, 0))
        .reshape(-1)
    )

    # C. Calendar

    idx = days - 1

    f["day_of_week"] = np.tile(
        cal["dow"][idx], n
    )

    f["month"] = np.tile(
        cal["month"][idx], n
    )

    f["is_weekend"] = np.tile(
        (cal["dow"][idx] >= 5).astype(np.int8),
        n
    )

    f["event_flag_1"] = np.tile(
        cal["event1"][idx], n
    )

    f["event_flag_2"] = np.tile(
        cal["event2"][idx], n
    )

    snap = np.where(
        state[:, None] == "CA",
        cal["snap_CA"][idx][None, :],

        np.where(
            state[:, None] == "TX",
            cal["snap_TX"][idx][None, :],
            cal["snap_WI"][idx][None, :]
        )
    )

    f["snap"] = snap.reshape(-1).astype(
        np.int8
    )

    # D. Categorical mapping

    for col in CATS:

        f[col] = np.repeat(
            cat_codes[col], m
        )

    # E. Historical prices

    w28 = cal["week"][days - 29]
    w56 = cal["week"][days - 57]

    p28 = price[
        :, [week_to_col[int(w)] for w in w28]
    ].reshape(-1).copy()

    p56 = price[
        :, [week_to_col[int(w)] for w in w56]
    ].reshape(-1).copy()

    f["price_lag_28"] = p28
    f["price_lag_56"] = p56

    valid = (
        np.isfinite(p28)
        & np.isfinite(p56)
        & (p56 > 0)
    )

    change = np.full(
        len(p28), np.nan, dtype=np.float32
    )

    np.divide(
        p28 - p56,
        p56,
        out=change,
        where=valid
    )

    f["price_change_28_56"] = change

    f["price_lag_28_missing"] = (
        np.isnan(p28).astype(np.int8)
    )

    f["price_lag_56_missing"] = (
        np.isnan(p56).astype(np.int8)
    )

    X = pd.DataFrame(f)

    if X.columns.tolist() != FEATURES:
        raise AssertionError(
            "Feature order mismatch"
        )

    return X


# ============================================================
# 4. INVENTORY SIMULATION - NOTEBOOK 5.3
# ============================================================

def simulate_inventory(
    demand,
    forecast,
    initial,
    lead,
    safety,
    holding,
    penalty
):

    demand = np.asarray(
        demand, dtype=np.float64
    )

    f = np.maximum(
        np.asarray(forecast, dtype=np.float64),
        0
    )

    initial = np.asarray(
        initial, dtype=np.float64
    )

    before = f[:, :lead].sum(axis=1)
    after = f[:, lead:].sum(axis=1)

    safety_stock = safety * f.mean(axis=1)

    expected_at_arrival = np.maximum(
        initial - before, 0
    )

    order = np.ceil(
        np.maximum(
            after + safety_stock
            - expected_at_arrival,
            0
        )
    )

    stock = initial.copy()

    fulfilled = np.zeros(len(initial))
    unmet = np.zeros(len(initial))
    holding_total = np.zeros(len(initial))
    stockout_days = np.zeros(
        len(initial), dtype=np.int32
    )

    for day in range(HORIZON):

        if day == lead:
            stock += order

        served = np.minimum(
            stock, demand[:, day]
        )

        short = demand[:, day] - served

        stock -= served

        fulfilled += served
        unmet += short

        holding_total += stock * holding

        stockout_days += (
            short > 0
        ).astype(np.int32)

    shortage_total = unmet * penalty

    if not np.allclose(
        initial + order,
        fulfilled + stock
    ):
        raise AssertionError(
            "Inventory conservation failed"
        )

    if not np.allclose(
        demand.sum(axis=1),
        fulfilled + unmet
    ):
        raise AssertionError(
            "Demand conservation failed"
        )

    return {
        "order": order,
        "fulfilled": fulfilled,
        "unmet": unmet,
        "end_stock": stock,
        "holding": holding_total,
        "shortage": shortage_total,
        "total": holding_total + shortage_total,
        "stockout_days": stockout_days
    }


# ============================================================
# 5. MAIN RESEARCH ARTIFACT BUILDER
# ============================================================

def main():

    data = ROOT / "Data/raw/m5-forecasting-accuracy"

    tables = ROOT / "reports/tables"

    files = {

        "notebook":
            ROOT / "notebooks/data_exploration.ipynb",

        "sales":
            data / "sales_train_validation.csv",

        "calendar":
            data / "calendar.csv",

        "prices":
            data / "sell_prices.csv",

        "booster":
            ROOT / "models/lightgbm/"
            / "lightgbm_B_final_d1885.txt",

        "config":
            tables / "final_test_config_44.json",

        "final":
            tables / "final_test_44.csv",

        "by_store":
            tables / "final_test_by_store_44.csv",

        "shap_global":
            tables / "shap_global_45.csv",

        "shap_local":
            tables / "shap_local_45.csv",

        "inventory":
            tables / "inventory_scenarios.csv"
    }

    for label, path in files.items():

        if not path.is_file() or path.stat().st_size == 0:

            raise FileNotFoundError(
                f"Missing/empty {label}: {path}"
            )

    # Notebook integrity

    if sha256(files["notebook"]) != NOTEBOOK_SHA:

        raise AssertionError(
            "Notebook SHA-256 mismatch"
        )

    # Environment

    if lgb.__version__ != "4.6.0":

        raise RuntimeError(
            f"Require LightGBM 4.6.0, "
            f"found {lgb.__version__}"
        )

    cfg = json.loads(
        files["config"].read_text(
            encoding="utf-8"
        )
    )

    expected_config = {
        "baseline": "Mean28",
        "challenger": "LightGBM_B_Price",
        "origin": 1885,
        "horizon": 28,
        "train_window": 168,
        "train_stride": 3,
        "lightgbm_version": "4.6.0",
        "final_test_used_for_tuning": False
    }

    for k, v in expected_config.items():

        if cfg.get(k) != v:

            raise AssertionError(
                f"Config mismatch: {k}"
            )

    # --------------------------------------------------------
    # STEP 1: METADATA AND HISTORY
    # --------------------------------------------------------

    print("[1/9] Loading M5 metadata/history...")

    meta = pd.read_csv(
        files["sales"],
        usecols=META
    )

    if (
        len(meta) != N_SERIES
        or meta["id"].duplicated().any()
        or meta[META].isna().any().any()
    ):
        raise AssertionError(
            "Invalid 30,490-series metadata"
        )

    if (
        meta["store_id"].nunique() != 10
        or not (
            meta.groupby("store_id")["item_id"]
            .nunique() == 3049
        ).all()
    ):
        raise AssertionError(
            "Store/product dimensions mismatch"
        )

    hist_cols = [
        f"d_{i}" for i in range(1, ORIGIN + 1)
    ]


    hist_df = pd.read_csv(
    files["sales"],
    usecols=hist_cols,
    dtype={c: np.int32 for c in hist_cols}
    )


    sales = hist_df.to_numpy(copy=False)

    del hist_df

    if (
        sales.shape != (N_SERIES, ORIGIN)
        or not np.isfinite(sales).all()
        or (sales < 0).any()
    ):
        raise AssertionError(
            "Invalid historical sales matrix"
        )

    cat_codes = {
        c: pd.Categorical(meta[c]).codes.astype(
            np.int32
        )
        for c in CATS
    }

    if any(
        (x < 0).any()
        for x in cat_codes.values()
    ):
        raise AssertionError(
            "Invalid categorical mapping"
        )

    state = meta["state_id"].to_numpy()

    if not set(state).issubset({"CA", "TX", "WI"}):
        raise AssertionError("Unknown state_id")

    # --------------------------------------------------------
    # STEP 2: CALENDAR AND HISTORICAL PRICES
    # --------------------------------------------------------

    print("[2/9] Loading calendar and prices...")

    cal_df = pd.read_csv(
        files["calendar"],
        usecols=[
            "d", "date", "wm_yr_wk",
            "event_name_1", "event_name_2",
            "snap_CA", "snap_TX", "snap_WI"
        ]
    )

    cal_df["day_number"] = (
        cal_df["d"].str[2:].astype(np.int32)
    )

    cal_df = (
        cal_df
        .set_index("day_number")
        .reindex(range(1, 1914))
    )

    if cal_df[["date", "wm_yr_wk"]].isna().any().any():

        raise AssertionError(
            "Calendar must cover d_1 through d_1913"
        )

    dates = pd.to_datetime(
        cal_df["date"], errors="raise"
    )

    cal = {

        "dow": dates.dt.dayofweek.to_numpy(),

        "month": dates.dt.month.to_numpy(),

        "event1": cal_df[
            "event_name_1"
        ].notna().to_numpy(np.int8),

        "event2": cal_df[
            "event_name_2"
        ].notna().to_numpy(np.int8),

        "snap_CA": cal_df[
            "snap_CA"
        ].to_numpy(np.int8),

        "snap_TX": cal_df[
            "snap_TX"
        ].to_numpy(np.int8),

        "snap_WI": cal_df[
            "snap_WI"
        ].to_numpy(np.int8),

        "week": cal_df[
            "wm_yr_wk"
        ].to_numpy(np.int32)
    }

    days = np.arange(
        1886, 1914, dtype=np.int32
    )

    price_days = np.unique(
        np.r_[days - 28, days - 56]
    )

    weeks = sorted(
        set(cal["week"][price_days - 1].tolist())
    )

    week_to_col = {
        int(w): i
        for i, w in enumerate(weeks)
    }

    pair_index = pd.MultiIndex.from_frame(
        meta[["store_id", "item_id"]]
    )

    if not pair_index.is_unique:
        raise AssertionError(
            "Duplicate store/item key"
        )

    price = np.full(
        (N_SERIES, len(weeks)),
        np.nan,
        np.float32
    )

    week_set = set(weeks)
    loaded = 0

    for chunk in pd.read_csv(
        files["prices"],
        usecols=[
            "store_id", "item_id",
            "wm_yr_wk", "sell_price"
        ],
        chunksize=200_000
    ):

        part = chunk.loc[
            chunk["wm_yr_wk"].isin(week_set)
        ]

        if part.empty:
            continue

        rows = pair_index.get_indexer(
            pd.MultiIndex.from_frame(
                part[["store_id", "item_id"]]
            )
        )

        cols = (
            part["wm_yr_wk"]
            .map(week_to_col)
            .to_numpy(np.int32)
        )

        vals = part[
            "sell_price"
        ].to_numpy(np.float32)

        valid = rows >= 0

        rows = rows[valid]
        cols = cols[valid]
        vals = vals[valid]

        if not np.isfinite(vals).all() or (vals <= 0).any():

            raise AssertionError(
                "Invalid sell price"
            )

        if len(vals):

            flat = np.ravel_multi_index(
                (rows, cols), price.shape
            )

            if (
                len(np.unique(flat)) != len(flat)
                or not np.isnan(price[rows, cols]).all()
            ):
                raise AssertionError(
                    "Duplicate price key"
                )

            price[rows, cols] = vals

            loaded += len(vals)

    print(
        f"Historical price records loaded: {loaded:,}"
    )

    # --------------------------------------------------------
    # STEP 3: LOCKED BOOSTER
    # --------------------------------------------------------

    print("[3/9] Validating Booster...")

    booster = lgb.Booster(
        model_file=str(files["booster"])
    )

    if (
        booster.num_feature() != 22
        or booster.num_trees() != 180
        or booster.feature_name() != FEATURES
    ):
        raise AssertionError(
            "Booster does not match locked B_Price"
        )

    # --------------------------------------------------------
    # STEP 4: FEATURES
    # --------------------------------------------------------

    print("[4/9] Building 22 Final Test features...")

    X = build_features(
        days, sales, meta, cat_codes,
        cal, state, price, week_to_col
    )

    if X.shape != (N_SERIES * HORIZON, 22):

        raise AssertionError(
            f"Feature matrix mismatch: {X.shape}"
        )

    if X.columns.tolist() != booster.feature_name():

        raise AssertionError(
            "Feature order mismatch"
        )

    non_price = [
        c for c in FEATURES
        if not c.startswith("price_")
    ]

    if not np.isfinite(
        X[non_price].to_numpy(np.float64)
    ).all():

        raise AssertionError(
            "Non-price feature contains NaN/Inf"
        )

    # --------------------------------------------------------
    # STEP 5: INFERENCE - NO TRAINING
    # --------------------------------------------------------

    print("[5/9] Running LightGBM inference only...")

    raw = np.empty(
        len(X), dtype=np.float64
    )

    for start in range(0, len(X), 50_000):

        end = min(start + 50_000, len(X))

        raw[start:end] = booster.predict(
            X.iloc[start:end],
            num_threads=4,
            validate_features=True
        )

    if not np.isfinite(raw).all():

        raise AssertionError(
            "LightGBM returned NaN/Inf"
        )

    pred_lgbm = np.maximum(
        raw, 0
    ).reshape(N_SERIES, HORIZON)

    mean_row = sales[
        :, 1857:1885
    ].mean(axis=1, keepdims=True)

    pred_mean = np.broadcast_to(
        mean_row,
        (N_SERIES, HORIZON)
    ).copy()

    # --------------------------------------------------------
    # STEP 6: READ HOLDOUT AFTER PREDICTION
    # --------------------------------------------------------

    print("[6/9] Reading holdout after inference...")

    hold_cols = [
        f"d_{i}" for i in range(1886, 1914)
    ]

    hold = pd.read_csv(
        files["sales"],
        usecols=["id"] + hold_cols,
        dtype={
            c: np.float32
            for c in hold_cols
        }
    )

    if not np.array_equal(
        hold["id"].to_numpy(),
        meta["id"].to_numpy()
    ):
        raise AssertionError(
            "Holdout series order mismatch"
        )

    actual = hold[
        hold_cols
    ].to_numpy(np.float32)

    if (
        actual.shape != (N_SERIES, HORIZON)
        or not np.isfinite(actual).all()
        or (actual < 0).any()
    ):
        raise AssertionError(
            "Invalid holdout matrix"
        )

    # --------------------------------------------------------
    # STEP 7: FORECAST VALIDATION
    # --------------------------------------------------------

    print("[7/9] Comparing forecast metrics...")

    models = {
        "Mean28": pred_mean,
        "LightGBM_B_Price": pred_lgbm
    }

    overall = []

    for name, prediction in models.items():

        overall.append({
            "Mô hình": name,
            **metric(actual, prediction)
        })

    overall_check = compare_reference(
        overall,
        files["final"],
        [],
        "Mô hình",
        ["MAE", "RMSE", "WAPE (%)", "Bias"]
    )

    stores = meta["store_id"].to_numpy()

    by_store = []

    for store in sorted(np.unique(stores)):

        mask = stores == store

        for name, prediction in models.items():

            by_store.append({

                "Cửa hàng": str(store),

                "Mô hình": name,

                "store_id": str(store),

                "model": name,

                **metric(
                    actual[mask],
                    prediction[mask]
                )
            })

    store_check = compare_reference(
        by_store,
        files["by_store"],
        ["Cửa hàng"],
        "Mô hình",
        ["MAE", "RMSE", "WAPE (%)", "Bias"]
    )

    # --------------------------------------------------------
    # STEP 8: INVENTORY VALIDATION
    # --------------------------------------------------------

    print("[8/9] Recomputing 7 x 2 inventory scenarios...")

    initial = np.ceil(
        sales[:, 1857:1885]
        .astype(np.float64)
        .mean(axis=1) * 7
    )

    inv_rows = []

    total_demand = float(actual.sum())

    for scenario, lead, safety, penalty in SCENARIOS:

        for name, prediction in models.items():

            sim = simulate_inventory(
                actual,
                prediction,
                initial,
                lead,
                safety,
                0.1,
                penalty
            )

            fulfilled = float(
                sim["fulfilled"].sum()
            )

            inv_rows.append({

                "Kịch bản": scenario,
                "Mô hình": name,

                "Lead time": lead,
                "Safety days": safety,
                "Shortage penalty": penalty,

                "Tổng lượng đặt": float(
                    sim["order"].sum()
                ),

                "Lượng đáp ứng": fulfilled,

                "Lượng thiếu giả định": float(
                    sim["unmet"].sum()
                ),

                "Fill Rate (%)": (
                    100 * fulfilled / total_demand
                    if total_demand else np.nan
                ),

                "Ngày thiếu hàng (chuỗi-ngày)": int(
                    sim["stockout_days"].sum()
                ),

                "Tồn cuối kỳ": float(
                    sim["end_stock"].sum()
                ),

                "Chi phí lưu kho": float(
                    sim["holding"].sum()
                ),

                "Chi phí thiếu hàng": float(
                    sim["shortage"].sum()
                ),

                "Tổng chi phí giả định": float(
                    sim["total"].sum()
                )
            })

    inv_check = compare_reference(
        inv_rows,
        files["inventory"],
        ["Kịch bản"],
        "Mô hình",
        [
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
            "Tổng chi phí giả định"
        ]
    )

    # --------------------------------------------------------
    # STEP 9: WRITE IMMUTABLE RESEARCH RELEASE
    # --------------------------------------------------------

    print("[9/9] Writing Research Release...")

    out_root = ROOT / "backend_be08/artifacts"

    out_root.mkdir(
        parents=True,
        exist_ok=True
    )

    out = out_root / RELEASE

    temp = out_root / f".{RELEASE}.building"

    if out.exists() or temp.exists():

        raise FileExistsError(
            "Release/build directory already exists. "
            "Refusing to overwrite."
        )

    temp.mkdir()

    try:

        # A. Catalog

        catalog = meta[
            ["store_id", "item_id", "cat_id", "dept_id"]
        ].drop_duplicates()

        catalog = catalog.sort_values(
            ["store_id", "item_id"]
        )

        catalog.to_parquet(
            temp / "catalog.parquet",
            index=False,
            compression="zstd"
        )

        # B. Forecast

        dates_iso = (
            dates.iloc[days - 1]
            .dt.strftime("%Y-%m-%d")
            .to_numpy()
        )

        store_rep = np.repeat(
            meta["store_id"].to_numpy(),
            HORIZON
        )

        item_rep = np.repeat(
            meta["item_id"].to_numpy(),
            HORIZON
        )

        day_rep = np.tile(
            days, N_SERIES
        )

        date_rep = np.tile(
            dates_iso, N_SERIES
        )

        forecast = pd.DataFrame({

            "store_id": store_rep,
            "item_id": item_rep,
            "date": date_rep,
            "day_number": day_rep,

            "actual_sales": actual.reshape(-1),

            "mean28": pred_mean.reshape(-1),

            "lightgbm": pred_lgbm.reshape(-1)
        })

        forecast.to_parquet(
            temp / "forecast_final_test.parquet",
            index=False,
            compression="zstd"
        )

        # C. Feature matrix for local SHAP

        feature_artifact = pd.DataFrame({

            "store_id": store_rep,
            "item_id": item_rep,
            "date": date_rep,
            "day_number": day_rep
        })

        for col in FEATURES:

            feature_artifact[col] = (
                X[col].to_numpy(copy=False)
            )

        feature_artifact.to_parquet(
            temp / "features_final_test.parquet",
            index=False,
            compression="zstd"
        )

        # D. Inventory initial stock

        pd.DataFrame({

            "store_id": meta["store_id"],
            "item_id": meta["item_id"],

            "initial_inventory": initial.astype(
                np.int64
            )

        }).to_parquet(
            temp / "inventory_inputs.parquet",
            index=False,
            compression="zstd"
        )

        # E. SHAP Global

        shap = pd.read_csv(
            files["shap_global"],
            encoding="utf-8-sig"
        )

        required_shap = {
            "Đặc trưng",
            "Mean Absolute SHAP",
            "Mean Signed SHAP"
        }

        if (
            len(shap) != 22
            or not required_shap.issubset(shap.columns)
        ):
            raise AssertionError(
                "Invalid SHAP Global reference"
            )

        shap = shap.rename(columns={

            "Đặc trưng": "feature",

            "Mean Absolute SHAP": "mean_abs_shap",

            "Mean Signed SHAP": "mean_signed_shap"
        })

        if (
            shap["feature"].duplicated().any()
            or set(shap["feature"]) != set(FEATURES)
        ):
            raise AssertionError(
                "SHAP feature names mismatch"
            )

        if not np.isfinite(
            shap[
                ["mean_abs_shap", "mean_signed_shap"]
            ].to_numpy(dtype=float)
        ).all():
            raise AssertionError(
                "SHAP Global contains NaN/Inf"
            )

        shap = shap.sort_values(
            "mean_abs_shap",
            ascending=False
        )

        shap.to_parquet(
            temp / "shap_global.parquet",
            index=False,
            compression="zstd"
        )

        # F. Comparison

        pd.DataFrame(overall).rename(
            columns={
                "Mô hình": "model",
                "WAPE (%)": "wape_pct"
            }
        ).to_json(
            temp / "comparison_all.json",
            orient="records",
            force_ascii=False,
            indent=2
        )

        pd.DataFrame(by_store).drop(
            columns=["Cửa hàng", "Mô hình"]
        ).rename(
            columns={"WAPE (%)": "wape_pct"}
        ).to_parquet(
            temp / "comparison_by_store.parquet",
            index=False,
            compression="zstd"
        )

        # G. Inventory reference and SHAP sample

        pd.DataFrame(inv_rows).to_csv(
            temp / "inventory_reference.csv",
            index=False,
            encoding="utf-8-sig"
        )

        shutil.copy2(
            files["shap_local"],
            temp / "shap_local_reference.csv"
        )

        shutil.copy2(
            files["config"],
            temp / "final_test_config_44.json"
        )

        # H. Locked model

        model_dir = temp / "models"

        model_dir.mkdir()

        shutil.copy2(
            files["booster"],
            model_dir / files["booster"].name
        )

        # I. Validation report

        validation = {

            "status": "PASS",

            "notebook_sha256_match": True,

            "lightgbm_version": lgb.__version__,

            "booster_features": booster.num_feature(),

            "booster_trees": booster.num_trees(),

            "series_count": N_SERIES,

            "store_count": int(
                meta["store_id"].nunique()
            ),

            "products_per_store": 3049,

            "forecast_rows_per_model": (
                N_SERIES * HORIZON
            ),

            "feature_rows": len(feature_artifact),

            "feature_count": len(FEATURES),

            "overall_metrics_reference": overall_check,

            "store_metrics_reference": store_check,

            "inventory_reference": inv_check,

            "prediction_method": (
                "Booster.predict only; no fit/train"
            ),

            "actuals_read_after_prediction": True,

            "metric_tolerance": {
                "rtol": 1e-8,
                "atol": 1e-8
            }
        }

        (temp / "validation_report.json").write_text(
            json.dumps(
                validation,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

        # J. SHA-256 manifest

        input_hashes = {

            k: {
                "path": str(p),
                "sha256": sha256(p),
                "size_bytes": p.stat().st_size
            }

            for k, p in files.items()
        }

        artifact_hashes = {

            str(p.relative_to(temp)): {
                "sha256": sha256(p),
                "size_bytes": p.stat().st_size
            }

            for p in sorted(temp.rglob("*"))
            if p.is_file()
        }

        manifest = {

            "research_release": RELEASE,

            "contract_version": "1.1.0-DRAFT",

            "data_mode": "historical_replay",

            "created_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "python_version": sys.version.split()[0],

            "pandas_version": pd.__version__,

            "numpy_version": np.__version__,

            "lightgbm_version": lgb.__version__,

            "notebook_sha256": NOTEBOOK_SHA,

            "origin": ORIGIN,

            "horizon": HORIZON,

            "start_date": str(
                dates.iloc[ORIGIN].date()
            ),

            "end_date": str(
                dates.iloc[ORIGIN + HORIZON - 1].date()
            ),

            "models": [
                "Mean28",
                "LightGBM_B_Price"
            ],

            "feature_names": FEATURES,

            "series_count": N_SERIES,

            "store_count": int(
                meta["store_id"].nunique()
            ),

            "forecast_rows_per_model": (
                N_SERIES * HORIZON
            ),

            "training_performed": False,

            "inputs": input_hashes,

            "artifacts": artifact_hashes
        }

        (temp / "manifest.json").write_text(
            json.dumps(
                manifest,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

        # Atomic publication: only after all checks pass.

        temp.rename(out)

    except Exception:

        print(
            "Build failed. Temporary evidence retained:",
            temp,
            file=sys.stderr
        )

        raise

    print("\n========================================")
    print("RESEARCH RELEASE BUILD PASS")
    print("========================================")

    print("Release:", out)

    print(
        "Forecast rows:",
        f"{N_SERIES * HORIZON:,}"
    )

    print("Overall metrics:", overall_check)

    print("Store metrics:", store_check)

    print("Inventory:", inv_check)

    print("Training performed: False")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
