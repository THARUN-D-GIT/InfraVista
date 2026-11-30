
import geopandas as gpd
import pytest
from shapely.geometry import Polygon, box

from infravista.validation.constraint_overlay import (
    POTENTIAL_OVERLAP,
    NO_OVERLAP,
    MISSING_LAYER,
    INVALID_CRS,
    INVALID_CANDIDATE,
    UNUSABLE_LAYER,
    PARTIAL_LAYER,
    assess_constraint_overlays,
)


def make_candidates(geometry):
    return gpd.GeoDataFrame(
        {"candidate_id": ["SITE_001"]},
        geometry=[geometry],
        crs="EPSG:32643",
    )


def make_layer(geometry, crs="EPSG:32643"):
    return gpd.GeoDataFrame(
        {"constraint_id": ["ZONE_001"]},
        geometry=[geometry],
        crs=crs,
    )


def test_detects_potential_overlap():
    candidates = make_candidates(box(0, 0, 10, 10))
    constraints = {"water_body": make_layer(box(5, 5, 15, 15))}

    results = assess_constraint_overlays(
        candidates, constraints, "candidate_id"
    )

    assert results[0]["status"] == POTENTIAL_OVERLAP
    assert results[0]["overlap_count"] == 1


def test_reports_no_overlap_in_available_layer():
    candidates = make_candidates(box(0, 0, 10, 10))
    constraints = {"protected_area": make_layer(box(20, 20, 30, 30))}

    results = assess_constraint_overlays(candidates, constraints)

    assert results[0]["status"] == NO_OVERLAP
    assert results[0]["overlap_count"] == 0


def test_missing_layer_is_not_treated_as_no_conflict():
    candidates = make_candidates(box(0, 0, 10, 10))

    results = assess_constraint_overlays(
        candidates, {"drainage": None}
    )

    assert results[0]["status"] == MISSING_LAYER


def test_empty_constraint_layer_is_not_treated_as_clear():
    candidates = make_candidates(box(0, 0, 10, 10))
    empty_layer = gpd.GeoDataFrame(geometry=[], crs="EPSG:32643")

    results = assess_constraint_overlays(
        candidates, {"terrain": empty_layer}
    )

    assert results[0]["status"] == UNUSABLE_LAYER


def test_invalid_candidate_geometry_is_rejected():
    invalid_polygon = Polygon([
        (0, 0), (2, 2), (0, 2), (2, 0), (0, 0)
    ])

    candidates = make_candidates(invalid_polygon)
    constraints = {"water_body": make_layer(box(0, 0, 5, 5))}

    results = assess_constraint_overlays(candidates, constraints)

    assert results[0]["status"] == INVALID_CANDIDATE


def test_reprojects_constraint_layer_before_comparison():
    candidates = gpd.GeoDataFrame(
        {"candidate_id": ["SITE_002"]},
        geometry=[box(8600000, 1400000, 8600100, 1400100)],
        crs="EPSG:3857",
    )

    layer = make_layer(
        box(77.0, 12.0, 78.0, 13.0),
        crs="EPSG:4326",
    )

    results = assess_constraint_overlays(
        candidates, {"test_zone": layer}
    )

    assert results[0]["status"] == POTENTIAL_OVERLAP


def test_missing_constraint_crs_is_not_assessed():
    candidates = make_candidates(box(0, 0, 10, 10))
    layer = make_layer(box(5, 5, 15, 15)).set_crs(None, allow_override=True)

    results = assess_constraint_overlays(
        candidates, {"unknown_crs": layer}
    )

    assert results[0]["status"] == INVALID_CRS


def test_invalid_constraint_geometry_prevents_clear_result():
    candidates = make_candidates(box(0, 0, 10, 10))
    invalid_polygon = Polygon([
        (20, 20), (30, 30), (20, 30), (30, 20), (20, 20)
    ])
    layer = make_layer(invalid_polygon)

    results = assess_constraint_overlays(
        candidates, {"incomplete_layer": layer}
    )

    assert results[0]["status"] == UNUSABLE_LAYER
    assert results[0]["invalid_constraint_geometry_count"] == 1


def test_partially_invalid_layer_is_not_reported_as_clear():
    candidates = make_candidates(box(0, 0, 10, 10))
    invalid_polygon = Polygon([
        (20, 20), (30, 30), (20, 30), (30, 20), (20, 20)
    ])

    layer = gpd.GeoDataFrame(
        {"constraint_id": ["VALID", "INVALID"]},
        geometry=[box(20, 20, 25, 25), invalid_polygon],
        crs="EPSG:32643",
    )

    results = assess_constraint_overlays(
        candidates, {"partial_layer": layer}
    )

    assert results[0]["status"] == PARTIAL_LAYER
    assert results[0]["invalid_constraint_geometry_count"] == 1


def test_valid_overlap_is_reported_even_with_invalid_features():
    candidates = make_candidates(box(0, 0, 10, 10))
    invalid_polygon = Polygon([
        (20, 20), (30, 30), (20, 30), (30, 20), (20, 20)
    ])

    layer = gpd.GeoDataFrame(
        {"constraint_id": ["OVERLAP", "INVALID"]},
        geometry=[box(5, 5, 15, 15), invalid_polygon],
        crs="EPSG:32643",
    )

    results = assess_constraint_overlays(
        candidates, {"partial_layer": layer}
    )

    assert results[0]["status"] == POTENTIAL_OVERLAP
    assert results[0]["overlap_count"] == 1
    assert results[0]["invalid_constraint_geometry_count"] == 1


def test_boundary_touching_counts_as_intersection():
    candidates = make_candidates(box(0, 0, 10, 10))
    layer = make_layer(box(10, 0, 20, 10))

    results = assess_constraint_overlays(
        candidates, {"boundary": layer}
    )

    assert results[0]["status"] == POTENTIAL_OVERLAP


def test_candidate_without_crs_is_rejected():
    candidates = make_candidates(box(0, 0, 10, 10))
    candidates = candidates.set_crs(None, allow_override=True)

    with pytest.raises(ValueError, match="defined CRS"):
        assess_constraint_overlays(
            candidates, {"water": make_layer(box(0, 0, 5, 5))}
        )
