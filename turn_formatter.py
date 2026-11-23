from simulation import TurnReport


class TurnFormatter:
    """Turns simulation reports into the text the program prints."""

    @staticmethod
    def format_movements(report: TurnReport) -> str:
        """Format the movements of one turn as the subject requires.

        Args:
            report: the report of the turn.

        Returns:
            One line with every movement as D<id>-<target>, separated
            by a space. Idle and delivered drones are not listed.
        """
        return " ".join(
            f"D{movement.drone_id}-{movement.target}"
            for movement in report.movements
        )
