from collections.abc import Sequence
from typing import ClassVar

from models import Graph
from simulation import Movement, TurnReport

from .color_palette import ColorPalette


class TerminalRenderer:
    """Draws the whole simulation in the terminal, using the map colors.

    It only reads reports and the graph, so it can be replaced by
    another renderer without touching the simulation.
    """

    # Drones listed in the start line before the rest is shown as "+N".
    MAX_LISTED_DRONES: ClassVar[int] = 8
    # Width of the header and footer rules.
    WIDTH: ClassVar[int] = 60
    _RULE: ClassVar[str] = "═"
    _GAP: ClassVar[str] = "    "

    def __init__(self, graph: Graph) -> None:
        """Keep the graph to look up the color of each zone.

        Args:
            graph: the network the drones fly through.
        """
        self._graph: Graph = graph

    def render_simulation(
        self, reports: Sequence[TurnReport], nb_drones: int
    ) -> str:
        """Draw the header, the start, every turn and the footer.

        Args:
            reports: one report per turn, in order.
            nb_drones: how many drones take part (all start together).

        Returns:
            The full text to print: a header with the number of drones,
            one line per turn, and a footer with the number of turns.
        """
        turns = self._count(len(reports), "turn")
        rule = ColorPalette.paint(self._RULE * self.WIDTH, "cyan")
        title = f"SIMULATION — {self._count(nb_drones, 'drone')}"
        margin = " " * max(0, (self.WIDTH - len(title)) // 2)
        lines = [
            rule,
            margin + ColorPalette.paint(title, "cyan", bold=True),
            rule,
            "",
            self._start_line(nb_drones),
            "",
        ]
        lines.extend(self.render_turn(report) for report in reports)
        lines.extend([
            "",
            rule,
            ColorPalette.paint(
                f"  Completed in {turns}.", "green", bold=True
            ),
            rule,
        ])
        return "\n".join(lines)

    def render_turn(self, report: TurnReport) -> str:
        """Draw one turn: its number and its movements.

        Args:
            report: the report of the turn.

        Returns:
            One line, ``Turn <n>:`` followed by the movements, each in
            the color of its destination zone.
        """
        label = ColorPalette.paint(f"Turn {report.turn:>3}:", "cyan")
        movements = self._GAP.join(self._movement(m) for m in report.movements)
        return f"{label}  {movements}"

    def _start_line(self, nb_drones: int) -> str:
        """Draw the drones waiting in the start zone before turn 1.

        Args:
            nb_drones: how many drones there are.

        Returns:
            The text ``Start (<zone>):`` in the color of the start zone
            (no color if it has none) and the drones, cut with +N when
            they do not fit in `MAX_LISTED_DRONES`.
        """
        limit = self.MAX_LISTED_DRONES
        shown = " ".join(
            ColorPalette.paint(f"D{i}", None, bold=True)
            for i in range(1, min(nb_drones, limit) + 1)
        )
        if nb_drones > limit:
            shown += f" +{nb_drones - limit}"
        name = self._graph.start.name
        label = ColorPalette.paint(f"Start ({name}):", self._color_of(name))
        return f"{label}  {shown}"

    def _color_of(self, zone_name: str) -> str | None:
        """Return the color of a zone, or None if it has none.

        Args:
            zone_name: name of the zone.

        Returns:
            The color written in the map, or None.
        """
        zone = self._graph.zones.get(zone_name)
        return None if zone is None else zone.color

    def _movement(self, movement: Movement) -> str:
        """Draw one movement; drones in flight are shown faded.

        Args:
            movement: the movement to draw.

        Returns:
            The text D<id>-<target>: the drone id is bold, the dash is
            plain, and the target takes the color of the zone (bold
            for a zone, faded and not bold for a connection in flight).
        """
        drone = ColorPalette.paint(f"D{movement.drone_id}", None, bold=True)
        target = ColorPalette.paint(
            movement.target,
            self._color_of(movement.zone),
            dim=movement.in_flight,
            bold=not movement.in_flight,
        )
        return f"{drone}-{target}"

    @staticmethod
    def _count(amount: int, noun: str) -> str:
        """Write an amount with its noun in singular or plural.

        Args:
            amount: the number.
            noun: the noun in singular.

        Returns:
            For example ``1 turn`` or ``5 turns``.
        """
        return f"{amount} {noun}{'' if amount == 1 else 's'}"
