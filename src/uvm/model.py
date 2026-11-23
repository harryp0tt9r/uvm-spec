"""Модель промежуточного представления УВМ варианта 5."""

from dataclasses import dataclass
from enum import IntEnum


class Opcode(IntEnum):
    """Коды операций из спецификации."""

    LOAD = 33
    READ = 2
    WRITE = 13
    XOR = 61


@dataclass(frozen=True)
class Instruction:
    """Команда в промежуточном представлении."""

    opcode: Opcode
    b: int
    c: int

    @property
    def fields(self):
        """Возвращает именованные поля A, B и C."""
        return {"A": int(self.opcode), "B": self.b, "C": self.c}


FIELD_LIMITS = {
    Opcode.LOAD: (3, 11),
    Opcode.READ: (3, 3),
    Opcode.WRITE: (29, 3),
    Opcode.XOR: (3, 3),
}


def validate(instruction):
    """Проверяет диапазоны полей команды."""
    b_bits, c_bits = FIELD_LIMITS[instruction.opcode]
    check_field(instruction.b, b_bits, "B")
    check_field(instruction.c, c_bits, "C")


def check_field(value, bits, name):
    """Проверяет, помещается ли беззнаковое поле в отведённые биты."""
    if not 0 <= value < (1 << bits):
        maximum = (1 << bits) - 1
        raise ValueError(f"поле {name} должно быть в диапазоне 0..{maximum}")
