import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QVBoxLayout,
    QHBoxLayout,
    QGraphicsDropShadowEffect,
    QMessageBox,
)
from PySide6.QtGui import QColor


class SettingsWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Settings | ReConnect")
        self.resize(1250, 700)
        self.setMinimumSize(1000, 650)

        # Default settings for the frontend prototype.
        self.saved_interval = "30 Days"

        self.build_ui()
        self.apply_styles()

    def build_ui(self):
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self.build_sidebar())

        # Main content area
        content = QFrame()
        content.setObjectName("content")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(40, 25, 40, 25)
        content_layout.setSpacing(20)

        heading = QLabel("Settings")
        heading.setObjectName("heading")
        content_layout.addWidget(heading)

        # Profile and follow-up interval
        top_layout = QHBoxLayout()
        top_layout.setSpacing(25)
        top_layout.setAlignment(Qt.AlignTop)

        # ----------------------------------
        # My Profile
        # ----------------------------------
        profile_layout = QVBoxLayout()
        profile_layout.setSpacing(10)

        profile_heading = QLabel("My Profile")
        profile_heading.setObjectName("sectionHeading")
        profile_layout.addWidget(profile_heading)

        profile_card = QFrame()
        profile_card.setObjectName("settingsCard")
        profile_card.setMinimumHeight(125)

        profile_card_layout = QVBoxLayout(profile_card)
        profile_card_layout.setContentsMargins(30, 20, 30, 20)
        profile_card_layout.setSpacing(8)

        # Sample profile from the Figma mockup.
        profile_name = QLabel("John Doe")
        profile_name.setObjectName("profileName")

        profile_email = QLabel("John.Doe@example.com")
        profile_email.setObjectName("profileDetails")

        profile_role = QLabel("Administrator")
        profile_role.setObjectName("profileDetails")

        profile_card_layout.addWidget(profile_name)
        profile_card_layout.addWidget(profile_email)
        profile_card_layout.addWidget(profile_role)

        self.add_shadow(profile_card)

        profile_layout.addWidget(profile_card)
        top_layout.addLayout(profile_layout, 3)

        # ----------------------------------
        # Default Follow-Up Interval
        # ----------------------------------
        interval_layout = QVBoxLayout()
        interval_layout.setSpacing(10)

        interval_heading = QLabel("Default Follow-Up Interval")
        interval_heading.setObjectName("sectionHeading")
        interval_layout.addWidget(interval_heading)

        self.interval_dropdown = QComboBox()
        self.interval_dropdown.setObjectName("intervalDropdown")

        self.interval_dropdown.addItems([
            "7 Days",
            "14 Days",
            "30 Days",
            "60 Days",
            "90 Days",
        ])

        self.interval_dropdown.setCurrentText(self.saved_interval)
        self.interval_dropdown.setMinimumHeight(42)

        self.add_shadow(self.interval_dropdown)

        interval_layout.addWidget(self.interval_dropdown)
        interval_layout.addStretch()

        top_layout.addLayout(interval_layout, 2)
        content_layout.addLayout(top_layout)

        # ----------------------------------
        # Connected Services
        # ----------------------------------
        services_heading = QLabel("Connected Services")
        services_heading.setObjectName("sectionHeading")
        content_layout.addWidget(services_heading)

        services_layout = QVBoxLayout()
        services_layout.setSpacing(14)

        # Sample connection states based on the Figma design.
        # Actual service integration will be implemented later.
        services = [
            ("Google Calendar", True),
            ("Apple Calendar", False),
            ("Email", True),
            ("WhatsApp", False),
        ]

        for service_name, connected in services:
            service_card = self.create_service_card(
                service_name,
                connected
            )
            services_layout.addWidget(service_card)

        services_container = QWidget()
        services_container.setLayout(services_layout)
        services_layout.setContentsMargins(0, 0, 0, 0)
        services_container.setMaximumWidth(600)

        content_layout.addWidget(services_container)
        content_layout.addStretch()

        # ----------------------------------
        # Save Changes and Sign Out
        # ----------------------------------
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(20)
        actions_layout.addStretch()

        save_button = QPushButton("Save Changes")
        save_button.setObjectName("saveButton")
        save_button.setFixedSize(145, 45)
        save_button.setCursor(Qt.PointingHandCursor)
        save_button.clicked.connect(self.save_settings)

        signout_button = QPushButton("Sign Out")
        signout_button.setObjectName("signoutButton")
        signout_button.setFixedSize(115, 45)
        signout_button.setCursor(Qt.PointingHandCursor)
        signout_button.clicked.connect(self.sign_out)

        self.add_shadow(save_button)
        self.add_shadow(signout_button)

        actions_layout.addWidget(save_button)
        actions_layout.addWidget(signout_button)

        content_layout.addLayout(actions_layout)
        main_layout.addWidget(content, 1)

    # ----------------------------------
    # Sidebar
    # ----------------------------------
    def build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 0, 15, 20)
        sidebar_layout.setSpacing(12)

        logo = QLabel("ReConnect")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignCenter)
        logo.setFixedHeight(85)

        sidebar_layout.addWidget(logo)

        navigation_items = [
            "Dashboard",
            "Contacts",
            "Cases",
            "Calendar",
            "To-Do",
            "Notifications",
            "Admin",
            "Settings",
        ]

        for item in navigation_items:
            label = QLabel(item)

            label.setObjectName(
                "activeNav" if item == "Settings" else "navItem"
            )

            label.setAlignment(
                Qt.AlignLeft | Qt.AlignVCenter
            )

            label.setFixedHeight(45)
            sidebar_layout.addWidget(label)

        sidebar_layout.addStretch()

        return sidebar

    # ----------------------------------
    # Connected service cards
    # ----------------------------------
    def create_service_card(self, service_name, connected):
        card = QFrame()
        card.setObjectName("settingsCard")
        card.setMinimumHeight(58)

        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(25, 8, 25, 8)

        service_label = QLabel(service_name)
        service_label.setObjectName("serviceName")

        status_button = QPushButton(
            "Connected" if connected else "Connect"
        )

        status_button.setObjectName(
            "connectedButton" if connected else "connectButton"
        )

        status_button.setCursor(Qt.PointingHandCursor)
        status_button.setFixedWidth(110)

        status_button.clicked.connect(
            lambda checked=False,
            name=service_name,
            state=connected: self.handle_connection(name, state)
        )

        card_layout.addWidget(service_label)
        card_layout.addStretch()
        card_layout.addWidget(status_button)

        self.add_shadow(card)

        return card

    # ----------------------------------
    # Service connection handling
    # ----------------------------------
    def handle_connection(self, service_name, connected):
        if connected:
            QMessageBox.information(
                self,
                "Connected Service",
                f"{service_name} is marked as connected "
                "in this frontend prototype."
            )
        else:
            QMessageBox.warning(
                self,
                "Connection Unavailable",
                f"Unable to connect to {service_name}.\n\n"
                "Service integration is not available yet."
            )

    # ----------------------------------
    # Save settings
    # ----------------------------------
    def save_settings(self):
        self.saved_interval = self.interval_dropdown.currentText()

        QMessageBox.information(
            self,
            "Settings Saved",
            "Settings saved for this session.\n\n"
            f"Default Follow-Up Interval: {self.saved_interval}"
        )

    # ----------------------------------
    # Sign out
    # ----------------------------------
    def sign_out(self):
        response = QMessageBox.question(
            self,
            "Sign Out",
            "Are you sure you want to sign out?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if response == QMessageBox.Yes:
            # Close the standalone frontend prototype.
            # Authentication integration will be handled later.
            self.close()

    # ----------------------------------
    # Card shadow effect
    # ----------------------------------
    def add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect(widget)
        shadow.setBlurRadius(8)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 65))
        widget.setGraphicsEffect(shadow)

    # ----------------------------------
    # Application styling
    # ----------------------------------
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                font-family: "Segoe UI";
                font-size: 14px;
                color: #111111;
            }

            QFrame#sidebar {
                background-color: #3C457B;
            }

            QLabel#logo {
                background-color: #101743;
                color: white;
                font-size: 30px;
                font-weight: bold;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }

            QLabel#navItem {
                color: white;
                font-size: 20px;
                padding-left: 15px;
            }

            QLabel#activeNav {
                background-color: #56679B;
                color: white;
                font-size: 20px;
                padding-left: 15px;
                border-radius: 6px;
            }

            QFrame#content {
                background-color: #E5EAED;
            }

            QLabel#heading {
                font-size: 32px;
                font-weight: bold;
            }

            QLabel#sectionHeading {
                font-size: 21px;
                font-weight: bold;
            }

            QFrame#settingsCard {
                background-color: #FFFFFF;
                border: 2px solid #D6D6D6;
                border-radius: 12px;
            }

            QLabel#profileName {
                font-size: 20px;
                font-weight: bold;
            }

            QLabel#profileDetails {
                font-size: 13px;
                color: #444444;
            }

            QLabel#serviceName {
                font-size: 15px;
                font-weight: bold;
            }

            QComboBox#intervalDropdown {
                background-color: white;
                border: 2px solid #D6D6D6;
                border-radius: 6px;
                padding-left: 15px;
                padding-right: 10px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #111111;
                selection-background-color: #56679B;
                selection-color: white;
            }

            QPushButton#connectedButton {
                background-color: transparent;
                color: #146B3A;
                font-weight: bold;
                border: none;
                padding: 8px;
            }

            QPushButton#connectButton {
                background-color: transparent;
                color: #444BD8;
                font-weight: bold;
                border: none;
                padding: 8px;
            }

            QPushButton#connectButton:hover {
                background-color: #EDF0FF;
                border-radius: 6px;
            }

            QPushButton#connectedButton:hover {
                background-color: #E7F4EB;
                border-radius: 6px;
            }

            QPushButton#saveButton {
                background-color: #17663C;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 7px;
            }

            QPushButton#saveButton:hover {
                background-color: #21854E;
            }

            QPushButton#signoutButton {
                background-color: white;
                color: #FF2525;
                font-weight: bold;
                border: none;
                border-radius: 7px;
            }

            QPushButton#signoutButton:hover {
                background-color: #FFE8E8;
            }

            QMessageBox {
                background-color: white;
            }
        """)


# Run the Settings page independently for testing.
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SettingsWindow()
    window.show()
    sys.exit(app.exec())