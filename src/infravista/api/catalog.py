import json
from pathlib import Path

from fastapi import HTTPException


CATALOG_PATH = (
    Path(__file__).resolve().parents[3]
    / "manifests"
    / "catalog"
    / "20261104T092142Z_publish_layer_catalog.json"
)


def get_study_areas():
    try:
        with CATALOG_PATH.open(encoding="utf-8") as file:
            catalog = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Published layer catalog is unavailable or invalid.",
        ) from exc

    zones = {}

    for layer in catalog.get("layers", []):
        zone_id = layer.get("zone_id")
        if not zone_id:
            continue

        zone = zones.setdefault(
            zone_id,
            {
                "zone_id": zone_id,
                "layer_count": 0,
                "total_features": 0,
                "layers": [],
            },
        )

        zone["layer_count"] += 1
        zone["total_features"] += layer.get("feature_count", 0)

        zone["layers"].append(
            {
                "layer_id": layer.get("layer_id"),
                "title": layer.get("title"),
                "feature_count": layer.get("feature_count"),
                "geometry_type": layer.get("geometry_type"),
                "bbox_4326": layer.get("bbox_4326"),
                "crs": layer.get("crs"),
                "processing_crs": layer.get("processing_crs"),
                "processing_crs_status": layer.get("processing_crs_status"),
                "rights_status": layer.get("rights_status"),
                "quality_flags": layer.get("quality_flags", []),
            }
        )

    return {
        "catalog_run_id": catalog.get("run_id"),
        "created_at": catalog.get("created_at"),
        "study_areas": sorted(
            zones.values(),
            key=lambda item: item["zone_id"],
        ),
        "notice": (
            "Layer extents are bounding boxes, not authoritative "
            "study-area boundaries. Data completeness and usage rights "
            "require review."
        ),
    }
