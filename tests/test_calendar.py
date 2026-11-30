import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QDate, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel

from frontend.calendar_page import (
    CalendarPage,
    CalendarStore,
    EventDetailsDialog,
    EventDialog,
)


class CalendarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = CalendarStore(Path(self.temp_dir.name) / "calendar.sqlite3")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_calendar_navigation_and_event_rendering(self):
        event_id = self.store.add_event(
            ("Planning", "2026-10-01", "09:00", "10:00", "Room 5", "Notes", 1)
        )
        with patch.object(CalendarPage, "show_event_details") as show_details:
            page = CalendarPage(self.store)
            page.displayed_month = QDate(2026, 10, 1)
            page.refresh()
            page.show()
            self.app.processEvents()
            self.assertEqual(page.month_label.text(), "October 2026")

            cell = page.table.cellWidget(0, 4)
            pills = cell.findChildren(QLabel, "eventPill")
            self.assertEqual(len(pills), 1)
            self.assertIn("Planning", pills[0].text())
            self.assertIn("border-radius", pills[0].styleSheet())
            QTest.mouseClick(pills[0], Qt.MouseButton.LeftButton)
            show_details.assert_called_once_with(event_id)

            page.change_month(1)
            self.assertEqual(page.month_label.text(), "November 2026")
            page.change_month(-1)
            self.assertEqual(page.month_label.text(), "October 2026")
            page.close()

    def test_event_details_are_read_only_and_hide_empty_optional_fields(self):
        event_id = self.store.add_event(
            ("Planning", "2026-10-01", "09:00", "15:00", "Room 5", "Bring notes", 1)
        )
        event = self.store.get_event(event_id)
        dialog = EventDetailsDialog(event)
        self.assertEqual(dialog.title.text(), "Planning")
        self.assertTrue(dialog.title.isReadOnly())
        self.assertEqual(dialog.start_time.text(), "9:00 a.m.")
        self.assertEqual(dialog.end_time.text(), "3:00 p.m.")
        self.assertTrue(dialog.start_time.isReadOnly())
        self.assertTrue(dialog.end_time.isReadOnly())
        self.assertEqual(dialog.location.text(), "Room 5")
        self.assertTrue(dialog.location.isReadOnly())
        self.assertEqual(dialog.notes.toPlainText(), "Bring notes")
        self.assertTrue(dialog.notes.isReadOnly())
        dialog.close()

        empty_id = self.store.add_event(
            ("No extras", "2026-10-01", "09:00", "10:00", "", "", 0)
        )
        empty_dialog = EventDetailsDialog(self.store.get_event(empty_id))
        self.assertIsNone(empty_dialog.location)
        self.assertIsNone(empty_dialog.notes)
        empty_dialog.close()

    def test_event_dialog_is_frameless_and_returns_form_values(self):
        dialog = EventDialog(event_date=QDate(2026, 10, 1))
        dialog.show()
        self.app.processEvents()
        dialog.title.setText("Follow-up")
        dialog.start_time.input.setEditText("930")
        dialog.start_time.normalize()
        dialog.end_time.input.setCurrentIndex(13)
        self.assertTrue(
            dialog.windowFlags() & Qt.WindowType.FramelessWindowHint
        )
        self.assertEqual(dialog.values()[:4], (
            "Follow-up", "2026-10-01", "09:30", "13:00"
        ))
        self.assertEqual(dialog.start_time.input.count(), 24)
        self.assertTrue(dialog.start_time.input.isEditable())
        self.assertEqual(dialog.start_time.input.currentText(), "9:30 a.m.")
        self.assertEqual(dialog.end_time.input.currentText(), "1:00 p.m.")
        dialog.start_time.input.showPopup()
        self.app.processEvents()
        self.assertTrue(dialog.start_time.input.view().isVisible())
        dialog.start_time.input.hidePopup()
        self.assertGreater(dialog.start_time.input.width(), 0)
        self.assertGreater(dialog.end_time.input.width(), 0)
        dialog.close()

    def test_store_filters_events_to_the_requested_month(self):
        self.store.add_event(
            ("October", "2026-10-31", "09:00", "10:00", "", "", 0)
        )
        self.store.add_event(
            ("November", "2026-11-01", "09:00", "10:00", "", "", 0)
        )
        events = self.store.list_events(date(2026, 10, 1), date(2026, 10, 31))
        self.assertEqual([event["title"] for event in events], ["October"])


if __name__ == "__main__":
    unittest.main()
