import sqlite3
import sys
from pathlib import Path

from PySide6.QtCore import QDate, QLocale, QStandardPaths, Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QComboBox, QDateEdit,
    QDialog, QDialogButtonBox, QFormLayout, QFrame, QGraphicsDropShadowEffect,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget,
)


STYLE = """
QWidget { font-family: 'Segoe UI', Arial, sans-serif; font-size: 16px; color: #202020; }
QMainWindow, QDialog { background: #f8f8f8; }
QFrame#sidebar { background: #3c467d; }
QLabel#brand {
    background: #101746; color: white; font-size: 27px; font-weight: 700;
    border-bottom: 5px solid #2b3464; border-bottom-left-radius: 12px;
    border-bottom-right-radius: 12px;
}
QPushButton#nav {
    background: transparent; color: white; border: none; border-radius: 5px;
    text-align: left; padding-left: 16px; font-size: 18px;
}
QPushButton#nav:hover { background: #48568e; }
QPushButton#nav:checked { background: #586aa1; }
QLabel#title { font-size: 36px; font-weight: 750; color: black; }
QPushButton#filter {
    background: white; border: 1px solid #a2a2a2; border-radius: 0px;
    font-size: 26px; font-weight: 700;
}
QPushButton#filter:hover { background: #f0f2f8; }
QPushButton#filter:checked { border-bottom: 3px solid #586aa1; }
QFrame#caseCard { background: #f8f8f8; border: 1px solid #777; border-radius: 11px; }
QTableWidget { background: #f8f8f8; border: none; outline: none; gridline-color: transparent; }
QTableWidget::item { background: white; border: none; padding: 6px; }
QTableWidget::item:selected { background: #e4e9f5; color: #18234b; }
QHeaderView { background: white; }
QHeaderView::section { background: white; border: none; padding: 8px; font-weight: 400; }
QPushButton#primary {
    color: white; background: #20745f; border: 1px solid #195946;
    border-radius: 5px; padding: 9px 20px; font-size: 22px; font-weight: 650;
}
QPushButton#primary:hover { background: #195e4e; }
QPushButton#primary:pressed { background: #154d40; }
QLineEdit, QComboBox, QDateEdit {
    background: white; border: 1px solid #bbb; border-radius: 4px;
    padding: 7px; min-height: 24px;
}
QDialogButtonBox QPushButton { padding: 7px 18px; }
QLabel#hint { color: #626777; }
"""


class CaseStore:
    """Small SQLite repository; replace this class to use your own backend."""

    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contact TEXT NOT NULL,
                    date TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL
                        CHECK(status IN ('Active', 'Follow-up', 'Complete'))
                )
            """)
            # Seed only once. A separate marker keeps an empty database empty.
            self.connection.execute(
                "CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY)"
            )
            seeded = self.connection.execute(
                "SELECT 1 FROM metadata WHERE key = 'seeded'"
            ).fetchone()
            if not seeded:
                year = QDate.currentDate().year()
                self.connection.executemany(
                    "INSERT INTO cases VALUES (?, ?, ?, ?, ?)",
                    [
                        (3645, "Aisha Rahman", f"{year}-09-30", "Phone", "Follow-up"),
                        (6721, "Hamza Daniel", f"{year}-03-15", "In-person", "Complete"),
                        (5072, "Hector Ipsum", f"{year}-08-21", "Email", "Active"),
                    ],
                )
                self.connection.execute("INSERT INTO metadata VALUES ('seeded')")

    def list_cases(self, status=None):
        # Preserve the screenshot's initial order, with new cases below it.
        query = "SELECT * FROM cases"
        parameters = ()
        if status is not None:
            query += " WHERE status = ?"
            parameters = (status,)
        query += " ORDER BY CASE id WHEN 3645 THEN 0 WHEN 6721 THEN 1 WHEN 5072 THEN 2 ELSE 3 END, id"
        return self.connection.execute(query, parameters).fetchall()

    def get_case(self, case_id):
        return self.connection.execute(
            "SELECT * FROM cases WHERE id = ?", (case_id,)
        ).fetchone()

    def save_case(self, values, case_id=None):
        with self.connection:
            if case_id is None:
                self.connection.execute(
                    "INSERT INTO cases (contact, date, kind, status) VALUES (?, ?, ?, ?)",
                    values,
                )
            else:
                self.connection.execute(
                    "UPDATE cases SET contact=?, date=?, kind=?, status=? WHERE id=?",
                    (*values, case_id),
                )


class CaseDialog(QDialog):
    def __init__(self, parent=None, case=None):
        super().__init__(parent)
        self.setWindowTitle(f"Edit Case #{case['id']}" if case else "New Case")
        self.setMinimumWidth(410)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        form = QFormLayout()
        form.setVerticalSpacing(16)
        self.contact = QLineEdit()
        self.contact.setPlaceholderText("Contact name")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.date.setDisplayFormat("MMM d, yyyy")
        self.kind = QComboBox()
        self.kind.addItems(["Phone", "In-person", "Email"])
        self.status = QComboBox()
        self.status.addItems(["Active", "Follow-up", "Complete"])
        form.addRow("Contact", self.contact)
        form.addRow("Date", self.date)
        form.addRow("Type", self.kind)
        form.addRow("Status", self.status)
        layout.addLayout(form)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        if case is not None:
            self.contact.setText(case["contact"])
            self.date.setDate(QDate.fromString(case["date"], "yyyy-MM-dd"))
            self.kind.setCurrentText(case["kind"])
            self.status.setCurrentText(case["status"])
        self.contact.setFocus()

    def accept(self):
        if not self.contact.text().strip():
            QMessageBox.warning(self, "Contact required", "Enter a contact name.")
            self.contact.setFocus()
            return
        super().accept()

    def values(self):
        return (
            self.contact.text().strip(), self.date.date().toString("yyyy-MM-dd"),
            self.kind.currentText(), self.status.currentText(),
        )


def add_shadow(widget):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(4)
    shadow.setOffset(0, 2)
    shadow.setColor(QColor(0, 0, 0, 55))
    widget.setGraphicsEffect(shadow)


class ReConnectWindow(QMainWindow):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.current_filter = None
        self.setWindowTitle("ReConnect — Cases")
        self.resize(1010, 570)
        self.setMinimumSize(960, 570)
        root = QWidget()
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        self.stack = QStackedWidget()
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(186)
        nav_layout = QVBoxLayout(sidebar)
        nav_layout.setContentsMargins(8, 0, 20, 20)
        nav_layout.setSpacing(5)
        brand = QLabel("ReConnect")
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setFixedHeight(74)
        # Full-width logo above the inset navigation buttons.
        nav_layout.setContentsMargins(0, 0, 0, 20)
        nav_layout.addWidget(brand)
        for name in ["Dashboard", "Contacts", "Cases", "Calendar", "To-Do", "Notifications", "Admin", "Settings"]:
            button = QPushButton(name)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setFixedHeight(41)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self.nav_group.addButton(button)
            row = QHBoxLayout()
            row.setContentsMargins(8, 0, 20, 0)
            row.addWidget(button)
            nav_layout.addLayout(row)
            page = self.build_cases_page() if name == "Cases" else self.build_placeholder(name)
            index = self.stack.addWidget(page)
            button.clicked.connect(lambda checked=False, i=index, title=name: self.navigate(i, title))
            if name == "Cases":
                button.setChecked(True)
                cases_index = index
        nav_layout.addStretch()
        shell.addWidget(sidebar)
        shell.addWidget(self.stack, 1)
        self.stack.setCurrentIndex(cases_index)
        self.refresh_cases()

    def build_cases_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 28, 100, 44)
        layout.setSpacing(0)
        title = QLabel("Cases")
        title.setObjectName("title")
        title.setFixedHeight(44)
        layout.addWidget(title)
        layout.addSpacing(40)
        filters = QHBoxLayout()
        filters.setSpacing(17)
        self.filter_group = QButtonGroup(self)
        self.filter_group.setExclusive(True)
        for label, status in [("All", None), ("Active", "Active"), ("Follow-up", "Follow-up"), ("Completed", "Complete")]:
            button = QPushButton(label)
            button.setObjectName("filter")
            button.setCheckable(True)
            button.setChecked(status is None)
            button.setFixedHeight(54)
            button.setMinimumWidth(144)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked=False, s=status: self.filter_cases(s))
            self.filter_group.addButton(button)
            filters.addWidget(button, 1)
            add_shadow(button)
        layout.addLayout(filters)
        layout.addSpacing(28)
        card = QFrame()
        card.setObjectName("caseCard")
        card.setMinimumHeight(245)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(1, 10, 1, 10)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Case", "Contact", "Date", "Type", "Status"])
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(45)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setFixedHeight(46)
        self.table.setShowGrid(False)
        self.table.setWordWrap(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.edit_case)
        self.table.setToolTip("Double-click a case to edit it")
        card_layout.addWidget(self.table)
        self.empty_label = QLabel("No cases match this filter.")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setObjectName("hint")
        card_layout.addWidget(self.empty_label)
        # Inset the table slightly, as in the prototype.
        card_row = QHBoxLayout()
        card_row.setContentsMargins(13, 0, 0, 0)
        card_row.addWidget(card)
        layout.addLayout(card_row, 1)
        layout.addSpacing(28)
        self.new_button = QPushButton("+New Case")
        self.new_button.setObjectName("primary")
        self.new_button.setFixedHeight(54)
        self.new_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_button.clicked.connect(self.new_case)
        add_shadow(self.new_button)
        layout.addWidget(self.new_button, 0, Qt.AlignmentFlag.AlignRight)
        return page

    def build_placeholder(self, name):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 28, 26, 28)
        title = QLabel(name)
        title.setObjectName("title")
        layout.addWidget(title)
        hint = QLabel(f"The {name} page is ready for your content.")
        hint.setObjectName("hint")
        layout.addWidget(hint)
        layout.addStretch()
        return page

    def navigate(self, index, title):
        self.stack.setCurrentIndex(index)
        self.setWindowTitle(f"ReConnect — {title}")

    def filter_cases(self, status):
        self.current_filter = status
        self.refresh_cases()

    def refresh_cases(self):
        cases = self.store.list_cases(self.current_filter)
        self.table.setRowCount(len(cases))
        self.empty_label.setVisible(not cases)
        locale = QLocale("en_US")
        for row, case in enumerate(cases):
            date = QDate.fromString(case["date"], "yyyy-MM-dd")
            values = [f"#{case['id']}", case["contact"], locale.toString(date, "MMM d"), case["kind"], case["status"]]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setData(Qt.ItemDataRole.UserRole, case["id"])
                if column == 0:
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)
                self.table.setItem(row, column, item)

    def new_case(self):
        self.open_case_dialog()

    def edit_case(self, row, column):
        case_id = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        self.open_case_dialog(self.store.get_case(case_id))

    def open_case_dialog(self, case=None):
        dialog = CaseDialog(self, case)
        while dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                self.store.save_case(dialog.values(), case["id"] if case is not None else None)
            except sqlite3.Error as error:
                QMessageBox.critical(self, "Could not save case", str(error))
                continue
            # Reveal the saved case if its status differs from the active filter.
            if self.current_filter is not None and self.current_filter != dialog.values()[3]:
                for button in self.filter_group.buttons():
                    if button.text() == "All":
                        button.setChecked(True)
                self.current_filter = None
            self.refresh_cases()
            break


def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("ReConnect")
    app.setApplicationName("ReConnect")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 11))
    app.setStyleSheet(STYLE)
    data_dir = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))
    try:
        store = CaseStore(data_dir / "cases.sqlite3")
    except (OSError, sqlite3.Error) as error:
        QMessageBox.critical(None, "Could not open cases", str(error))
        return 1
    window = ReConnectWindow(store)
    window.show()
    try:
        return app.exec()
    finally:
        store.connection.close()


if __name__ == "__main__":
    sys.exit(main())
