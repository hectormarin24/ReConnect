import sys

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


STYLESHEET = """
QWidget {
    background-color: #e8eef1;
    color: #111111;
    font-family: "Segoe UI";
    font-size: 13px;
}

QLabel {
    background: transparent;
}

QFrame#sidebar {
    background-color: #3c467e;
    border: none;
}

QWidget#navContainer {
    background: transparent;
}

QLabel#brand {
    color: white;
}

QPushButton#navButton {
    background: transparent;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 0;
}

QPushButton#navButton:hover {
    background-color: #4a558f;
}

QPushButton#navButton:checked {
    background-color: #6074b0;
}

QPushButton#navButton:pressed {
    background-color: #303a70;
}

QPushButton#navButton:focus {
    border: 1px solid #b7bee6;
}

QLabel#pageTitle {
    font-size: 26px;
    font-weight: 700;
}

QLabel#sectionTitle {
    font-size: 22px;
    font-weight: 700;
}

QFrame#statCard, QFrame#panel {
    background-color: #fdf8f7;
    border: none;
    border-radius: 10px;
}

QFrame#statCard QLabel, QFrame#panel QLabel, QFrame#panel QWidget {
    background: transparent;
}

QLabel#statTitle {
    color: #444444;
    font-size: 16px;
}

QLabel#statValue {
    font-size: 30px;
}

QLabel#tableHeader {
    color: #444444;
    font-size: 15px;
}

QLabel#contactName {
    font-size: 11px;
    font-weight: 700;
}

QLabel#tableCell {
    color: #555555;
    font-size: 11px;
}

QPushButton#openButton {
    background-color: #137a00;
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

QPushButton#openButton:hover {
    background-color: #0e6200;
}

QPushButton#openButton:pressed {
    background-color: #0a4d00;
}

QPushButton#openButton:focus {
    border: 2px solid #3c467e;
}

QLabel#meetingTime {
    color: #0b5d1e;
    font-size: 12px;
    font-weight: 700;
}

QLabel#meetingTitle {
    font-size: 12px;
    font-weight: 700;
}

QLabel#activity {
    color: #555555;
    font-size: 12px;
}
"""


# Demo data. Replace with real data from your backend.
STATS = [
    ("Overdue", 5, "#ff0000"),
    ("Due Today", 8, "#e07b00"),
    ("Upcoming", 17, "#1a7a00"),
    ("New Messages", 6, "#0a6ebd"),
]

OUTREACH = [
    {"id": "sarah-ahmed", "name": "Sarah Ahmed", "last": "Sep 14",
     "method": "Phone", "due": "Today"},
    {"id": "dr-aisha", "name": "Dr. Aisha", "last": "Sep 22",
     "method": "Email", "due": "Today"},
    {"id": "yusuf-khan", "name": "Yusuf Khan", "last": "Aug 28",
     "method": "WhatsApp", "due": "Overdue"},
]

MEETINGS = [
    {"time": "10:00 AM", "title": "Call Rahan Farzad"},
    {"time": "1:30 PM", "title": "Donor Meeting"},
]

ACTIVITY = [
    "WhatsApp message from Sarah Ahmed · 10 Min Ago",
    "Case #1048 Updated · 35 min ago",
    "New Account Waiting For Approval · 2 hr ago",
]


def create_label(text, object_name):
    label = QLabel(text)
    label.setObjectName(object_name)
    return label


def add_shadow(widget):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(3)
    shadow.setOffset(0, 2)
    shadow.setColor(QColor(0, 0, 0, 60))
    widget.setGraphicsEffect(shadow)


class StatCard(QFrame):
    def __init__(self, title, value, color):
        super().__init__()
        self.setObjectName("statCard")
        self.setMinimumHeight(84)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        layout.addWidget(create_label(title, "statTitle"))

        self.value_label = create_label(str(value), "statValue")
        self.value_label.setStyleSheet(f"color: {color};")
        self.value_label.setContentsMargins(8, 0, 0, 0)
        layout.addWidget(self.value_label)

        add_shadow(self)

    def set_value(self, value):
        self.value_label.setText(str(value))


class DashboardPage(QWidget):
    open_contact_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setStyleSheet(STYLESHEET)

        self.outreach = list(OUTREACH)
        self.meetings = list(MEETINGS)
        self.activity = list(ACTIVITY)

        layout = QVBoxLayout(self)
        self.page_layout = layout
        layout.setContentsMargins(28, 12, 28, 16)
        layout.setSpacing(0)

        layout.addWidget(create_label("Dashboard", "pageTitle"))
        layout.addSpacing(16)

        # Stat cards
        cards_layout = QHBoxLayout()
        self.cards_layout = cards_layout
        cards_layout.setSpacing(28)
        self.stat_cards = {}
        for title, value, color in STATS:
            card = StatCard(title, value, color)
            self.stat_cards[title] = card
            cards_layout.addWidget(card, 1)
        layout.addLayout(cards_layout)
        layout.addSpacing(28)

        # Middle row: outreach (left) + meetings (right)
        middle = QHBoxLayout()
        self.middle_layout = middle
        middle.setSpacing(28)
        middle.addLayout(self.create_outreach_section(), 3)
        middle.addLayout(self.create_meetings_section(), 2)
        layout.addLayout(middle, 1)
        layout.addSpacing(12)

        # Recent activity
        layout.addWidget(create_label("Recent Activity", "sectionTitle"))
        layout.addSpacing(6)

        self.activity_label = create_label("", "activity")
        self.activity_label.setWordWrap(True)
        self.activity_label.setContentsMargins(4, 0, 0, 0)
        layout.addWidget(self.activity_label)

        self.refresh_outreach()
        self.refresh_meetings()
        self.refresh_activity()

    # ---- Today's Outreach -------------------------------------------------

    def create_outreach_section(self):
        section = QVBoxLayout()
        section.setSpacing(0)
        section.addWidget(create_label("Today\u2019s Outreach", "sectionTitle"))
        section.addSpacing(8)

        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumHeight(220)
        add_shadow(panel)

        self.outreach_panel_layout = QVBoxLayout(panel)
        self.outreach_panel_layout.setContentsMargins(14, 10, 14, 14)
        self.outreach_panel_layout.setSpacing(0)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        self.apply_columns(
            header_layout,
            [create_label(t, "tableHeader") for t in
             ("Contact", "Last Contact", "Method", "Due", "Action")],
        )
        self.outreach_panel_layout.addWidget(header)
        self.outreach_panel_layout.addSpacing(6)

        self.outreach_rows_widget = QWidget()
        self.outreach_rows_layout = QVBoxLayout(self.outreach_rows_widget)
        self.outreach_rows_layout.setContentsMargins(0, 0, 0, 0)
        self.outreach_rows_layout.setSpacing(0)
        self.outreach_panel_layout.addWidget(self.outreach_rows_widget)

        self.outreach_empty = QLabel("No outreach scheduled for today.")
        self.outreach_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.outreach_empty.setMinimumHeight(100)
        self.outreach_panel_layout.addWidget(self.outreach_empty)

        self.outreach_panel_layout.addStretch()

        section.addWidget(panel, 1)
        return section

    @staticmethod
    def apply_columns(layout, widgets):
        """Shared column sizing so header and rows line up."""
        stretches = (3, 2, 2, 2)
        for widget, stretch in zip(widgets[:4], stretches):
            layout.addWidget(widget, stretch)
        action = widgets[4]
        action.setFixedWidth(70)
        layout.addWidget(action)

    def refresh_outreach(self):
        while self.outreach_rows_layout.count():
            item = self.outreach_rows_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.hide()
                widget.deleteLater()

        for entry in self.outreach:
            self.outreach_rows_layout.addWidget(self.create_outreach_row(entry))

        self.outreach_empty.setVisible(not self.outreach)

    def create_outreach_row(self, entry):
        row = QWidget()
        row.setFixedHeight(54)

        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        name = create_label(entry["name"], "contactName")
        name.setToolTip(entry["name"])

        button = QPushButton("OPEN")
        button.setObjectName("openButton")
        button.setFixedSize(44, 28)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setAccessibleName(f"Open {entry['name']}")
        button.clicked.connect(
            lambda checked=False, cid=entry["id"]:
            self.open_contact_requested.emit(cid)
        )

        action = QWidget()
        action_layout = QHBoxLayout(action)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.addWidget(button, 0, Qt.AlignmentFlag.AlignCenter)

        self.apply_columns(
            layout,
            [
                name,
                create_label(entry["last"], "tableCell"),
                create_label(entry["method"], "tableCell"),
                create_label(entry["due"], "tableCell"),
                action,
            ],
        )
        return row

    # ---- Upcoming Meetings ------------------------------------------------

    def create_meetings_section(self):
        section = QVBoxLayout()
        section.setSpacing(0)
        section.addWidget(create_label("Upcoming Meetings", "sectionTitle"))
        section.addSpacing(8)

        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumHeight(220)
        add_shadow(panel)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(14, 14, 14, 14)
        panel_layout.setSpacing(0)

        self.meetings_layout = QVBoxLayout()
        self.meetings_layout.setSpacing(24)
        panel_layout.addLayout(self.meetings_layout)

        self.meetings_empty = QLabel("No upcoming meetings.")
        self.meetings_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(self.meetings_empty)
        panel_layout.addStretch()

        section.addWidget(panel, 1)
        return section

    def refresh_meetings(self):
        while self.meetings_layout.count():
            item = self.meetings_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.hide()
                widget.deleteLater()

        for meeting in self.meetings:
            block = QWidget()
            block_layout = QVBoxLayout(block)
            block_layout.setContentsMargins(12, 0, 0, 0)
            block_layout.setSpacing(10)
            block_layout.addWidget(create_label(meeting["time"], "meetingTime"))
            title = create_label(meeting["title"], "meetingTitle")
            title.setContentsMargins(-12, 0, 0, 0)
            block_layout.addWidget(title)
            self.meetings_layout.addWidget(block)

        self.meetings_empty.setVisible(not self.meetings)

    # ---- Recent Activity --------------------------------------------------

    def refresh_activity(self):
        self.activity_label.setText("  |  ".join(self.activity))

    # ---- Public update helpers -------------------------------------------

    def set_stat(self, title, value):
        card = self.stat_cards.get(title)
        if card is not None:
            card.set_value(value)

    def resizeEvent(self, event):
        width = self.width()
        margin = max(16, min(28, round(width * 0.025)))
        self.page_layout.setContentsMargins(margin, 12, margin, 16)
        gap = max(12, min(28, round(width * 0.025)))
        self.cards_layout.setSpacing(gap)
        self.middle_layout.setSpacing(gap)
        super().resizeEvent(event)


class ReConnectWindow(QMainWindow):
    NAV_ITEMS = (
        "Dashboard", "Contacts", "Cases", "Calendar",
        "To-Do", "Notifications", "Admin", "Settings",
    )

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ReConnect — Dashboard")
        self.resize(1208, 680)
        self.setMinimumSize(900, 560)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.pages = {}

        main_layout.addWidget(self.create_sidebar())
        main_layout.addWidget(self.stack, 1)

        dashboard = DashboardPage()
        dashboard.open_contact_requested.connect(self.open_contact)
        self.add_page("Dashboard", dashboard)

        for name in self.NAV_ITEMS:
            if name != "Dashboard":
                self.add_page(name, self.create_placeholder(name))

        self.show_page("Dashboard")

    def create_sidebar(self):
        sidebar = QFrame()
        self.sidebar = sidebar
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.brand = create_label("ReConnect", "brand")
        self.brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.brand.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.brand.setContentsMargins(0, 14, 0, 14)
        layout.addWidget(self.brand)

        nav_container = QWidget()
        nav_container.setObjectName("navContainer")
        self.nav_layout = QVBoxLayout(nav_container)
        self.nav_layout.setContentsMargins(16, 0, 16, 0)
        self.nav_layout.setSpacing(0)
        layout.addWidget(nav_container, 1)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons = []

        for name in self.NAV_ITEMS:
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setChecked(name == "Dashboard")
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Expanding,
            )
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, page=name: self.show_page(page)
            )

            self.nav_group.addButton(button)
            self.nav_buttons.append(button)
            self.nav_layout.addWidget(button, 1)

        return sidebar

    def resizeEvent(self, event):
        sidebar_width = max(160, min(260, round(self.width() * 0.175)))
        self.sidebar.setFixedWidth(sidebar_width)

        side_margin = max(8, min(16, round(sidebar_width * 0.07)))
        self.nav_layout.setContentsMargins(side_margin, 0, side_margin, 0)

        brand_font = QFont(self.brand.font())
        brand_font.setPixelSize(max(20, min(30, round(sidebar_width * 0.12))))
        self.brand.setFont(brand_font)

        nav_font = QFont(self.nav_buttons[0].font())
        nav_font.setPixelSize(max(14, min(22, round(sidebar_width * 0.075))))
        for button in self.nav_buttons:
            button.setFont(nav_font)

        super().resizeEvent(event)

    def create_placeholder(self, name):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(42, 50, 42, 30)

        layout.addWidget(create_label(name, "pageTitle"))
        layout.addWidget(QLabel("This page is ready for your content."))
        layout.addStretch()

        return page

    def add_page(self, name, widget):
        self.pages[name] = widget
        self.stack.addWidget(widget)

    def show_page(self, name):
        self.stack.setCurrentWidget(self.pages[name])
        for button in self.nav_buttons:
            button.setChecked(button.text() == name)
        title = "Administration" if name == "Admin" else name
        self.setWindowTitle(f"ReConnect — {title}")

    def open_contact(self, contact_id: str):
        self.show_page("Contacts")
        contacts_page = self.pages["Contacts"]
        open_contact = getattr(contacts_page, "open_contact", None)
        if callable(open_contact):
            open_contact(contact_id)
        else:
            self.pending_contact_id = contact_id


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    window = ReConnectWindow()
    window.show()

    sys.exit(app.exec())