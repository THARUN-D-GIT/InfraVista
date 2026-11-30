
"""Independent spatial constraint overlay checks for InfraVista.

This module identifies potential geometric intersections only.
It does not establish legal restrictions, environmental harm,
flood risk, engineering feasibility, or site suitability.
"""

from collections.abc import Mapping

import geopandas as gpd


POTENTIAL_OVERLAP = "POTENTIAL_OVERLAP_REQUIRES_REVIEW"
NO_OVERLAP = "NO_OVERLAP_DETECTED_WITH_AVAILABLE_LAYER"
MISSING_LAYER = "NOT_ASSESSED_MISSING_LAYER"
INVALID_CRS = "NOT_ASSESSED_MISSING_OR_INVALID_CRS"
INVALID_CANDIDATE = "NOT_ASSESSED_INVALID_CANDIDATE_GEOMETRY"
UNUSABLE_LAYER = "NOT_ASSESSED_NO_USABLE_LAYER_GEOMETRIES"
PARTIAL_LAYER = "NOT_ASSESSED_PARTIAL_INVALID_LAYER_GEOMETRIES"


def assess_constraint_overlays(
    candidates: gpd.GeoDataFrame,
    constraint_layers: Mapping[str, gpd.GeoDataFrame | None],
    candidate_id_column: str | None = None,
) -> list[dict]:
    """Compare candidate geometries with supplied constraint layers.

    Constraint layers are reprojected to the candidate CRS.
    Boundary touching counts as an intersection.

    Missing, empty, or partially invalid layers are never
    interpreted as evidence that a candidate has no conflict.
    """

    if not isinstance(candidates, gpd.GeoDataFrame):
        raise TypeError("candidates must be a GeoDataFrame")

    if candidates.crs is None:
        raise ValueError("Candidate GeoDataFrame must have a defined CRS")

    if candidates.empty:
        raise ValueError("Candidate GeoDataFrame contains no records")

    if candidate_id_column and candidate_id_column not in candidates.columns:
        raise ValueError(
            f"Candidate ID column not found: {candidate_id_column}"
        )

    results = []

    for candidate_index, candidate in candidates.iterrows():
        candidate_id = (
            candidate[candidate_id_column]
            if candidate_id_column
            else candidate_index
        )
        candidate_geometry = candidate.geometry

        for layer_name, layer in constraint_layers.items():
            result = {
                "candidate_id": str(candidate_id),
                "constraint_layer": str(layer_name),
                "status": None,
                "overlap_count": 0,
                "invalid_constraint_geometry_count": 0,
                "details": "",
            }

            if layer is None:
                result["status"] = MISSING_LAYER
                result["details"] = "Constraint dataset was not supplied."
                results.append(result)
                continue

            if not isinstance(layer, gpd.GeoDataFrame):
                raise TypeError(
                    f"Constraint layer '{layer_name}' must be a GeoDataFrame or None"
                )

            if layer.crs is None:
                result["status"] = INVALID_CRS
                result["details"] = "Constraint layer has no defined CRS."
                results.append(result)
                continue

            if (
                candidate_geometry is None
                or candidate_geometry.is_empty
                or not candidate_geometry.is_valid
            ):
                result["status"] = INVALID_CANDIDATE
                result["details"] = (
                    "Candidate geometry is missing, empty or invalid."
                )
                results.append(result)
                continue

            if layer.empty:
                result["status"] = UNUSABLE_LAYER
                result["details"] = "Constraint layer contains no records."
                results.append(result)
                continue

            aligned_layer = layer.to_crs(candidates.crs)

            valid_geometries = []
            invalid_count = 0

            for geometry in aligned_layer.geometry:
                if (
                    geometry is None
                    or geometry.is_empty
                    or not geometry.is_valid
                ):
                    invalid_count += 1
                else:
                    valid_geometries.append(geometry)

            result["invalid_constraint_geometry_count"] = invalid_count

            if not valid_geometries:
                result["status"] = UNUSABLE_LAYER
                result["details"] = (
                    "No usable constraint geometries were available."
                )
                results.append(result)
                continue

            overlap_count = sum(
                candidate_geometry.intersects(geometry)
                for geometry in valid_geometries
            )

            result["overlap_count"] = int(overlap_count)

            if overlap_count:
                result["status"] = POTENTIAL_OVERLAP
                result["details"] = (
                    "Geometric intersection detected. Requires independent review."
                )
                if invalid_count:
                    result["details"] += (
                        f" {invalid_count} invalid constraint geometries "
                        "were excluded and remain unassessed."
                    )
            elif invalid_count:
                result["status"] = PARTIAL_LAYER
                result["details"] = (
                    f"No intersection detected in valid geometries, but "
                    f"{invalid_count} invalid geometries were excluded. "
                    "A clear result cannot be established."
                )
            else:
                result["status"] = NO_OVERLAP
                result["details"] = (
                    "No intersection detected against valid geometries "
                    "in this supplied layer only."
                )

            results.append(result)

    return results
