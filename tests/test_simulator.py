from pathlib import Path as FilePath

import pytest

from models import Graph
from parser import MapParser
from pathfinding import Move, Path, Planner
from simulation import ResourceUsage, TurnReport
from simulator import Simulator


def build(tmp_path: FilePath, nb_drones: int, body: str) -> Graph:
    """Write a map with the given drones and body, and parse it."""
    map_file = tmp_path / "map.txt"
    map_file.write_text(f"nb_drones: {nb_drones}\n" + body)
    graph, _ = MapParser().parse(str(map_file))
    return graph


def simulate(graph: Graph, nb_drones: int) -> list[TurnReport]:
    paths = Planner(graph, nb_drones).plan_all()
    return Simulator(graph, paths).run()


def lines(reports: list[TurnReport]) -> list[str]:
    """Format the movements like the subject: 'D1-m D2-e'."""
    return [
        " ".join(f"D{m.drone_id}-{m.target}" for m in report.movements)
        for report in reports
    ]


def usage(items: tuple[ResourceUsage, ...], name: str) -> ResourceUsage:
    return next(item for item in items if item.name == name)


LINE = (
    "start_hub: s 0 0\n"
    "hub: m 1 0\n"
    "end_hub: e 2 0\n"
    "connection: s-m\n"
    "connection: m-e\n"
)

RESTRICTED = (
    "start_hub: s 0 0\n"
    "hub: r 1 0 [zone=restricted]\n"
    "end_hub: e 2 0\n"
    "connection: s-r\n"
    "connection: r-e\n"
)


def test_single_drone_output(tmp_path: FilePath) -> None:
    reports = simulate(build(tmp_path, 1, LINE), 1)
    assert lines(reports) == ["D1-m", "D1-e"]


def test_idle_and_delivered_drones_are_omitted(tmp_path: FilePath) -> None:
    reports = simulate(build(tmp_path, 2, LINE), 2)
    assert lines(reports) == ["D1-m", "D1-e D2-m", "D2-e"]


def test_restricted_zone_shows_the_connection_in_flight(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 1, RESTRICTED), 1)
    assert lines(reports) == ["D1-s-r", "D1-r", "D1-e"]


def test_total_turns_is_the_latest_arrival(tmp_path: FilePath) -> None:
    graph = build(tmp_path, 3, LINE)
    paths = Planner(graph, 3).plan_all()
    assert Simulator(graph, paths).total_turns == 4


def test_no_drones_means_no_turns(tmp_path: FilePath) -> None:
    graph = build(tmp_path, 1, LINE)
    assert Simulator(graph, []).run() == []


def test_normal_move_counts_on_the_link_in_its_turn(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 1, LINE), 1)
    assert usage(reports[0].links, "s-m") == ResourceUsage("s-m", 1, 1)
    assert usage(reports[0].links, "m-e").used == 0
    assert usage(reports[1].links, "s-m").used == 0
    assert usage(reports[1].links, "m-e").used == 1


def test_restricted_move_counts_on_the_link_for_two_turns(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 1, RESTRICTED), 1)
    assert usage(reports[0].links, "s-r").used == 1
    assert usage(reports[1].links, "s-r").used == 1
    assert usage(reports[2].links, "s-r").used == 0


def test_zone_usage_is_measured_at_the_end_of_the_turn(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 2, LINE), 2)
    assert usage(reports[0].zones, "m") == ResourceUsage("m", 1, 1, (1,))
    assert usage(reports[1].zones, "m").used == 1
    assert usage(reports[2].zones, "m").used == 0


def test_start_zone_empties_as_drones_leave(tmp_path: FilePath) -> None:
    reports = simulate(build(tmp_path, 2, LINE), 2)
    assert usage(reports[0].zones, "s") == ResourceUsage("s", 1, None, (2,))
    assert usage(reports[1].zones, "s").used == 0


def test_end_zone_counts_a_drone_only_in_its_arrival_turn(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 2, LINE), 2)
    assert usage(reports[1].zones, "e") == ResourceUsage("e", 1, None, (1,))
    assert usage(reports[2].zones, "e").used == 1
    assert usage(reports[0].zones, "e").used == 0


def test_waiting_drone_is_listed_in_its_zone_but_not_in_movements(
    tmp_path: FilePath,
) -> None:
    reports = simulate(build(tmp_path, 2, LINE), 2)
    assert [m.drone_id for m in reports[0].movements] == [1]
    assert usage(reports[0].zones, "s").drones == (2,)


def test_zone_drones_are_sorted_by_id(tmp_path: FilePath) -> None:
    reports = simulate(build(tmp_path, 3, LINE), 3)
    assert usage(reports[0].zones, "s").drones == (2, 3)


def test_run_can_be_repeated(tmp_path: FilePath) -> None:
    graph = build(tmp_path, 3, LINE)
    simulator = Simulator(graph, Planner(graph, 3).plan_all())
    assert simulator.run() == simulator.run()


def test_a_plan_over_capacity_is_detected(tmp_path: FilePath) -> None:
    graph = build(tmp_path, 2, LINE)
    start, mid = graph.zones["s"], graph.zones["m"]
    link = graph.connections[0]
    same_move = Path([Move(link, mid, 1), Move(graph.connections[1],
                                               graph.zones["e"], 2)])
    other = Path([Move(link, mid, 1), Move(graph.connections[1],
                                           graph.zones["e"], 2)])
    assert start.capacity is None
    with pytest.raises(ValueError):
        Simulator(graph, [same_move, other]).run()


def test_subject_output_example(tmp_path: FilePath) -> None:
    body = (
        "start_hub: start 0 0\n"
        "hub: roof1 1 0\n"
        "hub: roof2 2 0\n"
        "hub: corridorA 1 1\n"
        "hub: tunnelB 2 1\n"
        "end_hub: goal 3 0\n"
        "connection: start-roof1\n"
        "connection: roof1-roof2\n"
        "connection: roof2-goal\n"
        "connection: start-corridorA\n"
        "connection: corridorA-tunnelB\n"
        "connection: tunnelB-goal\n"
    )
    reports = simulate(build(tmp_path, 2, body), 2)
    assert lines(reports) == [
        "D1-roof1 D2-corridorA",
        "D1-roof2 D2-tunnelB",
        "D1-goal D2-goal",
    ]
