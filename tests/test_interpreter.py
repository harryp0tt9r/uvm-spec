"""Проверки декодирования и интерпретации программ УВМ."""

import csv
from pathlib import Path

import pytest

from uvm.assembler import parse
from uvm.codec import DecodeError, assemble, decode
from uvm.interpreter import Machine
from uvm.interpreter_cli import main


def test_decode_restores_all_specification_fields():
    source = "load,0,486\nread,2,4\nwrite,255,6\nxor,6,7\n"
    program = assemble(parse(source))
    offset = 0
    instructions = []
    while offset < len(program):
        instruction, offset = decode(program, offset)
        instructions.append(instruction)
    assert instructions == parse(source)


@pytest.mark.parametrize("program", [b"", b"\x21", b"\x00\x00"])
def test_decode_rejects_invalid_binary(program):
    with pytest.raises(DecodeError):
        decode(program)


def test_load_read_and_write_copy_array():
    source = """load,0,100
read,0,1
write,200,1
load,0,101
read,0,1
write,201,1
"""
    initial_data = {100: 11, 101: 22}
    machine = Machine(assemble(parse(source)), initial_data)
    machine.run()
    assert machine.dump(200, 201) == [(200, 11), (201, 22)]
    assert machine.data[100] == initial_data[100]
    assert machine.data[101] == initial_data[101]


def test_xor_writes_to_c_and_preserves_b():
    source = """load,6,0b1010
load,7,0b1100
xor,6,7
write,200,7
write,201,6
"""
    machine = Machine(assemble(parse(source)))
    machine.run()
    assert machine.dump(200, 201) == [(200, 6), (201, 10)]


@pytest.mark.parametrize("example,vector", [
    ("xor_vector_1.csv", [0, 1, 2, 3, 4, 5, 6, 7, 8]),
    ("xor_vector_2.csv", [75, 0, 1, 74, 76, 127, 128, 255, 256]),
    ("xor_vector_3.csv", [2047, 1024, 512, 256, 128, 64, 32, 16, 8]),
])
def test_vector_program_stores_xor_in_separate_range(example, vector):
    path = Path(__file__).resolve().parents[1] / "examples" / example
    machine = Machine(assemble(parse(path.read_text(encoding="utf-8"))))
    machine.run()
    assert machine.dump(100, 108) == list(enumerate(vector, start=100))
    assert machine.dump(109, 117) == [
        (address, value ^ 75) for address, value in enumerate(vector, start=109)
    ]


def test_interpreter_cli_writes_verifiable_dump(tmp_path):
    program = tmp_path / "copy.bin"
    source = tmp_path / "copy.csv"
    data = tmp_path / "data.csv"
    initial_dump = tmp_path / "initial.csv"
    dump = tmp_path / "dump.csv"
    source.write_text(
        "load,0,100\nread,0,1\nwrite,200,1\n", encoding="utf-8"
    )
    program.write_bytes(assemble(parse(source.read_text(encoding="utf-8"))))
    data.write_text("100,12345\n", encoding="utf-8")
    result = main([
        str(program), str(dump), "199", "201", "--data", str(data),
        "--initial-dump", str(initial_dump), "100", "100",
    ])
    assert result == 0
    with initial_dump.open(encoding="utf-8", newline="") as dump_file:
        assert list(csv.reader(dump_file)) == [
            ["address", "value"],
            ["100", "12345"],
        ]
    with dump.open(encoding="utf-8", newline="") as dump_file:
        assert list(csv.reader(dump_file)) == [
            ["address", "value"],
            ["199", "0"],
            ["200", "12345"],
            ["201", "0"],
        ]
