from pathfinding import Path

from .turn_report import Movement


class Drone:
    """A drone and the path it has to follow."""

    def __init__(self, drone_id: int, path: Path) -> None:
        """Store the drone identifier and its planned path.

        Args:
            drone_id: unique identifier, starting at 1.
            path: the route planned for this drone.
        """
        self._id: int = drone_id
        self._path: Path = path

    @property
    def id(self) -> int:
        """Return the drone identifier.

        Returns:
            The unique id of the drone.
        """
        return self._id

    @property
    def path(self) -> Path:
        """Return the planned path.

        Returns:
            The route this drone follows.
        """
        return self._path

    def movement_at(self, turn: int) -> Movement | None:
        """Return what the drone shows in a turn, or None if it is idle.

        A drone shows its destination zone in the turn it arrives, and
        the connection name in the turns it is still in flight. Waiting
        and delivered drones show nothing.

        Args:
            turn: the turn number.

        Returns:
            The movement to print, or None.
        """
        for move in self._path.moves:
            if turn in move.link_turns:
                destination = move.destination.name
                if turn == move.arrival_turn:
                    return Movement(self._id, destination, destination)
                return Movement(self._id, move.connection.name, destination)
        return None
