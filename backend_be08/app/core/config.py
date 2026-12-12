from __future__ import annotations

import os


CONTRACT_VERSION = "1.1.0"
API_PREFIX = "/api/v1"
DEFAULT_RELEASE = "vietretail_research_v1_20261202"

# Keep this allow-list aligned with docs/API_CONTRACT.md.
DEFAULT_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)


def cors_origins() -> list[str]:
    configured = os.getenv("BE08_CORS_ORIGINS", "")
    if not configured.strip():
        return list(DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in configured.split(",") if origin.strip()]
