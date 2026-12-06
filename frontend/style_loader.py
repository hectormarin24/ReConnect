from pathlib import Path

from PySide6.QtGui import QBrush, QPalette
from PySide6.QtWidgets import QDateEdit, QStyledItemDelegate, QTableView, QWidget


_STYLES_DIRECTORY = Path(__file__).parent / "resources" / "styles"


def load_stylesheet(relative_path: str) -> str:
    """Load a QSS file relative to the frontend stylesheet directory."""
    stylesheet_path = _STYLES_DIRECTORY / relative_path
    return stylesheet_path.read_text(encoding="utf-8")


class _CalendarWeekdayDelegate(QStyledItemDelegate):
    def __init__(self, background: QBrush, parent=None):
        super().__init__(parent)
        self.background = background

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        if index.row() == 0:
            option.backgroundBrush = self.background


def apply_calendar_weekday_header_style(
    date_edit: QDateEdit, stylesheet: str
) -> None:
    style_token = QWidget()
    style_token.setObjectName("calendarWeekdayHeaderColor")
    style_token.setStyleSheet(stylesheet)
    style_token.ensurePolished()
    background = QBrush(
        style_token.palette().color(QPalette.ColorRole.Window)
    )

    calendar_view = date_edit.calendarWidget().findChild(
        QTableView, "qt_calendar_calendarview"
    )
    if calendar_view is None:
        raise RuntimeError("Could not find the calendar popup's date grid.")
    calendar_view.setItemDelegate(
        _CalendarWeekdayDelegate(background, calendar_view)
    )
