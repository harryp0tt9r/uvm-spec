"""Проверки формирования машинного кода этапа 2."""

import pytest

from uvm.assembler import parse
from uvm.codec import assemble, encode, format_bytes
from uvm.model import Instruction, Opcode


SPECIFICATION = """load,0,486
read,2,4
write,255,6
xor,6,7
"""


@pytest.mark.parametrize("source, expected", [
    ("load,0,486", bytes.fromhex("21 CC 03")),
    ("read,2,4", bytes.fromhex("82 08")),
    ("write,255,6", bytes.fromhex("CD 3F 00 00 30")),
    ("xor,6,7", bytes.fromhex("BD 0F")),
])
def test_specification_bytes(source, expected):
    assert encode(parse(source)[0]) == expected


def test_program_is_concatenation_of_little_endian_commands():
    expected = bytes.fromhex("21 CC 03 82 08 CD 3F 00 00 30 BD 0F")
    assert assemble(parse(SPECIFICATION)) == expected


def test_format_bytes_uses_specification_notation():
    instruction = Instruction(Opcode.LOAD, 0, 486)
    assert format_bytes(encode(instruction)) == "0x21, 0xCC, 0x03"
