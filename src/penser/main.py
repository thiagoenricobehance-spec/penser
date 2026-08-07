from __future__ import annotations

from pathlib import Path
import sys
import ctypes

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from penser.ui.main_window import MainWindow


def _app_icon_path() -> Path | None:
    root = Path(__file__).resolve().parents[2]
    for filename in ("icone app.png", "icone.png", "Icone.png"):
        path = root / filename
        if path.exists():
            return path
    return None


def _set_windows_app_id() -> None:
    if sys.platform != "win32":
        return
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PENSER.Desktop.App")


def main() -> int:
    _set_windows_app_id()
    app = QApplication(sys.argv)
    app.setApplicationName("PENSER")
    app.setOrganizationName("PENSER")

    icon_path = _app_icon_path()
    if icon_path is not None:
        app_icon = QIcon(str(icon_path))
        app.setWindowIcon(app_icon)

    window = MainWindow()
    if icon_path is not None:
        window.setWindowIcon(QIcon(str(icon_path)))
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
