import sys

from PySide6.QtWidgets import QApplication, QMainWindow, QStackedWidget

from frontend.admin_dashboard import AdminDashboardWidget
from frontend.createAccount import CreateAccountWidget
from frontend.login import LoginWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("ReConnect")
        self.resize(1920, 1080)
        self.setMinimumSize(1050, 700)

        self.pages = QStackedWidget()
        self.login_widget = LoginWidget()
        self.create_account_widget = CreateAccountWidget()
        self.admin_dashboard = AdminDashboardWidget()

        self.pages.addWidget(self.login_widget)
        self.pages.addWidget(self.create_account_widget)
        self.pages.addWidget(self.admin_dashboard)
        self.setCentralWidget(self.pages)

        self.login_widget.create_account_requested.connect(
            self.show_create_account
        )
        self.login_widget.login_succeeded.connect(self.show_dashboard)
        self.admin_dashboard.sign_out_requested.connect(self.show_login)
        self.create_account_widget.sign_in_requested.connect(
            self.show_login
        )

    def show_dashboard(self):
        self.admin_dashboard.show_page("Dashboard")
        self.pages.setCurrentWidget(self.admin_dashboard)

    def show_login(self):
        self.pages.setCurrentWidget(self.login_widget)

    def show_create_account(self):
        self.pages.setCurrentWidget(self.create_account_widget)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setOrganizationName("ReConnect")
    app.setApplicationName("ReConnect")
    app.setStyle("Fusion")
    window = MainWindow()
    try:
        window.admin_dashboard.start_notification_server()
    except RuntimeError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    window.show()
    sys.exit(app.exec())