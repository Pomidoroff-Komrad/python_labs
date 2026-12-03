# ЛР8 — ЛР8 – Модель данных без классов: запись Student как словарь, валидация и сериализация

## Задание A — модель Student

### Код [models.py](models.py)

```python
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio, birthdate, group, gpa) -> dict:
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    rec["gpa"] = float(gpa)
    return rec


def validate_student(rec: dict) -> None:
    if not isinstance(rec, dict):
        raise ValueError("ожидается словарь с полями Student")

    missing = [field for field in STUDENT_FIELDS if field not in rec]
    extra = [key for key in rec if key not in STUDENT_FIELDS]
    if missing or extra:
        raise ValueError(f"неверный набор полей Student: отсутствуют {missing}, лишние {extra}")

    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}: ожидается непустая строка")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str):
        raise ValueError("birthdate: ожидается строка в формате YYYY-MM-DD")
    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError as error:
        raise ValueError("birthdate: ожидается существующая дата в формате YYYY-MM-DD")
    if birthday.isoformat() != birthdate:
        raise ValueError("birthdate: ожидается дата в формате YYYY-MM-DD")
    if birthday > date.today():
        raise ValueError("birthdate: дата рождения не может быть в будущем")

    gpa = rec["gpa"]
    if not isinstance(gpa, (int, float)) or isinstance(gpa, bool) or not (0 <= gpa <= 5):
        raise ValueError("gpa: ожидается число от 0 до 5")


def student_age(rec: dict, today: date | None = None) -> int:
    birthday = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()
    before_birthday = (today.month, today.day) < (birthday.month, birthday.day)
    return today.year - birthday.year - before_birthday


def format_student(rec: dict) -> str:
    surname, *names = rec["fio"].split()
    initials = "".join(name[0].upper() + "." for name in names)
    short_name = f"{surname} {initials}".rstrip()
    return f"{short_name} ({rec['group'].strip()}), {student_age(rec)} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    validate_student(rec)
    return rec.copy()


def student_from_dict(d: dict) -> dict:
    validate_student(d)
    return {"fio": d["fio"], "birthdate": d["birthdate"], "group": d["group"], "gpa": float(d["gpa"])}
```

### Краткое описание

`Student` — словарь, а `STUDENT_FIELDS` задаёт точный набор из четырёх ключей. `make_student` собирает словарь и передаёт его в `validate_student`. Валидатор поднимает `ValueError`, если объект имеет неверный тип, отсутствует обязательный ключ, передан лишний ключ или значение поля не проходит проверку.

| Поле | Проверка |
|---|---|
| `fio` | Строка, в которой после `strip()` остаются символы |
| `birthdate` | Строка в формате `YYYY-MM-DD` с существующей датой, не позднее сегодняшней |
| `group` | Строка, в которой после `strip()` остаются символы |
| `gpa` | `int` или `float` от 0 до 5 включительно. `bool` отклоняется. При создании записи балл сохраняется как `float` |

`student_age` считает полные годы на дату `today`. Если день рождения в этом году ещё впереди, из разницы годов вычитается единица. По умолчанию используется текущая дата. `format_student` выводит фамилию с инициалами, группу, возраст и GPA с двумя знаками после точки.

`student_to_dict` валидирует запись и возвращает её копию для экспорта. `student_from_dict` проверяет словарь после чтения, создаёт новую запись и приводит `gpa` к `float`.

### Проверочные примеры

В `make_student` передаём ФИО, дату рождения, группу и средний балл. Возраст проверяем накануне дня рождения и в сам день рождения.

```python
from datetime import date
from src.lab08.models import make_student, student_age, format_student
student = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 4.3)
print(student_age(student, date(2026, 9, 19)))
print(student_age(student, date(2026, 9, 20)))
print(format_student(student))
```

### Вывод

![Вывод проверки возраста и форматирования студента](../../images/lab08/student-model.png)

Возраст в третьей строке зависит от даты запуска.

## Задание B — запись и чтение JSON

### Код [serialize.py](serialize.py)

```python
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
```

### Краткое описание

`students_to_json` проверяет каждую запись через `student_to_dict` и сохраняет массив объектов в UTF-8. `ensure_ascii=False` оставляет кириллицу читаемой, а `indent=2` задаёт отступ в два пробела. `students_from_json` читает массив и восстанавливает записи через `student_from_dict`.

### Входной файл [students_input.json](../../data/lab08/students_input.json)

```json
[
  {"fio": "Иванов Иван Иванович", "birthdate": "2007-09-20", "group": "БИВТ-26-6-1", "gpa": 4.3},
  {"fio": "Петрова Анна Сергеевна", "birthdate": "2006-02-28", "group": "БИВТ-26-6-2", "gpa": 5}
]
```

### Проверочные примеры

#### 1. Чтение, запись и повторное чтение

На вход `students_from_json` передаём путь к готовому JSON. Затем передаём полученный список и путь выходного файла в `students_to_json`.

```python
from src.lab08.serialize import students_from_json, students_to_json
students = students_from_json("data/lab08/students_input.json")
students_to_json(students, "data/lab08/students_output.json")
print(students_from_json("data/lab08/students_output.json") == students)
```

Повторное чтение даёт тот же список, поэтому в терминале выводится `True`. Целый балл `5` из входного файла сохраняется как `5.0`.

![Вывод после повторного чтения JSON](../../images/lab08/roundtrip.png)

#### 2. Запись с неверной датой

Во второй записи файла [students_bad.json](../../data/lab08/students_bad.json) указана дата `2003-02-30`. После импорта `students_from_json` из первого примера передаём функции путь к этому файлу.

```python
students_from_json("data/lab08/students_bad.json")
```

![Проверка неверной даты](../../images/lab08/bad-date.png)

#### 3. Запись с GPA 7

Третья запись того же файла содержит `gpa = 7`. Чтобы проверить её отдельно, записываем только её во временный JSON-массив. В нём проверяемая запись стоит первой.

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from src.lab08.serialize import students_from_json
bad = json.loads(Path("data/lab08/students_bad.json").read_text(encoding="utf-8"))
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "bad_gpa.json"
    _ = path.write_text(json.dumps([bad[2]], ensure_ascii=False), encoding="utf-8")
    students_from_json(path)
```

![Проверка среднего балла вне диапазона](../../images/lab08/bad-gpa.png)

### Результат в [students_output.json](../../data/lab08/students_output.json)

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-02-28",
    "group": "БИВТ-26-6-2",
    "gpa": 5.0
  }
]
```

### Политика обработки битых записей

Выбран режим `strict`. Первая неверная запись останавливает импорт, а в сообщении `ValueError` указываются её номер в массиве (с единицы) и причина. Синтаксические ошибки JSON обрабатывает `json.load`, который указывает строку и столбец.

## Дополнительное задание

### Код

Функция `update_student` из [models.py](models.py)

```python
def update_student(rec: dict, **fields) -> dict:
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(field)

    return student_from_dict({**rec, **fields})
```

Функция `students_from_csv` из [serialize.py](serialize.py)

```python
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
```

### Краткое описание

`update_student` объединяет поля в новом словаре и валидирует его. Исходная запись сохраняет прежние значения. Неизвестный ключ вызывает `KeyError`, неверное значение — `ValueError`.

`students_from_csv` проверяет заголовок `fio,birthdate,group,gpa`. `csv.DictReader` читает GPA как строку, поэтому перед вызовом `student_from_dict` функция преобразует его через `float`. Общая валидация проверяет диапазон. При ошибке сообщается номер строки CSV.

### Проверочные примеры

Сначала проверяем, что при обновлении GPA он меняется только в новой записи. Затем создаём пробный CSV и проверяем, что он читается как список с исходной записью.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from src.lab08.models import make_student, update_student
from src.lab08.serialize import students_from_csv
student = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 4.3)
revised = update_student(student, gpa=4.8)
print(student["gpa"], revised["gpa"])
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "students.csv"
    _ = path.write_text(
        "fio,birthdate,group,gpa\nИванов Иван Иванович,2007-09-20,БИВТ-26-6-1,4.3\n",
        encoding="utf-8",
    )
    print(students_from_csv(path) == [student])
```

### Вывод

![Вывод проверки обновления студента и чтения CSV](../../images/lab08/extra-tasks.png)
