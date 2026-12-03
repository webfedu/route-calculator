from math import radians, sin, cos, sqrt, atan2


def distance_haversine(lat1, lon1, lat2, lon2):
    """
    Обчислює відстань між двома точками (lat1, lon1) та (lat2, lon2) по сфері Землі.
    Відстань повертається в кілометрах.
    """
    R = 6371.0  # Радіус Землі в кілометрах

    # Переводимо градуси в радіани
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)

    # Різниця координат
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    # Формула гаверсинуса
    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distance = R * c
    print(distance)
    return distance

distance_haversine(50.12728380300644, 27.495415507186067, 50.17242601767893, 27.06371017446992)