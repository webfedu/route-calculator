import argparse
from pathlib import Path

from dotenv import load_dotenv

from src.excel_processor import process_workbook


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Знаходить найближчі елеватори та розраховує вартість доставки."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=Path("data/sample_workbook.xlsx"),
        help="Вхідний Excel-файл (за замовчуванням: data/sample_workbook.xlsx)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Вихідний Excel-файл (за замовчуванням: той самий, що вхідний)",
    )
    return parser


def main() -> int:
    load_dotenv()
    args = build_parser().parse_args()
    output = args.output or args.input
    process_workbook(args.input, output)
    print(f"Готово. Результат збережено у: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
