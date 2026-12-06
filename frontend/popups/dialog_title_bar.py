from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel

if __package__ and __package__.startswith("frontend."):
    from frontend.style_loader import load_stylesheet
else:
    from style_loader import load_stylesheet


class DialogTitleBar(QFrame):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self._drag_offset = None
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        title_label = QLabel(title)
        title_label.setStyleSheet(
            load_stylesheet("components/calendar_event_title_bar.qss")
        )
        layout.addWidget(title_label)
        layout.addStretch()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = (
                event.globalPosition().toPoint()
                - self.window().frameGeometry().topLeft()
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
