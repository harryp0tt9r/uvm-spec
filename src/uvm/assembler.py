"""Разбор CSV-ассемблера в промежуточное представление."""

import csv
import io
from pathlib import Path

from .model import Opcode, Instruction, validate


MNEMONICS = {
    "load": Opcode.LOAD,
    "read": Opcode.READ,
    "write": Opcode.WRITE,
    "xor": Opcode.XOR,
}
INSTRUCTION_FIELD_COUNT = 3


class AssemblyError(ValueError):
    """Ошибка исходной программы с указанием номера строки."""


def parse(source):
    """Преобразует CSV-текст в список команд."""
    instructions = []
    reader = csv.reader(io.StringIO(source), skipinitialspace=True)
    for line_number, row in enumerate(reader, 1):
        if not row or not any(cell.strip() for cell in row):
            continue
        if row[0].lstrip().startswith("#"):
            continue
        instructions.append(parse_row(row, line_number))
    return instructions


def parse_row(row, line_number):
    """Разбирает одну CSV-запись."""
    try:
        if len(row) != INSTRUCTION_FIELD_COUNT:
            raise ValueError("ожидаются три поля: операция,B,C")
        mnemonic = row[0].strip().lower()
        if mnemonic not in MNEMONICS:
            raise ValueError(f"неизвестная операция '{mnemonic}'")
        b = parse_number(row[1])
        c = parse_number(row[2])
        instruction = Instruction(MNEMONICS[mnemonic], b, c)
        validate(instruction)
        return instruction
    except ValueError as error:
        raise AssemblyError(f"строка {line_number}: {error}") from error


def parse_number(text):
    """Принимает десятичное число или запись с основанием 0x/0b/0o."""
    try:
        return int(text.strip(), 0)
    except ValueError as error:
        raise ValueError(f"некорректное число '{text.strip()}'") from error


def parse_file(source_path):
    """Читает и разбирает исходный файл в кодировке UTF-8."""
    source = Path(source_path).read_text(encoding="utf-8")
    return parse(source)


def format_instruction(instruction):
    """Форматирует промежуточное представление для режима тестирования."""
    fields = instruction.fields
    return ", ".join(f"{key}={value}" for key, value in fields.items())
