from math import atan2, cos, radians, sin, sqrt


EARTH_RADIUS_KM = 6371.0


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat1_rad, lon1_rad = radians(lat1), radians(lon1)
    lat2_rad, lon2_rad = radians(lat2), radians(lon2)
    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    value = (
        sin(delta_lat / 2) ** 2
        + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon / 2) ** 2
    )
    central_angle = 2 * atan2(sqrt(value), sqrt(1 - value))
    return EARTH_RADIUS_KM * central_angle


def transportation_cost(distance_km: float) -> float:
    if distance_km < 50:
        price = 4
    elif distance_km < 100:
        price = 3
    elif distance_km < 200:
        price = 2.5
    elif distance_km < 300:
        price = 2
    elif distance_km < 400:
        price = 1.9
    elif distance_km < 500:
        price = 1.8
    elif distance_km < 600:
        price = 1.8
    elif distance_km < 700:
        price = 1.7
    elif distance_km < 800:
        price = 1.65
    else:
        price = 1.6

    return max(100.0, distance_km * price)


def parse_coordinates(value: object) -> tuple[float, float] | None:
    if not isinstance(value, str):
        return None

    parts = value.split(",")
    if len(parts) != 2:
        return None

    try:
        lat, lon = float(parts[0].strip()), float(parts[1].strip())
    except (TypeError, ValueError):
        return None

    if lat == 0 or lon == 0:
        return None
    return lat, lon
