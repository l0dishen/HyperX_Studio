
"""HyperX RGB Studio menu-bar application."""

import sys
from app.engine.lighting_engine import LightingEngine
from PySide6.QtWidgets import (
    QApplication, QSystemTrayIcon, QStyle
)
from app.ui.main_window import MainWindow




def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    # Initialize the keyboard lighting engine
    engine = LightingEngine()
    engine.start()

    # Close the keyboard connection when the app quits
    app.aboutToQuit.connect(engine.stop)


    window = MainWindow(engine)

    screen = app.primaryScreen().availableGeometry()
    window.resize(
        int(screen.width() * 0.5),
        int(screen.height() * 0.5),
    )




    tray = QSystemTrayIcon(
        app.style().standardIcon(
            QStyle.StandardPixmap.SP_ComputerIcon
        ),
        app,
    )
    tray.setToolTip("HyperX RGB Studio")

    def on_tray_activated(reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            window.show()
            window.raise_()
            window.activateWindow()

    tray.activated.connect(on_tray_activated)
    tray.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
