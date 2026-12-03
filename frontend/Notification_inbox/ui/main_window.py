
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QLineEdit,
    QScrollArea,
    QVBoxLayout,
    QHBoxLayout,
)

if __package__ and "." in __package__:
    from ..data.sample_messages import SAMPLE_MESSAGES
    from .message_card import MessageCard
else:
    from data.sample_messages import SAMPLE_MESSAGES
    from ui.message_card import MessageCard

if __package__ and __package__.startswith("frontend."):
    from frontend.style_loader import load_stylesheet
else:
    from style_loader import load_stylesheet


class NotificationInboxWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.setObjectName("notificationInbox")
        self.setMinimumSize(600, 400)

        # Load the sample message data.
        self.messages = [
            message.copy() for message in SAMPLE_MESSAGES
        ]

        self.selected_channel = "All"
        self.nav_buttons = {}

        self.setStyleSheet(load_stylesheet("components/notification_inbox.qss"))

        self.create_ui()
        self.show_messages()

    # Build the main interface.
    def create_ui(self):
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.create_sidebar(root_layout)
        self.create_inbox(root_layout)

    # Create the sidebar and channel filters.
    def create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 15)
        sidebar_layout.setSpacing(5)

        title = QLabel("Notification Inbox")
        title.setObjectName("appTitle")
        title.setWordWrap(True)

        sidebar_layout.addWidget(title)
        sidebar_layout.addSpacing(20)

        for channel in ["All", "Email", "WhatsApp", "SMS"]:
            label = "Inbox" if channel == "All" else channel

            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(40)

            button.setProperty(
                "selected",
                channel == self.selected_channel,
            )

            button.clicked.connect(
                lambda checked=False, c=channel:
                self.filter_messages(c)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons[channel] = button

        sidebar_layout.addStretch()
        parent_layout.addWidget(sidebar)

    # Create the main inbox area.
    def create_inbox(self, parent_layout):
        content = QWidget()
        content_layout = QVBoxLayout(content)

        content_layout.setContentsMargins(25, 25, 25, 25)
        content_layout.setSpacing(0)

        title = QLabel("Messages")
        title.setObjectName("pageTitle")

        content_layout.addWidget(title)
        content_layout.addSpacing(15)

        self.search = QLineEdit()
        self.search.setObjectName("searchInput")
        self.search.setPlaceholderText("Search messages...")
        self.search.setMinimumHeight(38)

        self.search.textChanged.connect(self.show_messages)

        content_layout.addWidget(self.search)
        content_layout.addSpacing(15)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.message_frame = QWidget()
        self.message_frame.setObjectName("messageList")

        self.message_layout = QVBoxLayout(self.message_frame)
        self.message_layout.setContentsMargins(0, 0, 5, 0)
        self.message_layout.setSpacing(5)
        self.message_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        self.scroll_area.setWidget(self.message_frame)

        content_layout.addWidget(self.scroll_area, 1)
        parent_layout.addWidget(content, 1)

    # Filter messages by channel.
    def filter_messages(self, channel):
        self.selected_channel = channel

        for name, button in self.nav_buttons.items():
            button.setProperty(
                "selected",
                name == self.selected_channel,
            )

            # Refresh the style after changing the property.
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

        self.show_messages()

    # Search and display matching messages.
    def show_messages(self, text=None):
        # Remove the previously displayed widgets.
        while self.message_layout.count():
            item = self.message_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        query = self.search.text().lower().strip()

        filtered_messages = [
            message
            for message in self.messages
            if (
                self.selected_channel == "All"
                or message["channel"] == self.selected_channel
            )
            and (
                query in message["sender"].lower()
                or query in message["preview"].lower()
                or query in message["channel"].lower()
            )
        ]

        if not filtered_messages:
            empty_label = QLabel("No messages found.")
            empty_label.setObjectName("emptyLabel")
            empty_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.message_layout.addWidget(empty_label)
            return

        for message in filtered_messages:
            card = MessageCard(message)
            self.message_layout.addWidget(card)

        self.message_layout.addStretch()


NotificationInbox = NotificationInboxWidget
