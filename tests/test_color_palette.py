from visual import ColorPalette


def test_known_color_is_wrapped_with_escape_codes() -> None:
    assert ColorPalette.paint("hub", "red") == "\033[31mhub\033[0m"


def test_color_name_is_case_insensitive() -> None:
    assert ColorPalette.paint("hub", "RED") == ColorPalette.paint(
        "hub", "red"
    )


def test_gray_and_grey_are_the_same_color() -> None:
    assert ColorPalette.code_for("gray") == ColorPalette.code_for("grey")
    assert ColorPalette.code_for("gray") is not None


def test_unknown_color_leaves_text_unchanged() -> None:
    assert ColorPalette.paint("hub", "rainbow") == "hub"
    assert ColorPalette.code_for("rainbow") is None


def test_missing_color_leaves_text_unchanged() -> None:
    assert ColorPalette.paint("hub", None) == "hub"


def test_bold_works_with_and_without_color() -> None:
    assert ColorPalette.paint("x", None, bold=True) == "\033[1mx\033[0m"
    assert ColorPalette.paint("x", "rainbow", bold=True) == "\033[1mx\033[0m"
    assert ColorPalette.paint("x", "red", bold=True) == "\033[1;31mx\033[0m"


def test_every_color_used_in_the_provided_maps_is_handled() -> None:
    for name in ("orange", "darkred", "gold", "maroon", "crimson", "lime",
                 "violet", "purple", "brown", "black", "magenta", "cyan"):
        assert ColorPalette.code_for(name) is not None
