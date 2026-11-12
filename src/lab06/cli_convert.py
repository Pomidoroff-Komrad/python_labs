import argparse
from pathlib import Path

from src.lab05.json_csv import json_to_csv, csv_to_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Конвертеры JSON, CSV и XLSX")
    sub = parser.add_subparsers(dest="command", required=True)

    json_parser = sub.add_parser("json2csv", help="Преобразовать JSON в CSV")
    json_parser.add_argument("--in", dest="input", required=True, help="Входной JSON-файл")
    json_parser.add_argument("--out", dest="output", required=True, help="Выходной CSV-файл")

    csv_parser = sub.add_parser("csv2json", help="Преобразовать CSV в JSON")
    csv_parser.add_argument("--in", dest="input", required=True, help="Входной CSV-файл")
    csv_parser.add_argument("--out", dest="output", required=True, help="Выходной JSON-файл")

    xlsx_parser = sub.add_parser("csv2xlsx", help="Преобразовать CSV в XLSX")
    xlsx_parser.add_argument("--in", dest="input", required=True, help="Входной CSV-файл")
    xlsx_parser.add_argument("--out", dest="output", required=True, help="Выходной XLSX-файл")

    args = parser.parse_args()
    if not Path(args.input).exists():
        raise FileNotFoundError(f"Входной файл не найден: {args.input}")

    try:
        if args.command == "json2csv":
            json_to_csv(args.input, args.output)
        elif args.command == "csv2json":
            csv_to_json(args.input, args.output)
        elif args.command == "csv2xlsx":
            from src.lab05.csv_xlsx import csv_to_xlsx

            csv_to_xlsx(args.input, args.output)
    except ModuleNotFoundError as error:
        if error.name == "openpyxl":
            parser.error("Для csv2xlsx установите зависимости: python -m pip install -r requirements.txt")
        raise
    except UnicodeError:
        parser.error("Входной файл должен быть текстом в кодировке UTF-8")
    except ValueError as error:
        parser.error(str(error))
    except OSError as error:
        parser.error(f"Ошибка чтения или записи файла: {error}")


if __name__ == "__main__":
    main()
