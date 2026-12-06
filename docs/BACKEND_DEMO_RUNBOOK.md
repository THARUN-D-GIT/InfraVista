# InfraVista Backend Demo Runbook

## 1. Purpose

This runbook provides the steps to start, verify, and demonstrate the InfraVista backend API.

The current demo covers two pilot study areas in Bengaluru:
- HSR Layout (`hsr`)
- Whitefield (`whitefield`)

InfraVista is a screening and planning-readiness prototype. It is not a validated infrastructure demand forecast, investment ranking, site feasibility assessment, or construction recommendation system.

## 2. Start the Backend API

From the repository root:

Activate the virtual environment:

    source .venv/bin/activate

Start the FastAPI server:

    uvicorn infravista.api.main:app --app-dir src --reload --host 127.0.0.1 --port 8000

Keep this terminal open while running the demo.

API base URL:

    http://127.0.0.1:8000

Interactive API documentation:

    http://127.0.0.1:8000/docs

## 3. Verify API Health

Open a second Ubuntu terminal.

Activate the virtual environment if needed:

    cd ~/InfraVista
    source .venv/bin/activate

Run:

    curl -i http://127.0.0.1:8000/health

Expected result:
- HTTP 200
- Status: healthy
- Service: infravista-api

## 4. Demonstrate Study Areas

Request:

    curl -s http://127.0.0.1:8000/study-areas

Expected pilot areas:
- HSR Layout (`hsr`)
- Whitefield (`whitefield`)

Each area currently has 6 catalog layers.

Important:
- HSR Layout: 6,106 source features.
- Whitefield: 3,713 source features.
- Combined: 12 layers and 9,819 source features.

These are catalog feature counts, not verified real-world infrastructure inventories.

## 5. Demonstrate Indicator Catalog

Request:

    curl -s http://127.0.0.1:8000/indicators

The published catalog contains 20 indicator IDs.

The response includes:
- Run ID
- Method version
- Indicator IDs
- Validation status
- Rights status
- Processing CRS
- Warnings

Use the API response as the source of available indicator IDs.

## 6. Demonstrate Indicator Features

HSR Layout grid dataset:

    curl -s "http://127.0.0.1:8000/indicators/hsr?dataset=grid&offset=0&limit=5"

Whitefield grid dataset:

    curl -s "http://127.0.0.1:8000/indicators/whitefield?dataset=grid&offset=0&limit=5"

Example individual indicator:

    curl -s "http://127.0.0.1:8000/indicators/hsr/facility_count_school?dataset=grid&offset=0&limit=5"

Supported datasets:
- `grid`
- `window`

Pagination parameters:
- `offset`: zero or greater
- `limit`: 1 to 500

Continue requesting pages while `has_more` is true.

Published grid record counts:
- HSR Layout: 1,818
- Whitefield: 1,800

A zero mapped value does not confirm real-world absence.

## 7. Demonstrate Planning Reports

Demand readiness report:

    curl -s http://127.0.0.1:8000/reports/demand-readiness

Planning recommendations report:

    curl -s http://127.0.0.1:8000/reports/planning-recommendations

Both endpoints have been verified to return HTTP 200.

The reports provide planning-readiness, evidence-gap, and methodological information.

They do not produce validated demand estimates, infrastructure shortage scores, investment priorities, or approved construction recommendations.

## 8. API Error Handling

| HTTP status | Meaning |
|---|---|
| 400 | Invalid dataset parameter |
| 404 | Unknown study area or indicator |
| 422 | Invalid query parameter value |
| 503 | Published archive or report unavailable or invalid |

The frontend should handle non-2xx responses and display useful error messages.

## 9. Data Quality and Governance Limitations

Always communicate these limitations during the demo:

- Independent P6 validation is pending.
- OSM data completeness is unverified.
- OSM/ODbL data usage rights require review; current status is team-use only pending review.
- Processing CRS EPSG:32643 is proposed, not approved.
- Coverage fraction describes geometry coverage, not source-data completeness.
- Small-denominator cells should not be ranked.
- Facility point/polygon deduplication is not a fully verified inventory.
- Study-area bounding boxes are not authoritative boundaries.
- Zero mapped values do not establish that infrastructure is absent.

Do not describe the data as independently validated or cleared for external publication.

## 10. Troubleshooting

### API connection refused

Check that the FastAPI server is running in the first terminal.

### Module not found

From the repository root, activate `.venv` and start the API with `--app-dir src`.

### HTTP 404

Check that the area ID and indicator ID are valid.

### HTTP 422

Check query parameters. The supported limit is 1–500 and offset must be zero or greater.

### HTTP 503

Check that the published indicator archive or report files are available and valid.

## 11. Backend Test Verification

The last recorded full test run:

    PYTHONPATH=src pytest -q

Result:

    174 passed, 1 warning, 7 subtests passed

The warning was a Starlette deprecation warning involving the test client and HTTPX. It did not cause the tests to fail.

This is the recorded QA result, not a guarantee that tests have been rerun after every subsequent change.

## 12. Demo Scope

The current InfraVista demo uses two pilot study areas:
- HSR Layout
- Whitefield

The platform is designed for future expansion to broader Bengaluru coverage.

The backend currently serves published JSON, GeoJSON, ZIP archives, and manifests. It does not currently use PostgreSQL or PostGIS.

## 13. Demo Completion Checklist

- [ ] API starts successfully.
- [ ] Health endpoint returns HTTP 200.
- [ ] Both pilot study areas are returned.
- [ ] Indicator catalog returns 20 IDs.
- [ ] Grid and window datasets are available.
- [ ] Pagination works.
- [ ] Demand readiness report returns successfully.
- [ ] Planning recommendations report returns successfully.
- [ ] Data quality and governance limitations are communicated.
