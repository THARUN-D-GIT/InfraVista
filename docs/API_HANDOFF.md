# InfraVista API Handoff

## 1. Purpose

This document describes the InfraVista FastAPI backend for frontend integration.

The current demo uses two pilot study areas in Bengaluru:
- HSR Layout (`hsr`)
- Whitefield (`whitefield`)

The API serves existing published geospatial indicator data, the study-area catalog, and P4 planning reports.

This is a screening and planning-readiness prototype. It is not a validated infrastructure demand forecast, investment ranking, site feasibility assessment, or construction recommendation system.

## 2. Starting the API

From the repository root, activate the virtual environment:

    source .venv/bin/activate

Start the API:

    uvicorn infravista.api.main:app --app-dir src --reload --host 127.0.0.1 --port 8000

Base URL: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

### Frontend Development Configuration

Recommended frontend setup: React with Vite.

- Frontend development URL: `http://localhost:5173`
- Alternative local URL: `http://127.0.0.1:5173`
- Backend API base URL: `http://127.0.0.1:8000`

The backend CORS configuration allows requests from both frontend development origins above.

Configure the frontend API base URL as:

    http://127.0.0.1:8000

Use the configured API base URL for all backend requests. Do not hardcode different API URLs across frontend components.

## 3. Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API health |
| GET | `/study-areas` | Study-area and layer catalog |
| GET | `/indicators` | Indicator catalog |
| GET | `/indicators/{area_id}` | Indicators for an area |
| GET | `/indicators/{area_id}/{indicator_id}` | One indicator for an area |
| GET | `/reports/demand-readiness` | Demand readiness report |
| GET | `/reports/planning-recommendations` | Planning recommendations |

## 4. Study Areas API

Request:

    GET /study-areas

Returns:
- `catalog_run_id`
- `created_at`
- `study_areas`
- `notice`

Each study area contains:
- `zone_id`
- `layer_count`
- `total_features`
- `layers`

Each layer contains:
- `layer_id`
- `title`
- `feature_count`
- `geometry_type`
- `bbox_4326`
- `crs`
- `processing_crs`
- `processing_crs_status`
- `rights_status`
- `quality_flags`

The pilot catalog contains 6 layers for HSR Layout and 6 for Whitefield.

Important: bounding boxes are not authoritative study-area boundaries.

## 5. Indicator Catalog API

Request:

    GET /indicators

Returns:
- `run_id`
- `method_version`
- `indicator_ids`
- `validation_status`
- `rights_status`
- `processing_crs`
- `processing_crs_status`
- `warnings`

The current published catalog contains 20 indicator IDs.

Use the returned `indicator_ids` rather than hardcoding a separate list in the frontend.

## 6. Indicator Feature APIs

All indicators for an area:

    GET /indicators/hsr

One indicator for an area:

    GET /indicators/hsr/facility_count_school

Supported area IDs:
- `hsr`
- `whitefield`

Supported query parameters:

| Parameter | Default | Allowed values |
|---|---|---|
| `dataset` | `grid` | `grid`, `window` |
| `offset` | `0` | 0 or greater |
| `limit` | `100` | 1 to 500 |

Example:

    GET /indicators/hsr?dataset=grid&offset=0&limit=100

Response metadata:
- `run_id`
- `method_version`
- `evidence_type`
- `validation_status`
- `rights_status`
- `processing_crs`
- `processing_crs_status`
- `dataset`
- `count`
- `offset`
- `limit`
- `returned`
- `has_more`
- `features`

Each GeoJSON feature contains geometry and properties such as:
- `feature_id`
- `area_id`
- `indicator_id`
- `value`
- `units`
- `denominator`
- `coverage_fraction`
- `evidence_type`
- `quality_flags`
- `source_ids`
- `acquired_at`
- `method_version`
- `run_id`

Continue requesting pages while `has_more` is true.

The current grid dataset contains 1,818 records for HSR Layout and 1,800 for Whitefield. These are published grid records, not verified real-world infrastructure inventories.

## 7. Demand Readiness Report

Request:

    GET /reports/demand-readiness

Response sections:

- `metadata`
- `summary`
- `assessments`
- `assumptions_register`

The summary includes:
- `area_count`
- `sector_assessment_count`
- `demand_estimates_produced`
- `real_world_recommendations_produced`

Each assessment includes readiness, available and missing indicators, quality flags, data requirements, provenance, and review reasons.

The current report contains 8 sector assessments across 2 pilot areas. It does not produce validated demand estimates or real-world recommendations.

## 8. Planning Recommendations Report

Request:

    GET /reports/planning-recommendations

Response sections:

- `report_metadata`
- `methodology`
- `study_areas`

The methodology reports whether evidence-based recommendations are used, shortage scores calculated, investment priorities assigned, and source validation required.

The current methodology does not calculate infrastructure shortage scores or assign investment priorities.

Display these reports as planning-readiness and evidence-gap information, not approved investment or construction advice.

## 9. Error Handling

| HTTP status | Meaning |
|---|---|
| 400 | Invalid dataset parameter |
| 404 | Unknown study area or indicator |
| 422 | Invalid query parameter value (for example, limit outside 1–500 or negative offset) |
| 503 | Published archive or report unavailable or invalid |

Frontend clients should handle non-2xx responses and show a useful error message.

## 10. Data Quality and Governance

Important limitations:
- Independent P6 validation is pending.
- OSM data completeness is unverified.
- Data usage rights require review; current status is team-use only pending review.
- Processing CRS `EPSG:32643` is proposed, not approved.
- A zero mapped value does not confirm real-world absence.
- Coverage fraction describes geometry coverage, not data completeness.
- Small-denominator cells should not be ranked.
- Facility point/polygon deduplication is not a fully verified inventory.
- Study-area bounding boxes are not authoritative boundaries.

Do not describe the data as independently validated or cleared for external publication.

## 11. Frontend Integration Sequence

1. Call `/health`.
2. Call `/study-areas` to populate the pilot-area selector.
3. Call `/indicators` to retrieve available indicator IDs.
4. Call `/indicators/{area_id}` when an area is selected.
5. Call `/indicators/{area_id}/{indicator_id}` for a selected indicator.
6. Use pagination through `offset` and `limit`.
7. Load report endpoints when their respective views are opened.

Keep the API base URL configurable in the frontend.

## 12. Project Scope

The current demo covers two pilot areas: HSR Layout and Whitefield.

It does not represent complete Bengaluru-wide coverage.

The backend serves published JSON, GeoJSON, ZIP archives, and manifests. It does not currently use PostgreSQL or PostGIS.
