
"""Display-selection cards for Screen Sync."""

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QButtonGroup
)
from PySide6.QtGui import QGuiApplication


class MonitorSelector(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.selected_monitor = None
        self.buttons = QButtonGroup(self)
        self.buttons.setExclusive(True)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        for index, screen in enumerate(QGuiApplication.screens()):
            button = QPushButton(
                f"{screen.name()}\n"
                f"{screen.size().width()} × {screen.size().height()}"
            )

            button.setCheckable(True)
            button.setMinimumHeight(70)
            button.setProperty("monitor_index", index)

            self.buttons.addButton(button)
            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)
                self.selected_monitor = index

            button.clicked.connect(
                lambda checked, i=index: setattr(
                    self, "selected_monitor", i
                )
            )


    def get_selected_display_id(self, engine):
        """Match the selected Qt screen to a Swift display ID."""

        screens = QGuiApplication.screens()
        selected_screen = screens[self.selected_monitor]
        geometry = selected_screen.geometry()

        displays = engine.list_capture_displays()

        matches = [
            display for display in displays
            if f"{geometry.width()}x{geometry.height()}"
               in display.get("description", "")
        ]

        if len(matches) != 1:
            raise RuntimeError(
                "Cannot uniquely match the selected monitor "
                "to a ScreenCaptureKit display."
            )

        return matches[0]["id"]

