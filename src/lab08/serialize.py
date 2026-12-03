import csv
import json
from pathlib import Path

from .models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    data = [student_to_dict(student) for student in students]
    content = json.dumps(data, ensure_ascii=False, indent=2)
    Path(path).write_text(content + "\n", encoding="utf-8")


def students_from_json(path: str | Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("в JSON ожидается массив записей Student")

    students = []
    for number, item in enumerate(data, start=1):
        try:
            students.append(student_from_dict(item))
        except ValueError as error:
            raise ValueError(f"Запись №{number}: {error}")
    return students


def students_from_csv(path: str | Path) -> list[dict]:
    students = []
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("ожидается заголовок CSV: fio,birthdate,group,gpa")

        for row in reader:
            try:
                row["gpa"] = float(row["gpa"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Строка CSV №{reader.line_num}: gpa должен быть числом")
            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"Строка CSV №{reader.line_num}: {error}")
    return students
