import pytest

from chile_reverse_geocoder import InvalidCoordinatesError, InvalidLevelError, lookup

# Santiago Centro
LAT_SANTIAGO, LON_SANTIAGO = -33.4489, -70.6693


class TestSuccessfulLookup:
    def test_full_result_keys(self):
        result = lookup(LAT_SANTIAGO, LON_SANTIAGO)
        assert result is not None
        assert set(result.keys()) == {
            "region", "province", "commune",
            "region_code", "province_code", "commune_code",
        }

    def test_full_result_values(self):
        result = lookup(LAT_SANTIAGO, LON_SANTIAGO)
        assert result is not None
        assert result["commune"] == "Santiago"
        assert "Metropolitana" in result["region"]


class TestLevelFiltering:
    def test_level_region(self):
        result = lookup(LAT_SANTIAGO, LON_SANTIAGO, level="region")
        assert result is not None
        assert set(result.keys()) == {"region", "region_code"}
        assert "Metropolitana" in result["region"]

    def test_level_province(self):
        result = lookup(LAT_SANTIAGO, LON_SANTIAGO, level="province")
        assert result is not None
        assert set(result.keys()) == {"province", "province_code"}

    def test_level_commune(self):
        result = lookup(LAT_SANTIAGO, LON_SANTIAGO, level="commune")
        assert result is not None
        assert set(result.keys()) == {"commune", "commune_code"}
        assert result["commune"] == "Santiago"


class TestInvalidCoordinates:
    def test_lat_too_high(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(91.0, 0.0)

    def test_lat_too_low(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(-91.0, 0.0)

    def test_lon_too_high(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(0.0, 181.0)

    def test_lon_too_low(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(0.0, -181.0)

    def test_nan_lat(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(float("nan"), -70.0)

    def test_nan_lon(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(-33.0, float("nan"))

    def test_inf_lat(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup(float("inf"), -70.0)

    def test_non_numeric(self):
        with pytest.raises(InvalidCoordinatesError):
            lookup("bad", -70.0)  # type: ignore[arg-type]


class TestInvalidLevel:
    def test_unknown_level_string(self):
        with pytest.raises(InvalidLevelError):
            lookup(LAT_SANTIAGO, LON_SANTIAGO, level="city")

    def test_empty_string_level(self):
        with pytest.raises(InvalidLevelError):
            lookup(LAT_SANTIAGO, LON_SANTIAGO, level="")


class TestOutsideChile:
    def test_buenos_aires(self):
        assert lookup(-34.6037, -58.3816) is None

    def test_pacific_ocean(self):
        assert lookup(-30.0, -80.0) is None

    def test_north_of_chile(self):
        assert lookup(0.0, -70.0) is None
