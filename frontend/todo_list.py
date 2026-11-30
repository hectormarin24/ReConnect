"""UI-only To-Do List dashboard for ReConnect.

The screen mirrors the four Figma states: the default empty dashboard and the
Today, Upcoming, and Completed filter views. Tasks are stored in memory only;
closing the application resets the sample data.
"""

import sys

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


SAMPLE_TASKS = [
    {
        "id": 1,
        "title": "Send donor information to Ahmed",
        "due": "Due 2:00 pm",
        "category": "Today",
        "completed": False,
    },
    {
        "id": 2,
        "title": "Meeting",
        "due": "Due 8:00 pm",
        "category": "Today",
        "completed": False,
    },
    {
        "id": 3,
        "title": "Prepare volunteer roster",
        "due": "Due tomorrow",
        "category": "Upcoming",
        "completed": False,
    },
    {
        "id": 4,
        "title": "Meeting volunteers",
        "due": "Due tomorrow",
        "category": "Upcoming",
        "completed": False,
    },
]


class AddTaskDialog(QDialog):
    """Collect a new task without connecting to a backend."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Task | ReConnect")
        self.setModal(True)
        self.setFixedWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(10)

        heading = QLabel("Add Task")
        heading.setObjectName("dialogHeading")

        subtitle = QLabel("Create a task for your To-Do list.")
        subtitle.setObjectName("dialogSubtitle")

        title_label = QLabel("Task name")
        title_label.setObjectName("fieldLabel")

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter a task name")
        self.title_input.setAccessibleName("Task name")

        category_label = QLabel("List")
        category_label.setObjectName("fieldLabel")

        self.category_input = QComboBox()
        self.category_input.addItems(["Today", "Upcoming"])
        self.category_input.setAccessibleName("Task list")

        due_label = QLabel("Due")
        due_label.setObjectName("fieldLabel")

        self.due_input = QLineEdit()
        self.due_input.setPlaceholderText("Example: 4:30 pm or tomorrow")
        self.due_input.setAccessibleName("Due time")

        self.validation_message = QLabel("")
        self.validation_message.setObjectName("validationMessage")
        self.validation_message.setMinimumHeight(20)

        button_row = QHBoxLayout()
        button_row.setSpacing(10)
        button_row.addStretch()

        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("cancelButton")
        cancel_button.clicked.connect(self.reject)

        add_button = QPushButton("Add Task")
        add_button.setObjectName("confirmButton")
        add_button.clicked.connect(self.validate_and_accept)

        button_row.addWidget(cancel_button)
        button_row.addWidget(add_button)

        layout.addWidget(heading)
        layout.addWidget(subtitle)
        layout.addSpacing(10)
        layout.addWidget(title_label)
        layout.addWidget(self.title_input)
        layout.addSpacing(4)
        layout.addWidget(category_label)
        layout.addWidget(self.category_input)
        layout.addSpacing(4)
        layout.addWidget(due_label)
        layout.addWidget(self.due_input)
        layout.addWidget(self.validation_message)
        layout.addSpacing(4)
        layout.addLayout(button_row)

        self.title_input.returnPressed.connect(self.validate_and_accept)
        self.due_input.returnPressed.connect(self.validate_and_accept)
        self.title_input.setFocus()

        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
                color: #111111;
                font-family: Arial;
            }

            QLabel#dialogHeading {
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#dialogSubtitle {
                color: #666666;
                font-size: 13px;
            }

            QLabel#fieldLabel {
                font-size: 13px;
                font-weight: bold;
            }

            QLabel#validationMessage {
                color: #B42318;
                font-size: 12px;
            }

            QLineEdit,
            QComboBox {
                background-color: #FFFFFF;
                border: 1px solid #A8A8A8;
                border-radius: 3px;
                min-height: 39px;
                padding: 0 10px;
                font-size: 13px;
            }

            QLineEdit:focus,
            QComboBox:focus {
                border: 2px solid #247A63;
            }

            QPushButton {
                border-radius: 3px;
                min-width: 90px;
                min-height: 38px;
                padding: 0 14px;
                font-weight: bold;
            }

            QPushButton#cancelButton {
                background-color: #FFFFFF;
                color: #111111;
                border: 1px solid #A8A8A8;
            }

            QPushButton#cancelButton:hover {
                background-color: #F0F0F0;
            }

            QPushButton#confirmButton {
                background-color: #087A43;
                color: #FFFFFF;
                border: 1px solid #087A43;
            }

            QPushButton#confirmButton:hover {
                background-color: #066637;
            }
        """)

    def validate_and_accept(self):
        if not self.title_input.text().strip():
            self.validation_message.setText("Enter a task name.")
            self.title_input.setFocus()
            return

        self.accept()

    def task_values(self):
        due_text = self.due_input.text().strip()
        if due_text and not due_text.lower().startswith("due"):
            due_text = f"Due {due_text}"

        if not due_text:
            due_text = (
                "Due today"
                if self.category_input.currentText() == "Today"
                else "Due upcoming"
            )

        return {
            "title": self.title_input.text().strip(),
            "due": due_text,
            "category": self.category_input.currentText(),
            "completed": False,
        }


class TodoListWindow(QWidget):
    """Interactive, UI-only implementation of the Figma To-Do screens."""

    navigation_requested = Signal(str)

    NAVIGATION_ITEMS = [
        "Dashboard",
        "Contacts",
        "Cases",
        "Calendar",
        "To-Do",
        "Notifications",
        "Admin",
        "Settings",
    ]

    FILTERS = ["Today", "Upcoming", "Completed"]

    def __init__(self):
        super().__init__()

        self.setWindowTitle("My To-Do List | ReConnect")
        self.resize(1250, 720)
        self.setMinimumSize(1000, 620)

        self.tasks = [task.copy() for task in SAMPLE_TASKS]
        self.next_task_id = max(task["id"] for task in self.tasks) + 1
        self.selected_filter = None
        self.nav_buttons = {}
        self.filter_buttons = {}

        self.build_ui()
        self.apply_styles()
        self.render_tasks()

    def build_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self.create_sidebar())
        main_layout.addWidget(self.create_content(), 1)

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 24)
        sidebar_layout.setSpacing(0)

        brand = QFrame()
        brand.setObjectName("brand")
        brand.setFixedHeight(78)

        brand_layout = QVBoxLayout(brand)
        brand_layout.setContentsMargins(30, 0, 20, 0)

        logo = QLabel("ReConnect")
        logo.setObjectName("logo")
        brand_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignVCenter)

        sidebar_layout.addWidget(brand)
        sidebar_layout.addSpacing(12)

        for item in self.NAVIGATION_ITEMS:
            button = QPushButton(item)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, name=item: self.select_navigation(name)
            )
            self.nav_buttons[item] = button
            sidebar_layout.addWidget(button)

        self.nav_buttons["To-Do"].setChecked(True)
        sidebar_layout.addStretch()
        return sidebar

    def create_content(self):
        content = QFrame()
        content.setObjectName("content")

        layout = QVBoxLayout(content)
        layout.setContentsMargins(54, 18, 48, 32)
        layout.setSpacing(0)

        header_row = QHBoxLayout()

        title_column = QVBoxLayout()
        title_column.setSpacing(6)

        title = QLabel("My To-Do List")
        title.setObjectName("heading")

        subtitle = QLabel(
            "Tasks can be entered manually or created from scheduled interactions"
        )
        subtitle.setObjectName("subtitle")

        title_column.addWidget(title)
        title_column.addWidget(subtitle)

        self.add_task_button = QPushButton("+Add Task")
        self.add_task_button.setObjectName("addTaskButton")
        self.add_task_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_task_button.clicked.connect(self.open_add_task_dialog)

        header_row.addLayout(title_column)
        header_row.addStretch()
        header_row.addWidget(
            self.add_task_button,
            alignment=Qt.AlignmentFlag.AlignTop,
        )

        layout.addLayout(header_row)
        layout.addSpacing(14)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(18)

        for filter_name in self.FILTERS:
            button = QPushButton(filter_name)
            button.setObjectName("filterButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFixedSize(180, 58)
            button.clicked.connect(
                lambda checked=False, name=filter_name:
                self.select_filter(name)
            )
            self.filter_buttons[filter_name] = button
            filter_row.addWidget(button)

        filter_row.addStretch()
        layout.addLayout(filter_row)
        layout.addSpacing(10)

        self.task_scroll = QScrollArea()
        self.task_scroll.setObjectName("taskScroll")
        self.task_scroll.setWidgetResizable(True)
        self.task_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.task_container = QWidget()
        self.task_container.setObjectName("taskContainer")
        self.task_layout = QVBoxLayout(self.task_container)
        self.task_layout.setContentsMargins(0, 0, 0, 0)
        self.task_layout.setSpacing(12)
        self.task_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.task_scroll.setWidget(self.task_container)
        layout.addWidget(self.task_scroll, 1)
        return content

    def select_navigation(self, item):
        for name, button in self.nav_buttons.items():
            button.setChecked(name == item)

        self.navigation_requested.emit(item)

    def select_filter(self, filter_name):
        # Clicking the selected filter again returns to the blank Figma state.
        if self.selected_filter == filter_name:
            self.selected_filter = None
        else:
            self.selected_filter = filter_name

        for name, button in self.filter_buttons.items():
            button.setChecked(name == self.selected_filter)

        self.render_tasks()

    def visible_tasks(self):
        if self.selected_filter is None:
            return []

        if self.selected_filter == "Completed":
            return [task for task in self.tasks if task["completed"]]

        return [
            task
            for task in self.tasks
            if not task["completed"]
            and task["category"] == self.selected_filter
        ]

    def render_tasks(self):
        while self.task_layout.count():
            item = self.task_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        for task in self.visible_tasks():
            self.task_layout.addWidget(self.create_task_card(task))

        self.task_layout.addStretch()

    def create_task_card(self, task):
        card = QFrame()
        card.setObjectName("taskCard")
        card.setMinimumHeight(84)
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        layout = QHBoxLayout(card)
        layout.setContentsMargins(24, 12, 22, 12)
        layout.setSpacing(20)

        checkbox = QCheckBox()
        checkbox.setObjectName("taskCheckbox")
        checkbox.setAccessibleName(f"Complete {task['title']}")
        checkbox.setChecked(task["completed"])
        checkbox.setCursor(Qt.CursorShape.PointingHandCursor)
        checkbox.stateChanged.connect(
            lambda state, task_id=task["id"]:
            self.set_task_completed(task_id, state == Qt.CheckState.Checked.value)
        )

        details = QVBoxLayout()
        details.setSpacing(7)

        task_title = QLabel(task["title"])
        task_title.setObjectName(
            "completedTaskTitle" if task["completed"] else "taskTitle"
        )

        due = QLabel(task["due"])
        due.setObjectName("taskDue")

        details.addWidget(task_title)
        details.addWidget(due)

        status_text = "Completed" if task["completed"] else task["category"]
        status = QLabel(status_text)
        status.setObjectName("taskStatus")

        layout.addWidget(checkbox, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(details, 1)
        layout.addWidget(status, alignment=Qt.AlignmentFlag.AlignVCenter)
        return card

    def set_task_completed(self, task_id, completed):
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = completed
                break

        self.render_tasks()

    def open_add_task_dialog(self):
        dialog = AddTaskDialog(self)

        if self.selected_filter in ("Today", "Upcoming"):
            dialog.category_input.setCurrentText(self.selected_filter)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        new_task = dialog.task_values()
        new_task["id"] = self.next_task_id
        self.next_task_id += 1
        self.tasks.append(new_task)

        self.selected_filter = new_task["category"]
        for name, button in self.filter_buttons.items():
            button.setChecked(name == self.selected_filter)
        self.render_tasks()

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                color: #111111;
                font-family: Arial;
            }

            TodoListWindow {
                background-color: #FFFFFF;
            }

            QFrame#sidebar {
                background-color: #3F4F87;
            }

            QFrame#brand {
                background-color: #111B55;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }

            QLabel#logo {
                color: #FFFFFF;
                font-size: 28px;
                font-weight: bold;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                min-height: 47px;
                margin: 2px 12px;
                padding-left: 18px;
                text-align: left;
                font-size: 17px;
            }

            QPushButton#navButton:hover {
                background-color: #50629A;
            }

            QPushButton#navButton:checked {
                background-color: #5E73AB;
                border-bottom: 4px solid #27386C;
            }

            QFrame#content,
            QWidget#taskContainer {
                background-color: #FFFFFF;
            }

            QLabel#heading {
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #666666;
                font-size: 13px;
            }

            QPushButton#addTaskButton {
                background-color: #087A43;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                min-width: 130px;
                min-height: 42px;
                padding: 0 14px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#addTaskButton:hover {
                background-color: #066637;
            }

            QPushButton#addTaskButton:pressed {
                background-color: #054F2B;
            }

            QPushButton#filterButton {
                background-color: #FFFFFF;
                color: #080808;
                border: 1px solid #9A9A9A;
                border-radius: 0;
                font-size: 26px;
                font-weight: bold;
            }

            QPushButton#filterButton:hover {
                background-color: #F2F7F5;
                border: 1px solid #247A63;
            }

            QPushButton#filterButton:checked {
                background-color: #247A63;
                color: #FFFFFF;
                border: 1px solid #247A63;
            }

            QScrollArea#taskScroll {
                background-color: #FFFFFF;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #F2F2F2;
                width: 10px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #B4B4B4;
                border-radius: 5px;
                min-height: 30px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }

            QFrame#taskCard {
                background-color: #FFFFFF;
                border: 1px solid #C8C8C8;
                border-bottom: 2px solid #AFAFAF;
            }

            QCheckBox#taskCheckbox {
                spacing: 0;
            }

            QCheckBox#taskCheckbox::indicator {
                width: 34px;
                height: 34px;
                background-color: #FFFFFF;
                border: 1px solid #777777;
            }

            QCheckBox#taskCheckbox::indicator:hover {
                border: 2px solid #247A63;
            }

            QCheckBox#taskCheckbox::indicator:checked {
                background-color: #247A63;
                border: 1px solid #247A63;
            }

            QLabel#taskTitle,
            QLabel#completedTaskTitle {
                font-size: 14px;
                font-weight: bold;
            }

            QLabel#completedTaskTitle {
                color: #6B7280;
                text-decoration: line-through;
            }

            QLabel#taskDue {
                color: #222222;
                font-size: 13px;
            }

            QLabel#taskStatus {
                color: #00822B;
                font-size: 13px;
                font-weight: bold;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TodoListWindow()
    window.show()
    sys.exit(app.exec())
