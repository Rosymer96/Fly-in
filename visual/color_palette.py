from typing import ClassVar, Mapping


class ColorPalette:
    """Translate map color names into ANSI escape codes.

    The subject allows any single word as a color, so this table is only
    a helper: a name that is not in it simply means "no color".
    """

    _RESET: ClassVar[str] = "\033[0m"
    # Color name -> SGR parameters (30-37/90 basic, 38;5;N 256-color).
    _CODES: ClassVar[Mapping[str, str]] = {
        "black": "30",
        "red": "31",
        "green": "32",
        "yellow": "33",
        "blue": "34",
        "magenta": "35",
        "cyan": "36",
        "white": "37",
        "gray": "90",
        "grey": "90",
        "orange": "38;5;208",
        "gold": "38;5;220",
        "brown": "38;5;130",
        "maroon": "38;5;88",
        "darkred": "38;5;124",
        "crimson": "38;5;161",
        "lime": "38;5;118",
        "purple": "38;5;129",
        "violet": "38;5;177",
    }

    @classmethod
    def code_for(
        cls, color_name: str | None, dim: bool = False
    ) -> str | None:
        """Return the ANSI escape sequence that starts a color.

        Args:
            color_name: color written in the map, in any letter case,
                or None if the zone has no color.
            dim: whether the color is shown faded.

        Returns:
            The escape sequence, or None if the color is missing or
            unknown (for example ``rainbow``).
        """
        if color_name is None:
            return None
        parameters = cls._CODES.get(color_name.lower())
        if parameters is None:
            return None
        if dim:
            parameters = f"2;{parameters}"
        return f"\033[{parameters}m"

    @classmethod
    def paint(
        cls,
        text: str,
        color_name: str | None,
        dim: bool = False,
        bold: bool = False,
    ) -> str:
        """Wrap a text in the escape codes of a color and a style.

        Args:
            text: the text to color.
            color_name: color written in the map, or None.
            dim: whether the color is shown faded (ignored if the color
                is missing or unknown).
            bold: whether the text is shown in bold, with or without
                color.

        Returns:
            The styled text, or the text unchanged if there is nothing
            to apply (no bold and a missing or unknown color). It never
            raises.
        """
        parameters: list[str] = ["1"] if bold else []
        color = None if color_name is None else cls._CODES.get(
            color_name.lower()
        )
        if color is not None:
            if dim:
                parameters.append("2")
            parameters.append(color)
        if not parameters:
            return text
        return f"\033[{';'.join(parameters)}m{text}{cls._RESET}"
