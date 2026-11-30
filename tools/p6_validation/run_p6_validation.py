
"""Person 6 independent validation checks for InfraVista P3/P4.

This report validates available artifacts and software/data integrity.
It does not certify site suitability or real-world infrastructure safety.
"""

from pathlib import Path
import csv
import hashlib
import json
import math
import zipfile
from datetime import datetime, timezone

import geopandas as gpd


ROOT = Path(__file__).resolve().parents[2]

P3_ARCHIVE = ROOT / "handoff_data" / "P3_20261106T191045Z_indicators.zip"
P4_HANDOFF = ROOT / "reports" / "p4_screening" / "p4_consolidated_handoff.json"
FEATURES = ROOT / "data" / "processed" / "p4_ml" / "feature_matrix_raw.csv"
METADATA = ROOT / "data" / "processed" / "p4_ml" / "feature_matrix_metadata.csv"
ASSIGNMENTS = ROOT / "reports" / "p4_clustering" / "kmeans_cluster_assignments.csv"
SPATIAL_GRID = ROOT / "reports" / "p4_spatial" / "spatial_cluster_grid.geojson"

OUTPUT_DIR = ROOT / "reports" / "p6_validation"

EXPECTED_P3_HASHES = {
    "indicators_grid.geojson":
        "c500df2046f54ae72e94d4f1d0ca0e097cc0a2d20e7e255b292706931d6fb718",
    "indicators_window.geojson":
        "918a65b92fc9e87550ca936caed7fdaf2d4276354e31893d747e659cdbf71cb6",
}


checks = []


def record(name, status, evidence, limitation=None):
    checks.append({
        "check": name,
        "status": status,
        "evidence": evidence,
        "limitation": limitation,
    })


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def check_p3_archive():
    if not P3_ARCHIVE.exists():
        record("P3 archive", "FAIL", "Latest P3 ZIP archive is missing.")
        return

    try:
        with zipfile.ZipFile(P3_ARCHIVE) as archive:
            names = {
                Path(name).name: name
                for name in archive.namelist()
                if not name.endswith("/")
            }

            manifest = json.loads(
                archive.read(names["manifest.json"]).decode("utf-8")
            )

            run_id = manifest.get("run_id")
            record(
                "P3 run identity",
                "PASS" if run_id == "20261106T191045Z_indicators" else "FAIL",
                f"Observed run_id: {run_id}",
            )

            for filename, expected_hash in EXPECTED_P3_HASHES.items():
                if filename not in names:
                    record("P3 checksum: " + filename, "FAIL",
                           "File missing from archive.")
                    continue

                actual_hash = sha256(archive.read(names[filename]))
                passed = actual_hash == expected_hash

                record(
                    "P3 checksum: " + filename,
                    "PASS" if passed else "FAIL",
                    f"SHA256 match: {passed}",
                )

            grid = json.loads(
                archive.read(names["indicators_grid.geojson"]).decode("utf-8")
            )
            count = len(grid.get("features", []))

            record(
                "P3 grid feature count",
                "PASS" if count == 3618 else "FAIL",
                f"Observed {count}; expected 3618.",
            )

            manifest_status = manifest.get("validation_status", "")
            record(
                "P3 approval state",
                "WARNING",
                f"Manifest validation status: {manifest_status}",
                "P3 remains unvalidated until independent review and governance approval.",
            )

            record(
                "P3 data rights",
                "WARNING",
                f"Rights status: {manifest.get('rights_status')}",
                "ODbL/data-rights review remains required.",
            )

    except Exception as exc:
        record("P3 archive inspection", "FAIL", str(exc))



def check_p4_features():
    import math

    summary_path = ROOT / "data" / "processed" / "p4_ml" / "feature_matrix_summary.json"

    if not FEATURES.exists() or not METADATA.exists() or not summary_path.exists():
        record(
            "P4 feature matrix",
            "FAIL",
            "Feature matrix, metadata or summary file is missing.",
        )
        return

    try:
        features = read_csv(FEATURES)
        metadata = read_csv(METADATA)
        summary = json.loads(summary_path.read_text(encoding="utf-8"))

        expected_features = summary.get("selected_features", [])
        identifier_columns = {"grid_id", "area_id"}

        actual_features = [
            column for column in features[0].keys()
            if column not in identifier_columns
        ] if features else []

        record(
            "P4 feature matrix row count",
            "PASS" if len(features) == 201 else "FAIL",
            f"Feature rows: {len(features)}; metadata rows: {len(metadata)}; expected 201.",
        )

        dimensions_ok = (
            len(actual_features) == summary.get("feature_count")
            and set(actual_features) == set(expected_features)
        )

        record(
            "P4 model feature dimensions",
            "PASS" if dimensions_ok else "FAIL",
            f"Actual model features: {len(actual_features)}; "
            f"summary feature count: {summary.get('feature_count')}; "
            f"identifier columns excluded: {sorted(identifier_columns)}.",
        )

        feature_ids = {row.get("grid_id") for row in features}
        metadata_ids = {row.get("grid_id") for row in metadata}

        keys_ok = (
            len(feature_ids) == len(features)
            and len(metadata_ids) == len(metadata)
            and None not in feature_ids
            and None not in metadata_ids
            and feature_ids == metadata_ids
        )

        record(
            "P4 feature/metadata key consistency",
            "PASS" if keys_ok else "FAIL",
            f"Unique feature IDs: {len(feature_ids)}; "
            f"unique metadata IDs: {len(metadata_ids)}; exact match: {keys_ok}.",
        )

        finite = True
        invalid_values = []

        for row in features:
            for column in expected_features:
                try:
                    value = float(row[column])
                    if not math.isfinite(value):
                        finite = False
                        invalid_values.append(
                            f"{row.get('grid_id')}:{column}"
                        )
                except (ValueError, TypeError, KeyError):
                    finite = False
                    invalid_values.append(
                        f"{row.get('grid_id')}:{column}"
                    )

        record(
            "P4 numeric feature integrity",
            "PASS" if finite else "FAIL",
            f"All {len(expected_features)} selected features contain finite numeric values: {finite}. "
            f"Invalid entries: {invalid_values[:10]}.",
        )

    except Exception as exc:
        record("P4 feature matrix inspection", "FAIL", str(exc))



def check_p4_clusters():
    if not ASSIGNMENTS.exists():
        record("P4 cluster assignments", "FAIL", "Assignment CSV missing.")
        return

    try:
        rows = read_csv(ASSIGNMENTS)
        k3 = [row for row in rows if row.get("k") == "3"]

        ids = [row.get("grid_id") for row in k3]
        clusters = {
            row.get("cluster") for row in k3
        }

        passed = (
            len(k3) == 201
            and len(set(ids)) == 201
            and clusters == {"0", "1", "2"}
        )

        record(
            "P4 K=3 assignments",
            "PASS" if passed else "FAIL",
            f"Rows: {len(k3)}; unique IDs: {len(set(ids))}; clusters: {sorted(clusters)}.",
        )

    except Exception as exc:
        record("P4 cluster assignment inspection", "FAIL", str(exc))

    if not SPATIAL_GRID.exists():
        record("P4 spatial cluster geometry", "FAIL", "Spatial GeoJSON missing.")
        return

    try:
        grid = gpd.read_file(SPATIAL_GRID)

        valid = (
            len(grid) == 201
            and grid.crs is not None
            and grid.geometry.notna().all()
            and (~grid.geometry.is_empty).all()
            and grid.geometry.is_valid.all()
        )

        record(
            "P4 spatial geometry integrity",
            "PASS" if valid else "FAIL",
            f"Rows: {len(grid)}; CRS: {grid.crs}; "
            f"invalid geometries: {int((~grid.geometry.is_valid).sum())}.",
        )

    except Exception as exc:
        record("P4 spatial geometry inspection", "FAIL", str(exc))


def check_p4_governance():
    if not P4_HANDOFF.exists():
        record("P4 governance handoff", "FAIL", "Consolidated handoff missing.")
        return

    try:
        data = json.loads(P4_HANDOFF.read_text(encoding="utf-8"))
        metadata = data.get("metadata", {})
        summary = data.get("summary", {})

        p1_approved = metadata.get("p1_approval_confirmed") is True
        validation = str(metadata.get("p3_validation_status", "")).lower()
        rights = str(metadata.get("p3_rights_status", "")).lower()
        recommendations = summary.get("real_world_recommendations_produced")

        record(
            "P4 approval guardrail",
            "PASS" if not p1_approved else "WARNING",
            f"P1 approval confirmed: {p1_approved}.",
        )

        record(
            "P4 P3 validation guardrail",
            "WARNING" if "not validated" in validation else "REVIEW",
            f"P3 validation state: {validation}.",
        )

        record(
            "P4 data rights guardrail",
            "WARNING" if "review_required" in rights else "REVIEW",
            f"P3 rights state: {rights}.",
        )

        record(
            "P4 real-world recommendation guardrail",
            "PASS" if recommendations == 0 else "WARNING",
            f"Real-world recommendations: {recommendations}.",
        )

    except Exception as exc:
        record("P4 governance inspection", "FAIL", str(exc))


def record_unassessed_constraints():
    missing = [
        "Authoritative drainage network completeness",
        "Terrain/elevation and slope constraints",
        "Flood history and flood hazard",
        "Environmental/protected-area constraints",
    ]

    for item in missing:
        record(
            item,
            "NOT_ASSESSED",
            "No suitable authoritative constraint dataset was verified in the inspected project inventory.",
            "Absence of data is not evidence of absence of risk.",
        )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    check_p3_archive()
    check_p4_features()
    check_p4_clusters()
    check_p4_governance()
    record_unassessed_constraints()

    failures = sum(item["status"] == "FAIL" for item in checks)
    warnings = sum(item["status"] == "WARNING" for item in checks)
    unassessed = sum(item["status"] == "NOT_ASSESSED" for item in checks)

    report = {
        "report": "InfraVista Person 6 Independent Validation",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "overall_status": (
            "FAIL" if failures else
            "REVIEW_REQUIRED" if warnings or unassessed else
            "PASS"
        ),
        "summary": {
            "total_checks": len(checks),
            "failures": failures,
            "warnings": warnings,
            "not_assessed": unassessed,
        },
        "checks": checks,
        "limitations": [
            "This report does not approve candidate infrastructure sites.",
            "OSM completeness remains unverified.",
            "Processing CRS approval remains pending.",
            "ODbL/data-rights review remains required.",
            "No authoritative terrain, flood, drainage or environmental constraint layers were verified.",
            "Geometric overlap checks are not legal, engineering or environmental clearance.",
        ],
    }

    json_path = OUTPUT_DIR / "p6_independent_validation_report.json"
    md_path = OUTPUT_DIR / "p6_independent_validation_report.md"

    json_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# InfraVista — Person 6 Independent Validation Report",
        "",
        f"Generated (UTC): {report['generated_at_utc']}",
        "",
        f"## Overall status: {report['overall_status']}",
        "",
        f"- Total checks: {len(checks)}",
        f"- Failures: {failures}",
        f"- Warnings: {warnings}",
        f"- Not assessed: {unassessed}",
        "",
        "## Validation results",
        "",
        "| Check | Status | Evidence |",
        "|---|---|---|",
    ]

    for item in checks:
        evidence = item["evidence"].replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {item['check']} | {item['status']} | {evidence} |"
        )

    lines.extend([
        "",
        "## Limitations",
        "",
    ])

    lines.extend(f"- {item}" for item in report["limitations"])

    lines.extend([
        "",
        "## Interpretation",
        "",
        "This report checks the integrity and consistency of available project artifacts. "
        "It is not a site suitability assessment, construction approval, "
        "environmental clearance or infrastructure recommendation.",
        "",
    ])

    md_path.write_text("\n".join(lines), encoding="utf-8")

    print("P6 VALIDATION REPORT GENERATED")
    print("Overall status:", report["overall_status"])
    print("Total checks:", len(checks))
    print("Failures:", failures)
    print("Warnings:", warnings)
    print("Not assessed:", unassessed)
    print("JSON:", json_path)
    print("Markdown:", md_path)


if __name__ == "__main__":
    main()
