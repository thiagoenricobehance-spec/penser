from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, QPropertyAnimation, QEasingCurve, Property, Signal, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDialog,
    QGridLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class ColorDot(QPushButton):
    """Color circle with subtle opacity animation."""

    def __init__(self, color_hex: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(38, 34)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self._color = QColor(color_hex)
        self._opacity = 1.0
        self._lift = 0.0
        self._anim = QPropertyAnimation(self, b"dotOpacity", self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._lift_anim = QPropertyAnimation(self, b"liftAmount", self)
        self._lift_anim.setDuration(190)
        self._lift_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    @Property(float)
    def dotOpacity(self): return self._opacity
    @dotOpacity.setter
    def dotOpacity(self, v):
        self._opacity = v
        self.update()

    def enterEvent(self, e):
        super().enterEvent(e)
        self._anim.stop(); self._anim.setStartValue(self._opacity); self._anim.setEndValue(1.0); self._anim.start()
        self._lift_anim.stop(); self._lift_anim.setStartValue(self._lift); self._lift_anim.setEndValue(1.0); self._lift_anim.start()
        self.raise_()

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self._anim.stop(); self._anim.setStartValue(self._opacity); self._anim.setEndValue(1.0); self._anim.start()
        self._lift_anim.stop(); self._lift_anim.setStartValue(self._lift); self._lift_anim.setEndValue(0.0); self._lift_anim.start()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        lift = self._lift
        cx = self.width() / 2
        cy = self.height() / 2 - lift * 2.2
        r = 13.4 if self.isChecked() else 11.2
        r += 0.3 * lift

        if lift > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 0, 0, int(70 * lift)))
            p.drawEllipse(QPointF(cx, cy + 6), r + 1, 4)
            hover_ring = QColor(35, 105, 220, int(125 * lift)) if self.isChecked() else QColor(255, 255, 255, int(48 * lift))
            p.setPen(QPen(hover_ring, 1.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r + 0.7, r + 0.7)

        if self.isChecked():
            p.setPen(Qt.PenStyle.NoPen)
            glow_alpha = int(42 + 42 * lift)
            glow_color = QColor(28, 95, 210, glow_alpha) if lift > 0 else QColor(85, 180, 255, glow_alpha)
            p.setBrush(glow_color)
            p.drawEllipse(QPointF(cx, cy), r + 2.8, r + 2.8)

        c = QColor(self._color)
        c.setAlphaF(self._opacity)
        stroke_alpha = 120 if self._color.lightness() < 18 else 40
        stroke_width = 1.15 if self._color.lightness() < 18 else 0.9
        p.setPen(QPen(QColor(255, 255, 255, stroke_alpha), stroke_width))
        p.setBrush(c)
        p.drawEllipse(QPointF(cx, cy), r, r)

        if lift > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(45 * lift)))
            p.drawEllipse(QPointF(cx - 3, cy - 5), 4.5, 3.0)
            p.setPen(QPen(QColor(255, 255, 255, int(132 * lift)), 1.25))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r + 0.55, r + 0.55)

        if self.isChecked():
            p.setPen(QPen(QColor(125, 205, 255), 2.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r + 0.65, r + 0.65)

    @Property(float)
    def liftAmount(self): return self._lift
    @liftAmount.setter
    def liftAmount(self, v):
        self._lift = v
        self.update()


class StrokeDot(QPushButton):
    """Stroke width dot with subtle opacity animation."""

    def __init__(self, diameter: int, parent=None):
        super().__init__(parent)
        self.setFixedSize(30, 19)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self._d = diameter
        self._opacity = 0.7
        self._hover = 0.0
        self._press = 0.0
        self._select = 0.0
        self._anim = QPropertyAnimation(self, b"dotOpacity", self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._hover_anim = QPropertyAnimation(self, b"hoverAmount", self)
        self._hover_anim.setDuration(170)
        self._hover_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._press_anim = QPropertyAnimation(self, b"pressAmount", self)
        self._press_anim.setDuration(95)
        self._press_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._select_anim = QPropertyAnimation(self, b"selectAmount", self)
        self._select_anim.setDuration(230)
        self._select_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate_selection)

    @Property(float)
    def dotOpacity(self): return self._opacity
    @dotOpacity.setter
    def dotOpacity(self, v):
        self._opacity = v
        self.update()

    def enterEvent(self, e):
        super().enterEvent(e)
        self._anim.stop(); self._anim.setStartValue(self._opacity); self._anim.setEndValue(1.0); self._anim.start()
        self._hover_anim.stop(); self._hover_anim.setStartValue(self._hover); self._hover_anim.setEndValue(1.0); self._hover_anim.start()

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self._anim.stop(); self._anim.setStartValue(self._opacity); self._anim.setEndValue(0.7); self._anim.start()
        self._hover_anim.stop(); self._hover_anim.setStartValue(self._hover); self._hover_anim.setEndValue(0.0); self._hover_anim.start()
        self._animate_press(0.0)

    def mousePressEvent(self, e):
        self._animate_press(1.0)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._animate_press(0.0)
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover * self._hover * (3.0 - 2.0 * self._hover)
        selected = self.isChecked()
        active = max(self._select, 1.0 if selected else 0.0)
        cx, cy = self.width() / 2, self.height() / 2 - h * 0.4 + self._press * 0.55
        r = self._d / 2 + h * 0.4 + active * 0.25 - self._press * 0.22

        if active > 0.01:
            p.setPen(QPen(QColor(125, 205, 255, int(90 + 88 * active)), 1.0 + 0.35 * active))
            p.setBrush(QColor(0, 102, 255, int(18 + 30 * active)))
            p.drawEllipse(QPointF(cx, cy), r + 2.2 + active * 0.6, r + 2.2 + active * 0.6)
        elif h > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(14 * h)))
            p.drawEllipse(QPointF(cx, cy), r + 2.6, r + 2.6)

        color = QColor(96, 184, 255) if active > 0.01 else QColor(255, 255, 255)
        color.setAlphaF(self._opacity)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        p.drawEllipse(QPointF(cx, cy), r, r)

    def _animate_selection(self, checked: bool) -> None:
        self._select_anim.stop()
        self._select_anim.setStartValue(self._select)
        self._select_anim.setEndValue(1.0 if checked else 0.0)
        self._select_anim.start()

    def _animate_press(self, target: float) -> None:
        self._press_anim.stop()
        self._press_anim.setStartValue(self._press)
        self._press_anim.setEndValue(target)
        self._press_anim.start()

    @Property(float)
    def hoverAmount(self): return self._hover
    @hoverAmount.setter
    def hoverAmount(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def pressAmount(self): return self._press
    @pressAmount.setter
    def pressAmount(self, value: float):
        self._press = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def selectAmount(self): return self._select
    @selectAmount.setter
    def selectAmount(self, value: float):
        self._select = max(0.0, min(1.0, value))
        self.update()


class AddColorButton(QPushButton):
    def __init__(self, symbol: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(22, 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._symbol = symbol
        self._lift = 0.0
        self._press = 0.0
        self._lift_anim = QPropertyAnimation(self, b"liftAmount", self)
        self._lift_anim.setDuration(190)
        self._lift_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._press_anim = QPropertyAnimation(self, b"pressAmount", self)
        self._press_anim.setDuration(95)
        self._press_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def enterEvent(self, e):
        self._lift_anim.stop(); self._lift_anim.setStartValue(self._lift); self._lift_anim.setEndValue(1.0); self._lift_anim.start()
        self.raise_()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._lift_anim.stop(); self._lift_anim.setStartValue(self._lift); self._lift_anim.setEndValue(0.0); self._lift_anim.start()
        self._animate_press(0.0)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._animate_press(1.0)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._animate_press(0.0)
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        lift = self._lift
        hover = lift > 0.01 and self.isEnabled()
        disabled = not self.isEnabled()
        if self._symbol == "-" and hover:
            border = QColor(255, 120, 130, 0)
            fill = QColor(222, 74, 84, 42)
            icon = QColor(255, 150, 158, 226)
        elif self._symbol == "-":
            border = QColor(255, 120, 130, 0)
            fill = QColor(222, 74, 84, 18 if not disabled else 0)
            icon = QColor(255, 154, 160, 142 if not disabled else 46)
        else:
            border_alpha = 24 if disabled else (42 if not hover else 92)
            fill_alpha = 5 if disabled else (10 if not hover else 22)
            icon_alpha = 48 if disabled else (116 if not hover else 190)
            border = QColor(255, 255, 255, border_alpha)
            fill = QColor(255, 255, 255, fill_alpha)
            icon = QColor(255, 255, 255, icon_alpha)

        cx = self.width() / 2
        cy = self.height() / 2 - lift * 1.4 + self._press * 0.9
        radius = min(self.width(), self.height()) / 2 - 3 - self._press * 0.35

        if lift > 0:
            p.setPen(Qt.PenStyle.NoPen)
            shadow_color = QColor(222, 74, 84, int(34 * lift)) if self._symbol == "-" and self.isEnabled() else QColor(0, 0, 0, int(62 * lift))
            p.setBrush(shadow_color)
            p.drawEllipse(QPointF(cx, cy + 5), radius, 3.4)
            if self._symbol == "-" and self.isEnabled():
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(222, 74, 84, int(18 * lift)))
                p.drawEllipse(QPointF(cx, cy), radius + 2.6, radius + 2.6)
            else:
                ring_color = QColor(255, 255, 255, int(48 * lift))
                p.setPen(QPen(ring_color, 1.0))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(cx, cy), radius + 2, radius + 2)

        p.setPen(Qt.PenStyle.NoPen if border.alpha() == 0 else QPen(border, 1.0))
        p.setBrush(fill)
        p.drawEllipse(QPointF(cx, cy), radius, radius)

        p.setPen(QPen(icon, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(QPointF(cx - 4.5, cy), QPointF(cx + 4.5, cy))
        if self._symbol == "+":
            p.drawLine(QPointF(cx, cy - 4.5), QPointF(cx, cy + 4.5))

    def _animate_press(self, target: float) -> None:
        self._press_anim.stop()
        self._press_anim.setStartValue(self._press)
        self._press_anim.setEndValue(target)
        self._press_anim.start()

    @Property(float)
    def liftAmount(self): return self._lift
    @liftAmount.setter
    def liftAmount(self, v):
        self._lift = v
        self.update()

    @Property(float)
    def pressAmount(self): return self._press
    @pressAmount.setter
    def pressAmount(self, v):
        self._press = max(0.0, min(1.0, v))
        self.update()


class ColorChoiceButton(QPushButton):
    def __init__(self, color_hex: str, parent=None):
        super().__init__(parent)
        self.color_hex = color_hex
        self.setFixedSize(36, 36)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._color = QColor(color_hex)
        self._hover = 0.0
        self._hover_anim = QPropertyAnimation(self, b"hoverAmount", self)
        self._hover_anim.setDuration(150)
        self._hover_anim.setEasingCurve(QEasingCurve.Type.OutQuad)

    def enterEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(1.0)
        self._hover_anim.start()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(0.0)
        self._hover_anim.start()
        super().leaveEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx, cy = self.width() / 2, self.height() / 2
        hover = self._hover
        checked = self.isChecked()
        radius = 11.2 + hover * 0.7 + (1.5 if checked else 0.0)

        if hover > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(18 * hover)))
            p.drawEllipse(QPointF(cx, cy), radius + 4, radius + 4)

        if checked:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(58, 156, 255, 45))
            p.drawEllipse(QPointF(cx, cy), radius + 4.5, radius + 4.5)

        stroke_alpha = 130 if self._color.lightness() < 18 else 54
        if hover > 0 and not checked:
            stroke_alpha = 90

        p.setPen(QPen(QColor(255, 255, 255, stroke_alpha), 1.0))
        p.setBrush(self._color)
        p.drawEllipse(QPointF(cx, cy), radius, radius)

        if checked:
            p.setPen(QPen(QColor(125, 205, 255), 2.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy), radius + 1.8, radius + 1.8)

    @Property(float)
    def hoverAmount(self): return self._hover
    @hoverAmount.setter
    def hoverAmount(self, value: float):
        self._hover = value
        self.update()


class ColorGraph(QWidget):
    colorChanged = Signal(QColor)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(96)
        self.setMinimumWidth(310)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self._hue = 216
        self._sat = 255
        self._light = 136

    def set_color(self, color: QColor) -> None:
        if not color.isValid():
            return
        hue, sat, light, _alpha = color.getHsl()
        self._hue = max(0, hue)
        self._sat = max(0, sat)
        self._light = max(0, light)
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

        rect = QRectF(self.rect()).adjusted(1.0, 1.0, -1.0, -1.0)
        radius = 13.0
        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)

        painter.save()
        painter.setClipPath(path)
        for x in range(max(1, round(rect.width()))):
            hue = round(x / max(1, rect.width() - 1) * 359)
            color = QColor()
            color.setHsl(hue, 255, 136)
            painter.setPen(QPen(color, 1.0))
            px = rect.left() + x
            painter.drawLine(QPointF(px, rect.top()), QPointF(px, rect.bottom()))

        white = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        white.setColorAt(0.0, QColor(255, 255, 255, 170))
        white.setColorAt(0.34, QColor(255, 255, 255, 28))
        white.setColorAt(0.58, QColor(255, 255, 255, 0))
        white.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillPath(path, white)

        black = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        black.setColorAt(0.0, QColor(0, 0, 0, 0))
        black.setColorAt(0.52, QColor(0, 0, 0, 0))
        black.setColorAt(1.0, QColor(0, 0, 0, 190))
        painter.fillPath(path, black)
        painter.restore()

        painter.setPen(QPen(QColor(255, 255, 255, 22), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect, radius, radius)

        x = rect.left() + (self._hue / 359.0) * rect.width()
        light_t = 1.0 - (self._light / 255.0)
        y = rect.top() + max(0.0, min(1.0, light_t)) * rect.height()
        marker = QPointF(x, y)

        painter.setPen(QPen(QColor(0, 0, 0, 105), 3.2))
        painter.drawEllipse(marker, 6.2, 6.2)
        painter.setPen(QPen(QColor(255, 255, 255, 220), 1.4))
        painter.drawEllipse(marker, 5.6, 5.6)

    def _pick(self, pos: QPointF) -> None:
        rect = QRectF(self.rect()).adjusted(1.0, 1.0, -1.0, -1.0)
        x = max(rect.left(), min(rect.right(), pos.x()))
        y = max(rect.top(), min(rect.bottom(), pos.y()))
        self._hue = round((x - rect.left()) / max(1.0, rect.width()) * 359)
        light_t = (y - rect.top()) / max(1.0, rect.height())
        self._light = round(255 - light_t * 255)
        self._sat = 255
        color = QColor()
        color.setHsl(self._hue, self._sat, self._light)
        self.colorChanged.emit(color)
        self.update()


class ColorPickerDialog(QDialog):
    RECENT_LIMIT = 6
    COLOR_OPTIONS = (
        "#000000", "#FFFFFF", "#9CA3AF", "#64748B",
        "#0066FF", "#38BDF8", "#00CCCC", "#14B8A6",
        "#00CC00", "#22C55E", "#A3E635", "#FFCC00",
        "#FF8800", "#F97316", "#FF3333", "#EF4444",
        "#F472B6", "#9933FF", "#8B5CF6", "#312E81",
        "#92400E", "#8B5A2B", "#7F1D1D", "#D6D3D1",
    )

    def __init__(self, parent=None, recent_colors: list[str] | None = None):
        super().__init__(parent)
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setObjectName("colorPickerDialog")
        self._selected_color = QColor("#0066FF")
        self._buttons: list[ColorChoiceButton] = []
        self._recent_colors = list(recent_colors or [])[:self.RECENT_LIMIT]

        self.setStyleSheet("""
            QDialog#colorPickerDialog {
                background: transparent;
            }
            QFrame#colorPickerPanel {
                background: #080A0D;
                border: 1px solid rgba(160, 190, 215, 0.18);
                border-radius: 24px;
            }
            QLabel#pickerTitle {
                color: #E8EDF2;
                font-size: 13px;
                font-weight: 600;
                font-family: "Segoe UI";
            }
            QLabel#pickerPreview {
                background: #0066FF;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 12px;
                min-height: 24px;
            }
            QLabel#pickerHint {
                color: rgba(255, 255, 255, 0.48);
                font-size: 10px;
                font-weight: 600;
                font-family: "Segoe UI";
            }
            QFrame#pickerInputs {
                background: rgba(255, 255, 255, 0.026);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 14px;
            }
            QLineEdit#pickerField {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.075);
                border-radius: 9px;
                color: rgba(255, 255, 255, 0.9);
                font-size: 12px;
                min-height: 28px;
                padding: 0 8px;
                selection-background-color: rgba(0, 102, 255, 0.7);
                font-family: "Segoe UI";
            }
            QLineEdit#pickerField:focus {
                border: 1px solid rgba(100, 180, 255, 0.48);
                background: rgba(255, 255, 255, 0.068);
            }
            QPushButton#pickerAction {
                background: rgba(0, 102, 255, 0.82);
                border: 1px solid rgba(125, 205, 255, 0.28);
                border-radius: 10px;
                color: white;
                font-size: 12px;
                font-weight: 600;
                min-width: 78px;
                min-height: 30px;
            }
            QPushButton#pickerAction:hover {
                background: rgba(0, 116, 255, 0.95);
            }
            QPushButton#pickerGhost {
                background: rgba(255, 255, 255, 0.038);
                border: 1px solid rgba(255, 255, 255, 0.07);
                border-radius: 10px;
                color: rgba(255, 255, 255, 0.72);
                font-size: 12px;
                min-width: 68px;
                min-height: 30px;
            }
            QPushButton#pickerGhost:hover {
                background: rgba(255, 255, 255, 0.075);
                color: white;
            }
        """)

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        panel = QFrame(self)
        panel.setObjectName("colorPickerPanel")
        panel.setFixedWidth(388)
        root_layout.addWidget(panel)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(11)

        title = QLabel("Adicionar cor", self)
        title.setObjectName("pickerTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.preview = QLabel(self)
        self.preview.setObjectName("pickerPreview")
        layout.addWidget(self.preview)

        self.color_graph = ColorGraph(self)
        self.color_graph.colorChanged.connect(self._set_selected_color)
        layout.addWidget(self.color_graph)

        self._choice_group = QButtonGroup(self)
        self._choice_group.setExclusive(True)

        if self._recent_colors:
            recent_hint = QLabel("RECENTES", self)
            recent_hint.setObjectName("pickerHint")
            recent_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(recent_hint)

            recent_row = QHBoxLayout()
            recent_row.setContentsMargins(0, 0, 0, 0)
            recent_row.setSpacing(6)
            recent_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
            for color_hex in self._recent_colors:
                button = ColorChoiceButton(color_hex, self)
                button.clicked.connect(lambda _checked=False, b=button: self._select_button(b))
                self._choice_group.addButton(button)
                self._buttons.append(button)
                recent_row.addWidget(button)
            layout.addLayout(recent_row)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(7)
        grid.setVerticalSpacing(6)

        for index, color_hex in enumerate(self.COLOR_OPTIONS):
            button = ColorChoiceButton(color_hex, self)
            if index == 4:
                button.setChecked(True)
            button.clicked.connect(lambda _checked=False, b=button: self._select_button(b))
            self._choice_group.addButton(button)
            self._buttons.append(button)
            grid.addWidget(button, index // 6, index % 6)

        layout.addLayout(grid)

        self.inputs_frame = QFrame(self)
        self.inputs_frame.setObjectName("pickerInputs")
        inputs_layout = QGridLayout(self.inputs_frame)
        inputs_layout.setContentsMargins(10, 8, 10, 8)
        inputs_layout.setHorizontalSpacing(6)
        inputs_layout.setVerticalSpacing(6)

        self.hex_input = self._field("#0066FF")
        self.rgb_input = self._field("0, 102, 255")
        self.hsl_input = self._field("216, 100, 50")
        self.hex_input.editingFinished.connect(self._apply_hex_input)
        self.rgb_input.editingFinished.connect(self._apply_rgb_input)
        self.hsl_input.editingFinished.connect(self._apply_hsl_input)

        inputs_layout.addWidget(self._hint("HEX"), 0, 0)
        inputs_layout.addWidget(self.hex_input, 0, 1)
        inputs_layout.addWidget(self._hint("RGB"), 1, 0)
        inputs_layout.addWidget(self.rgb_input, 1, 1)
        inputs_layout.addWidget(self._hint("HSL"), 2, 0)
        inputs_layout.addWidget(self.hsl_input, 2, 1)
        layout.addWidget(self.inputs_frame)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 3, 0, 0)
        actions.setSpacing(8)
        actions.setAlignment(Qt.AlignmentFlag.AlignCenter)

        cancel = QPushButton("Cancelar", self)
        cancel.setObjectName("pickerGhost")
        cancel.clicked.connect(self.reject)
        add = QPushButton("Adicionar", self)
        add.setObjectName("pickerAction")
        add.clicked.connect(self.accept)
        actions.addWidget(cancel)
        actions.addWidget(add)
        layout.addLayout(actions)
        self._sync_custom_fields()

    def selected_color(self) -> QColor:
        return QColor(self._selected_color)

    def _select_button(self, button: ColorChoiceButton) -> None:
        self._selected_color = QColor(button.color_hex)
        self._sync_custom_fields()

    def _field(self, text: str) -> QLineEdit:
        field = QLineEdit(text, self)
        field.setObjectName("pickerField")
        field.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return field

    def _hint(self, text: str) -> QLabel:
        label = QLabel(text, self)
        label.setObjectName("pickerHint")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _sync_custom_fields(self) -> None:
        color = QColor(self._selected_color)
        h, s, l, _a = color.getHsl()
        self.hex_input.setText(color.name().upper())
        self.rgb_input.setText(f"{color.red()}, {color.green()}, {color.blue()}")
        self.hsl_input.setText(f"{max(0, h)}, {round(s / 255 * 100)}, {round(l / 255 * 100)}")
        self.preview.setStyleSheet(
            f"background: {color.name()}; "
            "border: 1px solid rgba(255, 255, 255, 0.12); "
            "border-radius: 12px;"
        )
        if hasattr(self, "color_graph"):
            self.color_graph.set_color(color)

    def _set_selected_color(self, color: QColor) -> None:
        if not color.isValid():
            self._sync_custom_fields()
            return

        self._selected_color = QColor(color)
        self._sync_custom_fields()
        self._sync_grid_selection()

    def _sync_grid_selection(self) -> None:
        selected = self._selected_color.name().lower()
        self._choice_group.setExclusive(False)
        for button in self._buttons:
            button.setChecked(button.color_hex.lower() == selected)
        self._choice_group.setExclusive(True)

    def _apply_hex_input(self) -> None:
        text = self.hex_input.text().strip()
        if text and not text.startswith("#"):
            text = f"#{text}"
        self._set_selected_color(QColor(text))

    def _apply_rgb_input(self) -> None:
        values = self._parse_numbers(self.rgb_input.text(), 3)
        if values is None:
            self._sync_custom_fields()
            return
        r, g, b = [max(0, min(255, v)) for v in values]
        self._set_selected_color(QColor(r, g, b))

    def _apply_hsl_input(self) -> None:
        values = self._parse_numbers(self.hsl_input.text(), 3)
        if values is None:
            self._sync_custom_fields()
            return
        h = max(0, min(359, values[0]))
        s = max(0, min(100, values[1]))
        l = max(0, min(100, values[2]))
        color = QColor()
        color.setHsl(h, round(s / 100 * 255), round(l / 100 * 255))
        self._set_selected_color(color)

    def _parse_numbers(self, text: str, count: int) -> list[int] | None:
        parts = text.replace(";", ",").split(",")
        if len(parts) != count:
            return None
        try:
            return [int(part.strip()) for part in parts]
        except ValueError:
            return None


class DeleteColorConfirmDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setObjectName("deleteColorDialog")

        self.setStyleSheet("""
            QDialog#deleteColorDialog {
                background: transparent;
            }
            QFrame#deleteColorPanel {
                background: #080A0D;
                border: 1px solid rgba(160, 190, 215, 0.18);
                border-radius: 20px;
            }
            QLabel#deleteColorTitle {
                color: rgba(238, 244, 248, 0.94);
                font-size: 13px;
                font-weight: 700;
                font-family: "Segoe UI";
            }
            QLabel#deleteColorText {
                color: rgba(230, 236, 242, 0.58);
                font-size: 11px;
                font-weight: 500;
                font-family: "Segoe UI";
            }
            QCheckBox#deleteColorCheck {
                color: rgba(230, 236, 242, 0.66);
                font-size: 11px;
                font-weight: 600;
                font-family: "Segoe UI";
                spacing: 7px;
            }
            QCheckBox#deleteColorCheck::indicator {
                width: 14px;
                height: 14px;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.16);
                background: rgba(255, 255, 255, 0.045);
            }
            QCheckBox#deleteColorCheck::indicator:checked {
                background: rgba(96, 184, 255, 0.82);
                border: 1px solid rgba(125, 205, 255, 0.92);
            }
            QPushButton#deleteColorGhost {
                background: rgba(255, 255, 255, 0.038);
                border: 1px solid rgba(255, 255, 255, 0.07);
                border-radius: 10px;
                color: rgba(255, 255, 255, 0.72);
                font-size: 12px;
                min-width: 74px;
                min-height: 30px;
                font-family: "Segoe UI";
            }
            QPushButton#deleteColorGhost:hover {
                background: rgba(255, 255, 255, 0.075);
                color: white;
            }
            QPushButton#deleteColorAction {
                background: rgba(222, 74, 84, 0.74);
                border: 1px solid rgba(255, 150, 158, 0.22);
                border-radius: 10px;
                color: white;
                font-size: 12px;
                font-weight: 700;
                min-width: 78px;
                min-height: 30px;
                font-family: "Segoe UI";
            }
            QPushButton#deleteColorAction:hover {
                background: rgba(232, 86, 96, 0.9);
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        panel = QFrame(self)
        panel.setObjectName("deleteColorPanel")
        panel.setFixedWidth(294)
        root.addWidget(panel)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        title = QLabel("Remover cor?", self)
        title.setObjectName("deleteColorTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        text = QLabel("Essa cor personalizada sera removida do menu.", self)
        text.setObjectName("deleteColorText")
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text.setWordWrap(True)
        layout.addWidget(text)

        self._skip_checkbox = QCheckBox("Nao perguntar novamente", self)
        self._skip_checkbox.setObjectName("deleteColorCheck")
        layout.addWidget(self._skip_checkbox, alignment=Qt.AlignmentFlag.AlignCenter)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 2, 0, 0)
        actions.setSpacing(8)
        actions.setAlignment(Qt.AlignmentFlag.AlignCenter)

        cancel = QPushButton("Cancelar", self)
        cancel.setObjectName("deleteColorGhost")
        cancel.clicked.connect(self.reject)
        remove = QPushButton("Remover", self)
        remove.setObjectName("deleteColorAction")
        remove.clicked.connect(self.accept)
        actions.addWidget(cancel)
        actions.addWidget(remove)
        layout.addLayout(actions)

    def skip_next_confirmations(self) -> bool:
        return self._skip_checkbox.isChecked()


class ColorStackSurface(QWidget):
    selectionChanged = Signal()

    def __init__(self, colors: list[str], group: QButtonGroup, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self._group = group
        self._base_count = len(colors)
        self._colors: list[QColor] = []
        self._state_buttons: list[QPushButton] = []
        self._selected_index = 0
        self._hover_index = -1
        self._hover_values: list[float] = []
        self._selection_pulse = 0.0
        self._step = 13.0
        self._selected_gap = 6.2
        self._top_padding = 7.0
        self._bottom_padding = 2.0
        self._max_radius = 16.0

        self._hover_timer = QTimer(self)
        self._hover_timer.setInterval(12)
        self._hover_timer.timeout.connect(self._tick_hover)
        self._selection_pulse_anim = QPropertyAnimation(self, b"selectionPulse", self)
        self._selection_pulse_anim.setDuration(340)
        self._selection_pulse_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        for index, color in enumerate(colors):
            self._append_color(color)
            if index == 0:
                self._select_index(0, notify=False)
        self._sync_size()

    def add_custom_color(self, color_hex: str) -> int:
        index = self._append_color(color_hex)
        self._select_index(index)
        return index

    def remove_selected_custom_color(self) -> bool:
        if self._selected_index < self._base_count:
            return False

        index = self._selected_index
        button = self._state_buttons.pop(index)
        self._group.removeButton(button)
        button.setParent(None)
        button.deleteLater()
        self._colors.pop(index)

        if not self._colors:
            self._selected_index = -1
        else:
            self._selected_index = min(index, len(self._colors) - 1)
            self._select_index(self._selected_index, notify=False)

        if self._hover_index >= len(self._colors):
            self._hover_index = -1
        if index < len(self._hover_values):
            self._hover_values.pop(index)

        self._sync_size()
        self.selectionChanged.emit()
        return True

    def can_remove_selected_color(self) -> bool:
        return self._selected_index >= self._base_count

    def color_count(self) -> int:
        return len(self._colors)

    def swatch_y(self, index: int) -> float:
        return self._center_for_index(index).y()

    def clear_hover(self) -> None:
        if self._hover_index == -1 and all(value <= 0.01 for value in self._hover_values):
            return
        self._hover_index = -1
        self._start_hover_motion()

    def leaveEvent(self, event) -> None:
        self.clear_hover()
        super().leaveEvent(event)

    def mouseMoveEvent(self, event) -> None:
        index = self._hit_index(event.position())
        if index != self._hover_index:
            self._set_hover_index(index)
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            index = self._hit_index(event.position())
            if index >= 0:
                self._select_index(index)
                event.accept()
                return
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._draw_stack_track(painter)

        hover_index = self._hover_index
        if not (0 <= hover_index < len(self._colors)) or self._hover_values[hover_index] <= 0.01:
            hover_index = -1

        special = {self._selected_index, hover_index}
        for index in range(len(self._colors)):
            if index not in special:
                self._draw_swatch(painter, index)

        if 0 <= self._selected_index < len(self._colors) and self._selected_index != hover_index:
            self._draw_swatch(painter, self._selected_index)

        if hover_index >= 0:
            self._draw_swatch(painter, hover_index)

    def _append_color(self, color_hex: str) -> int:
        color = QColor(color_hex)
        color.setAlpha(255)
        self._colors.append(color)
        self._hover_values.append(0.0)

        button = QPushButton(self)
        button.setCheckable(True)
        button.setProperty("colorHex", color.name())
        button.hide()
        self._group.addButton(button)
        self._state_buttons.append(button)
        self._sync_size()
        return len(self._colors) - 1

    def _select_index(self, index: int, notify: bool = True) -> None:
        if not 0 <= index < len(self._colors):
            return

        previous_index = self._selected_index
        self._selected_index = index
        self._state_buttons[index].setChecked(True)
        if notify and index != previous_index:
            self._start_selection_pulse()
        self.update()
        if notify:
            self.selectionChanged.emit()

    def _hit_index(self, pos: QPointF) -> int:
        for index in reversed(range(len(self._colors))):
            center = self._center_for_index(index)
            dx = pos.x() - center.x()
            dy = pos.y() - center.y()
            radius = 16.2 if index == self._selected_index else 14.4
            if dx * dx + dy * dy <= radius * radius:
                return index
        return -1

    def _center_for_index(self, index: int) -> QPointF:
        step = self._effective_step()
        selected_offset = 0.0
        if 0 <= self._selected_index < len(self._colors):
            if self._selected_index == 0:
                selected_offset = self._selected_gap if index > 0 else 0.0
            elif index == self._selected_index:
                selected_offset = self._selected_gap
            elif index > self._selected_index:
                selected_offset = self._selected_gap * 2.0
        return QPointF(self.width() / 2, self._top_padding + self._max_radius + index * step + selected_offset)

    def _content_height(self) -> int:
        if not self._colors:
            return 0
        return round(self._top_padding + self._bottom_padding + self._max_radius * 2 + (len(self._colors) - 1) * self._effective_step() + self._selected_gap * 2.0 - 2)

    def _effective_step(self) -> float:
        overflow_count = max(0, len(self._colors) - self._base_count)
        return max(10.0, self._step - overflow_count)

    def _sync_size(self) -> None:
        self.setFixedSize(58, max(1, self._content_height()))
        self.updateGeometry()
        self.update()

    def _draw_swatch(self, painter: QPainter, index: int) -> None:
        color = QColor(self._colors[index])
        center = self._center_for_index(index)
        selected = index == self._selected_index
        raw_hover = self._hover_values[index] if index < len(self._hover_values) else 0.0
        hover = raw_hover * raw_hover * (3.0 - 2.0 * raw_hover)
        hovered = hover > 0.01

        lift = hover * 0.45
        slide = hover * 0.32
        center = QPointF(center.x() + slide, center.y() - lift)

        radius = 11.4 + hover * 1.25
        if selected:
            radius = 14.0 + hover * 0.55

        if hovered:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 0, 0, int(46 * hover)))
            painter.drawEllipse(QPointF(center.x(), center.y() + 5.6), radius + 1.5, 3.0)

        if selected:
            pulse = self._selection_pulse
            painter.setPen(QPen(QColor(35, 122, 255, int(38 + 46 * pulse)), 2.2 + pulse * 1.1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, radius + 1.25 + pulse * 1.7, radius + 1.25 + pulse * 1.7)
        elif hovered:
            painter.setPen(QPen(QColor(255, 255, 255, int(42 * hover)), 1.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, radius + 1.4, radius + 1.4)

        stroke_alpha = 150 if color.lightness() < 22 else 54
        stroke_color = QColor(185, 195, 205, stroke_alpha) if color.lightness() < 22 else QColor(255, 255, 255, stroke_alpha)
        painter.setPen(QPen(stroke_color, 1.15))
        painter.setBrush(color)
        painter.drawEllipse(center, radius, radius)

        if hovered:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, int(13 * hover)))
            painter.drawEllipse(QPointF(center.x() - 3.0, center.y() - 4.9), 3.2, 2.0)
            painter.setPen(QPen(QColor(255, 255, 255, int(50 * hover)), 0.9))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, radius + 0.5, radius + 0.5)

        if selected:
            painter.setPen(QPen(QColor(96, 184, 255), 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, radius + 0.25, radius + 0.25)

    def _start_selection_pulse(self) -> None:
        self._selection_pulse_anim.stop()
        self._selection_pulse_anim.setStartValue(1.0)
        self._selection_pulse_anim.setEndValue(0.0)
        self._selection_pulse_anim.start()

    def _start_hover_motion(self) -> None:
        if not self._hover_timer.isActive():
            self._hover_timer.start()

    def _draw_stack_track(self, painter: QPainter) -> None:
        if len(self._colors) < 2:
            return

        top = self._center_for_index(0).y() - 11
        bottom = self._center_for_index(len(self._colors) - 1).y() + 11
        rect = QRectF(self.width() / 2 - 10.5, top, 21, bottom - top)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 6))
        painter.drawRoundedRect(rect, 10.5, 10.5)

        painter.setPen(QPen(QColor(255, 255, 255, 9), 0.8))
        painter.drawLine(QPointF(rect.center().x(), top + 7), QPointF(rect.center().x(), bottom - 7))

    def _set_hover_index(self, index: int) -> None:
        self._hover_index = index
        self._start_hover_motion()
        self.update()

    def _tick_hover(self) -> None:
        if not self._hover_values:
            self._hover_timer.stop()
            return

        moving = False
        for index, value in enumerate(self._hover_values):
            target = 1.0 if index == self._hover_index else 0.0
            next_value = value + (target - value) * 0.11
            if abs(next_value - target) < 0.008:
                next_value = target
            if abs(next_value - value) > 0.001:
                moving = True
            self._hover_values[index] = next_value

        self.update()
        if not moving:
            self._hover_timer.stop()

    @Property(float)
    def selectionPulse(self): return self._selection_pulse
    @selectionPulse.setter
    def selectionPulse(self, value: float):
        self._selection_pulse = max(0.0, min(1.0, value))
        self.update()


class ColorStack(QFrame):
    selectionChanged = Signal()

    def __init__(self, colors: list[str], group: QButtonGroup, parent=None):
        super().__init__(parent)
        self.setFixedWidth(58)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._surface = ColorStackSurface(colors, group, self)
        self._surface.selectionChanged.connect(self.selectionChanged.emit)
        layout.addWidget(self._surface, alignment=Qt.AlignmentFlag.AlignHCenter)
        self._sync_size()

    def add_custom_color(self, color_hex: str) -> None:
        self._surface.add_custom_color(color_hex)
        self._sync_size()

    def remove_selected_custom_color(self) -> bool:
        removed = self._surface.remove_selected_custom_color()
        if removed:
            self._sync_size()
        return removed

    def can_remove_selected_color(self) -> bool:
        return self._surface.can_remove_selected_color()

    def color_count(self) -> int:
        return self._surface.color_count()

    def can_add_color(self, max_colors: int) -> bool:
        return self.color_count() < max_colors

    def _sync_size(self) -> None:
        self.setFixedSize(58, self._surface.height())
        self.updateGeometry()
        parent = self.parentWidget()
        if parent is not None:
            parent.updateGeometry()
            parent_layout = parent.layout()
            if parent_layout is not None:
                parent_layout.invalidate()
            grandparent = parent.parentWidget()
            grandparent_layout = grandparent.layout() if grandparent is not None else None
            if grandparent_layout is not None:
                grandparent_layout.invalidate()


class PaletteDivider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(38, 20)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        y = self.height() / 2
        painter.setPen(QPen(QColor(255, 255, 255, 44), 1.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(QPointF(7, y), QPointF(self.width() - 7, y))


class ShapeButton(QPushButton):
    def __init__(self, shape: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 17)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self._shape = shape
        self._hover = 0.0
        self._press = 0.0
        self._select = 0.0
        self._hover_anim = QPropertyAnimation(self, b"hoverAmount", self)
        self._hover_anim.setDuration(245)
        self._hover_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._press_anim = QPropertyAnimation(self, b"pressAmount", self)
        self._press_anim.setDuration(95)
        self._press_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._select_anim = QPropertyAnimation(self, b"selectAmount", self)
        self._select_anim.setDuration(250)
        self._select_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate_selection)

    def enterEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(1.0)
        self._hover_anim.start()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(0.0)
        self._hover_anim.start()
        self._animate_press(0.0)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._animate_press(1.0)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._animate_press(0.0)
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover * self._hover * (3.0 - 2.0 * self._hover)
        selected = self.isChecked()
        active = max(self._select, 1.0 if selected else 0.0)
        rect = QRectF(self.rect()).adjusted(2.0, 1.8, -2.0, -1.8)

        if active > 0.01:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 102, 255, int(54 + 76 * active)))
            p.drawRoundedRect(rect, 7, 7)
            p.setPen(QPen(QColor(125, 205, 255, int(70 + 70 * active)), 1.0 + 0.2 * active))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(rect.adjusted(0.55, 0.55, -0.55, -0.55), 6.5, 6.5)
        elif h > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(18 * h)))
            p.drawRoundedRect(rect, 7, 7)

        color = QColor(255, 255, 255, int(176 + 66 * max(h, active)))
        p.setPen(QPen(color, 1.75 + 0.22 * h + 0.18 * active, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)

        cx, cy = self.width() / 2, self.height() / 2 - h * 0.42 + self._press * 0.55
        scale = 1.0 + 0.045 * h + 0.025 * active - 0.025 * self._press
        if self._shape == "square":
            size = 14.5 * scale
            p.drawRoundedRect(QRectF(cx - size / 2, cy - size / 2, size, size), 3.2, 3.2)
        elif self._shape == "triangle":
            r = 8.15 * scale
            p.drawPolygon(QPolygonF([
                QPointF(cx, cy - r),
                QPointF(cx + r, cy + r * 0.88),
                QPointF(cx - r, cy + r * 0.88),
            ]))
        elif self._shape == "circle":
            p.drawEllipse(QPointF(cx, cy), 8.15 * scale, 8.15 * scale)
        elif self._shape == "diamond":
            r = 8.85 * scale
            p.drawPolygon(QPolygonF([
                QPointF(cx, cy - r),
                QPointF(cx + r, cy),
                QPointF(cx, cy + r),
                QPointF(cx - r, cy),
            ]))
        elif self._shape == "pentagon":
            p.drawPath(self._polygon_path(cx, cy, 5, 8.85 * scale, -90))
        elif self._shape == "hexagon":
            p.drawPath(self._polygon_path(cx, cy, 6, 8.85 * scale, 30))
        elif self._shape == "star":
            p.drawPath(self._star_path(cx, cy, 8.9 * scale, 4.25 * scale))

    @Property(float)
    def hoverAmount(self): return self._hover
    @hoverAmount.setter
    def hoverAmount(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def pressAmount(self): return self._press
    @pressAmount.setter
    def pressAmount(self, value: float):
        self._press = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def selectAmount(self): return self._select
    @selectAmount.setter
    def selectAmount(self, value: float):
        self._select = max(0.0, min(1.0, value))
        self.update()

    def _animate_selection(self, checked: bool) -> None:
        self._select_anim.stop()
        self._select_anim.setStartValue(self._select)
        self._select_anim.setEndValue(1.0 if checked else 0.0)
        self._select_anim.start()

    def _animate_press(self, target: float) -> None:
        self._press_anim.stop()
        self._press_anim.setStartValue(self._press)
        self._press_anim.setEndValue(target)
        self._press_anim.start()
    def _polygon_path(self, cx: float, cy: float, sides: int, radius: float, rotation: float) -> QPainterPath:
        path = QPainterPath()
        for i in range(sides):
            angle = math.radians(rotation + (360 / sides) * i)
            point = QPointF(cx + math.cos(angle) * radius, cy + math.sin(angle) * radius)
            if i == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)
        path.closeSubpath()
        return path

    def _star_path(self, cx: float, cy: float, outer: float, inner: float) -> QPainterPath:
        path = QPainterPath()
        for i in range(10):
            radius = outer if i % 2 == 0 else inner
            angle = math.radians(-90 + 36 * i)
            point = QPointF(cx + math.cos(angle) * radius, cy + math.sin(angle) * radius)
            if i == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)
        path.closeSubpath()
        return path


class LineToolButton(QPushButton):
    def __init__(self, tool: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 17)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self._tool = tool
        self._hover = 0.0
        self._press = 0.0
        self._select = 0.0
        self._hover_anim = QPropertyAnimation(self, b"hoverAmount", self)
        self._hover_anim.setDuration(245)
        self._hover_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._press_anim = QPropertyAnimation(self, b"pressAmount", self)
        self._press_anim.setDuration(95)
        self._press_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._select_anim = QPropertyAnimation(self, b"selectAmount", self)
        self._select_anim.setDuration(250)
        self._select_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate_selection)

    def enterEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(1.0)
        self._hover_anim.start()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(0.0)
        self._hover_anim.start()
        self._animate_press(0.0)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._animate_press(1.0)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._animate_press(0.0)
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover * self._hover * (3.0 - 2.0 * self._hover)
        selected = self.isChecked()
        active = max(self._select, 1.0 if selected else 0.0)
        rect = QRectF(self.rect()).adjusted(2.0, 1.8, -2.0, -1.8)

        if active > 0.01:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 102, 255, int(54 + 76 * active)))
            p.drawRoundedRect(rect, 7, 7)
            p.setPen(QPen(QColor(125, 205, 255, int(70 + 70 * active)), 1.0 + 0.2 * active))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(rect.adjusted(0.6, 0.6, -0.6, -0.6), 6.5, 6.5)
        elif h > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(18 * h)))
            p.drawRoundedRect(rect, 7, 7)

        color = QColor(255, 255, 255, int(176 + 66 * max(h, active)))
        pen = QPen(color, 1.72 + 0.2 * h + 0.18 * active, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        y = self.height() / 2 - h * 0.42 + self._press * 0.55
        left = 5.0 - h * 0.45 - active * 0.25 + self._press * 0.2
        right = self.width() - 5.0 + h * 0.45 + active * 0.25 - self._press * 0.2

        if self._tool == "line":
            p.drawLine(QPointF(left, y), QPointF(right, y))
            self._draw_endpoint(p, QPointF(left, y), color, 1.65)
            self._draw_endpoint(p, QPointF(right, y), color, 1.65)
        elif self._tool == "arrow":
            p.drawLine(QPointF(left, y), QPointF(right - 1.8, y))
            self._draw_arrow_head(p, QPointF(right, y), 0, color)
        elif self._tool == "double_arrow":
            p.drawLine(QPointF(left + 1.8, y), QPointF(right - 1.8, y))
            self._draw_arrow_head(p, QPointF(right, y), 0, color)
            self._draw_arrow_head(p, QPointF(left, y), 180, color)
        elif self._tool == "elbow":
            mid_x = self.width() / 2
            top_y = y - 4.35
            bottom_y = y + 4.35
            path = QPainterPath()
            path.moveTo(left, top_y)
            path.lineTo(mid_x, top_y)
            path.lineTo(mid_x, bottom_y)
            path.lineTo(right, bottom_y)
            p.drawPath(path)
            self._draw_endpoint(p, QPointF(left, top_y), color, 1.35)
            self._draw_endpoint(p, QPointF(right, bottom_y), color, 1.35)

    def _draw_endpoint(self, painter: QPainter, center: QPointF, color: QColor, radius: float) -> None:
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(center, radius, radius)
        painter.restore()

    def _draw_arrow_head(self, painter: QPainter, tip: QPointF, rotation: float, color: QColor) -> None:
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.translate(tip)
        painter.rotate(rotation)
        painter.drawPolygon(QPolygonF([
            QPointF(0, 0),
            QPointF(-6.0, -3.8),
            QPointF(-4.35, 0),
            QPointF(-6.0, 3.8),
        ]))
        painter.restore()

    @Property(float)
    def hoverAmount(self): return self._hover
    @hoverAmount.setter
    def hoverAmount(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def pressAmount(self): return self._press
    @pressAmount.setter
    def pressAmount(self, value: float):
        self._press = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def selectAmount(self): return self._select
    @selectAmount.setter
    def selectAmount(self, value: float):
        self._select = max(0.0, min(1.0, value))
        self.update()

    def _animate_selection(self, checked: bool) -> None:
        self._select_anim.stop()
        self._select_anim.setStartValue(self._select)
        self._select_anim.setEndValue(1.0 if checked else 0.0)
        self._select_anim.start()

    def _animate_press(self, target: float) -> None:
        self._press_anim.stop()
        self._press_anim.setStartValue(self._press)
        self._press_anim.setEndValue(target)
        self._press_anim.start()


class LineStyleButton(QPushButton):
    def __init__(self, style: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(34, 20)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self._style = style
        self._hover = 0.0
        self._press = 0.0
        self._select = 0.0
        self._hover_anim = QPropertyAnimation(self, b"hoverAmount", self)
        self._hover_anim.setDuration(195)
        self._hover_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._press_anim = QPropertyAnimation(self, b"pressAmount", self)
        self._press_anim.setDuration(95)
        self._press_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._select_anim = QPropertyAnimation(self, b"selectAmount", self)
        self._select_anim.setDuration(230)
        self._select_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate_selection)

    def enterEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(1.0)
        self._hover_anim.start()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover_anim.stop()
        self._hover_anim.setStartValue(self._hover)
        self._hover_anim.setEndValue(0.0)
        self._hover_anim.start()
        self._animate_press(0.0)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        self._animate_press(1.0)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._animate_press(0.0)
        super().mouseReleaseEvent(e)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        h = self._hover * self._hover * (3.0 - 2.0 * self._hover)
        selected = self.isChecked()
        active = max(self._select, 1.0 if selected else 0.0)
        rect = QRectF(self.rect()).adjusted(1.2, 1.2, -1.2, -1.2)

        if active > 0.01:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 102, 255, int(80 + 150 * active)))
            p.drawRoundedRect(rect, 7, 7)
            p.setPen(QPen(QColor(125, 205, 255, int(50 + 70 * active)), 1.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(rect.adjusted(0.6, 0.6, -0.6, -0.6), 6.5, 6.5)
        elif h > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, int(12 * h)))
            p.drawRoundedRect(rect, 7, 7)

        color = QColor(255, 255, 255, int(150 + 85 * max(h, active)))
        pen = QPen(color, 1.65 + 0.2 * h + 0.15 * active, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        p.setPen(pen)

        cy = self.height() / 2 - h * 0.38 + self._press * 0.55
        left = 8 - h * 0.7 - active * 0.25 + self._press * 0.2
        right = 26 + h * 0.7 + active * 0.25 - self._press * 0.2
        if self._style == "solid":
            p.drawLine(QPointF(left + 1, cy), QPointF(right - 1, cy))
        elif self._style == "dotted":
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            for x in (10 - h * 0.4, 17, 24 + h * 0.4):
                p.drawEllipse(QPointF(x, cy), 1.75 + h * 0.2, 1.75 + h * 0.2)
        elif self._style == "dashed":
            p.drawLine(QPointF(left, cy), QPointF(13.2, cy))
            p.drawLine(QPointF(17, cy), QPointF(right, cy))
        elif self._style == "dashdot":
            p.drawLine(QPointF(left, cy), QPointF(15, cy))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawEllipse(QPointF(21, cy), 1.65 + h * 0.18, 1.65 + h * 0.18)
            p.setPen(pen)
            p.drawLine(QPointF(25, cy), QPointF(right + 1.5, cy))
        elif self._style == "wave":
            path = QPainterPath()
            amp = 6.0 + h * 0.8
            path.moveTo(left, cy)
            path.cubicTo(12, cy - amp, 16, cy + amp, 20, cy)
            path.cubicTo(23, cy - amp * 0.75, 26, cy + amp * 0.75, right + 2, cy)
            p.drawPath(path)

    @Property(float)
    def hoverAmount(self): return self._hover
    @hoverAmount.setter
    def hoverAmount(self, value: float):
        self._hover = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def pressAmount(self): return self._press
    @pressAmount.setter
    def pressAmount(self, value: float):
        self._press = max(0.0, min(1.0, value))
        self.update()

    @Property(float)
    def selectAmount(self): return self._select
    @selectAmount.setter
    def selectAmount(self, value: float):
        self._select = max(0.0, min(1.0, value))
        self.update()

    def _animate_selection(self, checked: bool) -> None:
        self._select_anim.stop()
        self._select_anim.setStartValue(self._select)
        self._select_anim.setEndValue(1.0 if checked else 0.0)
        self._select_anim.start()

    def _animate_press(self, target: float) -> None:
        self._press_anim.stop()
        self._press_anim.setStartValue(self._press)
        self._press_anim.setEndValue(target)
        self._press_anim.start()


class ColorPalette(QFrame):
    """Compact vertical palette for colors, stroke widths, and line styles."""

    MAX_COLORS = 13
    activeStateChanged = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("colorPalette")
        self._recent_colors: list[str] = []
        self._skip_delete_confirmation = False
        self.setFixedWidth(82)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setStyleSheet("""
            QFrame#colorPalette {
                background: #090909;
                border: 1px solid rgba(190, 200, 208, 0.18);
                border-radius: 15px;
            }
            QFrame#paletteSection {
                background: transparent;
                border: none;
            }
        """)

        ly = QVBoxLayout(self)
        ly.setContentsMargins(11, 12, 11, 12)
        ly.setSpacing(1)
        ly.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        color_section, color_layout = self._section()
        ly.addWidget(color_section, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.color_group = QButtonGroup(self)
        self.color_group.setExclusive(True)
        self.color_stack = ColorStack([
            "#000000", "#FFFFFF", "#9CA3AF", "#0066FF", "#00CCCC", "#00CC00",
            "#FFCC00", "#FF8800", "#FF3333", "#9933FF",
        ], self.color_group, self)
        self.color_stack.selectionChanged.connect(self.activeStateChanged.emit)
        color_layout.addWidget(self.color_stack, alignment=Qt.AlignmentFlag.AlignHCenter)

        color_controls = QFrame(self)
        color_controls_layout = QVBoxLayout(color_controls)
        color_controls_layout.setContentsMargins(0, 1, 0, 0)
        color_controls_layout.setSpacing(1)
        color_controls_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.add_color_button = AddColorButton("+", color_controls)
        self.remove_color_button = AddColorButton("-", color_controls)
        self.add_color_button.clicked.connect(self._add_custom_color)
        self.remove_color_button.clicked.connect(self._remove_custom_color)
        color_controls_layout.addWidget(self.add_color_button, alignment=Qt.AlignmentFlag.AlignHCenter)
        color_controls_layout.addWidget(self.remove_color_button, alignment=Qt.AlignmentFlag.AlignHCenter)
        color_layout.addWidget(color_controls, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.color_stack.selectionChanged.connect(self._update_remove_color_enabled)
        self._update_remove_color_enabled()

        ly.addSpacing(8)

        tools_section, tools_layout = self._section()
        tools_section.setFixedHeight(330)
        tools_layout.setSpacing(0)
        ly.addWidget(tools_section, alignment=Qt.AlignmentFlag.AlignHCenter)

        stroke_block = QFrame(tools_section)
        stroke_block.setObjectName("paletteSection")
        stroke_layout = QVBoxLayout(stroke_block)
        stroke_layout.setContentsMargins(0, 0, 0, 0)
        stroke_layout.setSpacing(0)
        stroke_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.stroke_group = QButtonGroup(self)
        self.stroke_group.setExclusive(True)
        self.stroke_group.buttonToggled.connect(lambda btn, checked: self.activeStateChanged.emit() if checked else None)
        for i, d in enumerate([4, 8, 12, 18]):
            btn = StrokeDot(d, stroke_block)
            btn.setProperty("strokeWidth", d)
            if i == 1: btn.setChecked(True)
            self.stroke_group.addButton(btn)
            stroke_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        tools_layout.addWidget(stroke_block, alignment=Qt.AlignmentFlag.AlignHCenter)
        tools_layout.addSpacing(18)

        shape_block = QFrame(tools_section)
        shape_block.setObjectName("paletteSection")
        shape_layout = QVBoxLayout(shape_block)
        shape_layout.setContentsMargins(0, 0, 0, 0)
        shape_layout.setSpacing(3)
        shape_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.shape_group = QButtonGroup(self)
        self.shape_group.setExclusive(True)
        self.shape_group.buttonToggled.connect(lambda btn, checked: self.activeStateChanged.emit() if checked else None)
        for shape in ("square", "triangle", "circle", "diamond", "pentagon", "hexagon", "star"):
            btn = ShapeButton(shape, shape_block)
            btn.setProperty("shapeId", shape)
            if shape == "circle": btn.setChecked(True)
            self.shape_group.addButton(btn)
            shape_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        tools_layout.addWidget(shape_block, alignment=Qt.AlignmentFlag.AlignHCenter)
        tools_layout.addSpacing(18)

        line_tool_block = QFrame(tools_section)
        line_tool_block.setObjectName("paletteSection")
        line_tool_layout = QVBoxLayout(line_tool_block)
        line_tool_layout.setContentsMargins(0, 0, 0, 0)
        line_tool_layout.setSpacing(3)
        line_tool_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.line_tool_group = QButtonGroup(self)
        self.line_tool_group.setExclusive(True)
        self.line_tool_group.buttonToggled.connect(lambda btn, checked: self.activeStateChanged.emit() if checked else None)
        for index, tool in enumerate(("line", "arrow", "double_arrow", "elbow")):
            btn = LineToolButton(tool, line_tool_block)
            btn.setProperty("lineToolId", tool)
            if index == 0:
                btn.setChecked(True)
            self.line_tool_group.addButton(btn)
            line_tool_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        tools_layout.addWidget(line_tool_block, alignment=Qt.AlignmentFlag.AlignHCenter)

        ly.addSpacing(16)

        style_section, style_layout = self._section()
        ly.addWidget(style_section, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.style_group = QButtonGroup(self)
        self.style_group.setExclusive(True)
        self.style_group.buttonToggled.connect(lambda btn, checked: self.activeStateChanged.emit() if checked else None)
        for i, style in enumerate(("solid", "dotted", "dashed", "dashdot", "wave")):
            btn = LineStyleButton(style, self)
            btn.setProperty("lineStyleId", style)
            if i == 0: btn.setChecked(True)
            self.style_group.addButton(btn)
            style_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.setFixedHeight(self.sizeHint().height())

    def _add_custom_color(self) -> None:
        if not self.color_stack.can_add_color(self.MAX_COLORS):
            self._update_remove_color_enabled()
            return

        dialog = ColorPickerDialog(self, recent_colors=self._recent_colors)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        color = dialog.selected_color()
        color_hex = color.name()
        self.color_stack.add_custom_color(color_hex)
        self._remember_recent_color(color_hex)
        self._update_remove_color_enabled()

    def _remove_custom_color(self) -> None:
        if not self.color_stack.can_remove_selected_color():
            self._update_remove_color_enabled()
            return

        if not self._skip_delete_confirmation:
            dialog = DeleteColorConfirmDialog(self)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            if dialog.skip_next_confirmations():
                self._skip_delete_confirmation = True

        if self.color_stack.remove_selected_custom_color():
            self._update_remove_color_enabled()

    def _update_remove_color_enabled(self, *_args) -> None:
        self.add_color_button.setEnabled(self.color_stack.can_add_color(self.MAX_COLORS))
        self.add_color_button.update()
        self.remove_color_button.setEnabled(self.color_stack.can_remove_selected_color())
        self.remove_color_button.update()

    def _remember_recent_color(self, color_hex: str) -> None:
        color = QColor(color_hex)
        if not color.isValid():
            return

        normalized = color.name()
        self._recent_colors = [normalized] + [c for c in self._recent_colors if c.lower() != normalized.lower()]
        self._recent_colors = self._recent_colors[:ColorPickerDialog.RECENT_LIMIT]

    def _section(self) -> tuple[QFrame, QVBoxLayout]:
        section = QFrame(self)
        section.setObjectName("paletteSection")
        section.setFixedWidth(60)
        section.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return section, layout

    def selected_color(self) -> QColor:
        btn = self.color_group.checkedButton()
        if btn:
            hex_val = btn.property("colorHex")
            if hex_val:
                return QColor(hex_val)
        return QColor(0, 0, 0)

    def selected_stroke_width(self) -> int:
        btn = self.stroke_group.checkedButton()
        return btn.property("strokeWidth") if btn else 8

    def selected_shape(self) -> str:
        btn = self.shape_group.checkedButton()
        return btn.property("shapeId") if btn else "circle"

    def selected_line_tool(self) -> str:
        btn = self.line_tool_group.checkedButton()
        return btn.property("lineToolId") if btn else "line"

    def selected_line_style(self) -> str:
        btn = self.style_group.checkedButton()
        return btn.property("lineStyleId") if btn else "solid"
