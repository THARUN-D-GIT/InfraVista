from fastapi.testclient import TestClient

from infravista.api.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_study_areas_endpoint():
    response = client.get("/study-areas")

    assert response.status_code == 200
    data = response.json()

    assert data["catalog_run_id"] == "20261104T092142Z_publish"

    areas = {
        area["zone_id"]: area
        for area in data["study_areas"]
    }

    assert areas["hsr"]["layer_count"] == 6
    assert areas["hsr"]["total_features"] == 6106

    assert areas["whitefield"]["layer_count"] == 6
    assert areas["whitefield"]["total_features"] == 3713

    assert all(
        layer["rights_status"] == "review_required"
        for area in areas.values()
        for layer in area["layers"]
    )


def test_study_areas_include_data_limitations():
    response = client.get("/study-areas")

    assert response.status_code == 200
    assert "not authoritative" in response.json()["notice"]


def test_indicator_catalog():
    response = client.get("/indicators")

    assert response.status_code == 200
    data = response.json()

    assert data["run_id"] == "20261106T191045Z_indicators"
    assert len(data["indicator_ids"]) == 20
    assert data["rights_status"].startswith("review_required")
    assert "pending" in data["validation_status"]


def test_hsr_indicators_pagination():
    response = client.get("/indicators/hsr?limit=5")

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 1818
    assert data["returned"] == 5
    assert data["limit"] == 5
    assert data["has_more"] is True
    assert all(
        feature["properties"]["area_id"] == "hsr"
        for feature in data["features"]
    )


def test_whitefield_indicators():
    response = client.get("/indicators/whitefield?limit=5")

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 1800
    assert data["returned"] == 5
    assert all(
        feature["properties"]["area_id"] == "whitefield"
        for feature in data["features"]
    )


def test_indicator_filter_and_quality_flags():
    response = client.get(
        "/indicators/hsr/"
        "road_density_km_per_km2_motorised_network?limit=5"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 101
    assert data["returned"] == 5

    for feature in data["features"]:
        properties = feature["properties"]
        assert properties["indicator_id"] == (
            "road_density_km_per_km2_motorised_network"
        )
        assert properties["area_id"] == "hsr"
        assert "quality_flags" in properties
        assert feature["geometry"]["type"] == "Polygon"


def test_indicator_pagination_second_page():
    response = client.get(
        "/indicators/hsr/"
        "road_density_km_per_km2_motorised_network"
        "?offset=100&limit=10"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 101
    assert data["offset"] == 100
    assert data["returned"] == 1
    assert data["has_more"] is False


def test_unknown_study_area_returns_404():
    response = client.get("/indicators/unknown")

    assert response.status_code == 404


def test_unknown_indicator_returns_404():
    response = client.get("/indicators/hsr/unknown_indicator")

    assert response.status_code == 404


def test_invalid_dataset_returns_400():
    response = client.get("/indicators/hsr?dataset=invalid")

    assert response.status_code == 400


def test_invalid_pagination_limit_returns_422():
    response = client.get("/indicators/hsr?limit=1000")

    assert response.status_code == 422


def test_demand_readiness_report_endpoint():
    response = client.get("/reports/demand-readiness")

    assert response.status_code == 200
    data = response.json()

    assert data["summary"]["sector_assessment_count"] == 8
    assert len(data["assessments"]) == 8
    assert data["metadata"]["p1_approval_confirmed"] is False


def test_planning_recommendations_report_endpoint():
    response = client.get("/reports/planning-recommendations")

    assert response.status_code == 200
    data = response.json()

    assert len(data["study_areas"]) == 2
    assert data["methodology"]["investment_priorities_assigned"] is False
