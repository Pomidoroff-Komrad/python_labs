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


def update_student(rec: dict, **fields) -> dict:
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(field)

    return student_from_dict({**rec, **fields})
