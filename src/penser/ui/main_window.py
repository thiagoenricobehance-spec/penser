from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QFileSystemWatcher, Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QMainWindow, QWidget

from penser.canvas.page_canvas import PageCanvas
from penser.ui.sidebar import Sidebar
from penser.ui.top_bar import TopBar
from penser.ui.color_palette import ColorPalette


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("PENSER")
        icon_path = self._app_icon_path()
        if icon_path is not None:
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setMinimumSize(1100, 720)
        self.resize(1280, 820)

        root = QWidget(self)
        root.setObjectName("root")

        layout = QHBoxLayout(root)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(18)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.sidebar = Sidebar(root)
        
        main_content = QWidget(root)
        main_content.setObjectName("mainContent")
        main_layout = QVBoxLayout(main_content)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.top_bar = TopBar(main_content)
        
        # Bottom area: color palette + paper, with equal spacing all around
        bottom_container = QWidget(main_content)
        bottom_layout = QHBoxLayout(bottom_container)
        bottom_layout.setContentsMargins(22, 4, 10, 10)
        bottom_layout.setSpacing(10)
        
        self.color_palette = ColorPalette(bottom_container)
        self.canvas = PageCanvas(bottom_container)
        self.top_bar.paperChanged.connect(self.canvas.set_paper)

        palette_slot = QWidget(bottom_container)
        palette_slot_layout = QVBoxLayout(palette_slot)
        palette_slot_layout.setContentsMargins(0, 12, 0, 12)
        palette_slot_layout.setSpacing(0)
        palette_slot_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        palette_slot_layout.addWidget(self.color_palette, alignment=Qt.AlignmentFlag.AlignTop)
        
        bottom_layout.addWidget(palette_slot)
        bottom_layout.addWidget(self.canvas, 1)
        
        # Connect drawing signals
        self.sidebar.activeToolChanged.connect(lambda tool_id, name: self.canvas.set_active_tool(tool_id))
        self.color_palette.activeStateChanged.connect(self._sync_palette_state)
        
        # Initial sync
        initial_tool, _ = self.sidebar.current_tool()
        self.canvas.set_active_tool(initial_tool)
        self._sync_palette_state()
        
        main_layout.addWidget(self.top_bar)
        main_layout.addWidget(bottom_container, 1)

        layout.addWidget(self.sidebar)
        layout.addWidget(main_content, 1)

        self.setCentralWidget(root)

        self._style_path = Path(__file__).resolve().parents[1] / "resources" / "styles.qss"
        self._style_watcher = QFileSystemWatcher(self)
        self._style_watcher.addPath(str(self._style_path))
        self._style_watcher.fileChanged.connect(self._schedule_style_reload)
        self._load_styles()

    def _app_icon_path(self) -> Path | None:
        root = Path(__file__).resolve().parents[3]
        for filename in ("icone app.png", "icone.png", "Icone.png"):
            path = root / filename
            if path.exists():
                return path
        return None

    def _load_styles(self) -> None:
        self.setStyleSheet(self._style_path.read_text(encoding="utf-8"))

    def _schedule_style_reload(self) -> None:
        QTimer.singleShot(80, self._reload_styles)

    def _reload_styles(self) -> None:
        if self._style_path.exists() and str(self._style_path) not in self._style_watcher.files():
            self._style_watcher.addPath(str(self._style_path))

        self._load_styles()

    def _sync_palette_state(self) -> None:
        self.canvas.set_palette_state(
            self.color_palette.selected_color(),
            self.color_palette.selected_stroke_width(),
            self.color_palette.selected_shape(),
            self.color_palette.selected_line_tool(),
            self.color_palette.selected_line_style()
        )
