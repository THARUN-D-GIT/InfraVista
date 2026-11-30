# InfraVista — Person 6 Independent Validation Report

Generated (UTC): 2026-11-30T10:22:40.821823+00:00

## Overall status: REVIEW_REQUIRED

- Total checks: 20
- Failures: 0
- Warnings: 4
- Not assessed: 4

## Validation results

| Check | Status | Evidence |
|---|---|---|
| P3 run identity | PASS | Observed run_id: 20261106T191045Z_indicators |
| P3 checksum: indicators_grid.geojson | PASS | SHA256 match: True |
| P3 checksum: indicators_window.geojson | PASS | SHA256 match: True |
| P3 grid feature count | PASS | Observed 3618; expected 3618. |
| P3 approval state | WARNING | Manifest validation status: not validated (P6 independent review pending) |
| P3 data rights | WARNING | Rights status: review_required (inherits OSM/ODbL status from P2); team use only |
| P4 feature matrix row count | PASS | Feature rows: 201; metadata rows: 201; expected 201. |
| P4 model feature dimensions | PASS | Actual model features: 11; summary feature count: 11; identifier columns excluded: ['area_id', 'grid_id']. |
| P4 feature/metadata key consistency | PASS | Unique feature IDs: 201; unique metadata IDs: 201; exact match: True. |
| P4 numeric feature integrity | PASS | All 11 selected features contain finite numeric values: True. Invalid entries: []. |
| P4 K=3 assignments | PASS | Rows: 201; unique IDs: 201; clusters: ['0', '1', '2']. |
| P4 spatial geometry integrity | PASS | Rows: 201; CRS: EPSG:4326; invalid geometries: 0. |
| P4 approval guardrail | PASS | P1 approval confirmed: False. |
| P4 P3 validation guardrail | WARNING | P3 validation state: not validated (p6 independent review pending). |
| P4 data rights guardrail | WARNING | P3 rights state: review_required (inherits osm/odbl status from p2); team use only. |
| P4 real-world recommendation guardrail | PASS | Real-world recommendations: 0. |
| Authoritative drainage network completeness | NOT_ASSESSED | No suitable authoritative constraint dataset was verified in the inspected project inventory. |
| Terrain/elevation and slope constraints | NOT_ASSESSED | No suitable authoritative constraint dataset was verified in the inspected project inventory. |
| Flood history and flood hazard | NOT_ASSESSED | No suitable authoritative constraint dataset was verified in the inspected project inventory. |
| Environmental/protected-area constraints | NOT_ASSESSED | No suitable authoritative constraint dataset was verified in the inspected project inventory. |

## Limitations

- This report does not approve candidate infrastructure sites.
- OSM completeness remains unverified.
- Processing CRS approval remains pending.
- ODbL/data-rights review remains required.
- No authoritative terrain, flood, drainage or environmental constraint layers were verified.
- Geometric overlap checks are not legal, engineering or environmental clearance.

## Interpretation

This report checks the integrity and consistency of available project artifacts. It is not a site suitability assessment, construction approval, environmental clearance or infrastructure recommendation.
