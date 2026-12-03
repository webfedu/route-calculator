import pytest

from src.route_calculator import haversine_distance, parse_coordinates, transportation_cost


def test_haversine_distance_same_point():
    assert haversine_distance(50.0, 30.0, 50.0, 30.0) == pytest.approx(0)


def test_haversine_distance_known_cities():
    distance = haversine_distance(50.4501, 30.5234, 49.8397, 24.0297)
    assert distance == pytest.approx(470.0, abs=20)


@pytest.mark.parametrize(
    ("distance", "expected"),
    [
        (10, 100),
        (100, 250),
        (300, 570),
        (900, 1440),
    ],
)
def test_transportation_cost_tiers(distance, expected):
    assert transportation_cost(distance) == pytest.approx(expected)


def test_parse_coordinates():
    assert parse_coordinates("50.4501, 30.5234") == (50.4501, 30.5234)
    assert parse_coordinates("invalid") is None
    assert parse_coordinates("0, 30") is None
