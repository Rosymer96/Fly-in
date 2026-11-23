import sys
from collections.abc import Sequence

from cli_arguments import CliArguments
from parser import MapError, MapParser
from pathfinding import Planner, PlanningError
from simulator import Simulator
from turn_formatter import TurnFormatter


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
        for report in reports:
            print(TurnFormatter.format_movements(report))
        return 0


if __name__ == "__main__":
    sys.exit(FlyIn().run(sys.argv[1:]))
