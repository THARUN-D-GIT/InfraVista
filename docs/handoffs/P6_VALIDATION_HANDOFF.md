

# InfraVista — Person 6 Validation, Side-effect Analysis & QA Handoff



**Role:** Person 6 — Validation, Side-effect Analysis & QA Engineer

**Date:** 30 November 2026

**Status:** Independent validation in progress — review required

**Repository:** THARUN-D-GIT/InfraVista



---



## 1. Purpose



This handoff records independent validation work performed on available P3 spatial indicators and P4 infrastructure-screening and clustering outputs.



The purpose is to identify data-integrity problems, spatial overlay risks, missing evidence, software defects and limitations before downstream integration or real-world interpretation.



This work does not certify site suitability, construction feasibility, environmental safety or infrastructure need.



## 2. Work completed



### 2.1 P3 artifact integrity



Inspected the latest P3 package:



`handoff_data/P3_20261106T191045Z_indicators.zip`



Verified:



- Run ID matches `20261106T191045Z_indicators`.

- Grid GeoJSON SHA256 matches the recorded expected checksum.

- Window GeoJSON SHA256 matches the recorded expected checksum.

- Grid contains 3,618 features.

- P3 validation remains pending independent review.

- Data-rights review remains required.



### 2.2 Independent P2 source-side cross-check



Executed:



`python tools/reference_check.py handoff_data/20261104T092142Z_publish.zip`



The standard-library checker independently calculated approximate road lengths and source feature counts for HSR and Whitefield.



Selected observations:



| Indicator | HSR | Whitefield |

|---|---:|---:|

| Motorised road length (km, approximate) | 425.10 | 241.39 |

| Service/track road length (km, approximate) | 64.42 | 89.71 |

| Pedestrian/cycle road length (km, approximate) | 58.73 | 33.94 |

| Raw hospital point + polygon count | 46 | 11 |

| Raw clinic point + polygon count | 27 | 17 |

| Raw school point + polygon count | 75 | 31 |

| Water polygons | 38 | 21 |



Whitefield contains two road features in the `other_unmapped_class` group; HSR contains none.



**Limitation:** These are independent source-side calculations, not a completed row-by-row reconciliation against P3 outputs. Road lengths are approximate. Raw facility counts do not establish deduplicated facility counts. Waterway counts do not establish waterway density or drainage completeness.



### 2.3 P4 feature matrix validation



Inspected P4 feature preparation code, summary metadata, raw feature matrix and metadata CSV.



Verified:



- 201 grid cells.

- 11 selected model features.

- `grid_id` and `area_id` are identifiers, not model features.

- Feature and metadata grid IDs match.

- No missing values in the inspected matrix.

- No non-finite values in the selected numeric features.

- No imputation was reported in the feature preparation summary.



### 2.4 P4 clustering and spatial outputs



Verified:



- K=3 assignment output contains 201 records.

- 201 unique grid IDs.

- Three cluster labels: 0, 1 and 2.

- Spatial cluster output contains 201 geometries.

- Output CRS is EPSG:4326.

- No invalid geometries were detected in the inspected spatial output.



Cluster labels represent similarity groupings. They are not rankings, shortage classifications, infrastructure recommendations or evidence of adequacy.



### 2.5 Governance and approval checks



Verified from the P4 consolidated handoff:



- P1 approval is not confirmed.

- Real-world recommendations produced: 0.

- P3 independent validation remains pending.

- ODbL/data-rights review remains required.



Real-world recommendations must remain disabled until the required approvals and evidence reviews are completed.



## 3. Constraint overlay module



Implemented:



`src/infravista/validation/constraint_overlay.py`



The module compares candidate geometries with supplied constraint layers.



It supports:



- Candidate-to-constraint geometry intersection checks.

- CRS validation.

- Reprojection of constraint layers to candidate CRS.

- Missing-layer detection.

- Empty-layer detection.

- Invalid candidate geometry detection.

- Invalid constraint geometry detection.

- Partial invalid-layer handling.

- Boundary-touching intersection detection.



### Status interpretation



| Status | Meaning |

|---|---|

| POTENTIAL_OVERLAP_REQUIRES_REVIEW | Intersection detected; requires independent review |

| NO_OVERLAP_DETECTED_WITH_AVAILABLE_LAYER | No intersection in the valid supplied geometries only |

| NOT_ASSESSED_MISSING_LAYER | Constraint dataset not supplied |

| NOT_ASSESSED_MISSING_OR_INVALID_CRS | Constraint CRS unavailable |

| NOT_ASSESSED_INVALID_CANDIDATE_GEOMETRY | Candidate geometry unusable |

| NOT_ASSESSED_NO_USABLE_LAYER_GEOMETRIES | No usable constraint geometry |

| NOT_ASSESSED_PARTIAL_INVALID_LAYER_GEOMETRIES | Some constraint geometries excluded; clear result cannot be established |



A geometric intersection is not proof of legal restriction, environmental harm or engineering infeasibility.



A no-overlap result is not clearance or proof of site safety.



## 4. Automated tests



Test file:



`tests/unit/validation/test_constraint_overlay.py`



The 12 tests cover:



1\. Potential overlap detection.

2\. No overlap against an available layer.

3\. Missing constraint layer.

4\. Empty constraint layer.

5\. Invalid candidate geometry.

6\. CRS reprojection.

7\. Missing constraint CRS.

8\. Invalid constraint geometry.

9\. Partially invalid constraint layer.

10\. Valid overlap alongside invalid features.

11\. Boundary-touching geometries.

12\. Candidate geometry without CRS.



Latest test execution:



- P6 validation tests: 12 passed.

- Complete project suite: 160 passed.

- Existing subtests: 7 passed.

- No test failures.



## 5. Unassessed risks and limitations



The inspected project inventory did not verify suitable authoritative datasets for:



- Drainage network completeness.

- Terrain, elevation and slope.

- Flood history and flood hazard.

- Environmental and protected-area constraints.



Additional limitations:



- OSM completeness is unverified.

- An absent OSM feature or tag does not establish real-world absence.

- Storm drains may be unmapped.

- Road-node data must not automatically be treated as a verified intersection inventory.

- Processing CRS approval remains pending.

- ODbL/data-rights review remains required.

- The available reference checker does not by itself complete numerical P2-to-P3 reconciliation.

- API, frontend and end-to-end integration validation remain pending.



## 6. Candidate review annotation guidance



Any future candidate assessment should use explicit review states:



- PENDING_REVIEW

- POTENTIAL_CONFLICT

- NOT_ASSESSED

- REJECTED_AFTER_DOCUMENTED_REVIEW

- APPROVED_AFTER_AUTHORIZED_REVIEW



Approval or rejection must be based on documented evidence and authorized review. The overlay module must not independently approve or reject real-world infrastructure sites.



## 7. Recommended next actions



1\. Complete direct numerical reconciliation between P2 reference calculations and P3 output indicators.

2\. Obtain authoritative drainage, terrain, flood and environmental datasets.

3\. Confirm CRS and data-rights requirements with the responsible team members.

4\. Independently review P4 assumptions, clustering interpretation and coverage limitations.

5\. Integrate validation results into the backend and dashboard when P1/P5 integration is available.

6\. Run API, frontend and end-to-end tests after integration.

7\. Keep real-world infrastructure recommendations disabled until authorized approval.



## 8. Overall conclusion



The available P3/P4 artifacts passed the implemented integrity checks, and the new P6 spatial overlay module passed its 12 automated tests.



The complete project test suite passed 160 tests and 7 subtests.



However, important real-world constraints and governance checks remain unassessed or pending. Therefore, the overall P6 status is:



**REVIEW_REQUIRED**



This handoff is an independent software and data-quality review. It is not a site suitability certification, environmental clearance, engineering approval or construction recommendation.
