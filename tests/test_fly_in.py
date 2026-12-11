import sys
from pathlib import Path

import pytest

from cli_arguments import CliArguments
from fly_in import FlyIn
from simulation import Movement, TurnReport
from turn_formatter import TurnFormatter

LINE = (
    "nb_drones: 2\n"
    "start_hub: s 0 0\n"
    "hub: m 1 0\n"
    "end_hub: e 2 0\n"
    "connection: s-m\n"
    "connection: m-e\n"
)


def write_map(tmp_path: Path, text: str) -> str:
    map_file = tmp_path / "map.txt"
    map_file.write_text(text)
    return str(map_file)


def test_formatter_joins_movements_with_spaces() -> None:
    report = TurnReport(
        1,
        (Movement(1, "roof1", "roof1"), Movement(2, "a-b", "b")),
        (),
        (),
    )
    assert TurnFormatter.format_movements(report) == "D1-roof1 D2-a-b"


def test_cli_reads_the_map_path() -> None:
    assert CliArguments.parse(["map.txt"]).map_path == "map.txt"


def test_cli_plain_flag_is_off_by_default() -> None:
    assert not CliArguments.parse(["map.txt"]).plain
    assert CliArguments.parse(["map.txt", "--plain"]).plain


def test_output_is_colored_in_a_terminal(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.delenv("NO_COLOR", raising=False)
    FlyIn().run([write_map(tmp_path, LINE)])
    out = capsys.readouterr().out
    assert "SIMULATION — 2 drones" in out
    assert "\033[" in out
    assert "Completed in 3 turns." in out


def test_plain_flag_keeps_the_subject_format_in_a_terminal(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    FlyIn().run([write_map(tmp_path, LINE), "--plain"])
    assert capsys.readouterr().out == "D1-m\nD1-e D2-m\nD2-e\n"


def test_no_color_variable_keeps_the_subject_format(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setenv("NO_COLOR", "1")
    FlyIn().run([write_map(tmp_path, LINE)])
    assert capsys.readouterr().out == "D1-m\nD1-e D2-m\nD2-e\n"


def test_cli_without_map_exits_with_usage() -> None:
    with pytest.raises(SystemExit) as info:
        CliArguments.parse([])
    assert info.value.code == 2


def test_program_prints_one_line_per_turn(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = FlyIn().run([write_map(tmp_path, LINE)])
    assert status == 0
    assert capsys.readouterr().out == "D1-m\nD1-e D2-m\nD2-e\n"


def test_missing_file_gives_a_clear_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = FlyIn().run([str(tmp_path / "nope.txt")])
    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "Cannot read map file" in captured.err


def test_map_error_reports_the_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = FlyIn().run([write_map(tmp_path, "nb_drones: x\n")])
    assert status == 1
    assert "Line 1" in capsys.readouterr().err


def test_disconnected_map_gives_a_clear_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    text = (
        "nb_drones: 1\n"
        "start_hub: s 0 0\n"
        "end_hub: e 5 0\n"
    )
    status = FlyIn().run([write_map(tmp_path, text)])
    assert status == 1
    assert "no route" in capsys.readouterr().err
