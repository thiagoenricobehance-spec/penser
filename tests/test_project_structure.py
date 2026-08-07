from pathlib import Path


def test_style_file_contains_requested_sidebar_color() -> None:
    root = Path(__file__).resolve().parents[1]
    style = (root / "src" / "penser" / "resources" / "styles.qss").read_text(
        encoding="utf-8"
    )

    assert "#131313" in style
    assert "#000000" in style
    assert "border-radius" in style


def test_sidebar_icons_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    icons_path = root / "src" / "penser" / "resources" / "icons"

    for icon_name in (
        "cursor.svg",
        "lasso.svg",
        "pen.svg",
        "highlighter.svg",
        "eraser.svg",
        "ruler.svg",
        "compass.svg",
        "image.svg",
        "text.svg",
        "message.svg",
    ):
        assert (icons_path / icon_name).is_file()
