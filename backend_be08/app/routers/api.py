from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import APIRouter, Body, Query, Request

from app.core.errors import APIError
from app.repositories.research_repository import ResearchDataError, ResearchRepository
from app.schemas.api import (
    ComparisonResponse,
    ForecastResponse,
    GlobalExplanationResponse,
    HealthResponse,
    LocalExplanationResponse,
    OverviewResponse,
    ProductsResponse,
    ScenariosResponse,
    SimulationRequest,
    SimulationResponse,
    StoresResponse,
)

router = APIRouter()


def _repository(request: Request) -> ResearchRepository:
    repo = getattr(request.app.state, "research_repository", None)
    if repo is None:
        raise APIError(
            503,
            "SERVICE_UNAVAILABLE",
            "Dịch vụ nghiên cứu chưa sẵn sàng",
        )
    return repo


def _metadata(repo: ResearchRepository) -> dict[str, Any]:
    manifest = repo.manifest
    return {
        "data_mode": "historical_replay",
        "research_release": manifest["research_release"],
        "origin": int(manifest["origin"]),
        "horizon": int(manifest["horizon"]),
        "start_date": str(manifest["start_date"]),
        "end_date": str(manifest["end_date"]),
    }


def _require_store(repo: ResearchRepository, store_id: str) -> None:
    if not repo.has_store(store_id):
        raise APIError(404, "STORE_NOT_FOUND", "Không tìm thấy cửa hàng")


def _require_product(
    repo: ResearchRepository,
    store_id: str,
    item_id: str,
) -> None:
    if not repo.has_product(store_id, item_id):
        raise APIError(404, "SKU_NOT_FOUND", "Không tìm thấy SKU tại cửa hàng")


def _nonblank(value: str, field: str) -> None:
    if not value or not value.strip():
        raise APIError(422, "VALIDATION_ERROR", f"{field} không được để trống")


def _strict_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise APIError(422, "VALIDATION_ERROR", "Ngày phải có định dạng YYYY-MM-DD") from exc
    if parsed.isoformat() != value:
        raise APIError(422, "VALIDATION_ERROR", "Ngày phải có định dạng YYYY-MM-DD")
    return parsed


def _repository_error(exc: ResearchDataError) -> APIError:
    # Invalid or missing frozen research assets make the service unavailable;
    # never silently substitute mock data.
    return APIError(503, "SERVICE_UNAVAILABLE", "Tài nguyên nghiên cứu chưa sẵn sàng")


@router.get("/health", response_model=HealthResponse)
def health(request: Request):
    repo = _repository(request)
    return {
        "status": "ok",
        "data_mode": "historical_replay",
        "contract_version": "1.1.0",
    }


@router.get("/overview", response_model=OverviewResponse)
def overview(request: Request):
    repo = _repository(request)
    try:
        comparison = repo.get_comparison()
        if comparison is None:
            raise APIError(404, "DATA_UNAVAILABLE", "Chưa có kết quả so sánh tổng thể")
        return {
            **_metadata(repo),
            "dataset": "Walmart M5",
            "series_count": int(len(repo.catalog)),
            "store_count": int(repo.catalog["store_id"].nunique()),
            "product_count": int(repo.catalog["item_id"].nunique()),
            # The overview KPI is sourced from the all-scope comparison artifact.
            "metrics": comparison["metrics"],
        }
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/stores", response_model=StoresResponse)
def stores(request: Request):
    repo = _repository(request)
    try:
        return {
            **_metadata(repo),
            "stores": [{"store_id": store_id} for store_id in repo.get_stores()],
        }
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/products", response_model=ProductsResponse)
def products(
    request: Request,
    store_id: str = Query(..., min_length=1),
):
    _nonblank(store_id, "store_id")
    repo = _repository(request)
    try:
        _require_store(repo, store_id)
        return {
            **_metadata(repo),
            "products": repo.get_products(store_id),
        }
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/forecast", response_model=ForecastResponse)
def forecast(
    request: Request,
    store_id: str = Query(..., min_length=1),
    item_id: str = Query(..., min_length=1),
):
    _nonblank(store_id, "store_id")
    _nonblank(item_id, "item_id")
    repo = _repository(request)
    try:
        _require_store(repo, store_id)
        _require_product(repo, store_id, item_id)
        result = repo.get_forecast(store_id, item_id)
        if result is None:
            raise APIError(404, "DATA_UNAVAILABLE", "Không có dữ liệu dự báo cho SKU")
        return {**_metadata(repo), **result}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/models/comparison", response_model=ComparisonResponse)
def comparison(
    request: Request,
    store_id: str | None = Query(default=None, min_length=1),
    item_id: str | None = Query(default=None, min_length=1),
):
    if store_id is not None:
        _nonblank(store_id, "store_id")
    if item_id is not None:
        _nonblank(item_id, "item_id")
    if item_id is not None and store_id is None:
        raise APIError(422, "INVALID_SCOPE", "Không thể chỉ truyền item_id khi so sánh")

    repo = _repository(request)
    try:
        if store_id is not None:
            _require_store(repo, store_id)
        if item_id is not None and store_id is not None:
            _require_product(repo, store_id, item_id)
        result = repo.get_comparison(store_id, item_id)
        if result is None:
            raise APIError(404, "DATA_UNAVAILABLE", "Không có dữ liệu so sánh cho phạm vi yêu cầu")
        return {**_metadata(repo), **result}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/explain/global", response_model=GlobalExplanationResponse)
def explain_global(request: Request):
    repo = _repository(request)
    try:
        return {**_metadata(repo), **repo.get_global_shap()}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.get("/explain/local", response_model=LocalExplanationResponse)
def explain_local(
    request: Request,
    store_id: str = Query(..., min_length=1),
    item_id: str = Query(..., min_length=1),
    date_value: str = Query(..., alias="date", min_length=1),
):
    _nonblank(store_id, "store_id")
    _nonblank(item_id, "item_id")
    _nonblank(date_value, "date")
    parsed_date = _strict_date(date_value)
    repo = _repository(request)
    try:
        _require_store(repo, store_id)
        _require_product(repo, store_id, item_id)
        metadata = _metadata(repo)
        if not (date.fromisoformat(metadata["start_date"]) <= parsed_date <= date.fromisoformat(metadata["end_date"])):
            raise APIError(404, "DATE_NOT_SUPPORTED", "Ngày nằm ngoài khoảng Historical Replay")
        result = repo.get_local_explanation(store_id, item_id, date_value)
        if result is None:
            raise APIError(404, "EXPLANATION_UNAVAILABLE", "Không có giải thích SHAP cho khóa yêu cầu")
        return {**metadata, **result}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc
    except ValueError as exc:
        raise APIError(422, "VALIDATION_ERROR", "Ngày không hợp lệ") from exc


@router.get("/inventory/scenarios", response_model=ScenariosResponse)
def inventory_scenarios(request: Request):
    repo = _repository(request)
    try:
        return {**_metadata(repo), **repo.get_inventory_scenarios()}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc


@router.post("/inventory/simulate", response_model=SimulationResponse)
def inventory_simulate(
    request: Request,
    payload: SimulationRequest = Body(...),
):
    _nonblank(payload.store_id, "store_id")
    _nonblank(payload.item_id, "item_id")
    _nonblank(payload.scenario_id, "scenario_id")
    repo = _repository(request)
    try:
        _require_store(repo, payload.store_id)
        _require_product(repo, payload.store_id, payload.item_id)
        valid_ids = {item["scenario_id"] for item in repo.get_inventory_scenarios()["scenarios"]}
        if payload.scenario_id not in valid_ids:
            raise APIError(422, "VALIDATION_ERROR", "scenario_id không thuộc danh sách kịch bản cố định")
        result = repo.simulate_inventory(
            payload.store_id,
            payload.item_id,
            payload.scenario_id,
        )
        if result is None:
            raise APIError(404, "DATA_UNAVAILABLE", "Không có dữ liệu mô phỏng cho SKU")
        return {**_metadata(repo), **result}
    except ResearchDataError as exc:
        raise _repository_error(exc) from exc
