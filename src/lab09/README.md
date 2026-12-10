# ЛР9 — База данных студентов на CSV

## Задание A — хранилище и CRUD

### Код [group.py](group.py)

```python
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
```

### Краткое описание

Каждая функция получает путь к CSV первым аргументом. `ensure_storage`
создаёт файл с заголовком и недостающие каталоги. `load_students` читает записи
через `students_from_csv` из [ЛР8](../lab08/README.md). Эта функция проверяет
заголовок и строки и преобразует GPA в число. `save_students` проверяет записи
перед тем, как перезаписать CSV с помощью `csv.DictWriter`.

| Функция | Результат |
| --- | --- |
| `add_student` | Добавляет проверенную запись в конец файла |
| `list_students` | Возвращает записи в порядке файла или сортирует их по ФИО либо GPA по возрастанию |
| `find_students` | Ищет подстроку в ФИО без учёта регистра |
| `update_student` | Обновляет первую запись с указанным ФИО и возвращает `True`, если запись найдена |
| `remove_student` | Удаляет все записи с указанным ФИО и возвращает их количество |

При добавлении, обновлении и удалении CSV читается целиком. Изменения вносятся
в список словарей, после чего список сохраняется в файл.

## Задание B — консольная утилита

### Код [cli_students.py](cli_students.py)

```python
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
```

### Краткое описание

`argparse` разбирает подкоманды. По умолчанию используется файл
[students.csv](../../data/lab09/students.csv). При работе с другим CSV можно
передать `--db` перед подкомандой. `list` и `find` выводят по одной строке
на запись с помощью `format_student` из ЛР8. Ошибки валидации выводятся
в stderr, код возврата равен `1`.

### Подкоманды и параметры

| Подкоманда | Параметры |
| --- | --- |
| `add` | `--fio`, `--birthdate`, `--group`, `--gpa` |
| `list` | Необязательный `--sort fio\|gpa` |
| `find` | `--q` |
| `update` | `--fio` и поля для изменения через `--birthdate`, `--group`, `--gpa` |
| `remove` | `--fio` |
| `stats` | Без параметров |

### Проверочные примеры

Команды выполняются из корня проекта. Для демонстрации использовалась временная
копия с исходным файлом по стандартному пути `data/lab09/students.csv`.
Возраст в выводе зависит от даты запуска.

#### Входной CSV

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,БИВТ-26-6-1,4.3
Петрова Анна,2006-02-28,БИВТ-26-6-2,4.1
```

#### 1. Добавление и вывод списка

Добавляем студента, затем выводим список в порядке записей в файле и с сортировкой по GPA.

```text
$ python -m src.lab09.cli_students add --fio 'Морозов Олег' \
    --birthdate 2007-05-01 --group 'БИВТ-26-6-2' --gpa 4.5
Студент добавлен.

$ python -m src.lab09.cli_students list
Иванов И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Петрова А. (БИВТ-26-6-2), 20 лет, GPA 4.10
Морозов О. (БИВТ-26-6-2), 19 лет, GPA 4.50

$ python -m src.lab09.cli_students list --sort gpa
Петрова А. (БИВТ-26-6-2), 20 лет, GPA 4.10
Иванов И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Морозов О. (БИВТ-26-6-2), 19 лет, GPA 4.50
```

![Добавление студента и вывод списка](../../images/lab09/add-list.png)

#### 2. Поиск, обновление и удаление

Находим Иванова по части ФИО, меняем его GPA на 4.8 и удаляем добавленного студента.

```text
$ python -m src.lab09.cli_students find --q 'иВаНоВ'
Иванов И. (БИВТ-26-6-1), 19 лет, GPA 4.30

$ python -m src.lab09.cli_students update --fio 'Иванов Иван' --gpa 4.8
Запись обновлена.

$ python -m src.lab09.cli_students remove --fio 'Морозов Олег'
Удалено записей: 1
```

![Поиск, обновление и удаление студента](../../images/lab09/find-update-remove.png)

#### 3. Проверка неверного GPA

```text
$ python -m src.lab09.cli_students add --fio 'Сидоров Лев' \
    --birthdate 2007-03-20 --group 'БИВТ-26-6-2' --gpa 7
Ошибка: gpa: ожидается число от 0 до 5
$ echo $?
1
```

![Сообщение об ошибке GPA и код возврата 1](../../images/lab09/bad-gpa.png)

### Результат в [students.csv](../../data/lab09/students.csv)

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,БИВТ-26-6-1,4.8
Петрова Анна,2006-02-28,БИВТ-26-6-2,4.1
```