from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPoint, Qt, Signal, QSize, QPropertyAnimation, QEasingCurve, Property, QRectF
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QLinearGradient
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy, QWidget,
    QButtonGroup,
)

ICONS_DIR = Path(__file__).resolve().parents[1] / "resources" / "icons"

PAPER_TYPES = (
    ("lined", "Padrão"),
    ("blank", "Branco"),
    ("grid", "Grade"),
    ("dots", "Pontos"),
    ("cornell", "Cornell"),
    ("planner", "Planner"),
)

PAPER_COLORS = (
    "#F4F4F4",
    "#FFF7E6",
    "#EEF6FF",
    "#F3FAEF",
    "#F7EEF8",
    "#E8ECEF",
)


class TopBarButton(QPushButton):
    """A small icon button for the top bar with hover fade."""

    def __init__(self, icon_name: str, tooltip: str = "", size: int = 28, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("topBarButton")
        self.setFixedSize(QSize(size, size))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tooltip)

        self._icon_path = ICONS_DIR / f"{icon_name}.svg"
        self._original_icon = QIcon(str(self._icon_path))
        self.setIcon(self._original_icon)
        self.setIconSize(QSize(16, 16))

        self._hover = 0.0
        self._anim = QPropertyAnimation(self, b"hoverVal", self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutQuad)

    def enterEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover

        if h > 0:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, int(12 * h)))
            painter.drawRoundedRect(QRectF(self.rect()).adjusted(2, 2, -2, -2), 6, 6)

        icon_size = 16
        pixmap = self._original_icon.pixmap(QSize(icon_size, icon_size))
        img = pixmap.toImage()
        p2 = QPainter(img)
        p2.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        v = int(130 + 90 * h)
        p2.fillRect(img.rect(), QColor(v, v, v))
        p2.end()
        pixmap = QPixmap.fromImage(img)
        painter.drawPixmap(int((self.width() - icon_size) / 2), int((self.height() - icon_size) / 2), pixmap)

    @Property(float)
    def hoverVal(self): return self._hover
    @hoverVal.setter
    def hoverVal(self, v):
        self._hover = v
        self.update()


class TopBarToggleButton(TopBarButton):
    def __init__(self, icon_name: str, tooltip: str = "", size: int = 28, parent=None) -> None:
        super().__init__(icon_name, tooltip, size, parent)
        self.setCheckable(True)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect())
        h = self._hover
        checked = self.isChecked()

        if checked:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, 18))
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 6, 6)
        elif h > 0:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, int(10 * h)))
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 6, 6)

        icon_size = 16
        pixmap = self._original_icon.pixmap(QSize(icon_size, icon_size))
        img = pixmap.toImage()
        p2 = QPainter(img)
        p2.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        if checked:
            p2.fillRect(img.rect(), QColor(255, 255, 255))
        else:
            v = int(130 + 70 * h)
            p2.fillRect(img.rect(), QColor(v, v, v))
        p2.end()
        pixmap = QPixmap.fromImage(img)
        painter.drawPixmap(int((self.width() - icon_size) / 2), int((self.height() - icon_size) / 2), pixmap)


class TopMenuButton(QPushButton):
    def __init__(self, label: str, parent=None) -> None:
        super().__init__(label, parent)
        self.setObjectName("menuButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(30)
        self.setFixedWidth(max(48, self.fontMetrics().horizontalAdvance(label) + 24))
        self._hover = 0.0
        self._anim = QPropertyAnimation(self, b"hoverVal", self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def enterEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover * self._hover * (3.0 - 2.0 * self._hover)

        text_color = QColor(
            round(160 + 80 * h),
            round(160 + 86 * h),
            round(160 + 95 * h),
        )
        painter.setPen(text_color)
        painter.setFont(self.font())
        painter.drawText(QRectF(self.rect()).adjusted(0, -2, 0, -2), Qt.AlignmentFlag.AlignCenter, self.text())

        if h > 0.01:
            text_width = self.fontMetrics().horizontalAdvance(self.text()) + 10
            line_width = text_width * (0.35 + 0.65 * h)
            cx = self.width() / 2
            y = self.height() - 3.5
            painter.setPen(QPen(QColor(0, 102, 255, int(80 * h)), 4.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(QPointF(cx - line_width / 2, y), QPointF(cx + line_width / 2, y))
            painter.setPen(QPen(QColor(96, 184, 255, int(225 * h)), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(QPointF(cx - line_width / 2, y), QPointF(cx + line_width / 2, y))

    @Property(float)
    def hoverVal(self): return self._hover
    @hoverVal.setter
    def hoverVal(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()


class PaperSelectorButton(QPushButton):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("paperSelectorButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(92, 28)
        self._style_label = "Padrão"
        self._paper_color = QColor(PAPER_COLORS[0])
        self._hover = 0.0
        self._anim = QPropertyAnimation(self, b"hoverVal", self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def set_paper(self, label: str, color_hex: str) -> None:
        self._style_label = label
        self._paper_color = QColor(color_hex)
        self.update()

    def enterEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover
        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)

        if h > 0:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, int(9 * h)))
            painter.drawRoundedRect(rect, 8, 8)

        swatch = QRectF(9, 7, 14, 14)
        painter.setPen(QPen(QColor(255, 255, 255, 52), 1.0))
        painter.setBrush(self._paper_color)
        painter.drawRoundedRect(swatch, 4, 4)

        painter.setPen(QColor(205, 210, 218, int(178 + 42 * h)))
        painter.setFont(self.font())
        painter.drawText(QRectF(30, 0, 42, self.height()), Qt.AlignmentFlag.AlignVCenter, self._style_label)

        painter.setPen(QPen(QColor(185, 195, 205, int(130 + 60 * h)), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        cx, cy = self.width() - 18, self.height() / 2 + 1
        painter.drawLine(QPoint(cx - 4, round(cy - 2)), QPoint(cx, round(cy + 2)))
        painter.drawLine(QPoint(cx, round(cy + 2)), QPoint(cx + 4, round(cy - 2)))

    @Property(float)
    def hoverVal(self): return self._hover
    @hoverVal.setter
    def hoverVal(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()


class PaperStyleOption(QPushButton):
    def __init__(self, style_id: str, label: str, parent=None) -> None:
        super().__init__(parent)
        self.style_id = style_id
        self.label = label
        self.setCheckable(True)
        self.setFixedSize(72, 54)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._hover = 0.0
        self._anim = QPropertyAnimation(self, b"hoverVal", self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(lambda _checked: self.update())

    def enterEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(1.0)
        self._anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._hover)
        self._anim.setEndValue(0.0)
        self._anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        hover = self._hover * self._hover * (3.0 - 2.0 * self._hover)
        checked = self.isChecked()
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)

        fill = QColor(0, 102, 255, 46) if checked else QColor(255, 255, 255, int(9 + 8 * hover))
        border = QColor(105, 190, 255, 120) if checked else QColor(255, 255, 255, int(32 + 34 * hover))
        painter.setPen(QPen(border, 1.0))
        painter.setBrush(fill)
        painter.drawRoundedRect(rect, 10, 10)

        paper = QRectF(20, 7, 32, 24)
        painter.setPen(QPen(QColor(255, 255, 255, 36), 1.0))
        painter.setBrush(QColor(245, 247, 249))
        painter.drawRoundedRect(paper, 5, 5)

        painter.setPen(QPen(QColor(120, 145, 180, 120), 1.0))
        if self.style_id == "lined":
            for y in (14, 20, 26):
                painter.drawLine(QPoint(round(paper.left() + 5), y), QPoint(round(paper.right() - 5), y))
        elif self.style_id == "grid":
            for x in (30, 40):
                painter.drawLine(QPoint(x, round(paper.top() + 4)), QPoint(x, round(paper.bottom() - 4)))
            for y in (15, 22):
                painter.drawLine(QPoint(round(paper.left() + 4), y), QPoint(round(paper.right() - 4), y))
        elif self.style_id == "dots":
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(120, 145, 180, 125))
            for x in (29, 36, 43):
                for y in (15, 22):
                    painter.drawEllipse(QPoint(x, y), 1.0, 1.0)
        elif self.style_id == "cornell":
            painter.drawLine(QPoint(31, 12), QPoint(31, 28))
            painter.drawLine(QPoint(24, 24), QPoint(49, 24))
        elif self.style_id == "planner":
            painter.drawLine(QPoint(31, 12), QPoint(31, 28))
            painter.drawLine(QPoint(41, 12), QPoint(41, 28))
            painter.drawLine(QPoint(24, 18), QPoint(49, 18))

        painter.setPen(QColor(220, 225, 232, 230 if checked else int(145 + 54 * hover)))
        painter.drawText(QRectF(0, 32, self.width(), 18), Qt.AlignmentFlag.AlignCenter, self.label)

    @Property(float)
    def hoverVal(self): return self._hover
    @hoverVal.setter
    def hoverVal(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()


class PaperColorOption(QPushButton):
    def __init__(self, color_hex: str, parent=None) -> None:
        super().__init__(parent)
        self.color_hex = color_hex
        self.setCheckable(True)
        self.setFixedSize(28, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPoint(self.width() // 2, self.height() // 2)
        radius = 8.5 if not self.isChecked() else 10.2

        if self.isChecked():
            painter.setPen(QPen(QColor(96, 184, 255), 1.8))
            painter.setBrush(QColor(0, 102, 255, 28))
            painter.drawEllipse(center, radius + 3.5, radius + 3.5)

        painter.setPen(QPen(QColor(255, 255, 255, 55), 1.0))
        painter.setBrush(QColor(self.color_hex))
        painter.drawEllipse(center, radius, radius)


class PaperCustomColorGraph(QWidget):
    colorChanged = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedHeight(46)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self._hue = 216
        self._light = 136

    def set_color(self, color_hex: str) -> None:
        color = QColor(color_hex)
        if not color.isValid():
            return
        hue, _sat, light, _alpha = color.getHsl()
        self._hue = max(0, hue)
        self._light = light
        self.update()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._pick(event.position())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._pick(event.position())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        path = QPainterPath()
        path.addRoundedRect(rect, 12, 12)

        painter.save()
        painter.setClipPath(path)
        for x in range(max(1, round(rect.width()))):
            hue = round(x / max(1, rect.width() - 1) * 359)
            color = QColor()
            color.setHsl(hue, 255, 136)
            painter.setPen(QPen(color, 1.0))
            px = rect.left() + x
            painter.drawLine(QPoint(round(px), round(rect.top())), QPoint(round(px), round(rect.bottom())))

        white = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        white.setColorAt(0.0, QColor(255, 255, 255, 178))
        white.setColorAt(0.34, QColor(255, 255, 255, 34))
        white.setColorAt(0.58, QColor(255, 255, 255, 0))
        white.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillPath(path, white)

        dim = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        dim.setColorAt(0.0, QColor(0, 0, 0, 0))
        dim.setColorAt(0.52, QColor(0, 0, 0, 0))
        dim.setColorAt(1.0, QColor(0, 0, 0, 190))
        painter.fillPath(path, dim)
        painter.restore()

        painter.setPen(QPen(QColor(255, 255, 255, 34), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect, 12, 12)

        x = rect.left() + (self._hue / 359.0) * rect.width()
        y = rect.top() + (1.0 - (self._light / 255.0)) * rect.height()
        y = max(rect.top() + 6, min(rect.bottom() - 6, y))
        marker = QPoint(round(x), round(y))
        painter.setPen(QPen(QColor(0, 0, 0, 96), 3.0))
        painter.drawEllipse(marker, 5.5, 5.5)
        painter.setPen(QPen(QColor(255, 255, 255, 230), 1.2))
        painter.drawEllipse(marker, 5.0, 5.0)

    def _pick(self, pos) -> None:
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        x = max(rect.left(), min(rect.right(), pos.x()))
        y = max(rect.top(), min(rect.bottom(), pos.y()))
        self._hue = round((x - rect.left()) / max(1.0, rect.width()) * 359)
        light_t = (y - rect.top()) / max(1.0, rect.height())
        self._light = round(255 - light_t * 255)
        color = QColor()
        color.setHsl(self._hue, 255, self._light)
        self.colorChanged.emit(color.name())
        self.update()


class PaperPickerPopup(QFrame):
    paperSelected = Signal(str, str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("paperPickerPopup")
        self.setFixedWidth(286)
        self._style_id = "lined"
        self._color_hex = PAPER_COLORS[0]
        self._label = "Padrão"

        self.setStyleSheet("""
            QFrame#paperPickerPopup {
                background: #080A0D;
                border: 1px solid rgba(160, 190, 215, 0.18);
                border-radius: 18px;
            }
            QLabel#paperPickerTitle {
                color: rgba(235, 240, 245, 0.92);
                font-size: 12px;
                font-weight: 600;
                font-family: "Segoe UI";
            }
            QLabel#paperPickerHint {
                color: rgba(255, 255, 255, 0.46);
                font-size: 10px;
                font-weight: 600;
                font-family: "Segoe UI";
            }
            QLineEdit#paperHexField {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.075);
                border-radius: 10px;
                color: rgba(255, 255, 255, 0.9);
                font-size: 12px;
                min-height: 28px;
                padding: 0 10px;
                selection-background-color: rgba(0, 102, 255, 0.7);
                font-family: "Segoe UI";
            }
            QLineEdit#paperHexField:focus {
                border: 1px solid rgba(100, 180, 255, 0.48);
                background: rgba(255, 255, 255, 0.068);
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(9)

        title = QLabel("Papel", self)
        title.setObjectName("paperPickerTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        type_grid = QGridLayout()
        type_grid.setHorizontalSpacing(7)
        type_grid.setVerticalSpacing(7)

        self._style_group = QButtonGroup(self)
        self._style_group.setExclusive(True)
        for index, (style_id, label) in enumerate(PAPER_TYPES):
            button = PaperStyleOption(style_id, label, self)
            if index == 0:
                button.setChecked(True)
            button.clicked.connect(lambda _checked=False, b=button: self._select_style(b))
            self._style_group.addButton(button)
            type_grid.addWidget(button, index // 3, index % 3)
        layout.addLayout(type_grid)

        hint = QLabel("COR", self)
        hint.setObjectName("paperPickerHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        colors = QHBoxLayout()
        colors.setContentsMargins(0, 0, 0, 0)
        colors.setSpacing(7)
        colors.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._color_group = QButtonGroup(self)
        self._color_group.setExclusive(True)
        for index, color_hex in enumerate(PAPER_COLORS):
            button = PaperColorOption(color_hex, self)
            if index == 0:
                button.setChecked(True)
            button.clicked.connect(lambda _checked=False, b=button: self._select_color(b))
            self._color_group.addButton(button)
            colors.addWidget(button)
        layout.addLayout(colors)

        custom_hint = QLabel("COR PERSONALIZADA", self)
        custom_hint.setObjectName("paperPickerHint")
        custom_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(custom_hint)

        self._custom_color_graph = PaperCustomColorGraph(self)
        self._custom_color_graph.colorChanged.connect(self._select_custom_color)
        layout.addWidget(self._custom_color_graph)

        hex_hint = QLabel("HEXADECIMAL", self)
        hex_hint.setObjectName("paperPickerHint")
        hex_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hex_hint)

        self._hex_field = QLineEdit(self._color_hex.upper(), self)
        self._hex_field.setObjectName("paperHexField")
        self._hex_field.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._hex_field.editingFinished.connect(self._apply_hex_field)
        layout.addWidget(self._hex_field)

    def _select_style(self, button: PaperStyleOption) -> None:
        self._style_id = button.style_id
        self._label = button.label
        self.paperSelected.emit(self._style_id, self._color_hex, self._label)

    def _select_color(self, button: PaperColorOption) -> None:
        self._color_hex = button.color_hex
        self._custom_color_graph.set_color(self._color_hex)
        self._sync_hex_field()
        self.paperSelected.emit(self._style_id, self._color_hex, self._label)

    def _select_custom_color(self, color_hex: str) -> None:
        self._color_hex = color_hex
        self._color_group.setExclusive(False)
        for button in self._color_group.buttons():
            button.setChecked(False)
        self._color_group.setExclusive(True)
        self._sync_hex_field()
        self.paperSelected.emit(self._style_id, self._color_hex, self._label)

    def _apply_hex_field(self) -> None:
        text = self._hex_field.text().strip()
        if text and not text.startswith("#"):
            text = f"#{text}"
        color = QColor(text)
        if not color.isValid():
            self._sync_hex_field()
            return

        self._color_hex = color.name()
        self._custom_color_graph.set_color(self._color_hex)
        self._color_group.setExclusive(False)
        for button in self._color_group.buttons():
            button.setChecked(button.color_hex.lower() == self._color_hex)
        self._color_group.setExclusive(True)
        self._sync_hex_field()
        self.paperSelected.emit(self._style_id, self._color_hex, self._label)

    def _sync_hex_field(self) -> None:
        if hasattr(self, "_hex_field"):
            self._hex_field.setText(QColor(self._color_hex).name().upper())


class TopBarPill(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("topBarPill")
        self.setFixedHeight(36)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(6, 0, 6, 0)
        self._layout.setSpacing(4)

    def addWidget(self, w): self._layout.addWidget(w)
    def addSpacing(self, s): self._layout.addSpacing(s)


class TopBar(QFrame):
    """Top bar with absolutely-centered title overlay."""

    paperChanged = Signal(str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("topBar")
        self.setFixedHeight(64) # Increased height
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        # Main layout holds ONLY left and right, spaced apart
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 2) # Added 14px top margin to lower content
        main_layout.setSpacing(0)

        # === LEFT ===
        left = QWidget(self)
        ll = QHBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(4)
        ll.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for name in ["File", "Edit", "View", "Journal", "Tools", "Help"]:
            btn = TopMenuButton(name, self)
            ll.addWidget(btn)
        main_layout.addWidget(left)

        main_layout.addStretch(1)

        # === RIGHT ===
        right = QWidget(self)
        rl = QHBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(12)
        rl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        # Pill 1: Page Nav
        nav = TopBarPill(self)
        nav.addWidget(TopBarButton("chevron_left", "Previous Page", 28, self))
        lbl = QLabel("1  /  1", self)
        lbl.setObjectName("pageLabel")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setFixedWidth(44)
        nav.addWidget(lbl)
        nav.addWidget(TopBarButton("chevron_right", "Next Page", 28, self))
        rl.addWidget(nav)

        # Pill 2: Zoom
        zoom = TopBarPill(self)
        zoom.addWidget(TopBarButton("search", "Search", 28, self))
        zoom.addSpacing(6)
        zw = QWidget(self)
        zl = QHBoxLayout(zw)
        zl.setContentsMargins(4, 0, 4, 0)
        zl.setSpacing(2)
        zl.addWidget(QLabel("100%", self, objectName="zoomLabel"))
        chev = TopBarButton("chevron_down", size=16, parent=self)
        chev.setIconSize(QSize(10, 10))
        zl.addWidget(chev)
        zoom.addWidget(zw)
        zoom.addSpacing(6)
        zoom.addWidget(TopBarButton("minus", "Zoom Out", 28, self))
        zoom.addWidget(TopBarButton("plus", "Zoom In", 28, self))
        rl.addWidget(zoom)

        # Pill 3: View toggles
        view = TopBarPill(self)
        vg = QButtonGroup(self)
        vg.setExclusive(True)
        pv = TopBarToggleButton("page_view", "Page View", 28, self)
        pv.setChecked(True)
        gv = TopBarToggleButton("grid_view", "Grid View", 28, self)
        vg.addButton(pv)
        vg.addButton(gv)
        view.addWidget(pv)
        view.addWidget(gv)
        rl.addWidget(view)

        # Pill 4: Paper
        paper = TopBarPill(self)
        self._paper_button = PaperSelectorButton(self)
        self._paper_button.clicked.connect(self._show_paper_picker)
        self._paper_popup = PaperPickerPopup(self)
        self._paper_popup.paperSelected.connect(self._apply_paper_choice)
        paper.addWidget(self._paper_button)
        rl.addWidget(paper)

        main_layout.addWidget(right)

        # === CENTER (overlay, not in layout) ===
        self._center = QWidget(self)
        cl = QVBoxLayout(self._center)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(1)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        tr = QWidget(self._center)
        trl = QHBoxLayout(tr)
        trl.setContentsMargins(0, 0, 0, 0)
        trl.setSpacing(4)
        trl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        dummy_spacer = QWidget(self._center)
        dummy_spacer.setFixedSize(16, 16)

        self._title = QLabel("Untitled", self._center)
        self._title.setObjectName("topBarTitle")
        tchev = TopBarButton("chevron_down", size=16, parent=self._center)
        tchev.setIconSize(QSize(10, 10))
        
        trl.addWidget(dummy_spacer)
        trl.addWidget(self._title)
        trl.addWidget(tchev)

        self._subtitle = QLabel("Page 1 of 1", self._center)
        self._subtitle.setObjectName("topBarSubtitle")
        self._subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        cl.addWidget(tr)
        cl.addWidget(self._subtitle)

        self._center.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self._center.raise_()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._center.adjustSize()
        cw = self._center.sizeHint().width()
        ch = self._center.sizeHint().height()
        self._center.setFixedSize(cw, ch)
        
        # Calculate Y to be centered within the new margins (top 14, bottom 2)
        y_pos = 14 + ((self.height() - 16 - ch) // 2)
        self._center.move((self.width() - cw) // 2, y_pos)
        self._center.raise_()

    def set_title(self, title: str) -> None:
        self._title.setText(title)

    def _show_paper_picker(self) -> None:
        pos = self._paper_button.mapToGlobal(QPoint(-150, self._paper_button.height() + 10))
        self._paper_popup.move(pos)
        self._paper_popup.show()

    def _apply_paper_choice(self, style_id: str, color_hex: str, label: str) -> None:
        self._paper_button.set_paper(label, color_hex)
        self.paperChanged.emit(style_id, color_hex)
