from PySide6.QtCore import QEvent, QEasingCurve, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGraphicsDropShadowEffect,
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
        self.setFixedWidth(140)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.brand_header = QFrame()
        self.brand_header.setObjectName("brandHeader")
        self.brand_header.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        brand_shadow = QGraphicsDropShadowEffect(self.brand_header)
        brand_shadow.setBlurRadius(0)
        brand_shadow.setOffset(0, 5)
        brand_shadow.setColor(QColor(0, 0, 0, 100))
        self.brand_header.setGraphicsEffect(brand_shadow)

        brand_layout = QVBoxLayout(self.brand_header)
        brand_layout.setContentsMargins(12, 8, 12, 8)
        self.brand = QLabel("ReConnect")
        self.brand.setObjectName("brand")
        self.brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_layout.addWidget(self.brand)
        layout.addWidget(self.brand_header)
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
        self.button_effects = {}
        self.button_progress = {}
        self.button_animations = {}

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
                QSizePolicy.Policy.Fixed,
            )
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            shadow = QGraphicsDropShadowEffect(button)
            shadow.setBlurRadius(0)
            shadow.setOffset(0, 0)
            shadow.setColor(QColor(0, 0, 0, 100))
            button.setGraphicsEffect(shadow)
            button.installEventFilter(self)

            button.clicked.connect(
                lambda checked=False, page=name:
                self.page_requested.emit(page)
            )

            self.nav_group.addButton(button)
            self.nav_buttons.append(button)
            self.buttons_by_page[name] = button
            self.button_effects[button] = shadow
            self.button_progress[button] = 0.0
            self.nav_layout.addWidget(button)

        self.nav_layout.addStretch()

    def eventFilter(self, watched, event):
        if watched in self.button_effects:
            if event.type() == QEvent.Type.Enter:
                self._animate_button(watched, watched.isChecked(), hovered=True)
            elif event.type() == QEvent.Type.Leave:
                self._animate_button(watched, watched.isChecked(), hovered=False)
        return super().eventFilter(watched, event)

    def set_current_page(self, name):
        button = self.buttons_by_page.get(name)
        if button is None:
            return

        for page_name, page_button in self.buttons_by_page.items():
            selected = page_name == name
            page_button.setChecked(selected)
            self._animate_button(
                page_button,
                selected,
                hovered=page_button.underMouse(),
            )

    def resize_for_window(self, window_width):
        sidebar_width = max(120, min(260, round(window_width * 0.115)))
        self.setFixedWidth(sidebar_width)

        side_margin = max(8, min(20, round(sidebar_width * 0.085)))
        self.nav_layout.setContentsMargins(side_margin, 0, side_margin, 0)
        self.layout().setSpacing(max(6, round(sidebar_width * 0.07)))
        self.brand_header.setFixedHeight(
            max(42, min(68, round(sidebar_width * 0.36)))
        )

        brand_font_size = max(16, min(28, round(sidebar_width * 0.14)))
        self.brand.setStyleSheet(
            "font-size: {}px;".format(brand_font_size)
        )

        nav_font_size = max(12, min(22, round(sidebar_width * 0.1)))
        for button in self.nav_buttons:
            button.setStyleSheet(
                "font-size: {}px;".format(nav_font_size)
            )
            button.setFixedHeight(
                max(30, min(52, round(sidebar_width * 0.25)))
            )

    def _animate_button(self, button, selected, hovered=False):
        target = 1.0 if selected else 0.5 if hovered else 0.0
        running_animation = self.button_animations.get(button)
        if running_animation is not None:
            if running_animation.endValue() == target:
                return
            self.button_animations.pop(button)
            running_animation.stop()
            running_animation.deleteLater()

        start = self.button_progress[button]
        if abs(start - target) < 0.01:
            return

        animation = QVariantAnimation(self)
        animation.setDuration(180)
        animation.setStartValue(start)
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.valueChanged.connect(
            lambda value, current=button:
            self._apply_elevation(current, float(value))
        )
        animation.finished.connect(
            lambda current=button, running=animation:
            self._finish_animation(current, running)
        )
        self.button_animations[button] = animation
        animation.start()

    def _apply_elevation(self, button, progress):
        self.button_progress[button] = progress
        effect = self.button_effects[button]
        effect.setBlurRadius(0)
        effect.setOffset(0, 5 * progress)

    def _finish_animation(self, button, animation):
        if self.button_animations.get(button) is animation:
            self.button_animations.pop(button)
        animation.deleteLater()
