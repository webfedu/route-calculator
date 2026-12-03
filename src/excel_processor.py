import os
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import openpyxl
import requests

from src.route_calculator import (
    haversine_distance,
    parse_coordinates,
    transportation_cost,
)


FARMER_SHEET = "Господарства"
ELEVATOR_SHEET = "Елеватори"
CENTRAL_POINT = (46.32061335812151, 30.64665085570873)


@dataclass(frozen=True)
class Elevator:
    name: str
    price: float
    lat: float
    lon: float
    straight_distance: float


class GoogleDirectionsClient:
    def __init__(self, api_key: str, timeout_seconds: float = 20.0) -> None:
        if not api_key:
            raise ValueError(
                "Не знайдено GOOGLE_DIRECTIONS_API_KEY. "
                "Створіть .env на основі .env.example."
            )
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds

    def distance_km(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/directions/json",
            params={
                "origin": f"{lat1},{lon1}",
                "destination": f"{lat2},{lon2}",
                "mode": "driving",
                "key": self.api_key,
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        data = response.json()

        status = data.get("status")
        if status != "OK":
            raise RuntimeError(f"Google Directions API error: {status}")

        try:
            meters = data["routes"][0]["legs"][0]["distance"]["value"]
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Google Directions API повернув неповні дані") from error
        return meters / 1000


def sheet_headers(sheet) -> dict[str, int]:
    return {
        cell.value: cell.column - 1
        for cell in sheet[1]
        if isinstance(cell.value, str)
    }


def validate_headers(headers: dict[str, int], required: Sequence[str], sheet_name: str) -> None:
    missing = [name for name in required if name not in headers]
    if missing:
        raise ValueError(
            f"На листі «{sheet_name}» відсутні стовпці: {', '.join(missing)}"
        )


def parse_elevator_price(value: object) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def process_workbook(input_path: Path, output_path: Path) -> None:
    input_path = Path(input_path)
    output_path = Path(output_path)
    if not input_path.is_file():
        raise FileNotFoundError(f"Excel-файл не знайдено: {input_path}")

    api_key = os.getenv("GOOGLE_DIRECTIONS_API_KEY", "")
    directions = GoogleDirectionsClient(api_key)
    workbook = openpyxl.load_workbook(input_path)

    if FARMER_SHEET not in workbook.sheetnames or ELEVATOR_SHEET not in workbook.sheetnames:
        raise ValueError(
            f"У книзі мають бути листи «{FARMER_SHEET}» та «{ELEVATOR_SHEET}»"
        )

    farmer_sheet = workbook[FARMER_SHEET]
    elevator_sheet = workbook[ELEVATOR_SHEET]
    farmer_headers = sheet_headers(farmer_sheet)
    elevator_headers = sheet_headers(elevator_sheet)

    farmer_required = ["Координати"]
    farmer_required.extend(
        [
            "ЧМ, км",
            "ЧМ, грн",
            *[f"Ел{i}, назва" for i in range(1, 6)],
            *[f"Ел{i}, км" for i in range(1, 6)],
            *[f"Ел{i}, грн" for i in range(1, 6)],
            *[f"ГЕл{i}ЧМ, грн" for i in range(1, 6)],
        ]
    )
    elevator_required = ["Координати", "Назва", "Пускають", "НТВ"]
    validate_headers(farmer_headers, farmer_required, FARMER_SHEET)
    validate_headers(elevator_headers, elevator_required, ELEVATOR_SHEET)

    elevators: list[Elevator] = []
    for row in elevator_sheet.iter_rows(min_row=2):
        if row[elevator_headers["Пускають"]].value != "так":
            continue
        coordinates = parse_coordinates(row[elevator_headers["Координати"]].value)
        price = parse_elevator_price(row[elevator_headers["НТВ"]].value)
        name = row[elevator_headers["Назва"]].value
        if coordinates is None or price is None or not isinstance(name, str):
            continue

        lat, lon = coordinates
        elevators.append(
            Elevator(
                name=name,
                price=price,
                lat=lat,
                lon=lon,
                straight_distance=0,
            )
        )

    processed = 0
    for farmer_row in farmer_sheet.iter_rows(min_row=2):
        coordinates = parse_coordinates(farmer_row[farmer_headers["Координати"]].value)
        if coordinates is None:
            continue

        farmer_lat, farmer_lon = coordinates
        candidates: list[Elevator] = []
        for elevator in elevators:
            distance = haversine_distance(
                farmer_lat,
                farmer_lon,
                elevator.lat,
                elevator.lon,
            )
            candidates.append(
                Elevator(
                    name=elevator.name,
                    price=elevator.price,
                    lat=elevator.lat,
                    lon=elevator.lon,
                    straight_distance=distance,
                )
            )

        candidates.sort(key=lambda item: item.straight_distance)
        nearest = candidates[:5]

        distance_to_center = directions.distance_km(
            farmer_lat,
            farmer_lon,
            CENTRAL_POINT[0],
            CENTRAL_POINT[1],
        )
        farmer_row[farmer_headers["ЧМ, км"]].value = round(distance_to_center, 2)
        farmer_row[farmer_headers["ЧМ, грн"]].value = round(
            transportation_cost(distance_to_center), 2
        )

        for index, elevator in enumerate(nearest, start=1):
            route_distance = directions.distance_km(
                farmer_lat,
                farmer_lon,
                elevator.lat,
                elevator.lon,
            )
            route_cost = transportation_cost(route_distance)
            farmer_row[farmer_headers[f"Ел{index}, назва"]].value = elevator.name
            farmer_row[farmer_headers[f"Ел{index}, км"]].value = round(route_distance, 2)
            farmer_row[farmer_headers[f"Ел{index}, грн"]].value = round(route_cost, 2)
            farmer_row[farmer_headers[f"ГЕл{index}ЧМ, грн"]].value = round(
                route_cost + elevator.price,
                2,
            )

        processed += 1
        if processed % 100 == 0:
            workbook.save(output_path)

    workbook.save(output_path)
