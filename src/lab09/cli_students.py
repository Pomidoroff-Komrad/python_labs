import argparse
import csv
import json
import sys

from src.lab08.models import STUDENT_FIELDS, format_student
from src.lab09 import group

DEFAULT_DB = "data/lab09/students.csv"


def parse_gpa(value: str) -> float:
    try:
        return float(value)
    except ValueError as error:
        raise ValueError("gpa: ожидается число от 0 до 5") from error


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Управление списком студентов")
    parser.add_argument("--db", default=DEFAULT_DB, help="Путь к CSV-файлу")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="Добавить студента")
    for field in STUDENT_FIELDS:
        add.add_argument(f"--{field}", required=True)

    listing = commands.add_parser("list", help="Показать список")
    listing.add_argument("--sort", choices=("fio", "gpa"))
    find = commands.add_parser("find", help="Найти по части ФИО")
    find.add_argument("--q", required=True)
    remove = commands.add_parser("remove", help="Удалить по ФИО")
    remove.add_argument("--fio", required=True)
    update = commands.add_parser("update", help="Обновить запись по ФИО")
    update.add_argument("--fio", required=True)
    for field in ("birthdate", "group", "gpa"):
        update.add_argument(f"--{field}")
    commands.add_parser("stats", help="Показать статистику")

    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            student = {field: getattr(args, field) for field in STUDENT_FIELDS}
            student["gpa"] = parse_gpa(args.gpa)
            group.add_student(args.db, student)
            print("Студент добавлен.")
        elif args.command == "list":
            for student in group.list_students(args.db, args.sort):
                print(format_student(student))
        elif args.command == "find":
            for student in group.find_students(args.db, args.q):
                print(format_student(student))
        elif args.command == "remove":
            print(f"Удалено записей: {group.remove_student(args.db, args.fio)}")
        elif args.command == "update":
            fields = {
                field: getattr(args, field)
                for field in ("birthdate", "group", "gpa")
                if getattr(args, field) is not None
            }
            if args.gpa is not None:
                fields["gpa"] = parse_gpa(args.gpa)
            updated = group.update_student(args.db, args.fio, **fields)
            print("Запись обновлена." if updated else "Студент не найден.")
        elif args.command == "stats":
            print(json.dumps(group.stats(args.db), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, csv.Error) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
