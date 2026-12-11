import os
import sys
from collections.abc import Sequence

from cli_arguments import CliArguments
from parser import MapError, MapParser
from pathfinding import Planner, PlanningError
from simulator import Simulator
from turn_formatter import TurnFormatter
from visual import TerminalRenderer


class FlyIn:
    """The program: read the map, plan the drones, run and print."""

    def run(self, argv: Sequence[str]) -> int:
        """Run the whole program.

        Errors in the map, or a map without a route, are reported on
        stderr with a clear message instead of a traceback.

        Args:
            argv: the command-line arguments, without the program name.

        Returns:
            The exit status: 0 on success, 1 if the map cannot be run.
        """
        arguments = CliArguments.parse(argv)
        try:
            graph, nb_drones = MapParser().parse(arguments.map_path)
            paths = Planner(graph, nb_drones).plan_all()
            reports = Simulator(graph, paths).run()
        except (MapError, PlanningError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        except ValueError as error:
            print(f"Internal error: invalid plan ({error})", file=sys.stderr)
            return 1
        if self._wants_visual(arguments):
            renderer = TerminalRenderer(graph)
            print(renderer.render_simulation(reports, nb_drones))
        else:
            for report in reports:
                print(TurnFormatter.format_movements(report))
        return 0

    @staticmethod
    def _wants_visual(arguments: CliArguments) -> bool:
        """Decide whether to draw the colored view or the plain lines.

        The colored view is used only when stdout is a terminal, the
        NO_COLOR variable is not set and ``--plain`` was not given; in
        any other case the output is exactly the subject's format.

        Args:
            arguments: the command-line options.

        Returns:
            True for the colored view, False for the plain lines.
        """
        return (
            not arguments.plain
            and sys.stdout.isatty()
            and "NO_COLOR" not in os.environ
        )


if __name__ == "__main__":
    sys.exit(FlyIn().run(sys.argv[1:]))
