# VietRetail AI — Backend BE.08

FastAPI service for the frozen `vietretail_research_v1_20261202` Historical Replay release.

## Scope and safety rules

- Uses the immutable M5 research release bundled under `artifacts/`.
- Loads the pre-trained LightGBM Booster for SHAP local explanations only; it does not train or fit a model.
- Does not use the original Mock API and does not fall back to synthetic data.
- Exposes the 10 API Contract V1.1 endpoints under `/api/v1`.
- Keeps the fixed 28-day replay window and seven fixed inventory scenarios.
- Inventory simulation is a retrospective, single-order simulation. It does not place orders or change inventory data.

## Environment

Recommended: Windows, Python 3.12.5, matching the research release environment.

```powershell
cd D:\DoAnThucTe\backend_be08

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If Python 3.12 is already installed at a known path, create the environment with that interpreter:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
cd D:\DoAnThucTe\backend_be08
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API verifies the release manifest and SHA-256 hashes at startup. If a required artifact is missing or fails integrity verification, the process stays available but business endpoints return `503 SERVICE_UNAVAILABLE`; it never silently switches to mock data.

- Health: http://127.0.0.1:8000/api/v1/health
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Swagger UI: http://127.0.0.1:8000/docs

## Frontend configuration

In the React/Vite project `.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Allowed development origins by default:

- `http://localhost:5173`
- `http://127.0.0.1:5173`

Set `BE08_CORS_ORIGINS` to a comma-separated allow-list only when the agreed Vite origin differs. Do not use `*` in a deployed environment.

## Endpoints

| Method | Endpoint | Required inputs |
|---|---|---|
| GET | `/health` | — |
| GET | `/overview` | — |
| GET | `/stores` | — |
| GET | `/products` | `store_id` |
| GET | `/forecast` | `store_id`, `item_id` |
| GET | `/models/comparison` | optional `store_id`, `item_id` |
| GET | `/explain/global` | — |
| GET | `/explain/local` | `store_id`, `item_id`, `date` |
| GET | `/inventory/scenarios` | — |
| POST | `/inventory/simulate` | JSON `store_id`, `item_id`, optional `scenario_id` (default `Base`) |

All successful business responses include `data_mode`, `research_release`, `origin`, `horizon`, `start_date`, and `end_date`. Health returns only `status`, `data_mode`, and `contract_version`.

## Error response

```json
{
  "detail": {
    "code": "SKU_NOT_FOUND",
    "message": "Không tìm thấy SKU tại cửa hàng"
  }
}
```

The backend maps request validation errors to `VALIDATION_ERROR`; it does not expose FastAPI's default array-shaped validation body or stack traces.

## Automated tests

Run the fast API-contract tests (they use an in-memory repository fixture and do not replace the real-release audit):

```powershell
cd D:\DoAnThucTe\backend_be08
.\.venv\Scripts\python.exe -m pytest -q
```

Run the real-release smoke test against the bundled Parquet artifacts and original LightGBM Booster:

```powershell
cd D:\DoAnThucTe\backend_be08
.\.venv\Scripts\python.exe .\tests\smoke_real_release.py
```

The real-release test checks all ten endpoints, the 28-day horizon, 22-feature SHAP additivity and forecast consistency, and inventory conservation. It does not train or modify the release.

## Manual smoke tests

After starting the API in one terminal, run these in another:

```powershell
$base = "http://127.0.0.1:8000/api/v1"
Invoke-RestMethod "$base/health"
Invoke-RestMethod "$base/overview"
Invoke-RestMethod "$base/stores"
Invoke-RestMethod "$base/products?store_id=CA_1"
Invoke-RestMethod "$base/forecast?store_id=CA_1&item_id=HOBBIES_1_001"
Invoke-RestMethod "$base/models/comparison"
Invoke-RestMethod "$base/models/comparison?store_id=CA_1"
Invoke-RestMethod "$base/models/comparison?store_id=CA_1&item_id=HOBBIES_1_001"
Invoke-RestMethod "$base/explain/global"
Invoke-RestMethod "$base/explain/local?store_id=CA_1&item_id=HOBBIES_1_001&date=2016-03-28"
Invoke-RestMethod "$base/inventory/scenarios"

$body = @{
  store_id = "CA_1"
  item_id = "HOBBIES_1_001"
  scenario_id = "Base"
} | ConvertTo-Json
Invoke-RestMethod "$base/inventory/simulate" -Method Post -ContentType "application/json" -Body $body
```

## Notes

- `overview.product_count` counts unique `item_id` values (3,049); `series_count` counts store/SKU pairs (30,490).
- `overview.metrics` is populated from the all-scope comparison research artifact, not hardcoded KPI values.
- The Markdown contract requires overview KPIs to come from all-scope comparison but does not name that JSON property; this implementation uses `metrics`. Confirm this one field against the companion `OPENAPI_REFERENCE.json` before declaring the FE/BE schema frozen.
- SHAP Local is recomputed from the exact encoded feature row and original Booster using `pred_contrib=True`; it is not copied from the one-row reference CSV.
- The API does not expose free-form model, origin, horizon, or inventory scenario parameters because these are fixed by the contract.
