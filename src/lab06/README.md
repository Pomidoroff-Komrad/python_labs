# ЛР6 — CLI-утилиты с argparse
Все команды выполняются из корневой папки `python_labs`.

```bash
python -m pip install -r requirements.txt
```

Для `csv2xlsx` используется `openpyxl` через существующую функцию ЛР5. Остальные команды и справка работают без этой библиотеки. В самой ЛР6 используются стандартные модули `argparse`, `pathlib` и ранее написанные функции.

## Задание A — вывод файлов и частоты слов

### Код cli_text.py

```python
import argparse
from pathlib import Path

from src.lib.text import normalize, tokenize, count_freq, top_n


def cat(path: str, number: bool = False) -> None:
    """Выводит строки файла, при необходимости с номерами"""
    with Path(path).open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if number:
                print(f"{line_number}: ", end="")
            print(line, end="")


def stats(path: str, top: int = 5) -> None:
    """Выводит наиболее частые слова с помощью функций из ЛР3"""
    text = Path(path).read_text(encoding="utf-8")
    tokens = tokenize(normalize(text))
    freq = count_freq(tokens)
    for word, count in top_n(freq, top):
        print(f"{word}: {count}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Вывод файлов и анализ частот слов")
    sub = parser.add_subparsers(dest="command", required=True)

    cat_parser = sub.add_parser("cat", help="Вывести содержимое файла")
    cat_parser.add_argument("--input", required=True, help="Путь к входному файлу")
    cat_parser.add_argument("-n", action="store_true", help="Нумеровать строки")

    stats_parser = sub.add_parser("stats", help="Показать частоты слов")
    stats_parser.add_argument("--input", required=True, help="Путь к текстовому файлу")
    stats_parser.add_argument("--top", type=int, default=5, help="Количество слов (по умолчанию 5)")

    args = parser.parse_args()
    if args.command == "stats" and args.top <= 0:
        parser.error("--top должен быть положительным целым числом")

    try:
        if args.command == "cat":
            cat(args.input, args.n)
        elif args.command == "stats":
            stats(args.input, args.top)
    except FileNotFoundError:
        raise FileNotFoundError(f"Входной файл не найден: {args.input}")
    except UnicodeError:
        parser.error("Входной файл должен быть текстом в кодировке UTF-8")
    except OSError as error:
        parser.error(f"Не удалось прочитать файл: {error}")


if __name__ == "__main__":
    main()
```

### Краткое описание

`cat` открывает файл в UTF-8 и выводит строки. `enumerate(source, start=1)` задаёт номера с единицы. При включённом флаге `-n` перед строкой печатается номер.

`stats` читает текст и вызывает функции ЛР3 из `src.lib.text`: `normalize`, `tokenize`, `count_freq`, `top_n`. Результат сортируется по убыванию частоты, а при равенстве — по алфавиту. Выводятся первые `--top` слов; по умолчанию — пять. Если слов меньше, выводятся все найденные. Для пустого файла список пуст.

В `main` создаётся `ArgumentParser`. `add_subparsers` задаёт обязательную подкоманду, `add_argument` — её параметры, а `parse_args` разбирает аргументы запуска. Флаг `-n` использует `action="store_true"`: без флага значение `False`, с флагом — `True`.

### Параметры

| Подкоманда | Параметр | Назначение |
|---|---|---|
| `cat` | `--input` | Обязательный путь к входному файлу |
| `cat` | `-n` | Нумерация строк с единицы |
| `stats` | `--input` | Обязательный путь к тексту в UTF-8 |
| `stats` | `--top` | Положительное целое число; по умолчанию `5` |
| Обе | `--help` | Справка по подкоманде |

### Проверка cat

```bash
python -m src.lab06.cli_text cat --input data/samples/people.csv
python -m src.lab06.cli_text cat --input data/samples/people.csv -n
```

Результат с нумерацией:

```text
1: name,age,city
2: Алиса,22,Санкт-Петербург
3: Борис,25,Москва
4: Вера,20,
```

### Проверка stats

Входной файл `data/samples/people.txt`:

```text
Привет, мир! Привет!!!
```

Команда:

```bash
python -m src.lab06.cli_text stats --input data/samples/people.txt --top 5
```

Результат:

```text
привет: 2
мир: 1
```

### Справка

```bash
python -m src.lab06.cli_text --help
python -m src.lab06.cli_text cat --help
python -m src.lab06.cli_text stats --help
```

Вывод `cat -n`, `stats --top 5` и справки обеих подкоманд:

![Вывод cat, stats и справки](../../images/lab06/cli_text.png)

## Задание B — конвертеры данных

### Код cli_convert.py

```python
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
```

### Краткое описание

CLI вызывает готовые функции ЛР5: `json_to_csv`, `csv_to_json`, `csv_to_xlsx`. Форматы и содержимое данных обрабатываются этими функциями. `dest="input"` позволяет обратиться к аргументу `--in` через `args.input`, а `dest="output"` — к `--out` через `args.output`.

### Подкоманды и параметры

| Подкоманда | Вход | Результат | Функция ЛР5 |
|---|---|---|---|
| `json2csv` | JSON со списком словарей | CSV с заголовком | `json_to_csv` |
| `csv2json` | CSV с заголовком | JSON со списком словарей | `csv_to_json` |
| `csv2xlsx` | CSV с заголовком | Книга XLSX, лист `Sheet1` | `csv_to_xlsx` |

| Параметр | Назначение |
|---|---|
| `--in` | Обязательный путь к входному файлу |
| `--out` | Обязательный путь к результату |
| `--help` | Справка по выбранной подкоманде |

### Проверка JSON → CSV

```bash
python -m src.lab06.cli_convert json2csv --in data/samples/people.json --out data/out/people.csv
```

Результат — `data/out/people.csv`:

```csv
name,age,city
Алиса,22,Санкт-Петербург
Борис,25,Москва
Вера,20,
```

Отсутствующее в JSON поле `city` у Веры записывается как пустая ячейка.

### Проверка CSV → JSON

```bash
python -m src.lab06.cli_convert csv2json --in data/samples/people.csv --out data/out/people.json
```

Результат — список из трёх словарей. Первая запись:

```json
{
  "name": "Алиса",
  "age": "22",
  "city": "Санкт-Петербург"
}
```

CSV хранит текст, поэтому возраст сохраняется строкой

### Проверка CSV → XLSX

```bash
python -m src.lab06.cli_convert csv2xlsx --in data/samples/people.csv --out data/out/people.xlsx
```

Результат — `data/out/people.xlsx`. На листе `Sheet1` находятся заголовок и три записи, всего четыре строки и три столбца. Ячейки сохраняются как текст, ширина колонок подбирается по содержимому.

### Справка

```bash
python -m src.lab06.cli_convert --help
python -m src.lab06.cli_convert json2csv --help
python -m src.lab06.cli_convert csv2json --help
python -m src.lab06.cli_convert csv2xlsx --help
```

Запуск всех трёх конвертеров и справка по каждой подкоманде:

![Конвертации JSON, CSV, XLSX и справка](../../images/lab06/cli_convert.png)

На скриншоте код завершения `0` после каждой конвертации подтверждает успешное выполнение команды.

## Валидация и обработка ошибок

| Ситуация | Результат |
|---|---|
| Нет входного файла | `FileNotFoundError` с указанием пути |
| Нет подкоманды или обязательного аргумента | Ошибка и подсказка `argparse` |
| Неизвестная подкоманда или параметр | Ошибка и подсказка `argparse` |
| `--top` не является целым числом | Ошибка `argparse` при разборе аргумента |
| `--top` меньше или равен нулю | `parser.error` с требованием положительного числа |
| Текст не удаётся прочитать как UTF-8 | `parser.error` с сообщением о кодировке |
| Неверное расширение или структура JSON/CSV | `ValueError` функции ЛР5 передаётся в `parser.error` |
| Нет `openpyxl` при запуске `csv2xlsx` | `parser.error` с командой установки зависимостей |
| Другие ошибки чтения или записи | `parser.error` с описанием ошибки |
