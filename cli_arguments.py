import argparse
from collections.abc import Sequence


class CliArguments:
    """The command-line options of the program, read in a single place.

    To add an option, declare it in `parse` and expose it as a property.
    """

    def __init__(self, map_path: str, plain: bool = False) -> None:
        """Store the parsed options.

        Args:
            map_path: path of the map file to simulate.
            plain: print only the subject's output lines, no colors.
        """
        self._map_path: str = map_path
        self._plain: bool = plain

    @property
    def map_path(self) -> str:
        """Return the path of the map file.

        Returns:
            The path given on the command line.
        """
        return self._map_path

    @property
    def plain(self) -> bool:
        """Return whether the plain output was requested.

        Returns:
            True if ``--plain`` was given.
        """
        return self._plain

    @classmethod
    def parse(cls, argv: Sequence[str]) -> "CliArguments":
        """Read the options from a list of command-line arguments.

        On a missing or unknown option argparse prints the usage and
        exits with status 2.

        Args:
            argv: the arguments, without the program name.

        Returns:
            The parsed options.
        """
        parser = argparse.ArgumentParser(
            prog="fly_in.py",
            description="Route drones through a network of zones.",
        )
        parser.add_argument("map_path", help="path of the map file")
        parser.add_argument(
            "--plain",
            action="store_true",
            help="print only the movement lines, without colors or the "
            "zone block",
        )
        namespace = parser.parse_args(argv)
        return cls(str(namespace.map_path), bool(namespace.plain))
