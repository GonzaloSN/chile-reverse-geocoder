from __future__ import annotations

import math

import shapely

from .exceptions import InvalidCoordinatesError, InvalidLevelError
from .loader import GeocoderData, load_data

_VALID_LEVELS = frozenset({"region", "province", "commune"})

_cache: GeocoderData | None = None


def _get_data() -> GeocoderData:
    global _cache
    if _cache is None:
        _cache = load_data()
    return _cache


def _validate_coordinates(lat: float, lon: float) -> None:
    if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
        raise InvalidCoordinatesError(
            f"lat and lon must be numeric, got {type(lat).__name__}, {type(lon).__name__}"
        )
    if math.isnan(lat) or math.isnan(lon) or math.isinf(lat) or math.isinf(lon):
        raise InvalidCoordinatesError(
            f"lat and lon must be finite numbers, got lat={lat}, lon={lon}"
        )
    if not (-90.0 <= lat <= 90.0):
        raise InvalidCoordinatesError(f"lat must be in [-90, 90], got {lat}")
    if not (-180.0 <= lon <= 180.0):
        raise InvalidCoordinatesError(f"lon must be in [-180, 180], got {lon}")


def lookup(lat: float, lon: float, level: str | None = None) -> dict | None:
    """Return administrative divisions for the given coordinates.

    Args:
        lat: Latitude in decimal degrees (WGS84).
        lon: Longitude in decimal degrees (WGS84).
        level: One of 'region', 'province', 'commune', or None for all levels.

    Returns:
        Dict with administrative division(s), or None if outside Chile.

    Raises:
        InvalidCoordinatesError: If lat/lon are not valid geographic coordinates.
        InvalidLevelError: If level is not a recognized value.
    """
    _validate_coordinates(lat, lon)
    if level is not None and level not in _VALID_LEVELS:
        raise InvalidLevelError(
            f"level must be one of {sorted(_VALID_LEVELS)} or None, got {level!r}"
        )

    data = _get_data()
    point = shapely.Point(lon, lat)
    candidates = data.tree.query(point, predicate="intersects")

    if len(candidates) == 0:
        return None

    idx = int(candidates[0])
    attrs = data.attributes

    if level is None:
        return {
            "region": attrs["REGION"][idx],
            "province": attrs["PROVINCIA"][idx],
            "commune": attrs["COMUNA"][idx],
            "region_code": attrs["CUT_REG"][idx],
            "province_code": attrs["CUT_PROV"][idx],
            "commune_code": attrs["CUT_COM"][idx],
        }
    if level == "region":
        return {"region": attrs["REGION"][idx], "region_code": attrs["CUT_REG"][idx]}
    if level == "province":
        return {
            "province": attrs["PROVINCIA"][idx],
            "province_code": attrs["CUT_PROV"][idx],
        }
    return {"commune": attrs["COMUNA"][idx], "commune_code": attrs["CUT_COM"][idx]}
