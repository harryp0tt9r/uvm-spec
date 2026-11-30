"""Интерфейс командной строки интерпретатора, этап 3."""

import argparse
import csv
import sys
from pathlib import Path

from .assembler import parse_number
from .interpreter import Machine


DATA_FIELD_COUNT = 2


def build_parser():
    """Создаёт разборщик аргументов интерпретатора."""
    parser = argparse.ArgumentParser(
        prog="uvm-interpreter",
        description="Интерпретатор УВМ, вариант 5, этап 3",
    )
    parser.add_argument("program", help="путь к двоичной программе")
    parser.add_argument("dump", help="путь к CSV-дампу памяти")
    parser.add_argument("start", type=int, help="первый адрес дампа")
    parser.add_argument("end", type=int, help="последний адрес дампа")
    parser.add_argument(
        "--data",
        help="CSV с исходными данными в формате адрес,значение",
    )
    parser.add_argument(
        "--initial-dump",
        nargs=3,
        metavar=("PATH", "START", "END"),
        help="сохранить дамп памяти до выполнения программы",
    )
    return parser


def load_data(path):
    """Читает исходные значения памяти данных из CSV-файла."""
    if path is None:
        return {}
    data = {}
    with Path(path).open(encoding="utf-8", newline="") as source:
        for line_number, row in enumerate(csv.reader(source), 1):
            if not row or not any(cell.strip() for cell in row):
                continue
            if row[0].lstrip().startswith("#"):
                continue
            if len(row) != DATA_FIELD_COUNT:
                raise ValueError(
                    f"строка {line_number}: ожидаются адрес,значение"
                )
            try:
                address = parse_number(row[0])
                value = parse_number(row[1])
            except ValueError as error:
                raise ValueError(f"строка {line_number}: {error}") from error
            data[address] = value
    return data


def write_dump(path, rows):
    """Записывает диапазон памяти в CSV с заголовком."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as dump_file:
        writer = csv.writer(dump_file)
        writer.writerow(["address", "value"])
        writer.writerows(rows)


def write_initial_dump(machine, option):
    """Сохраняет исходное состояние заданного диапазона памяти."""
    if option is None:
        return
    path, start, end = option
    rows = machine.dump(parse_number(start), parse_number(end))
    write_dump(path, rows)


def main(argv=None):
    """Выполняет двоичную программу и сохраняет дамп памяти данных."""
    args = build_parser().parse_args(argv)
    try:
        program = Path(args.program).read_bytes()
        machine = Machine(program, load_data(args.data))
        write_initial_dump(machine, args.initial_dump)
        machine.run()
        rows = machine.dump(args.start, args.end)
        write_dump(args.dump, rows)
    except (OSError, ValueError) as error:
        print(f"uvm-interpreter: {error}", file=sys.stderr)
        return 1
    print("Выполнение завершено")
    print(f"Дамп памяти {args.start}..{args.end}: {args.dump}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
