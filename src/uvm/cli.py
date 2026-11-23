"""Интерфейс командной строки ассемблера, этап 1."""

import argparse
import sys

from .assembler import format_instruction, parse_file


def build_parser():
    """Создаёт разборщик аргументов ассемблера."""
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер УВМ, вариант 5, этап 1",
    )
    parser.add_argument("source", help="путь к исходному CSV-файлу")
    parser.add_argument("output", help="путь к будущему двоичному результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="вывести промежуточное представление программы",
    )
    return parser


def main(argv=None):
    """Разбирает программу и выводит её промежуточное представление."""
    args = build_parser().parse_args(argv)
    try:
        instructions = parse_file(args.source)
    except (OSError, ValueError) as error:
        print(f"uvm: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            print(format_instruction(instruction))
    print(f"Команд прочитано: {len(instructions)}")
    print(f"Выходной файл (будет использован на этапе 2): {args.output}")
    return 0
