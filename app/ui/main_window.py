
"""Main control window for HyperX RGB Studio."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QStackedWidget, QSlider, QCheckBox, QScrollArea
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton, QHBoxLayout, QButtonGroup
from app.ui.monitor_selector import MonitorSelector
from PySide6.QtWidgets import QColorDialog
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
class MainWindow(QWidget):

    def __init__(self, engine):
        super().__init__()
        self.engine = engine

        self._running = False
        self._thread = None

        self.setWindowTitle("HyperX RGB Studio")
        self.setMinimumSize(360, 420)

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(16)


        title = QLabel("HyperX RGB Studio")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layout.addWidget(title)

        # Lighting effect selector
        self.selected_effect = "static"

        effect_layout = QHBoxLayout()
        effect_layout.setSpacing(0)

        self.effect_buttons = QButtonGroup(self)
        self.effect_buttons.setExclusive(True)

        for label, effect_id in [
            ("Screen Sync", "screen_sync"),
            ("Rainbow", "rainbow"),
            ("Solid Color", "static"),
        ]:
            button = QPushButton(label)
            button.setCheckable(True)
            button.setMinimumHeight(38)
            button.setProperty("effect_id", effect_id)

            if effect_id == self.selected_effect:
                button.setChecked(True)

            self.effect_buttons.addButton(button)
            effect_layout.addWidget(button)

            button.clicked.connect(
                lambda checked, b=button: setattr(
                    self, "selected_effect", b.property("effect_id")
                )
            )

        self.layout.addLayout(effect_layout)


        # Dynamic settings panel
        self.settings_stack = QStackedWidget()

        effect_pages = [
            ("screen_sync", "Screen Sync Settings\n\nMonitor • Smoothness • Saturation"),
            ("rainbow", "Rainbow Settings\n\nSpeed • Direction"),
            ("static", "Solid Color Settings\n\nColor Picker"),
        ]

        for effect_id, description in effect_pages:
            page = QWidget()
            page_layout = QVBoxLayout(page)

            label = QLabel(description)
            label.setWordWrap(True)
            page_layout.addWidget(label)


            if effect_id == "screen_sync":
                self.monitor_selector = MonitorSelector()

                def change_monitor(button):
                    if self.engine.active_effect != "screen_sync":
                        return

                    try:
                        display_id = self.monitor_selector.get_selected_display_id(
                            self.engine
                        )

                        if display_id == self.engine.screen_display_id:
                            return

                        self.engine.set_effect("static")
                        self.engine.stop_screen_capture()
                        self.engine.start_screen_capture(display_id)
                        self.engine.set_effect("screen_sync")

                    except Exception as error:
                        print(f"Monitor switching error: {error}")

                self.monitor_selector.buttons.buttonClicked.connect(
                    change_monitor
                )

                page_layout.addWidget(self.monitor_selector)

                # Screen Sync smoothness (0.00–0.95)
                self.smoothness = 0.7

                self.smoothness_label = QLabel("Smoothness: 0.70")
                page_layout.addWidget(self.smoothness_label)

                self.smoothness_slider = QSlider(Qt.Orientation.Horizontal)
                self.smoothness_slider.setRange(0, 95)
                self.smoothness_slider.setValue(70)
                self.smoothness_slider.setTickInterval(5)

                def update_smoothness(value):
                    self.smoothness = value / 100.0
                    self.smoothness_label.setText(
                        f"Smoothness: {self.smoothness:.2f}"
                    )
                    self.engine.screen_smoothness = self.smoothness

                self.smoothness_slider.valueChanged.connect(update_smoothness)

                page_layout.addWidget(self.smoothness_slider)

                # Screen Sync saturation (0.0–2.0)
                self.screen_saturation = 0.5

                self.saturation_label = QLabel("Screen Saturation: 0.50")
                page_layout.addWidget(self.saturation_label)

                self.saturation_slider = QSlider(Qt.Orientation.Horizontal)
                self.saturation_slider.setRange(0, 200)
                self.saturation_slider.setValue(50)

                def update_saturation(value):
                    self.screen_saturation = value / 100.0
                    self.saturation_label.setText(
                        f"Screen Saturation: {self.screen_saturation:.2f}"
                    )
                    self.engine.screen_saturation = self.screen_saturation

                self.saturation_slider.valueChanged.connect(update_saturation)
                page_layout.addWidget(self.saturation_slider)


            if effect_id == "rainbow":
                # Rainbow animation speed
                self.rainbow_speed = 1.0

                self.rainbow_speed_label = QLabel("Rainbow Speed: 1.0×")
                page_layout.addWidget(self.rainbow_speed_label)

                self.rainbow_speed_slider = QSlider(Qt.Orientation.Horizontal)
                self.rainbow_speed_slider.setRange(1, 50)
                self.rainbow_speed_slider.setValue(10)


                def update_rainbow_speed(value):
                    self.rainbow_speed = value / 10.0
                    self.rainbow_speed_label.setText(
                        f"Rainbow Speed: {self.rainbow_speed:.1f}×"
                    )
                    self.engine.rainbow_speed = self.rainbow_speed

                self.rainbow_speed_slider.valueChanged.connect(
                    update_rainbow_speed
                )

                page_layout.addWidget(self.rainbow_speed_slider)



                # Rainbow direction selector
                self.rainbow_direction = "right"

                direction_label = QLabel("Rainbow Direction")
                page_layout.addWidget(direction_label)

                direction_layout = QHBoxLayout()
                direction_layout.setSpacing(6)

                self.direction_buttons = QButtonGroup(self)
                self.direction_buttons.setExclusive(True)

                for icon, direction in [
                    ("←", "left"),
                    ("→", "right"),
                    ("↑", "up"),
                    ("↓", "down"),
                ]:
                    button = QPushButton(icon)
                    button.setCheckable(True)
                    button.setMinimumHeight(36)
                    button.setChecked(direction == self.rainbow_direction)
                    button.setToolTip(direction.capitalize())

                    self.direction_buttons.addButton(button)
                    direction_layout.addWidget(button)


                    button.clicked.connect(
                        lambda checked, d=direction: (
                            setattr(self, "rainbow_direction", d),
                            setattr(self.engine, "rainbow_direction", d)
                        )
                    )


                page_layout.addLayout(direction_layout)


            if effect_id == "static":
                # Solid Color settings
                self.solid_color = QColor("#B400FF")

                self.color_preview = QPushButton()
                self.color_preview.setMinimumHeight(65)

                def update_color_preview():
                    self.color_preview.setText(self.solid_color.name().upper())
                    self.color_preview.setStyleSheet(
                        f"background-color: {self.solid_color.name()};"
                        "color: white;"
                        "border-radius: 8px;"
                        "font-weight: bold;"
                    )

                def choose_color():
                    color = QColorDialog.getColor(
                        self.solid_color,
                        self,
                        "Choose Keyboard Color"
                    )

                    if color.isValid():
                        self.solid_color = color
                        update_color_preview()
                        self.engine.set_solid_color((
                            color.red(),
                            color.green(),
                            color.blue(),
                        ))


                self.color_preview.clicked.connect(choose_color)
                update_color_preview()

                page_layout.addWidget(self.color_preview)

            self.settings_stack.addWidget(page)
        self.settings_stack.setCurrentIndex(2)
        self.layout.addWidget(self.settings_stack)

        # Bass Reactive master toggle
        self.bass_reactive_enabled = True

        bass_row = QHBoxLayout()

        bass_label = QLabel("Bass Reactive")
        bass_row.addWidget(bass_label)
        bass_row.addStretch()

        self.bass_toggle = QCheckBox()
        self.bass_toggle.setChecked(False)
        self.bass_reactive_enabled = False
        self.bass_toggle.setCursor(Qt.CursorShape.PointingHandCursor)

        self.bass_toggle.setStyleSheet("""
            QCheckBox::indicator {
                width: 38px;
                height: 20px;
                border-radius: 10px;
                background-color: #777777;
            }
            QCheckBox::indicator:checked {
                background-color: #34C759;
            }
        """)

        self.bass_toggle.toggled.connect(
            lambda enabled: setattr(
                self, "bass_reactive_enabled", enabled
            )
        )

        self.bass_toggle.toggled.connect(
            self.engine.set_bass_reactive
        )

        bass_row.addWidget(self.bass_toggle)
        self.layout.addLayout(bass_row)

        # Bass Reactive mode selector
        self.bass_reactive_mode = "vibrant"

        self.bass_mode_widget = QWidget()
        bass_mode_layout = QHBoxLayout(self.bass_mode_widget)
        bass_mode_layout.setContentsMargins(0, 0, 0, 0)
        bass_mode_layout.setSpacing(0)

        self.bass_mode_buttons = QButtonGroup(self)
        self.bass_mode_buttons.setExclusive(True)

        for label, mode in [
            ("Brightness", "brightness"),
            ("Vibrant", "vibrant"),
        ]:
            button = QPushButton(label)
            button.setCheckable(True)
            button.setMinimumHeight(34)
            button.setChecked(mode == self.bass_reactive_mode)
            button.setProperty("bass_mode", mode)

            self.bass_mode_buttons.addButton(button)
            bass_mode_layout.addWidget(button)


            button.clicked.connect(
                lambda checked, m=mode: (
                    setattr(self, "bass_reactive_mode", m),
                    setattr(self.engine, "bass_reactive_mode", m)
                )
            )
        self.layout.addWidget(self.bass_mode_widget)

        # Bass sensitivity slider (0–100)
        self.bass_sensitivity = 20.0

        self.bass_sensitivity_widget = QWidget()
        sensitivity_layout = QVBoxLayout(self.bass_sensitivity_widget)
        sensitivity_layout.setContentsMargins(0, 0, 0, 0)

        self.bass_sensitivity_label = QLabel("Bass Sensitivity: 20")
        sensitivity_layout.addWidget(self.bass_sensitivity_label)

        self.bass_sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.bass_sensitivity_slider.setRange(0, 100)
        self.bass_sensitivity_slider.setValue(20)

        def update_bass_sensitivity(value):
            self.bass_sensitivity = float(value)
            self.bass_sensitivity_label.setText(
                f"Bass Sensitivity: {value}"
            )
            self.engine.bass_sensitivity = self.bass_sensitivity
            self.engine.bass_worker.sensitivity = self.bass_sensitivity


        self.bass_sensitivity_slider.valueChanged.connect(
            update_bass_sensitivity
        )

        sensitivity_layout.addWidget(self.bass_sensitivity_slider)
        self.layout.addWidget(self.bass_sensitivity_widget)

        self.bass_toggle.toggled.connect(
            self.bass_sensitivity_widget.setVisible
        )
        self.bass_sensitivity_widget.setVisible(
            self.bass_reactive_enabled
        )
        # Bass strength slider (0.00–1.00)
        self.bass_strength = 0.8

        self.bass_strength_widget = QWidget()
        strength_layout = QVBoxLayout(self.bass_strength_widget)
        strength_layout.setContentsMargins(0, 0, 0, 0)

        self.bass_strength_label = QLabel("Bass Strength: 0.80")
        strength_layout.addWidget(self.bass_strength_label)

        self.bass_strength_slider = QSlider(Qt.Orientation.Horizontal)
        self.bass_strength_slider.setRange(0, 100)
        self.bass_strength_slider.setValue(80)

        def update_bass_strength(value):
            self.bass_strength = value / 100.0
            self.bass_strength_label.setText(
                f"Bass Strength: {self.bass_strength:.2f}"
            )
            self.engine.bass_strength = self.bass_strength


        self.bass_strength_slider.valueChanged.connect(
            update_bass_strength
        )

        strength_layout.addWidget(self.bass_strength_slider)
        self.layout.addWidget(self.bass_strength_widget)

        # Show or hide with Bass Reactive
        self.bass_toggle.toggled.connect(
            self.bass_strength_widget.setVisible
        )
        self.bass_strength_widget.setVisible(
            self.bass_reactive_enabled
        )

        # Bass minimum brightness (0.00–1.00)
        self.bass_minimum_brightness = 0.3

        self.bass_minimum_widget = QWidget()
        minimum_layout = QVBoxLayout(self.bass_minimum_widget)
        minimum_layout.setContentsMargins(0, 0, 0, 0)

        self.bass_minimum_label = QLabel("Minimum Brightness: 0.30")
        minimum_layout.addWidget(self.bass_minimum_label)

        self.bass_minimum_slider = QSlider(Qt.Orientation.Horizontal)
        self.bass_minimum_slider.setRange(0, 100)
        self.bass_minimum_slider.setValue(30)

        def update_minimum_brightness(value):
            self.bass_minimum_brightness = value / 100.0
            self.bass_minimum_label.setText(
                f"Minimum Brightness: {self.bass_minimum_brightness:.2f}"
            )
            self.engine.bass_minimum_brightness = self.bass_minimum_brightness

        self.bass_minimum_slider.valueChanged.connect(
            update_minimum_brightness
        )

        minimum_layout.addWidget(self.bass_minimum_slider)
        self.layout.addWidget(self.bass_minimum_widget)

        # Bass saturation boost (0.00–1.00)
        self.bass_saturation_boost = 0.7

        self.bass_saturation_widget = QWidget()
        saturation_layout = QVBoxLayout(self.bass_saturation_widget)
        saturation_layout.setContentsMargins(0, 0, 0, 0)

        self.bass_saturation_label = QLabel("Bass Saturation Boost: 0.70")
        saturation_layout.addWidget(self.bass_saturation_label)

        self.bass_saturation_slider = QSlider(Qt.Orientation.Horizontal)
        self.bass_saturation_slider.setRange(0, 100)
        self.bass_saturation_slider.setValue(70)

        def update_bass_saturation(value):
            self.bass_saturation_boost = value / 100.0
            self.bass_saturation_label.setText(
                f"Bass Saturation Boost: {self.bass_saturation_boost:.2f}"
            )
            self.engine.bass_saturation_boost = self.bass_saturation_boost

        self.bass_saturation_slider.valueChanged.connect(
            update_bass_saturation
        )

        saturation_layout.addWidget(self.bass_saturation_slider)
        self.layout.addWidget(self.bass_saturation_widget)

        # Only show this control when Bass Reactive is enabled
        self.bass_toggle.toggled.connect(
            self.bass_saturation_widget.setVisible
        )
        self.bass_saturation_widget.setVisible(
            self.bass_reactive_enabled
        )

        # Saturation boost is only relevant in Vibrant mode
        def update_saturation_visibility():
            show = (
                    self.bass_reactive_enabled
                    and self.bass_reactive_mode == "vibrant"
            )
            self.bass_saturation_widget.setVisible(show)

        # Update when Bass Reactive is toggled
        self.bass_toggle.toggled.connect(
            lambda enabled: update_saturation_visibility()
        )

        # Update when Brightness/Vibrant mode changes
        self.bass_mode_buttons.buttonClicked.connect(
            lambda button: update_saturation_visibility()
        )

        # Set correct visibility at startup
        update_saturation_visibility()

        # Show or hide with Bass Reactive
        self.bass_toggle.toggled.connect(
            self.bass_minimum_widget.setVisible
        )
        self.bass_minimum_widget.setVisible(
            self.bass_reactive_enabled
        )


        # Hide mode controls when Bass Reactive is disabled
        self.bass_toggle.toggled.connect(
            self.bass_mode_widget.setVisible
        )
        self.bass_mode_widget.setVisible(
            self.bass_reactive_enabled
        )

        # Change settings panel when the selected effect changes
        def update_effect_page(button):
            effect_id = button.property("effect_id")
            self.selected_effect = effect_id

            page_index = [
                "screen_sync", "rainbow", "static"
            ].index(effect_id)

            self.settings_stack.setCurrentIndex(page_index)
            if effect_id == "screen_sync":
                try:
                    display_id = self.monitor_selector.get_selected_display_id(
                        self.engine
                    )

                    self.engine.start_screen_capture(display_id)
                    self.engine.set_effect("screen_sync")

                except Exception as error:
                    print(f"Screen Sync error: {error}")

            elif effect_id in ("rainbow", "static"):
                self.engine.set_effect(effect_id)

        self.effect_buttons.buttonClicked.connect(update_effect_page)


        # Make the existing settings layout scrollable
        content = QWidget()
        content.setLayout(self.layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_area.setWidget(content)


        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(scroll_area)

        # Quit button stays visible below the scroll area
        quit_button = QPushButton("Quit HyperX RGB Studio")
        quit_button.setMinimumHeight(42)
        quit_button.clicked.connect(QApplication.instance().quit)

        outer_layout.addWidget(quit_button)

        self.setLayout(outer_layout)








