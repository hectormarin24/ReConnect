import calendar
import re
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from PySide6.QtCore import QDate, QLocale, QTime, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QFrame,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

CALENDAR_STYLE = """
QLabel#calendarTitle {
    font-size: 26px;
    font-weight: 700;
}
QPushButton#calendarPrimary {
    background-color: #20745f;
    color: white;
    border: 1px solid #195946;
    border-radius: 3px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton#calendarPrimary:hover { background-color: #195e4e; }
QLabel#calendarMonth {
    font-size: 19px;
    font-weight: 600;
}
QTableWidget#calendarGrid {
    gridline-color: #e8e8e8;
    selection-background-color: #e6edf9;
}
"""

EVENT_DIALOG_STYLE = """
QDialog#eventDialog {
    background: white;
    border: 1px solid #888;
}
QLineEdit, QDateEdit, QComboBox, QTextEdit {
    background: white;
    border: 1px solid #aaa;
    border-radius: 4px;
    padding: 5px;
}
QPushButton {
    padding: 6px 12px;
    border: 1px solid #aaa;
    background: white;
}
QPushButton#calendarPrimary {
    color: white;
    background: #20745f;
    border: 1px solid #195946;
    font-weight: 600;
}
QPushButton#calendarPrimary:hover { background: #195e4e; }
"""


class EventTitleBar(QFrame):
    def __init__(self, parent=None, title="Add Event"):
        super().__init__(parent)
        self._drag_offset = None
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 16px; font-weight: 700;")
        layout.addWidget(title_label)
        layout.addStretch()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = (
                event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            )
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_offset = None
        super().mouseReleaseEvent(event)


class TimeInput(QWidget):
    def __init__(self, value):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.input = QComboBox()
        self.input.setEditable(True)
        self.input.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.input.setMaxVisibleItems(8)
        for hour in range(24):
            time_text = self.format_time(QTime(hour, 0))
            self.input.addItem(time_text)
        self.input.setCurrentText(value)
        self.input.setToolTip(
            "Enter a time such as 9:30 a.m. or choose an hourly time from the dropdown."
        )
        self.input.lineEdit().setPlaceholderText("e.g. 9:30 a.m.")
        self.input.lineEdit().editingFinished.connect(self.normalize)
        layout.addWidget(self.input)

    def parsed_time(self):
        value = self.input.currentText().strip().lower().replace(".", "")
        match = re.fullmatch(r"(\d{1,2})(?::?(\d{2}))?\s*(am|pm)?", value)
        if match is None:
            return None
        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        period = match.group(3)
        if period:
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + (12 if period == "pm" else 0)
        parsed = QTime(hour, minute)
        return parsed if parsed.isValid() else None

    @staticmethod
    def format_time(value):
        hour = value.hour()
        period = "a.m." if hour < 12 else "p.m."
        display_hour = hour % 12 or 12
        return f"{display_hour}:{value.minute():02d} {period}"

    def normalize(self):
        parsed = self.parsed_time()
        if parsed is not None:
            self.input.setEditText(self.format_time(parsed))

    def time_text(self):
        parsed = self.parsed_time()
        return parsed.toString("HH:mm") if parsed is not None else ""


class CalendarStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as connection:
            with connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS calendar_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        event_date TEXT NOT NULL,
                        start_time TEXT NOT NULL,
                        end_time TEXT NOT NULL,
                        location TEXT NOT NULL DEFAULT '',
                        notes TEXT NOT NULL DEFAULT '',
                        reminder INTEGER NOT NULL DEFAULT 0
                    )
                """)

    def list_events(self, first_day, last_day):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.row_factory = sqlite3.Row
            return connection.execute(
                """
                SELECT * FROM calendar_events
                WHERE event_date >= ? AND event_date <= ?
                ORDER BY event_date, start_time, id
                """,
                (first_day.isoformat(), last_day.isoformat()),
            ).fetchall()

    def add_event(self, values):
        with closing(sqlite3.connect(self.path)) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO calendar_events
                        (title, event_date, start_time, end_time, location, notes, reminder)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    values,
                )
                return cursor.lastrowid

    def get_event(self, event_id):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.row_factory = sqlite3.Row
            return connection.execute(
                "SELECT * FROM calendar_events WHERE id = ?", (event_id,)
            ).fetchone()


class EventDialog(QDialog):
    def __init__(self, parent=None, event_date=None):
        super().__init__(parent)
        self.setWindowTitle("Add Event")
        self.setObjectName("eventDialog")
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint
        )
        self.setMinimumWidth(390)
        self.setStyleSheet(EVENT_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(EventTitleBar(self))
        form = QFormLayout()
        form.setVerticalSpacing(10)

        self.title = QLineEdit()
        self.title.setPlaceholderText("e.g. 1:1 Meeting")
        self.date = QDateEdit(
            event_date if event_date is not None else QDate.currentDate()
        )
        self.date.setCalendarPopup(True)
        self.date.setDisplayFormat("MMM d, yyyy")
        self.start_time = TimeInput("9:00 a.m.")
        self.end_time = TimeInput("3:00 p.m.")
        self.location = QLineEdit()
        self.location.setPlaceholderText("e.g. 123 Main St, Room 5")
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Add any additional details...")
        self.notes.setFixedHeight(82)
        self.reminder = QCheckBox("Send reminder")
        self.reminder.setChecked(True)

        form.addRow("Event title:", self.title)
        form.addRow("Date:", self.date)
        times = QHBoxLayout()
        times.setSpacing(12)
        start_column = QVBoxLayout()
        start_column.addWidget(QLabel("Start time:"))
        start_column.addWidget(self.start_time)
        end_column = QVBoxLayout()
        end_column.addWidget(QLabel("End time:"))
        end_column.addWidget(self.end_time)
        times.addLayout(start_column, 1)
        times.addLayout(end_column, 1)
        form.addRow(times)
        form.addRow("Location (optional):", self.location)
        form.addRow("Notes (optional):", self.notes)
        form.addRow("", self.reminder)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        save = QPushButton("Save Event")
        save.setObjectName("calendarPrimary")
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)
        self.title.setFocus()

    def accept(self):
        if not self.title.text().strip():
            QMessageBox.warning(self, "Event title required", "Enter an event title.")
            self.title.setFocus()
            return
        start_time = self.start_time.parsed_time()
        end_time = self.end_time.parsed_time()
        if start_time is None or end_time is None:
            QMessageBox.warning(
                self,
                "Invalid event time",
                "Enter a valid time in 24-hour format, such as 09:30.",
            )
            (
                self.start_time if start_time is None else self.end_time
            ).input.setFocus()
            return
        if end_time <= start_time:
            QMessageBox.warning(
                self, "Invalid event time", "The end time must be after the start time."
            )
            self.end_time.input.setFocus()
            return
        super().accept()

    def values(self):
        return (
            self.title.text().strip(),
            self.date.date().toString("yyyy-MM-dd"),
            self.start_time.time_text(),
            self.end_time.time_text(),
            self.location.text().strip(),
            self.notes.toPlainText().strip(),
            int(self.reminder.isChecked()),
        )


class EventDetailsDialog(QDialog):
    def __init__(self, event, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Event Details")
        self.setObjectName("eventDialog")
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint
        )
        self.setMinimumWidth(390)
        self.setStyleSheet(EVENT_DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(EventTitleBar(self, "Event Details"))

        form = QFormLayout()
        form.setVerticalSpacing(10)
        self.title = self.read_only_line(event["title"])
        self.date = self.read_only_line(
            QDate.fromString(event["event_date"], "yyyy-MM-dd").toString("MMM d, yyyy")
        )
        self.start_time = self.read_only_line(
            self.display_time(event["start_time"])
        )
        self.end_time = self.read_only_line(
            self.display_time(event["end_time"])
        )
        form.addRow("Event title:", self.title)
        form.addRow("Date:", self.date)
        times = QHBoxLayout()
        times.setSpacing(12)
        start_column = QVBoxLayout()
        start_column.addWidget(QLabel("Start time:"))
        start_column.addWidget(self.start_time)
        end_column = QVBoxLayout()
        end_column.addWidget(QLabel("End time:"))
        end_column.addWidget(self.end_time)
        times.addLayout(start_column, 1)
        times.addLayout(end_column, 1)
        form.addRow(times)

        self.location = None
        if event["location"].strip():
            self.location = self.read_only_line(event["location"])
            form.addRow("Location:", self.location)

        self.notes = None
        if event["notes"].strip():
            self.notes = QTextEdit()
            self.notes.setPlainText(event["notes"])
            self.notes.setReadOnly(True)
            self.notes.setFixedHeight(82)
            form.addRow("Notes:", self.notes)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)

    @staticmethod
    def read_only_line(value):
        field = QLineEdit(value)
        field.setReadOnly(True)
        return field

    @staticmethod
    def display_time(value):
        time = QTime.fromString(value, "HH:mm")
        return TimeInput.format_time(time)


class CalendarPage(QWidget):
    WEEKDAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")

    def __init__(self, store):
        super().__init__()
        self.setStyleSheet(CALENDAR_STYLE)
        self.store = store
        today = QDate.currentDate()
        self.displayed_month = QDate(today.year(), today.month(), 1)
        self.selected_date = today

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(14)

        header = QHBoxLayout()
        title = QLabel("Calendar")
        title.setObjectName("calendarTitle")
        header.addWidget(title)
        header.addStretch()

        self.add_button = QPushButton("+ Add Event")
        self.add_button.setObjectName("calendarPrimary")
        self.add_button.clicked.connect(self.add_event)
        self.sync_button = QPushButton("Sync Calendar")
        self.sync_button.clicked.connect(self.refresh)
        header.addWidget(self.add_button)
        header.addWidget(self.sync_button)
        layout.addLayout(header)

        month_row = QHBoxLayout()
        self.previous_button = QPushButton("‹")
        self.previous_button.setAccessibleName("Previous month")
        self.previous_button.clicked.connect(lambda: self.change_month(-1))
        self.month_label = QLabel()
        self.month_label.setObjectName("calendarMonth")
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.next_button = QPushButton("›")
        self.next_button.setAccessibleName("Next month")
        self.next_button.clicked.connect(lambda: self.change_month(1))
        self.today_button = QPushButton("Today")
        self.today_button.clicked.connect(self.show_today)
        month_row.addWidget(self.previous_button)
        month_row.addWidget(self.month_label, 1)
        month_row.addWidget(self.next_button)
        month_row.addWidget(self.today_button)
        layout.addLayout(month_row)

        self.table = QTableWidget(6, 7)
        self.table.setObjectName("calendarGrid")
        self.table.setHorizontalHeaderLabels(self.WEEKDAYS)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setWordWrap(True)
        self.table.cellClicked.connect(self.select_day)
        self.table.cellDoubleClicked.connect(self.add_event)
        layout.addWidget(self.table, 1)
        self.refresh()

    def change_month(self, offset):
        self.displayed_month = self.displayed_month.addMonths(offset)
        self.selected_date = self.displayed_month
        self.refresh()

    def show_today(self):
        self.selected_date = QDate.currentDate()
        self.displayed_month = QDate(
            self.selected_date.year(), self.selected_date.month(), 1
        )
        self.refresh()

    def select_day(self, row, column):
        item = self.table.item(row, column)
        if item is not None:
            self.selected_date = item.data(Qt.ItemDataRole.UserRole)

    def select_calendar_day(self, day, row, column):
        self.selected_date = day
        self.table.setCurrentCell(row, column)

    def add_event_for_date(self, event_date):
        self.selected_date = event_date
        self.add_event()

    def show_event_details(self, event_id):
        try:
            event = self.store.get_event(event_id)
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Could not load event details", str(error))
            return
        if event is None:
            QMessageBox.warning(
                self, "Event unavailable", "This event could not be found."
            )
            return
        EventDetailsDialog(event, self).exec()

    def add_event(self, row=None, column=None):
        if row is not None and column is not None:
            self.select_day(row, column)
        dialog = EventDialog(self, self.selected_date)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            self.store.add_event(dialog.values())
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Could not save event", str(error))
            return
        event_date = dialog.date.date()
        if (
            event_date.year() != self.displayed_month.year()
            or event_date.month() != self.displayed_month.month()
        ):
            self.displayed_month = QDate(event_date.year(), event_date.month(), 1)
        self.selected_date = event_date
        self.refresh()

    def refresh(self):
        year = self.displayed_month.year()
        month = self.displayed_month.month()
        self.month_label.setText(
            QLocale("en_US").toString(self.displayed_month, "MMMM yyyy")
        )
        first = date(year, month, 1)
        last = date(year, month, calendar.monthrange(year, month)[1])
        try:
            events = self.store.list_events(first, last)
        except sqlite3.Error as error:
            QMessageBox.critical(self, "Could not load calendar events", str(error))
            return
        events_by_day = {}
        for event in events:
            events_by_day.setdefault(event["event_date"], []).append(event)

        start = first.weekday()
        first_sunday_offset = (start + 1) % 7
        for row in range(6):
            for column in range(7):
                day = first.fromordinal(
                    first.toordinal() + row * 7 + column - first_sunday_offset
                )
                event_date = QDate(day.year, day.month, day.day)
                item = QTableWidgetItem()
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    event_date,
                )
                day_color = "#202020"
                if day.month != month:
                    day_color = "#999999"
                elif column == 0:
                    day_color = "#d93025"
                elif column == 6:
                    day_color = "#1769c2"
                self.table.setItem(row, column, item)
                cell = CalendarDayCell(
                    event_date,
                    events_by_day.get(day.isoformat(), []),
                    day_color,
                )
                cell.clicked.connect(
                    lambda selected_date, r=row, c=column:
                    self.select_calendar_day(selected_date, r, c)
                )
                cell.double_clicked.connect(self.add_event_for_date)
                cell.event_clicked.connect(self.show_event_details)
                self.table.setCellWidget(row, column, cell)


class CalendarDayCell(QWidget):
    clicked = Signal(QDate)
    double_clicked = Signal(QDate)
    event_clicked = Signal(int)

    def __init__(self, event_date, events, day_color):
        super().__init__()
        self.event_date = event_date
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 3, 4, 3)
        layout.setSpacing(3)

        day_label = QLabel(str(event_date.day()))
        day_label.setStyleSheet(f"color: {day_color};")
        day_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(day_label)

        for event in events[:3]:
            pill = EventPill(event)
            pill.clicked.connect(self.event_clicked.emit)
            layout.addWidget(pill)

        if len(events) > 3:
            more = QLabel(f"+{len(events) - 3} more")
            more.setObjectName("eventPill")
            more.setStyleSheet("""
                QLabel#eventPill {
                    background-color: #e8f1ee;
                    color: #205c4e;
                    border-radius: 5px;
                    padding: 3px 5px;
                    font-size: 11px;
                }
            """)
            more.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            layout.addWidget(more)

        layout.addStretch()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.event_date)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.double_clicked.emit(self.event_date)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class EventPill(QLabel):
    clicked = Signal(int)

    def __init__(self, event):
        super().__init__(f'{event["start_time"]} {event["title"]}')
        self.event_id = event["id"]
        self.setObjectName("eventPill")
        self.setWordWrap(True)
        self.setMaximumHeight(34)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("View event details")
        self.setStyleSheet("""
            QLabel#eventPill {
                background-color: #e8f1ee;
                color: #205c4e;
                border-radius: 5px;
                padding: 3px 5px;
                font-size: 11px;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.event_id)
            event.accept()
            return
        super().mousePressEvent(event)
