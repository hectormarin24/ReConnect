"""UI-only To-Do List dashboard for ReConnect.

The screen mirrors the four Figma states: the default empty dashboard and the
Today, Upcoming, and Completed filter views. Tasks are stored in memory only;
closing the application resets the sample data.
"""

import sys

from PySide6.QtCore import Qt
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

if __package__:
    from frontend.popups.dialog_title_bar import DialogTitleBar
    from frontend.style_loader import load_stylesheet
else:
    from popups.dialog_title_bar import DialogTitleBar
    from style_loader import load_stylesheet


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
        self.setObjectName("taskDialog")
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint
        )
        self.setModal(True)
        self.setFixedWidth(440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 22)
        layout.setSpacing(10)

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

        layout.addWidget(DialogTitleBar("Add Task", self))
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

        self.setStyleSheet(load_stylesheet("dialogs/add_task_dialog.qss"))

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


class TodoListWidget(QWidget):
    """Interactive, UI-only implementation of the Figma To-Do screens."""

    FILTERS = ["Today", "Upcoming", "Completed"]

    def __init__(self):
        super().__init__()

        self.setObjectName("todoListPage")

        self.tasks = [task.copy() for task in SAMPLE_TASKS]
        self.next_task_id = max(task["id"] for task in self.tasks) + 1
        self.selected_filter = "Today"
        self.filter_buttons = {}

        self.build_ui()
        self.apply_styles()
        self.render_tasks()

    def build_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self.create_content(), 1)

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
            button.setChecked(filter_name == self.selected_filter)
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
        self.setStyleSheet(load_stylesheet("pages/todo_list.qss"))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TodoListWidget()
    window.resize(1250, 720)
    window.show()
    sys.exit(app.exec())
