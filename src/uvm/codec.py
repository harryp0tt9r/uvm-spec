"""Преобразование промежуточного представления в машинный код."""

from .model import FIELD_LIMITS, validate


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
