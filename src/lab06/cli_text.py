import argparse
from pathlib import Path

from src.lib.text import normalize, tokenize, count_freq, top_n


def cat(path: str, number: bool = False) -> None:
    """Выводит строки файла, при необходимости с номерами."""
    with Path(path).open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if number:
                print(f"{line_number}: ", end="")
            print(line, end="")


def stats(path: str, top: int = 5) -> None:
    """Выводит наиболее частые слова с помощью функций из ЛР3."""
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
