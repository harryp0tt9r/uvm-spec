"""Проверки CSV-ассемблера и его интерфейса командной строки."""

import pytest

from uvm.assembler import AssemblyError, parse
from uvm.cli import main


SPECIFICATION = """load,0,486
read,2,4
write,255,6
xor,6,7
"""


def test_specification_fields():
    fields = [item.fields for item in parse(SPECIFICATION)]
    assert fields == [
        {"A": 33, "B": 0, "C": 486},
        {"A": 2, "B": 2, "C": 4},
        {"A": 13, "B": 255, "C": 6},
        {"A": 61, "B": 6, "C": 7},
    ]


def test_comments_blank_lines_and_hex_numbers():
    code = "# comment\n\nload, 1, 0x4B\n"
    assert parse(code)[0].fields == {"A": 33, "B": 1, "C": 75}


@pytest.mark.parametrize("source", [
    "load,0\n",
    "unknown,0,1\n",
    "load,8,1\n",
    "load,0,2048\n",
    "load,0,nope\n",
])
def test_invalid_source(source):
    with pytest.raises(AssemblyError):
        parse(source)


def test_cli_test_mode(tmp_path, capsys):
    source = tmp_path / "program.csv"
    output_path = tmp_path / "build" / "program.bin"
    source.write_text(SPECIFICATION, encoding="utf-8")
    result = main([str(source), str(output_path), "--test"])
    output = capsys.readouterr().out
    assert result == 0
    assert "A=33, B=0, C=486" in output
    assert "0x21, 0xCC, 0x03" in output
    assert "0xBD, 0x0F" in output
    assert "Размер двоичного файла: 12 байт" in output
    assert output_path.read_bytes() == bytes.fromhex(
        "21 CC 03 82 08 CD 3F 00 00 30 BD 0F"
    )
