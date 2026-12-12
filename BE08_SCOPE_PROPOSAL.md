# BE.08 — Frontend Integration MVP — scope proposal
09/12/2026 | ACTIVE — SCOPE REVIEW

Goal: connect the frontend to the locked API Contract 1.1.0 with minimal changes and complete Backend MVP handover. No runtime expansion or contract drift.

## Contract inventory (extracted from locked OpenAPI)
| Method | Route |
|---|---|
| GET | `/api/v1/health` |
| GET | `/api/v1/overview` |
| GET | `/api/v1/stores` |
| GET | `/api/v1/products` |
| GET | `/api/v1/forecast` |
| GET | `/api/v1/models/comparison` |
| GET | `/api/v1/explain/global` |
| GET | `/api/v1/explain/local` |
| GET | `/api/v1/inventory/scenarios` |
| POST | `/api/v1/inventory/simulate` |

## Proposed execution sequence
1. Inspect current frontend source, configuration, existing mock mappings and contract; identify missing integration work. No numeric reads or runtime.
2. Design one integration package: API client, base URL, loading/error/readiness states, DTO mapping, historical replay labels and mock/actual separation. Use synthetic examples only until authorized. Preserve research and simulation semantics; inventory/simulate route must retain accepted behavior, no new simulation without approval.
3. Review lifecycle gap: BE.07 is a bounded 25-case runner that shuts down. Do not assume it is an interactive persistent server. Determine minimal authorized launch/session lifecycle for UI and CORS origin from actual source and contract. Any necessary new runtime capability requires explicit owner approval.
4. One focused integration verification on approved fixture/session, then review evidence and owner acceptance. No production deployment, authentication redesign, new model or optimization.

## Acceptance proposal
All required UI flows map to existing contract, correct request/response fields, readiness and error handling, no fake actual values, loopback boundary and approved CORS, no regression to locked BE.07, documented launch/shutdown and evidence. Specific frontend flows and test counts to be fixed after source inventory, not guessed.

## Blocker
Current frontend source/package not available in this closure input set. Need latest frontend source or existing UI handover; no need for numeric datasets. No code, installation, preflight or actual execution authorized by this proposal.
