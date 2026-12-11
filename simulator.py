from collections.abc import Callable, Sequence

from models import Graph
from pathfinding import Move, Path
from simulation import Drone, Movement, ResourceUsage, TurnReport


class Simulator:
    """Replays the planned paths turn by turn and reports each turn.

    The simulator prints nothing: it returns TurnReport objects for the
    formatter and the renderer. Zones and connections track who is in
    them, so a plan that breaks a capacity raises an error here even if
    the planner made a mistake.
    """

    def __init__(self, graph: Graph, paths: Sequence[Path]) -> None:
        """Create one drone per path; drone ids start at 1.

        Args:
            graph: the network the drones fly through.
            paths: one planned path per drone, in drone order.
        """
        self._graph: Graph = graph
        self._drones: list[Drone] = [
            Drone(drone_id, path)
            for drone_id, path in enumerate(paths, start=1)
        ]

    @property
    def total_turns(self) -> int:
        """Return how many turns the simulation lasts.

        Returns:
            The turn in which the last drone arrives (0 if no drones).
        """
        return max(
            (drone.path.arrival_turn for drone in self._drones), default=0
        )

    def run(self) -> list[TurnReport]:
        """Replay every turn from the initial state until all arrive.

        Zones and connections are emptied first, so the method can be
        called more than once.

        Returns:
            One report per turn, in order.

        Raises:
            ValueError: if a plan puts a drone in a full zone or
                connection (a bug of the planner, not of the map).
        """
        self._reset()
        return [
            self._play_turn(turn) for turn in range(1, self.total_turns + 1)
        ]

    def _reset(self) -> None:
        """Empty every resource and put each drone in its first zone."""
        for zone in self._graph.zones.values():
            zone.reset()
        for connection in self._graph.connections:
            connection.reset()
        for drone in self._drones:
            drone.path.origin.enter(drone.id)

    def _play_turn(self, turn: int) -> TurnReport:
        """Apply one turn and take the snapshot of the occupancy.

        The order follows the subject: drones that leave free their
        zone first, then the drones that arrive take theirs. Links are
        measured after the departures and before the arrivals, so every
        drone that uses a link during the turn is counted; zones are
        measured after the arrivals.

        Args:
            turn: the turn number to play.

        Returns:
            The report of that turn.

        Raises:
            ValueError: if a zone or connection has no room.
        """
        starting = self._moves_where(lambda move: move.start_turn == turn)
        arriving = self._moves_where(lambda move: move.arrival_turn == turn)

        for drone, move in starting:
            move.origin.leave(drone.id)
            move.connection.enter(drone.id)
        links = tuple(
            ResourceUsage(link.name, link.occupancy, link.capacity)
            for link in self._graph.connections
        )

        for drone, move in arriving:
            move.connection.leave(drone.id)
            move.destination.enter(drone.id)
        zones = tuple(
            ResourceUsage(
                zone.name,
                zone.occupancy,
                zone.capacity,
                tuple(sorted(zone.occupants)),
            )
            for zone in self._graph.zones.values()
        )

        for drone, move in arriving:
            if move.destination is self._graph.end:
                move.destination.leave(drone.id)

        movements: list[Movement] = []
        for drone in self._drones:
            movement = drone.movement_at(turn)
            if movement is not None:
                movements.append(movement)
        return TurnReport(turn, tuple(movements), zones, links)

    def _moves_where(
        self, condition: Callable[[Move], bool]
    ) -> list[tuple[Drone, Move]]:
        """Collect the (drone, move) pairs whose move meets a condition.

        Args:
            condition: a test applied to every move of every drone.

        Returns:
            The matching pairs, ordered by drone id.
        """
        return [
            (drone, move)
            for drone in self._drones
            for move in drone.path.moves
            if condition(move)
        ]
