import csv
from collections import Counter
from operator import itemgetter
from pathlib import Path
from statistics import mean

from src.lab08.models import STUDENT_FIELDS, student_from_dict
from src.lab08.models import update_student as update_record
from src.lab08.serialize import students_from_csv


def ensure_storage(path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="") as file:
            csv.DictWriter(file, fieldnames=STUDENT_FIELDS).writeheader()
    except FileExistsError:
        if not path.is_file():
            raise


def load_students(path) -> list[dict]:
    try:
        return students_from_csv(path)
    except FileNotFoundError:
        return []


def save_students(path, students) -> None:
    rows = [student_from_dict(student) for student in students]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def add_student(path, student: dict) -> None:
    record = student_from_dict(student)
    students = load_students(path)
    if any(row["fio"] == record["fio"] for row in students):
        raise ValueError(f"студент с ФИО «{record['fio']}» уже существует")
    students.append(record)
    save_students(path, students)


def list_students(path, sort_by=None) -> list[dict]:
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("сортировка доступна по fio или gpa")
    students = load_students(path)
    if sort_by is None:
        return students
    return sorted(students, key=itemgetter(sort_by))


def find_students(path, substr: str) -> list[dict]:
    query = substr.casefold()
    return [row for row in load_students(path) if query in row["fio"].casefold()]


def remove_student(path, fio: str) -> int:
    students = load_students(path)
    remaining = [row for row in students if row["fio"] != fio]
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed


def update_student(path, fio: str, **fields) -> bool:
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(field)
    students = load_students(path)
    for index, row in enumerate(students):
        if row["fio"] == fio:
            students[index] = update_record(row, **fields)
            save_students(path, students)
            return True
    return False


def stats(path) -> dict:
    students = load_students(path)
    grades = [row["gpa"] for row in students]
    top = sorted(students, key=itemgetter("gpa"), reverse=True)[:5]
    return {
        "count": len(students),
        "min_gpa": min(grades, default=None),
        "max_gpa": max(grades, default=None),
        "avg_gpa": mean(grades) if grades else None,
        "groups": dict(Counter(row["group"] for row in students)),
        "top_5_students": [{"fio": row["fio"], "gpa": row["gpa"]} for row in top],
    }
