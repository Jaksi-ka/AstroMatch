from unittest.mock import patch, MagicMock

import pytest
from geopy.exc import GeocoderServiceError

from src.astrology.geocoding import get_birth_location


@pytest.fixture(autouse=True)
def clear_cache():
    get_birth_location.cache_clear()
    yield
    get_birth_location.cache_clear()


@patch("src.astrology.geocoding.geocode")
def test_valid_location(mock_geocode):
    mock_geocode.return_value = MagicMock(
        address="Colombo, Sri Lanka",
        latitude=6.9271,
        longitude=79.8612
    )

    result = get_birth_location("Colombo, Sri Lanka")

    assert result.latitude == pytest.approx(6.9271)
    assert result.longitude == pytest.approx(79.8612)
    assert result.address == "Colombo, Sri Lanka"


@patch("src.astrology.geocoding.geocode")
def test_unknown_location(mock_geocode):
    mock_geocode.return_value = None

    with pytest.raises(ValueError, match="Birthplace not found"):
        get_birth_location("Unknown Test City")


def test_empty_location():
    with pytest.raises(ValueError):
        get_birth_location("")


def test_whitespace_location():
    with pytest.raises(ValueError):
        get_birth_location("   ")


@patch("src.astrology.geocoding.geocode")
def test_service_failure(mock_geocode):
    mock_geocode.side_effect = GeocoderServiceError("Network error")

    with pytest.raises(RuntimeError):
        get_birth_location("Colombo")


@patch("src.astrology.geocoding.geocode")
def test_location_caching(mock_geocode):
    mock_geocode.return_value = MagicMock(
        address="Colombo, Sri Lanka",
        latitude=6.9271,
        longitude=79.8612
    )

    first = get_birth_location("Colombo")
    second = get_birth_location("Colombo")

    assert first == second
    assert mock_geocode.call_count == 1


@patch("src.astrology.geocoding.geocode")
def test_location_whitespace_removal(mock_geocode):
    mock_geocode.return_value = MagicMock(
        address="Colombo",
        latitude=6.9271,
        longitude=79.8612
    )

    get_birth_location("  Colombo  ")

    mock_geocode.assert_called_once_with("Colombo")
