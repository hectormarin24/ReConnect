from pathlib import Path


_STYLES_DIRECTORY = Path(__file__).parent / "resources" / "styles"


def load_stylesheet(relative_path: str) -> str:
    """Load a QSS file relative to the frontend stylesheet directory."""
    stylesheet_path = _STYLES_DIRECTORY / relative_path
    return stylesheet_path.read_text(encoding="utf-8")
