from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ReplayMetadata(ContractModel):
    data_mode: Literal["historical_replay"] = "historical_replay"
    research_release: str
    origin: int
    horizon: int
    start_date: str
    end_date: str


class HealthResponse(ContractModel):
    status: Literal["ok"]
    data_mode: Literal["historical_replay"]
    contract_version: str


class Metric(ContractModel):
    model: Literal["Mean28", "LightGBM_B_Price"]
    mae: float
    rmse: float
    wape_pct: float | None
    bias: float


class OverviewResponse(ReplayMetadata):
    dataset: Literal["Walmart M5"]
    series_count: int
    store_count: int
    product_count: int
    metrics: list[Metric]


class StoreItem(ContractModel):
    store_id: str


class StoresResponse(ReplayMetadata):
    stores: list[StoreItem]


class ProductItem(ContractModel):
    item_id: str
    store_id: str
    cat_id: str
    dept_id: str


class ProductsResponse(ReplayMetadata):
    products: list[ProductItem]


class ForecastPoint(ContractModel):
    date: str
    day_number: int
    actual_sales: float | None
    mean28: float
    lightgbm: float


class ForecastResponse(ReplayMetadata):
    store_id: str
    item_id: str
    points: list[ForecastPoint] = Field(min_length=28, max_length=28)


class ComparisonResponse(ReplayMetadata):
    scope: Literal["all", "store", "sku"]
    store_id: str | None
    item_id: str | None
    metrics: list[Metric] = Field(min_length=2, max_length=2)


class GlobalFeature(ContractModel):
    feature: str
    mean_abs_shap: float
    mean_signed_shap: float


class GlobalExplanationResponse(ReplayMetadata):
    model: Literal["LightGBM_B_Price"]
    scope: Literal["all"]
    sample_size: int
    features: list[GlobalFeature] = Field(min_length=22, max_length=22)


class LocalContribution(ContractModel):
    feature: str
    input_value: float | int | str | None
    shap_value: float


class LocalExplanationResponse(ReplayMetadata):
    store_id: str
    item_id: str
    date: str
    model: Literal["LightGBM_B_Price"]
    base_value: float
    raw_prediction: float
    prediction: float
    contributions: list[LocalContribution] = Field(min_length=22, max_length=22)


class Scenario(ContractModel):
    scenario_id: str
    lead_time: int
    safety_days: int
    holding_cost: float
    shortage_cost: float


class ScenariosResponse(ReplayMetadata):
    scenarios: list[Scenario] = Field(min_length=7, max_length=7)


class SimulationRequest(ContractModel):
    store_id: str = Field(min_length=1)
    item_id: str = Field(min_length=1)
    scenario_id: str = "Base"


class SimulationParameters(ContractModel):
    scenario_id: str
    lead_time: int
    safety_days: int
    holding_cost: float
    shortage_cost: float


class SimulationResult(ContractModel):
    model: Literal["Mean28", "LightGBM_B_Price"]
    initial_inventory: int
    order_qty: int
    demand_proxy: float
    fulfilled: float
    unmet: float
    end_stock: float
    stockout_days: int
    fill_rate_pct: float | None
    holding_cost_total: float
    shortage_cost_total: float
    total_cost: float


class SimulationResponse(ReplayMetadata):
    store_id: str
    item_id: str
    parameters: SimulationParameters
    cost_unit: Literal["assumed_cost_unit"]
    policy: Literal["single_order"]
    results: list[SimulationResult] = Field(min_length=2, max_length=2)
