import json
from functools import lru_cache
from pathlib import Path

from fastapi import HTTPException


REPORT_DIR = (
    Path(__file__).resolve().parents[3]
    / "reports"
    / "p4_screening"
)

DEMAND_REPORT = REPORT_DIR / "demand_readiness.json"
PLANNING_REPORT = (
    REPORT_DIR / "infrastructure_planning_recommendations.json"
)


@lru_cache(maxsize=2)
def _load_report(path_string):
    path = Path(path_string)

    try:
        with path.open(encoding="utf-8") as file:
            report = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=503,
            detail="The requested report is unavailable or invalid.",
        ) from exc

    if not isinstance(report, dict):
        raise HTTPException(
            status_code=503,
            detail="The requested report has an invalid structure.",
        )

    return report


def get_demand_readiness():
    report = _load_report(str(DEMAND_REPORT))

    required = {"metadata", "summary", "assessments",
                "assumptions_register"}

    if not required.issubset(report):
        raise HTTPException(
            status_code=503,
            detail="Demand readiness report is missing required sections.",
        )

    return report


def get_planning_recommendations():
    report = _load_report(str(PLANNING_REPORT))

    required = {"report_metadata", "methodology", "study_areas"}

    if not required.issubset(report):
        raise HTTPException(
            status_code=503,
            detail="Planning report is missing required sections.",
        )

    return report
