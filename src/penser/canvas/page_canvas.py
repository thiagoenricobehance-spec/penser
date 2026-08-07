from __future__ import annotations

import math
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QFrame, QSizePolicy, QGraphicsDropShadowEffect


class PageCanvas(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("pageCanvas")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._paper_style = "lined"
        self._paper_color = QColor("#F4F4F4")
        
        # Add a subtle drop shadow to the paper
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 100))
        self.setGraphicsEffect(shadow)

        # Drawing state
        self._active_tool = "pen"
        self._color = QColor(0, 0, 0)
        self._stroke_width = 8
        self._shape = "circle"
        self._line_tool = "line"
        self._line_style_id = "solid"
        
        # Buffers
        self._main_buffer = QPixmap()
        self._temp_buffer = QPixmap()
        self._is_drawing = False
        self._start_point = QPointF()
        self._current_stroke: list[QPointF] = []

    def set_paper(self, style_id: str, color_hex: str) -> None:
        color = QColor(color_hex)
        if not color.isValid():
            return
        self._paper_style = style_id
        self._paper_color = color
        self.update()

    def set_active_tool(self, tool_id: str) -> None:
        self._active_tool = tool_id
        if tool_id == "hand":
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        elif tool_id in ("pen", "highlighter", "ruler", "compass"):
            self.setCursor(Qt.CursorShape.CrossCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def set_palette_state(self, color: QColor, stroke: int, shape: str, line_tool: str, line_style: str) -> None:
        self._color = color
        self._stroke_width = stroke
        self._shape = shape
        self._line_tool = line_tool
        self._line_style_id = line_style

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        size = self.size()
        if size.isEmpty():
            return

        # Resize main buffer and preserve content
        new_main = QPixmap(size)
        new_main.fill(Qt.GlobalColor.transparent)
        if not self._main_buffer.isNull():
            p = QPainter(new_main)
            p.drawPixmap(0, 0, self._main_buffer)
            p.end()
        self._main_buffer = new_main

        # Resize temp buffer
        self._temp_buffer = QPixmap(size)
        self._temp_buffer.fill(Qt.GlobalColor.transparent)

    def _get_pen(self) -> QPen:
        pen = QPen()
        pen.setWidth(self._stroke_width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        
        color = QColor(self._color)
        if self._active_tool == "highlighter":
            color.setAlpha(80)
            pen.setWidth(self._stroke_width * 3)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        elif self._active_tool == "eraser":
            pen.setColor(Qt.GlobalColor.transparent)
            pen.setWidth(self._stroke_width * 4)
            return pen

        pen.setColor(color)

        if self._line_style_id == "dotted":
            pen.setStyle(Qt.PenStyle.DotLine)
        elif self._line_style_id == "dashed":
            pen.setStyle(Qt.PenStyle.DashLine)
        elif self._line_style_id == "dashdot":
            pen.setStyle(Qt.PenStyle.DashDotLine)
        else:
            pen.setStyle(Qt.PenStyle.SolidLine)
            
        return pen

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
            
        if self._active_tool not in ("pen", "highlighter", "eraser", "ruler", "compass"):
            return

        self._is_drawing = True
        self._start_point = event.position()

        if self._active_tool in ("pen", "highlighter", "eraser"):
            self._current_stroke = [event.position()]
            self._draw_stroke_to_buffer(self._temp_buffer, finalize=False)

    def mouseMoveEvent(self, event) -> None:
        if not self._is_drawing:
            return

        current_point = event.position()

        if self._active_tool in ("pen", "highlighter", "eraser"):
            if not self._current_stroke:
                self._current_stroke.append(current_point)
            else:
                last_point = self._current_stroke[-1]
                dx = current_point.x() - last_point.x()
                dy = current_point.y() - last_point.y()
                dist_sq = dx * dx + dy * dy
                if dist_sq > 4.0:  # Minimum distance of 2px
                    self._current_stroke.append(current_point)
            self._draw_stroke_to_buffer(self._temp_buffer, finalize=False)
        elif self._active_tool in ("ruler", "compass"):
            self._temp_buffer.fill(Qt.GlobalColor.transparent)
            painter = QPainter(self._temp_buffer)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(self._get_pen())
            if self._active_tool == "ruler":
                self._draw_line_tool(painter, self._start_point, current_point)
            elif self._active_tool == "compass":
                self._draw_shape(painter, self._start_point, current_point)
            painter.end()
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton or not self._is_drawing:
            return

        self._is_drawing = False
        current_point = event.position()

        if self._active_tool in ("pen", "highlighter", "eraser"):
            self._draw_stroke_to_buffer(self._main_buffer, finalize=True)
            self._current_stroke.clear()
            self._temp_buffer.fill(Qt.GlobalColor.transparent)
            self.update()
        elif self._active_tool in ("ruler", "compass"):
            painter = QPainter(self._main_buffer)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(self._get_pen())
            if self._active_tool == "ruler":
                self._draw_line_tool(painter, self._start_point, current_point)
            elif self._active_tool == "compass":
                self._draw_shape(painter, self._start_point, current_point)
            painter.end()
            self._temp_buffer.fill(Qt.GlobalColor.transparent)
            self.update()

    def _create_smooth_path(self, points: list[QPointF]) -> QPainterPath:
        path = QPainterPath()
        if not points:
            return path
        
        path.moveTo(points[0])
        if len(points) == 1:
            path.lineTo(points[0].x() + 0.1, points[0].y())
            return path
            
        if len(points) == 2:
            path.lineTo(points[1])
            return path

        mid0 = QPointF((points[0].x() + points[1].x()) / 2.0, (points[0].y() + points[1].y()) / 2.0)
        path.lineTo(mid0)

        for i in range(1, len(points) - 1):
            p1 = points[i]
            p2 = points[i + 1]
            mid = QPointF((p1.x() + p2.x()) / 2.0, (p1.y() + p2.y()) / 2.0)
            path.quadTo(p1, mid)

        path.lineTo(points[-1])
        return path

    def _draw_stroke_to_buffer(self, target_buffer: QPixmap, finalize: bool = False) -> None:
        if not finalize:
            target_buffer.fill(Qt.GlobalColor.transparent)
            
        painter = QPainter(target_buffer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        if self._active_tool == "eraser":
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
        elif self._active_tool == "highlighter":
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Multiply)

        painter.setPen(self._get_pen())
        
        path = self._create_smooth_path(self._current_stroke)
        painter.drawPath(path)
            
        painter.end()
        self.update()

    def _draw_line_tool(self, painter: QPainter, p1: QPointF, p2: QPointF) -> None:
        if self._line_style_id == "wave":
            # Wave line from p1 to p2
            path = QPainterPath()
            path.moveTo(p1)
            dx = p2.x() - p1.x()
            dy = p2.y() - p1.y()
            dist = math.hypot(dx, dy)
            if dist > 0:
                angle = math.atan2(dy, dx)
                waves = int(dist / 15)
                for i in range(1, waves + 1):
                    t = i / waves
                    cx = p1.x() + dx * t
                    cy = p1.y() + dy * t
                    amp = 6 if i % 2 == 0 else -6
                    wx = cx + math.cos(angle + math.pi/2) * amp
                    wy = cy + math.sin(angle + math.pi/2) * amp
                    path.lineTo(wx, wy)
                path.lineTo(p2)
            painter.drawPath(path)
        elif self._line_tool == "elbow":
            # Elbow (horizontal then vertical)
            path = QPainterPath()
            path.moveTo(p1)
            path.lineTo(p2.x(), p1.y())
            path.lineTo(p2)
            painter.drawPath(path)
        else:
            painter.drawLine(p1, p2)

        # Arrow heads
        if self._line_tool in ("arrow", "double_arrow"):
            angle = math.atan2(p2.y() - p1.y(), p2.x() - p1.x())
            self._draw_arrow_head(painter, p2, angle)
            if self._line_tool == "double_arrow":
                self._draw_arrow_head(painter, p1, angle + math.pi)

    def _draw_arrow_head(self, painter: QPainter, tip: QPointF, angle: float) -> None:
        size = self._stroke_width * 2 + 5
        p1 = QPointF(tip.x() - size * math.cos(angle - math.pi/6),
                     tip.y() - size * math.sin(angle - math.pi/6))
        p2 = QPointF(tip.x() - size * math.cos(angle + math.pi/6),
                     tip.y() - size * math.sin(angle + math.pi/6))
        
        painter.save()
        painter.setBrush(self._color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(QPolygonF([tip, p1, p2]))
        painter.restore()

    def _draw_shape(self, painter: QPainter, p1: QPointF, p2: QPointF) -> None:
        rect = QRectF(p1, p2).normalized()
        
        if self._shape == "square":
            painter.drawRect(rect)
        elif self._shape == "circle":
            painter.drawEllipse(rect)
        elif self._shape == "triangle":
            poly = QPolygonF([
                QPointF(rect.center().x(), rect.top()),
                QPointF(rect.right(), rect.bottom()),
                QPointF(rect.left(), rect.bottom())
            ])
            painter.drawPolygon(poly)
        elif self._shape == "diamond":
            poly = QPolygonF([
                QPointF(rect.center().x(), rect.top()),
                QPointF(rect.right(), rect.center().y()),
                QPointF(rect.center().x(), rect.bottom()),
                QPointF(rect.left(), rect.center().y())
            ])
            painter.drawPolygon(poly)
        elif self._shape == "pentagon":
            self._draw_polygon_shape(painter, rect, 5)
        elif self._shape == "hexagon":
            self._draw_polygon_shape(painter, rect, 6)
        elif self._shape == "star":
            self._draw_star_shape(painter, rect)

    def _draw_polygon_shape(self, painter: QPainter, rect: QRectF, sides: int) -> None:
        cx, cy = rect.center().x(), rect.center().y()
        rx, ry = rect.width() / 2, rect.height() / 2
        poly = QPolygonF()
        rotation = -math.pi / 2
        for i in range(sides):
            angle = rotation + (2 * math.pi / sides) * i
            poly.append(QPointF(cx + math.cos(angle) * rx, cy + math.sin(angle) * ry))
        painter.drawPolygon(poly)

    def _draw_star_shape(self, painter: QPainter, rect: QRectF) -> None:
        cx, cy = rect.center().x(), rect.center().y()
        rx, ry = rect.width() / 2, rect.height() / 2
        poly = QPolygonF()
        rotation = -math.pi / 2
        for i in range(10):
            r_x = rx if i % 2 == 0 else rx * 0.4
            r_y = ry if i % 2 == 0 else ry * 0.4
            angle = rotation + (2 * math.pi / 10) * i
            poly.append(QPointF(cx + math.cos(angle) * r_x, cy + math.sin(angle) * r_y))
        painter.drawPolygon(poly)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(self.rect())
        margin = 12
        paper_rect = rect.adjusted(margin, margin, -margin, -margin)

        # Draw paper background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._paper_color)
        painter.drawRoundedRect(paper_rect, 16, 16)

        painter.setClipping(True)
        path = QPainterPath()
        path.addRoundedRect(paper_rect, 16, 16)
        painter.setClipPath(path)

        # Draw pattern
        self._draw_paper_pattern(painter, paper_rect)

        # Draw buffers
        if not self._main_buffer.isNull():
            painter.drawPixmap(0, 0, self._main_buffer)
        if not self._temp_buffer.isNull():
            painter.drawPixmap(0, 0, self._temp_buffer)

    def _draw_paper_pattern(self, painter: QPainter, paper_rect: QRectF) -> None:
        style = self._paper_style
        line_pen = QPen(self._line_color(126), 1)
        soft_pen = QPen(self._line_color(82), 1)

        if style == "blank":
            return

        if style == "lined":
            painter.setPen(line_pen)
            y = paper_rect.top() + 60
            while y < paper_rect.bottom():
                painter.drawLine(paper_rect.left(), y, paper_rect.right(), y)
                y += 32
            return

        if style == "cornell":
            cue_x = paper_rect.left() + min(220, paper_rect.width() * 0.28)
            summary_y = paper_rect.bottom() - min(104, paper_rect.height() * 0.18)

            painter.setPen(QPen(self._line_color(74), 1))
            y = paper_rect.top() + 60
            while y < summary_y - 12:
                painter.drawLine(paper_rect.left() + 24, y, paper_rect.right() - 24, y)
                y += 32

            y = summary_y + 28
            while y < paper_rect.bottom() - 16:
                painter.drawLine(paper_rect.left() + 24, y, paper_rect.right() - 24, y)
                y += 28

            painter.setPen(QPen(self._line_color(108), 1.1))
            painter.drawLine(cue_x, paper_rect.top() + 24, cue_x, summary_y)
            painter.drawLine(paper_rect.left() + 24, summary_y, paper_rect.right() - 24, summary_y)
            return

        if style == "grid":
            painter.setPen(soft_pen)
            spacing = 28
            x = paper_rect.left() + spacing
            while x < paper_rect.right():
                painter.drawLine(x, paper_rect.top(), x, paper_rect.bottom())
                x += spacing

            y = paper_rect.top() + spacing
            while y < paper_rect.bottom():
                painter.drawLine(paper_rect.left(), y, paper_rect.right(), y)
                y += spacing
            return

        if style == "dots":
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self._line_color(92))
            spacing = 24
            y = paper_rect.top() + 30
            while y < paper_rect.bottom():
                x = paper_rect.left() + 30
                while x < paper_rect.right():
                    painter.drawEllipse(QRectF(x - 1.05, y - 1.05, 2.1, 2.1))
                    x += spacing
                y += spacing
            return

        if style == "planner":
            painter.setPen(soft_pen)
            thirds = [paper_rect.left() + paper_rect.width() * i / 3 for i in (1, 2)]
            for x in thirds:
                painter.drawLine(x, paper_rect.top() + 60, x, paper_rect.bottom())

            y = paper_rect.top() + 60
            while y < paper_rect.bottom():
                painter.drawLine(paper_rect.left(), y, paper_rect.right(), y)
                y += 64

            painter.setPen(soft_pen)
            painter.drawLine(paper_rect.left(), paper_rect.top() + 60, paper_rect.right(), paper_rect.top() + 60)

    def _line_color(self, alpha: int) -> QColor:
        if self._paper_color.lightness() < 150:
            return QColor(255, 255, 255, max(35, alpha - 35))
        return QColor(160, 178, 205, alpha)
