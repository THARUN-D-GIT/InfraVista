from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from infravista.api.catalog import get_study_areas
from infravista.api.indicators import (
    get_indicator_catalog,
    get_indicators,
)

app = FastAPI(
    title="InfraVista API",
    description="Geospatial infrastructure screening API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "infravista-api",
        "version": "0.1.0",
    }


@app.get("/study-areas")
def study_areas():
    return get_study_areas()


@app.get("/indicators")
def indicator_catalog():
    return get_indicator_catalog()


@app.get("/indicators/{area_id}")
def area_indicators(
    area_id: str,
    dataset: str = "grid",
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
):
    result = get_indicators(area_id=area_id, dataset=dataset)

    features = result.pop("features")
    result["offset"] = offset
    result["limit"] = limit
    result["features"] = features[offset:offset + limit]
    result["returned"] = len(result["features"])
    result["has_more"] = offset + limit < result["count"]

    return result


@app.get("/indicators/{area_id}/{indicator_id}")
def area_indicator(
    area_id: str,
    indicator_id: str,
    dataset: str = "grid",
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
):
    result = get_indicators(
        area_id=area_id,
        indicator_id=indicator_id,
        dataset=dataset,
    )

    features = result.pop("features")
    result["offset"] = offset
    result["limit"] = limit
    result["features"] = features[offset:offset + limit]
    result["returned"] = len(result["features"])
    result["has_more"] = offset + limit < result["count"]

    return result


@app.get("/reports/demand-readiness")
def demand_readiness_report():
    from infravista.api.reports import get_demand_readiness

    return get_demand_readiness()


@app.get("/reports/planning-recommendations")
def planning_recommendations_report():
    from infravista.api.reports import get_planning_recommendations

    return get_planning_recommendations()
