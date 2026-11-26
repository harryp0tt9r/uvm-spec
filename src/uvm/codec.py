"""Кодирование и декодирование машинного представления команд."""

from .model import FIELD_LIMITS, Instruction, Opcode, validate


class DecodeError(ValueError):
    """Ошибка структуры двоичной программы."""


COMMAND_SIZES = {
    33: 3,
    2: 2,
    13: 5,
    61: 2,
}


def encode(instruction):
    """Кодирует поля команды в последовательность little-endian."""
    validate(instruction)
    b_bits, _ = FIELD_LIMITS[instruction.opcode]
    value = int(instruction.opcode)
    value |= instruction.b << 6
    value |= instruction.c << (6 + b_bits)
    size = COMMAND_SIZES[int(instruction.opcode)]
    return value.to_bytes(size, byteorder="little")


def assemble(instructions):
    """Объединяет машинный код последовательности команд."""
    return b"".join(encode(instruction) for instruction in instructions)


def format_bytes(data):
    """Форматирует байты как в тестах спецификации УВМ."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def decode(program, offset=0):
    """Читает команду и возвращает её вместе со смещением следующей."""
    if offset >= len(program):
        raise DecodeError("неожиданный конец программы")
    opcode_value = program[offset] & 0x3F
    try:
        opcode = Opcode(opcode_value)
        size = COMMAND_SIZES[opcode_value]
        b_bits, c_bits = FIELD_LIMITS[opcode]
    except (ValueError, KeyError) as error:
        raise DecodeError(
            f"неизвестный код операции {opcode_value} по смещению {offset}"
        ) from error
    end = offset + size
    if end > len(program):
        raise DecodeError(f"обрезанная команда по смещению {offset}")
    value = int.from_bytes(program[offset:end], byteorder="little")
    b = (value >> 6) & ((1 << b_bits) - 1)
    c = (value >> (6 + b_bits)) & ((1 << c_bits) - 1)
    return Instruction(opcode, b, c), end
