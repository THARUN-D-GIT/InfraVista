import hashlib
import json
from functools import lru_cache
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from fastapi import HTTPException


ARCHIVE_PATH = (
    Path(__file__).resolve().parents[3]
    / "handoff_data"
    / "P3_20261106T191045Z_indicators.zip"
)


@lru_cache(maxsize=1)
def load_indicator_data():
    try:
        with ZipFile(ARCHIVE_PATH) as archive:
            manifest = json.loads(archive.read("manifest.json"))

            datasets = {}

            for name, expected_hash in manifest["outputs"].items():
                content = archive.read(name)
                actual_hash = hashlib.sha256(content).hexdigest()

                if actual_hash != expected_hash:
                    raise HTTPException(
                        status_code=503,
                        detail=f"Checksum verification failed: {name}",
                    )

                datasets[name] = json.loads(content)

    except HTTPException:
        raise
    except (OSError, BadZipFile, KeyError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Published P3 indicator archive is unavailable or invalid.",
        ) from exc

    return {
        "manifest": manifest,
        "grid": datasets["indicators_grid.geojson"],
        "window": datasets["indicators_window.geojson"],
    }


def get_indicators(area_id=None, indicator_id=None, dataset="grid"):
    data = load_indicator_data()

    if dataset not in ("grid", "window"):
        raise HTTPException(status_code=400, detail="Invalid dataset.")

    geojson = data[dataset]
    features = geojson.get("features", [])

    if area_id and area_id not in ("hsr", "whitefield"):
        raise HTTPException(status_code=404, detail="Unknown study area.")

    manifest = data["manifest"]

    if indicator_id and indicator_id not in manifest["indicator_ids"]:
        raise HTTPException(status_code=404, detail="Unknown indicator.")

    filtered = []

    for feature in features:
        properties = feature.get("properties", {})

        if area_id and properties.get("area_id") != area_id:
            continue

        if indicator_id and properties.get("indicator_id") != indicator_id:
            continue

        filtered.append(feature)

    return {
        "run_id": manifest["run_id"],
        "method_version": manifest["method_version"],
        "evidence_type": manifest["evidence_type"],
        "validation_status": manifest["validation_status"],
        "rights_status": manifest["rights_status"],
        "processing_crs": manifest["processing_crs"],
        "processing_crs_status": manifest["processing_crs_status"],
        "dataset": dataset,
        "count": len(filtered),
        "features": filtered,
    }


def get_indicator_catalog():
    manifest = load_indicator_data()["manifest"]

    return {
        "run_id": manifest["run_id"],
        "method_version": manifest["method_version"],
        "indicator_ids": manifest["indicator_ids"],
        "validation_status": manifest["validation_status"],
        "rights_status": manifest["rights_status"],
        "processing_crs": manifest["processing_crs"],
        "processing_crs_status": manifest["processing_crs_status"],
        "warnings": manifest["warnings"],
    }
