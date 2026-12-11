from dataclasses import dataclass


@dataclass(frozen=True)
class Movement:
    """One drone movement shown in a turn.

    Attributes:
        drone_id: identifier of the drone (printed as D<id>).
        target: the destination zone name, or the connection name if the
            drone is still in flight towards a restricted zone.
        zone: name of the zone the drone is heading to (equal to
            `target` when it arrives in this turn).
    """

    drone_id: int
    target: str
    zone: str

    @property
    def in_flight(self) -> bool:
        """Return whether the drone is still on a connection.

        Returns:
            True if `target` is a connection name, not the zone.
        """
        return self.target != self.zone


@dataclass(frozen=True)
class ResourceUsage:
    """How many drones use a zone or a connection, and its limit.

    Attributes:
        name: zone name, or connection name ('a-b').
        used: number of drones using it.
        capacity: the limit, or None if the resource is unlimited.
        drones: ids of the drones using it, sorted (empty if not
            recorded).
    """

    name: str
    used: int
    capacity: int | None
    drones: tuple[int, ...] = ()


@dataclass(frozen=True)
class TurnReport:
    """Everything that happened in one turn.

    Attributes:
        turn: turn number (the first turn is 1).
        movements: the drones that moved, ordered by drone id. Idle and
            delivered drones are not listed.
        zones: zone usage at the end of the turn. A drone that reaches
            the end zone counts there only in the turn it arrives.
        links: connection usage during the turn, so a drone that
            arrives in this turn is still counted on its connection.
    """

    turn: int
    movements: tuple[Movement, ...]
    zones: tuple[ResourceUsage, ...]
    links: tuple[ResourceUsage, ...]
