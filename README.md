# Route Calculator

Python utility for calculating driving distances and logistics costs for farms
and grain elevators. It reads coordinates from an Excel workbook, calls Google
Directions API, finds the five closest elevators, and writes route distances
and prices back into the workbook.

## Features

- Haversine distance for an initial elevator shortlist
- Google driving-route distance
- Configurable transportation tariff
- Progress saving every 100 processed farms
- Command-line input and output paths
- API key loaded from environment variables

## Project Structure

- `main.py` - command-line entry point
- `src/` - application modules
- `tests/` - unit tests
- `data/` - local input/output workbooks (ignored by Git)
- `legacy/` - earlier experimental scripts

## Setup

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your own key into `.env`:

```text
GOOGLE_DIRECTIONS_API_KEY=your_key
```

Do not commit `.env` or a Google API key.

## Run

```powershell
python main.py path\to\input.xlsx -o path\to\result.xlsx
```

If `-o` is omitted, the input workbook is updated in place.

The workbook must contain sheets named `Господарства` and `Елеватори`.

Required farmer columns:

- `Координати`
- `ЧМ, км`, `ЧМ, грн`
- `Ел1` through `Ел5`: `назва`, `км`, `грн`
- `ГЕл1ЧМ, грн` through `ГЕл5ЧМ, грн`

Required elevator columns:

- `Координати`
- `Назва`
- `Пускають`
- `НТВ`

The real workbook may contain sensitive business data. It is excluded by
`.gitignore`; use anonymized or sample data for public repositories.

## Test

```powershell
python -m pytest -q
```
