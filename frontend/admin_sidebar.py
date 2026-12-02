from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class AdminSidebar(QFrame):
    page_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        brand_header = QFrame()
        brand_header.setObjectName("brandHeader")
        brand_header.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        brand_layout = QVBoxLayout(brand_header)
        brand_layout.setContentsMargins(12, 8, 12, 8)
        self.brand = QLabel("ReConnect")
        self.brand.setObjectName("brand")
        self.brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_layout.addWidget(self.brand)
        layout.addWidget(brand_header)
        layout.addSpacing(10)

        nav_container = QWidget()
        nav_container.setObjectName("navContainer")
        self.nav_layout = QVBoxLayout(nav_container)
        self.nav_layout.setContentsMargins(16, 0, 16, 0)
        self.nav_layout.setSpacing(0)
        layout.addWidget(nav_container, 1)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons = []
        self.buttons_by_page = {}

        for name in (
            "Dashboard", "Contacts", "Cases", "Calendar",
            "To-Do", "Notifications", "Admin", "Settings",
        ):
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setChecked(name == "Admin")
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Expanding,
            )
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, page=name:
                self.page_requested.emit(page)
            )

            self.nav_group.addButton(button)
            self.nav_buttons.append(button)
            self.buttons_by_page[name] = button
            self.nav_layout.addWidget(button, 1)

    def set_current_page(self, name):
        button = self.buttons_by_page.get(name)
        if button is not None:
            button.setChecked(True)

    def resize_for_window(self, window_width):
        sidebar_width = max(200, min(300, round(window_width * 0.2)))
        self.setFixedWidth(sidebar_width)

        side_margin = max(10, min(18, round(sidebar_width * 0.075)))
        self.nav_layout.setContentsMargins(side_margin, 0, side_margin, 0)
        self.layout().setSpacing(max(6, round(sidebar_width * 0.05)))

        brand_font = QFont(self.brand.font())
        brand_font.setPixelSize(max(22, min(34, round(sidebar_width * 0.14))))
        self.brand.setFont(brand_font)

        nav_font = QFont(self.nav_buttons[0].font())
        nav_font.setPixelSize(max(18, min(32, round(sidebar_width * 0.1))))
        for button in self.nav_buttons:
            button.setFont(nav_font)
