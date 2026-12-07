"""Модель памяти и цикл интерпретации УВМ варианта 5."""

from .codec import decode
from .model import Opcode


REGISTER_COUNT = 8
MAX_ADDRESS = (1 << 29) - 1


class ExecutionError(ValueError):
    """Ошибка выполнения двоичной программы."""


class Machine:
    """Содержит раздельные память команд, регистры и память данных."""

    def __init__(self, program, initial_data=None):
        """Создаёт УВМ с неизменяемой памятью команд и исходными данными."""
        self.program = bytes(program)
        self.registers = [0] * REGISTER_COUNT
        self.data = dict(initial_data or {})
        for address in self.data:
            check_address(address)

    def execute(self, instruction):
        """Выполняет одну команду промежуточного представления."""
        if instruction.opcode == Opcode.LOAD:
            self.registers[instruction.b] = instruction.c
        elif instruction.opcode == Opcode.READ:
            address = self.registers[instruction.b]
            self.registers[instruction.c] = self.data.get(address, 0)
        elif instruction.opcode == Opcode.WRITE:
            self.data[instruction.b] = self.registers[instruction.c]
        elif instruction.opcode == Opcode.XOR:
            self.registers[instruction.c] ^= self.registers[instruction.b]
        else:
            raise ExecutionError(
                f"операция {instruction.opcode.name.lower()} пока не поддержана"
            )

    def run(self):
        """Декодирует и выполняет команды до конца памяти программы."""
        offset = 0
        while offset < len(self.program):
            instruction, next_offset = decode(self.program, offset)
            try:
                self.execute(instruction)
            except ExecutionError as error:
                raise ExecutionError(
                    f"смещение {offset}: {error}"
                ) from error
            offset = next_offset

    def dump(self, start, end):
        """Возвращает пары адрес-значение для включительного диапазона."""
        check_address(start)
        check_address(end)
        if start > end:
            raise ValueError("начало диапазона не должно превышать его конец")
        return [(address, self.data.get(address, 0))
                for address in range(start, end + 1)]


def check_address(address):
    """Проверяет адрес памяти данных."""
    if not 0 <= address <= MAX_ADDRESS:
        raise ValueError(f"адрес должен быть в диапазоне 0..{MAX_ADDRESS}")
