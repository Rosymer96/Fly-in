import re
from pathlib import Path

from models import Graph
from parser import MapParser
from pathfinding import Planner
from simulation import TurnReport
from simulator import Simulator
from turn_formatter import TurnFormatter
from visual import TerminalRenderer

ANSI = re.compile(r"\033\[[0-9;]*m")


def strip(text: str) -> str:
    """Remove the ANSI escape codes of a text."""
    return ANSI.sub("", text)


def run(
    tmp_path: Path, nb_drones: int, body: str
) -> tuple[Graph, list[TurnReport]]:
    """Parse a map, plan it and simulate it."""
    map_file = tmp_path / "map.txt"
    map_file.write_text(f"nb_drones: {nb_drones}\n" + body)
    graph, _ = MapParser().parse(str(map_file))
    paths = Planner(graph, nb_drones).plan_all()
    return graph, Simulator(graph, paths).run()


COLORED = (
    "start_hub: s 0 0 [color=green]\n"
    "hub: r 1 0 [zone=restricted color=Red]\n"
    "end_hub: e 2 0 [color=blue]\n"
    "connection: s-r\n"
    "connection: r-e\n"
)

UNCOLORED = (
    "start_hub: s 0 0\n"
    "hub: m 1 0\n"
    "end_hub: e 2 0\n"
    "connection: s-m\n"
    "connection: m-e\n"
)


def test_text_without_ansi_has_the_subject_movements(tmp_path: Path) -> None:
    graph, reports = run(tmp_path, 2, COLORED)
    renderer = TerminalRenderer(graph)
    for report in reports:
        line = strip(renderer.render_turn(report))
        movements = line.split(":", 1)[1].strip().split("    ")
        assert " ".join(movements) == TurnFormatter.format_movements(report)


def test_simulation_has_header_start_turns_and_footer(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 2, UNCOLORED)
    text = strip(TerminalRenderer(graph).render_simulation(reports, 2))
    lines = text.split("\n")
    assert "SIMULATION — 2 drones" in lines[1]
    assert "turn" not in lines[1]
    assert "Start (s):  D1 D2" in text
    assert "Turn   1:  D1-m" in lines
    assert "Turn   2:  D1-e    D2-m" in lines
    assert "Turn   3:  D2-e" in lines
    assert lines[-2] == "  Completed in 3 turns."


def test_singular_nouns_for_one_drone_and_one_turn(tmp_path: Path) -> None:
    body = "start_hub: s 0 0\nend_hub: e 1 0\nconnection: s-e\n"
    graph, reports = run(tmp_path, 1, body)
    text = strip(TerminalRenderer(graph).render_simulation(reports, 1))
    assert "SIMULATION — 1 drone" in text
    assert "Completed in 1 turn." in text


def test_movement_is_painted_with_the_color_of_its_zone(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 1, COLORED)
    line = TerminalRenderer(graph).render_turn(reports[-1])
    assert line.endswith("\033[1mD1\033[0m-\033[1;34me\033[0m")


def test_flight_is_painted_faded_with_the_destination_color(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 1, COLORED)
    line = TerminalRenderer(graph).render_turn(reports[0])
    assert line.endswith("\033[1mD1\033[0m-\033[2;31ms-r\033[0m")


def test_unknown_color_does_not_crash_and_is_not_painted(
    tmp_path: Path,
) -> None:
    body = COLORED.replace("color=blue", "color=rainbow")
    graph, reports = run(tmp_path, 1, body)
    line = TerminalRenderer(graph).render_turn(reports[-1])
    assert line.endswith("\033[1mD1\033[0m-\033[1me\033[0m")


def test_zone_without_color_is_not_painted(tmp_path: Path) -> None:
    graph, reports = run(tmp_path, 1, UNCOLORED)
    line = TerminalRenderer(graph).render_turn(reports[0])
    assert line.endswith("\033[1mD1\033[0m-\033[1mm\033[0m")


def test_start_label_uses_the_color_of_the_start_zone(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 1, COLORED)
    text = TerminalRenderer(graph).render_simulation(reports, 1)
    assert "\033[32mStart (s):\033[0m  \033[1mD1\033[0m" in text


def test_start_label_has_no_color_if_the_zone_has_none(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 1, UNCOLORED)
    text = TerminalRenderer(graph).render_simulation(reports, 1)
    assert "\nStart (s):  \033[1mD1\033[0m\n" in text


def test_header_and_footer_are_bold(tmp_path: Path) -> None:
    graph, reports = run(tmp_path, 2, UNCOLORED)
    lines = TerminalRenderer(graph).render_simulation(reports, 2).split("\n")
    assert lines[1].strip() == "\033[1;36mSIMULATION — 2 drones\033[0m"
    assert lines[-2] == "\033[1;32m  Completed in 3 turns.\033[0m"


def test_many_drones_in_the_start_line_are_cut_with_plus_n(
    tmp_path: Path,
) -> None:
    graph, reports = run(tmp_path, 12, UNCOLORED)
    text = strip(TerminalRenderer(graph).render_simulation(reports, 12))
    limit = TerminalRenderer.MAX_LISTED_DRONES
    expected = " ".join(f"D{i}" for i in range(1, limit + 1))
    assert f"Start (s):  {expected} +{12 - limit}" in text
