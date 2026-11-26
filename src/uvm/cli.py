"""Интерфейс командной строки ассемблера, этап 2."""

import argparse
import sys
from pathlib import Path

from .assembler import format_instruction, parse_file
from .codec import assemble, encode, format_bytes


def build_parser():
    """Создаёт разборщик аргументов ассемблера."""
    parser = argparse.ArgumentParser(
        prog="uvm",
        description="Ассемблер УВМ, вариант 5, этап 2",
    )
    parser.add_argument("source", help="путь к исходному CSV-файлу")
    parser.add_argument("output", help="путь к двоичному результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="вывести поля и байты каждой команды",
    )
    return parser


def main(argv=None):
    """Ассемблирует CSV-программу и записывает двоичный файл."""
    args = build_parser().parse_args(argv)
    try:
        instructions = parse_file(args.source)
        program = assemble(instructions)
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(program)
    except (OSError, ValueError) as error:
        print(f"uvm: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            print(format_instruction(instruction))
            print(format_bytes(encode(instruction)))
    print(f"Команд прочитано: {len(instructions)}")
    print(f"Размер двоичного файла: {len(program)} байт")
    print(f"Выходной файл: {args.output}")
    return 0
