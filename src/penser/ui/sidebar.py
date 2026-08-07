from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import Property, QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSize, Qt, Signal, QTimer
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QTransform
from PySide6.QtWidgets import QButtonGroup, QFrame, QPushButton, QSizePolicy, QVBoxLayout


COLOR_TOOL_HOVER = QColor(255, 255, 255, 8)
COLOR_ICON_IDLE = QColor(160, 160, 160)
COLOR_ICON_ACTIVE = QColor(255, 255, 255)
BUTTON_SIZE = 48
BUTTON_RADIUS = 20
MORPH_DURATION_MS = 250


@dataclass
class Bubble:
    x: float
    y: float
    speed: float
    radius: float
    wobble_offset: float
    wobble_speed: float
    alpha: int


# ─── Fish Palettes (20 species) ─────────────────────────────────────────────
FISH_PALETTES = [
    (QColor(255, 130, 40), QColor(255, 80, 0), QColor(255, 210, 120)),     # Koi Orange
    (QColor(255, 215, 0), QColor(255, 165, 0), QColor(255, 240, 150)),     # Goldfish
    (QColor(255, 105, 180), QColor(219, 112, 147), QColor(255, 182, 193)), # Neon Pink
    (QColor(0, 206, 209), QColor(0, 139, 139), QColor(224, 255, 255)),     # Azure Cyan
    (QColor(50, 205, 50), QColor(34, 139, 34), QColor(152, 251, 152)),     # Emerald Green
    (QColor(220, 20, 60), QColor(139, 0, 0), QColor(255, 99, 71)),         # Crimson Red
    (QColor(245, 245, 245), QColor(200, 200, 200), QColor(255, 255, 255)), # Ghost White
    (QColor(147, 112, 219), QColor(75, 0, 130), QColor(230, 230, 250)),    # Violet
    (QColor(60, 60, 60), QColor(30, 30, 30), QColor(100, 100, 100)),       # Black Moor
    (QColor(65, 105, 225), QColor(199, 21, 133), QColor(0, 255, 255)),     # Betta Blue
    (QColor(255, 99, 71), QColor(178, 34, 34), QColor(255, 160, 122)),     # Tomato Clown
    (QColor(255, 182, 193), QColor(255, 105, 180), QColor(255, 228, 225)), # Sakura Pink
    (QColor(173, 216, 230), QColor(70, 130, 180), QColor(240, 248, 255)), # Baby Blue
    (QColor(255, 140, 0), QColor(184, 134, 11), QColor(255, 223, 186)),    # Amber
    (QColor(0, 250, 154), QColor(0, 128, 128), QColor(127, 255, 212)),     # Sea Green
    (QColor(186, 85, 211), QColor(128, 0, 128), QColor(221, 160, 221)),    # Orchid
    (QColor(240, 128, 128), QColor(205, 92, 92), QColor(255, 192, 203)),   # Coral
    (QColor(100, 149, 237), QColor(0, 0, 139), QColor(176, 196, 222)),     # Cornflower
    (QColor(218, 165, 32), QColor(139, 101, 8), QColor(250, 250, 210)),    # Saffron
    (QColor(127, 255, 0), QColor(85, 107, 47), QColor(224, 255, 224)),     # Chartreuse
]

# Weighted spawn intervals
SPAWN_INTERVALS = [
    (60, 120),   # Quick   (~2-4s)
    (150, 300),  # Medium  (~5-10s)
    (350, 600),  # Long    (~11-18s)
    (700, 1200), # Rare    (~21-36s)
]
SPAWN_WEIGHTS = [1, 3, 2, 1]

# Rarity tiers for creature selection
TIER_COMMON = "common"        # Fish
TIER_UNCOMMON = "uncommon"    # Sharks, Dolphins
TIER_LEGENDARY = "legendary"  # Megalodon, Jellyfish
TIER_WEIGHTS = {TIER_COMMON: 80, TIER_UNCOMMON: 16, TIER_LEGENDARY: 4}


# ─── Base Creature ───────────────────────────────────────────────────────────
class Creature:
    """Base class for all aquatic creatures."""
    tier = TIER_COMMON

    def __init__(self):
        self.active = False
        self.x = 0.0
        self.y = 0.0
        self.direction = 1
        self.phase = 0.0
        self.scale = 0.4
        self.speed = 1.0
        self.opacity = 0.4
        self.wobble_amp = 1.5

    def update(self):
        if self.active:
            self.x += self.speed * self.direction
            self.phase += self.speed * 0.3
            margin = 35
            if (self.direction == 1 and self.x > BUTTON_SIZE + margin) or \
               (self.direction == -1 and self.x < -margin):
                self.active = False

    def spawn(self):
        self.active = True
        self.direction = 1 if random.random() > 0.5 else -1
        self.x = -30.0 if self.direction == 1 else BUTTON_SIZE + 30.0
        depth = random.uniform(0.0, 1.0)
        self._apply_depth(depth)
        self.y = random.uniform(16.0, BUTTON_SIZE - 6.0)
        self.phase = random.uniform(0.0, math.pi * 2)
        self.wobble_amp = random.uniform(0.5, 3.0)

    def _apply_depth(self, depth: float):
        self.scale = 0.25 + depth * 0.3
        self.speed = 0.6 + depth * 1.4
        self.opacity = 0.15 + depth * 0.45

    def draw(self, painter: QPainter, base_rect: QRectF):
        pass


# ─── Cute Fish ────────────────────────────────────────────────────────────────
class CuteFish(Creature):
    tier = TIER_COMMON

    def __init__(self, palette):
        super().__init__()
        self.body_color = palette[0]
        self.fin_color = palette[1]
        self.belly_color = palette[2]
        self.tail_amp = 20.0

    def spawn(self):
        super().spawn()
        self.tail_amp = random.uniform(15.0, 35.0)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        painter.save()
        painter.setOpacity(self.opacity)
        fx = base_rect.x() + self.x
        fy = base_rect.y() + self.y + math.sin(self.phase) * self.wobble_amp
        painter.translate(fx, fy)
        if self.direction < 0:
            painter.scale(-1, 1)
        pitch = math.cos(self.phase) * self.wobble_amp * 6.0
        painter.rotate(pitch)
        painter.scale(self.scale, self.scale)
        painter.setPen(Qt.PenStyle.NoPen)

        tail_angle = math.sin(self.phase * 1.5) * self.tail_amp
        painter.save()
        painter.translate(-10, 0)
        painter.rotate(tail_angle)
        tail = QPainterPath()
        tail.moveTo(0, 0)
        tail.cubicTo(-10, -10, -20, -15, -20, -5)
        tail.cubicTo(-15, 0, -15, 0, -20, 5)
        tail.cubicTo(-20, 15, -10, 10, 0, 0)
        painter.setBrush(self.fin_color)
        painter.drawPath(tail)
        painter.restore()

        top_fin = QPainterPath()
        top_fin.moveTo(-5, -6)
        top_fin.cubicTo(-2, -15, 8, -12, 10, -4)
        painter.setBrush(self.fin_color)
        painter.drawPath(top_fin)
        bot_fin = QPainterPath()
        bot_fin.moveTo(-2, 6)
        bot_fin.cubicTo(0, 12, 6, 10, 8, 4)
        painter.drawPath(bot_fin)

        body = QPainterPath()
        body.moveTo(15, 0)
        body.cubicTo(15, -10, -5, -12, -12, 0)
        body.cubicTo(-5, 12, 15, 10, 15, 0)
        painter.setBrush(self.body_color)
        painter.drawPath(body)

        belly = QPainterPath()
        belly.moveTo(10, 4)
        belly.cubicTo(5, 10, -5, 10, -10, 2)
        belly.cubicTo(-5, 6, 5, 6, 10, 4)
        painter.setBrush(self.belly_color)
        painter.drawPath(belly)

        side_fin = QPainterPath()
        side_fin.moveTo(2, 2)
        side_fin.cubicTo(-2, 6, -6, 4, -4, 0)
        side_fin.cubicTo(-2, 2, 0, 2, 2, 2)
        painter.setBrush(self.fin_color)
        painter.drawPath(side_fin)

        painter.setBrush(Qt.GlobalColor.white)
        painter.drawEllipse(QPointF(8, -3), 2.5, 2.5)
        painter.setBrush(Qt.GlobalColor.black)
        painter.drawEllipse(QPointF(9, -3), 1.0, 1.0)
        painter.restore()


# ─── Shark ────────────────────────────────────────────────────────────────────
SHARK_PALETTES = [
    (QColor(100, 110, 120), QColor(70, 80, 90), QColor(160, 170, 180)),   # Great White
    (QColor(60, 80, 110), QColor(40, 55, 80), QColor(120, 140, 170)),     # Blue Shark
    (QColor(90, 85, 75), QColor(60, 55, 50), QColor(140, 135, 125)),      # Tiger Shark
]

class Shark(Creature):
    tier = TIER_UNCOMMON

    def __init__(self, palette):
        super().__init__()
        self.body_color = palette[0]
        self.fin_color = palette[1]
        self.belly_color = palette[2]
        self.tail_amp = 12.0

    def _apply_depth(self, depth: float):
        self.scale = 0.35 + depth * 0.3
        self.speed = 0.8 + depth * 1.2
        self.opacity = 0.2 + depth * 0.4

    def spawn(self):
        super().spawn()
        self.tail_amp = random.uniform(8.0, 18.0)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        painter.save()
        painter.setOpacity(self.opacity)
        fx = base_rect.x() + self.x
        fy = base_rect.y() + self.y + math.sin(self.phase) * self.wobble_amp * 0.5
        painter.translate(fx, fy)
        if self.direction < 0:
            painter.scale(-1, 1)
        pitch = math.cos(self.phase) * self.wobble_amp * 2.0
        painter.rotate(pitch)
        painter.scale(self.scale, self.scale)
        painter.setPen(Qt.PenStyle.NoPen)

        tail_angle = math.sin(self.phase * 1.2) * self.tail_amp
        # Tail – powerful crescent
        painter.save()
        painter.translate(-14, 0)
        painter.rotate(tail_angle)
        tail = QPainterPath()
        tail.moveTo(0, 0)
        tail.cubicTo(-6, -14, -18, -18, -22, -8)
        tail.lineTo(-16, 0)
        tail.lineTo(-22, 8)
        tail.cubicTo(-18, 18, -6, 14, 0, 0)
        painter.setBrush(self.fin_color)
        painter.drawPath(tail)
        painter.restore()

        # Body – sleek torpedo
        body = QPainterPath()
        body.moveTo(20, 0)
        body.cubicTo(20, -8, 5, -10, -5, -8)
        body.cubicTo(-12, -6, -16, -3, -16, 0)
        body.cubicTo(-16, 3, -12, 6, -5, 8)
        body.cubicTo(5, 10, 20, 8, 20, 0)
        painter.setBrush(self.body_color)
        painter.drawPath(body)

        # Belly
        belly = QPainterPath()
        belly.moveTo(16, 3)
        belly.cubicTo(10, 9, -5, 9, -14, 2)
        belly.cubicTo(-5, 5, 10, 5, 16, 3)
        painter.setBrush(self.belly_color)
        painter.drawPath(belly)

        # Dorsal fin – tall and iconic
        dorsal = QPainterPath()
        dorsal.moveTo(2, -8)
        dorsal.cubicTo(0, -22, 8, -20, 10, -8)
        dorsal.lineTo(2, -8)
        painter.setBrush(self.fin_color)
        painter.drawPath(dorsal)

        # Pectoral fins
        pec = QPainterPath()
        pec.moveTo(6, 4)
        pec.cubicTo(2, 12, -4, 10, -2, 4)
        painter.drawPath(pec)

        # Eye – small and menacing
        painter.setBrush(QColor(20, 20, 20))
        painter.drawEllipse(QPointF(14, -3), 1.5, 1.5)
        # Tiny glint
        painter.setBrush(QColor(255, 255, 255, 180))
        painter.drawEllipse(QPointF(14.5, -3.5), 0.5, 0.5)

        # Gills – 3 subtle lines
        pen = QPen(QColor(0, 0, 0, 60), 0.5)
        painter.setPen(pen)
        for i in range(3):
            gx = 10 - i * 2
            painter.drawLine(QPointF(gx, -4), QPointF(gx, 4))

        painter.restore()


class SharkPair(Creature):
    tier = TIER_UNCOMMON

    def __init__(self, palette):
        super().__init__()
        self.sharks = [Shark(palette), Shark(palette)]

    def _apply_depth(self, depth: float):
        super()._apply_depth(depth)
        for s in self.sharks:
            s._apply_depth(depth)

    def spawn(self):
        super().spawn()
        self.offsets = [
            (0, 0),
            (random.uniform(-25, -18), random.uniform(8, 12))
        ]
        for s in self.sharks:
            s.active = True
            s.direction = self.direction
            s.scale = self.scale * random.uniform(0.85, 1.0)
            s.opacity = self.opacity
            s.wobble_amp = self.wobble_amp * random.uniform(0.9, 1.1)
            s.tail_amp = random.uniform(8.0, 18.0)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        for i, s in enumerate(self.sharks):
            ox, oy = self.offsets[i]
            s.x = self.x + (ox if self.direction == 1 else -ox)
            s.y = self.y + oy
            s.phase = self.phase - (i * 1.5)
            s.draw(painter, base_rect)


# ─── Dolphin ──────────────────────────────────────────────────────────────────
class Dolphin(Creature):
    tier = TIER_UNCOMMON

    def __init__(self):
        super().__init__()
        self.body_color = QColor(100, 130, 160)
        self.belly_color = QColor(200, 215, 230)
        self.fin_color = QColor(70, 100, 130)

    def _apply_depth(self, depth: float):
        self.scale = 0.3 + depth * 0.3
        self.speed = 1.0 + depth * 1.2
        self.opacity = 0.2 + depth * 0.45

    def spawn(self):
        super().spawn()
        self.wobble_amp = random.uniform(2.0, 4.0)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        painter.save()
        painter.setOpacity(self.opacity)
        fx = base_rect.x() + self.x
        fy = base_rect.y() + self.y + math.sin(self.phase * 0.8) * self.wobble_amp
        painter.translate(fx, fy)
        if self.direction < 0:
            painter.scale(-1, 1)
        pitch = math.cos(self.phase * 0.8) * self.wobble_amp * 5.0
        painter.rotate(pitch)
        painter.scale(self.scale, self.scale)
        painter.setPen(Qt.PenStyle.NoPen)

        # Tail fluke – horizontal (dolphins swim vertically!)
        tail_angle = math.sin(self.phase * 1.8) * 15
        painter.save()
        painter.translate(-14, 0)
        painter.rotate(tail_angle)
        fluke = QPainterPath()
        fluke.moveTo(0, 0)
        fluke.cubicTo(-8, -3, -16, -10, -22, -6)
        fluke.cubicTo(-18, -2, -18, 2, -22, 6)
        fluke.cubicTo(-16, 10, -8, 3, 0, 0)
        painter.setBrush(self.fin_color)
        painter.drawPath(fluke)
        painter.restore()

        # Body – smooth, curved
        body = QPainterPath()
        body.moveTo(18, -1)
        body.cubicTo(22, -6, 10, -10, 0, -8)
        body.cubicTo(-10, -6, -16, -3, -16, 0)
        body.cubicTo(-16, 3, -10, 6, 0, 8)
        body.cubicTo(10, 10, 22, 6, 18, 1)
        body.closeSubpath()
        painter.setBrush(self.body_color)
        painter.drawPath(body)

        # Belly
        belly = QPainterPath()
        belly.moveTo(16, 2)
        belly.cubicTo(8, 9, -8, 8, -14, 1)
        belly.cubicTo(-8, 4, 8, 5, 16, 2)
        painter.setBrush(self.belly_color)
        painter.drawPath(belly)

        # Snout / beak
        snout = QPainterPath()
        snout.moveTo(18, -1)
        snout.cubicTo(22, -2, 26, -1, 26, 0)
        snout.cubicTo(26, 1, 22, 2, 18, 1)
        painter.setBrush(self.body_color)
        painter.drawPath(snout)

        # Dorsal fin – curved
        dorsal = QPainterPath()
        dorsal.moveTo(0, -8)
        dorsal.cubicTo(-2, -18, 6, -16, 8, -8)
        painter.setBrush(self.fin_color)
        painter.drawPath(dorsal)

        # Pectoral fin
        pec = QPainterPath()
        pec.moveTo(8, 4)
        pec.cubicTo(4, 10, 0, 8, 2, 4)
        painter.drawPath(pec)

        # Eye – friendly and round
        painter.setBrush(QColor(30, 30, 30))
        painter.drawEllipse(QPointF(16, -3), 1.8, 1.8)
        painter.setBrush(QColor(255, 255, 255, 200))
        painter.drawEllipse(QPointF(16.5, -3.5), 0.6, 0.6)

        # Smile line
        pen = QPen(QColor(40, 60, 80, 100), 0.5)
        painter.setPen(pen)
        smile = QPainterPath()
        smile.moveTo(20, -1)
        smile.cubicTo(22, 0, 22, 1, 20, 1)
        painter.drawPath(smile)

        painter.restore()


class DolphinPod(Creature):
    tier = TIER_UNCOMMON

    def __init__(self):
        super().__init__()
        self.dolphins = [Dolphin() for _ in range(3)]

    def _apply_depth(self, depth: float):
        super()._apply_depth(depth)
        for d in self.dolphins:
            d._apply_depth(depth)

    def spawn(self):
        super().spawn()
        self.offsets = [
            (0, 0),
            (random.uniform(-18, -12), random.uniform(-10, -5)),
            (random.uniform(-15, -10), random.uniform(6, 12))
        ]
        for d in self.dolphins:
            d.active = True
            d.direction = self.direction
            d.scale = self.scale * random.uniform(0.85, 1.0)
            d.opacity = self.opacity
            d.wobble_amp = self.wobble_amp * random.uniform(0.9, 1.1)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        for i, d in enumerate(self.dolphins):
            ox, oy = self.offsets[i]
            d.x = self.x + (ox if self.direction == 1 else -ox)
            d.y = self.y + oy
            d.phase = self.phase - (i * 1.0)
            d.draw(painter, base_rect)


# ─── Jellyfish ────────────────────────────────────────────────────────────────
class Jellyfish(Creature):
    tier = TIER_LEGENDARY

    def __init__(self):
        super().__init__()
        hue = random.choice([280, 200, 320, 170])  # Purple, Cyan, Pink, Teal
        self.bell_color = QColor.fromHsl(hue, 180, 160, 120)
        self.inner_color = QColor.fromHsl(hue, 200, 200, 80)
        self.tentacle_color = QColor.fromHsl(hue, 150, 140, 60)

    def _apply_depth(self, depth: float):
        self.scale = 0.3 + depth * 0.25
        self.speed = 0.3 + depth * 0.5  # Jellyfish drift slowly
        self.opacity = 0.15 + depth * 0.35

    def spawn(self):
        super().spawn()
        self.wobble_amp = random.uniform(1.0, 2.5)

    def update(self):
        if self.active:
            self.x += self.speed * self.direction
            self.phase += 0.06  # Slow pulsing
            margin = 35
            if (self.direction == 1 and self.x > BUTTON_SIZE + margin) or \
               (self.direction == -1 and self.x < -margin):
                self.active = False

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        painter.save()
        painter.setOpacity(self.opacity)
        fx = base_rect.x() + self.x
        fy = base_rect.y() + self.y + math.sin(self.phase * 0.7) * self.wobble_amp
        painter.translate(fx, fy)
        painter.scale(self.scale, self.scale)
        painter.setPen(Qt.PenStyle.NoPen)

        pulse = 1.0 + math.sin(self.phase * 2.0) * 0.1

        # Bell / dome
        bell = QPainterPath()
        bw = 14 * pulse
        bell.moveTo(-bw, 2)
        bell.cubicTo(-bw, -14, bw, -14, bw, 2)
        # Scalloped bottom edge
        steps = 6
        for i in range(steps):
            x1 = bw - (2 * bw / steps) * i
            x2 = bw - (2 * bw / steps) * (i + 1)
            mid = (x1 + x2) / 2
            bell.cubicTo(x1, 5, mid, 0, x2, 2)
        bell.closeSubpath()
        painter.setBrush(self.bell_color)
        painter.drawPath(bell)

        # Inner glow
        inner = QPainterPath()
        iw = 8 * pulse
        inner.moveTo(-iw, 0)
        inner.cubicTo(-iw, -8, iw, -8, iw, 0)
        inner.cubicTo(iw, 2, -iw, 2, -iw, 0)
        painter.setBrush(self.inner_color)
        painter.drawPath(inner)

        # Tentacles – wavy trailing lines
        painter.setPen(QPen(self.tentacle_color, 0.8))
        num_tentacles = 5
        for i in range(num_tentacles):
            tx = -8 + (16 / (num_tentacles - 1)) * i
            tent = QPainterPath()
            tent.moveTo(tx, 3)
            length = random.uniform(12, 20) if i % 2 == 0 else random.uniform(8, 14)
            for seg in range(4):
                sy = 3 + (length / 4) * (seg + 1)
                sx = tx + math.sin(self.phase * 1.5 + i + seg * 0.8) * 3
                tent.lineTo(sx, sy)
            painter.drawPath(tent)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.restore()


# ─── Megalodon ────────────────────────────────────────────────────────────────
class Megalodon(Creature):
    tier = TIER_LEGENDARY

    def __init__(self):
        super().__init__()
        self.body_color = QColor(50, 50, 60)
        self.belly_color = QColor(110, 110, 120)
        self.fin_color = QColor(35, 35, 45)
        self.scar_color = QColor(80, 70, 65)

    def _apply_depth(self, depth: float):
        # Always big and imposing
        self.scale = 0.55 + depth * 0.25
        self.speed = 0.5 + depth * 0.8  # Slow, powerful
        self.opacity = 0.25 + depth * 0.35

    def spawn(self):
        super().spawn()
        self.wobble_amp = random.uniform(0.5, 1.5) # Barely wobbles – heavy beast
        self.y = random.uniform(18.0, BUTTON_SIZE - 10.0)

    def draw(self, painter: QPainter, base_rect: QRectF):
        if not self.active: return
        painter.save()
        painter.setOpacity(self.opacity)
        fx = base_rect.x() + self.x
        fy = base_rect.y() + self.y + math.sin(self.phase) * self.wobble_amp
        painter.translate(fx, fy)
        if self.direction < 0:
            painter.scale(-1, 1)
        pitch = math.cos(self.phase) * 1.5
        painter.rotate(pitch)
        painter.scale(self.scale, self.scale)
        painter.setPen(Qt.PenStyle.NoPen)

        tail_angle = math.sin(self.phase * 0.8) * 10
        # Massive tail
        painter.save()
        painter.translate(-18, 0)
        painter.rotate(tail_angle)
        tail = QPainterPath()
        tail.moveTo(0, 0)
        tail.cubicTo(-8, -16, -24, -22, -28, -10)
        tail.lineTo(-20, 0)
        tail.lineTo(-28, 10)
        tail.cubicTo(-24, 22, -8, 16, 0, 0)
        painter.setBrush(self.fin_color)
        painter.drawPath(tail)
        painter.restore()

        # Massive body
        body = QPainterPath()
        body.moveTo(24, 0)
        body.cubicTo(26, -12, 8, -14, -2, -10)
        body.cubicTo(-14, -7, -20, -4, -20, 0)
        body.cubicTo(-20, 4, -14, 7, -2, 10)
        body.cubicTo(8, 14, 26, 12, 24, 0)
        painter.setBrush(self.body_color)
        painter.drawPath(body)

        # Belly
        belly = QPainterPath()
        belly.moveTo(20, 4)
        belly.cubicTo(12, 13, -10, 11, -18, 2)
        belly.cubicTo(-10, 6, 12, 7, 20, 4)
        painter.setBrush(self.belly_color)
        painter.drawPath(belly)

        # Giant dorsal fin
        dorsal = QPainterPath()
        dorsal.moveTo(0, -10)
        dorsal.cubicTo(-4, -28, 10, -26, 14, -10)
        painter.setBrush(self.fin_color)
        painter.drawPath(dorsal)

        # Pectoral fin
        pec = QPainterPath()
        pec.moveTo(8, 6)
        pec.cubicTo(2, 16, -6, 12, -2, 6)
        painter.drawPath(pec)

        # Scars – battle worn ancient beast
        pen = QPen(self.scar_color, 0.6)
        painter.setPen(pen)
        painter.drawLine(QPointF(4, -6), QPointF(10, -4))
        painter.drawLine(QPointF(-6, -3), QPointF(-2, -5))
        painter.drawLine(QPointF(6, 2), QPointF(12, 3))
        painter.setPen(Qt.PenStyle.NoPen)

        # Eye – fierce, small
        painter.setBrush(QColor(200, 180, 0))
        painter.drawEllipse(QPointF(18, -4), 2.0, 2.0)
        painter.setBrush(QColor(10, 10, 10))
        painter.drawEllipse(QPointF(18.5, -4), 0.8, 0.8)

        # Jaw line – open mouth hint
        pen = QPen(QColor(0, 0, 0, 80), 0.8)
        painter.setPen(pen)
        jaw = QPainterPath()
        jaw.moveTo(24, 0)
        jaw.cubicTo(22, 2, 18, 3, 16, 2)
        painter.drawPath(jaw)

        # Teeth hints
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 120))
        for i in range(3):
            tx = 22 - i * 2
            painter.drawEllipse(QPointF(tx, 1.5), 0.5, 1.0)

        painter.restore()


# ─── ToolButton ───────────────────────────────────────────────────────────────
class ToolButton(QPushButton):
    hoverStateChanged = Signal(QPushButton, bool)

    def __init__(self, name: str, icon_path: Path, parent=None) -> None:
        super().__init__(parent)

        self._hover_progress = 0.0
        self._active_progress = 0.0
        self._hover_animation = self._make_animation(b"hoverProgress")
        self._active_animation = self._make_animation(b"activeProgress")

        self.setObjectName("toolButton")
        self.setFixedSize(QSize(BUTTON_SIZE, BUTTON_SIZE))
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(name)
        self.setAccessibleName(name)
        
        self._original_icon = QIcon(str(icon_path))
        self.setIcon(self._original_icon)
        self.setIconSize(QSize(24, 24))
        self.toggled.connect(self._animate_active)

    def _make_animation(self, property_name: bytes) -> QPropertyAnimation:
        animation = QPropertyAnimation(self, property_name, self)
        animation.setDuration(200)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        return animation

    def _animate_hover(self, target: float) -> None:
        self._hover_animation.stop()
        self._hover_animation.setStartValue(self._hover_progress)
        self._hover_animation.setEndValue(target)
        self._hover_animation.start()

    def _animate_active(self, checked: bool) -> None:
        self._active_animation.stop()
        self._active_animation.setStartValue(self._active_progress)
        self._active_animation.setEndValue(1.0 if checked else 0.0)
        self._active_animation.start()

    def enterEvent(self, event) -> None:
        self._animate_hover(1.0)
        self.hoverStateChanged.emit(self, True)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_hover(0.0)
        self.hoverStateChanged.emit(self, False)
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(self.rect())
        hover = self._hover_progress
        active = self._active_progress
        pressed = 1.0 if self.isDown() else 0.0

        if hover > 0 and active == 0:
            fill_color = QColor(COLOR_TOOL_HOVER)
            fill_color.setAlpha(int(COLOR_TOOL_HOVER.alpha() * hover))
            if pressed > 0:
                fill_color.setAlpha(int(fill_color.alpha() * 1.5))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(fill_color)
            painter.drawRoundedRect(rect, BUTTON_RADIUS, BUTTON_RADIUS)

        if active > 0:
            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            # Soft radial glow behind the icon
            from PySide6.QtGui import QRadialGradient
            grad = QRadialGradient(rect.center(), BUTTON_SIZE / 1.5)
            grad.setColorAt(0.0, QColor(0, 200, 255, int(100 * active)))
            grad.setColorAt(1.0, QColor(0, 200, 255, 0))
            painter.setBrush(grad)
            painter.drawRoundedRect(rect, BUTTON_RADIUS, BUTTON_RADIUS)
            
            # Subtle glass-like bright stroke
            glow_rect = rect.adjusted(1, 1, -1, -1)
            pen = QPen(QColor(100, 200, 255, int(150 * active)))
            pen.setWidthF(1.5)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(glow_rect, BUTTON_RADIUS - 1, BUTTON_RADIUS - 1)
            painter.restore()

        icon_size = 22
        if pressed > 0:
            icon_size -= 2
        
        pixmap = self._original_icon.pixmap(QSize(icon_size, icon_size))
        
        temp_img = pixmap.toImage()
        img_painter = QPainter(temp_img)
        img_painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        
        r = int(COLOR_ICON_IDLE.red() * (1 - active) + COLOR_ICON_ACTIVE.red() * active)
        g = int(COLOR_ICON_IDLE.green() * (1 - active) + COLOR_ICON_ACTIVE.green() * active)
        b = int(COLOR_ICON_IDLE.blue() * (1 - active) + COLOR_ICON_ACTIVE.blue() * active)
        
        img_painter.fillRect(temp_img.rect(), QColor(r, g, b))
        img_painter.end()
        
        pixmap = QPixmap.fromImage(temp_img)

        x = int((self.width() - icon_size) / 2)
        y = int((self.height() - icon_size) / 2)
        
        if active > 0:
            y -= int(2 * active)
            
        painter.drawPixmap(x, y, pixmap)

    def get_hover_progress(self) -> float:
        return self._hover_progress

    def set_hover_progress(self, value: float) -> None:
        self._hover_progress = value
        self.update()

    def get_active_progress(self) -> float:
        return self._active_progress

    def set_active_progress(self, value: float) -> None:
        self._active_progress = value
        self.update()

    hoverProgress = Property(float, get_hover_progress, set_hover_progress)
    activeProgress = Property(float, get_active_progress, set_active_progress)


class ToolSeparator(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("toolSeparator")
        self.setFixedSize(QSize(36, 1))


class LogoMark(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("logoMark")
        self.setFixedSize(QSize(48, 48))
        self.setToolTip("PENSER")
        self._logo = QPixmap()
        root = Path(__file__).resolve().parents[3]
        for filename in ("Logo.png", "logo.png"):
            path = root / filename
            if path.exists():
                self._logo = QPixmap(str(path))
                break

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if self._logo.isNull():
            rect = QRectF(self.rect()).adjusted(2.0, 2.0, -2.0, -2.0)
            painter.setPen(QPen(QColor(255, 255, 255), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            scale = self.width() / 40.0
            path = QPainterPath()
            path.moveTo(12 * scale, 26 * scale)
            path.cubicTo(16 * scale, 16 * scale, 20 * scale, 16 * scale, 20 * scale, 23 * scale)
            path.cubicTo(20 * scale, 29 * scale, 27 * scale, 27 * scale, 30 * scale, 18 * scale)
            painter.drawPath(path)
            return

        target = QRectF(self.rect()).adjusted(5.0, 5.0, -5.0, -5.0)
        scaled = self._logo.scaled(
            target.size().toSize(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = int(target.x() + (target.width() - scaled.width()) / 2)
        y = int(target.y() + (target.height() - scaled.height()) / 2)
        painter.drawPixmap(x, y, scaled)


# ─── Sidebar ──────────────────────────────────────────────────────────────────
class Sidebar(QFrame):
    activeToolChanged = Signal(str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._highlight_y = 0.0
        self._morph_start_y = 0.0
        self._morph_end_y = 0.0
        self._morph_start_fill = 1.0
        self._morph_end_fill = 0.0
        self._morph_progress = 1.0
        self._highlight_ready = False
        
        self._target_hover_y = 0.0
        self._water_hover_progress = 0.0
        
        self._water_angle1 = 0.0
        self._water_angle2 = 0.0
        
        self._bubbles = []
        for _ in range(8):
            self._spawn_bubble()

        # Build creature pool with tiers
        self._creatures: list[Creature] = []
        for palette in FISH_PALETTES:
            self._creatures.append(CuteFish(palette))
            
        for palette in SHARK_PALETTES:
            self._creatures.append(Shark(palette))
        # Add a SharkPair
        self._creatures.append(SharkPair(SHARK_PALETTES[1]))

        self._creatures.append(Dolphin())
        self._creatures.append(Dolphin())
        self._creatures.append(DolphinPod()) # A pod of 3 dolphins

        self._creatures.append(Jellyfish())
        self._creatures.append(Jellyfish())
        self._creatures.append(Megalodon())

        self._next_spawn = random.randint(30, 90)

        self._water_timer = QTimer(self)
        self._water_timer.timeout.connect(self._update_water)
        self._water_timer.start(30)
        
        self._morph_animation = QPropertyAnimation(self, b"morphProgress", self)
        self._morph_animation.setDuration(MORPH_DURATION_MS)
        self._morph_animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._morph_animation.finished.connect(self._finish_morph)
        
        self._water_hover_animation = QPropertyAnimation(self, b"waterHoverProgress", self)
        self._water_hover_animation.setDuration(250)
        self._water_hover_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.setObjectName("sideMenu")
        self.setFixedWidth(82)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 18, 12, 18)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        layout.addWidget(LogoMark(self), alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addSpacing(10)

        icons_path = Path(__file__).resolve().parents[1] / "resources" / "icons"
        tool_groups = (
            (
                ("hand", "Mão", icons_path / "cursor.svg"),
                ("lasso", "Laço", icons_path / "lasso.svg"),
            ),
            (
                ("pen", "Caneta", icons_path / "pen.svg"),
                ("highlighter", "Marca-texto", icons_path / "highlighter.svg"),
                ("eraser", "Borracha", icons_path / "eraser.svg"),
            ),
            (
                ("ruler", "Régua", icons_path / "ruler.svg"),
                ("compass", "Compasso", icons_path / "compass.svg"),
            ),
            (
                ("image", "Imagem", icons_path / "image.svg"),
                ("text", "Texto", icons_path / "text.svg"),
            ),
            (("message", "Mensagem", icons_path / "message.svg"),),
        )

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.button_group.buttonClicked.connect(self._handle_tool_clicked)

        for group_index, tools in enumerate(tool_groups):
            if group_index > 0:
                layout.addSpacing(6)
                layout.addWidget(ToolSeparator(self), alignment=Qt.AlignmentFlag.AlignHCenter)
                layout.addSpacing(6)

            for tool_id, name, icon_path in tools:
                button = ToolButton(name, icon_path, self)
                button.setProperty("toolId", tool_id)
                button.hoverStateChanged.connect(self._handle_tool_hover)
                self.button_group.addButton(button)
                layout.addWidget(button)

        first_button = self.button_group.buttons()[0]
        first_button.setChecked(True)

        layout.addStretch(1)

    def _spawn_bubble(self, initial_y: float = None):
        if initial_y is None:
            initial_y = BUTTON_SIZE + random.uniform(5, 15)
        self._bubbles.append(Bubble(
            x=random.uniform(6, BUTTON_SIZE - 6),
            y=initial_y,
            speed=random.uniform(0.3, 0.8),
            radius=random.uniform(0.6, 2.2),
            wobble_offset=random.uniform(0, math.pi * 2),
            wobble_speed=random.uniform(0.02, 0.06),
            alpha=random.randint(60, 140)
        ))

    def _pick_next_interval(self) -> int:
        lo, hi = random.choices(SPAWN_INTERVALS, weights=SPAWN_WEIGHTS, k=1)[0]
        return random.randint(lo, hi)

    def _update_water(self):
        self._water_angle1 = (self._water_angle1 + 1.8) % 360.0
        self._water_angle2 = (self._water_angle2 + 1.8) % 360.0
        
        for b in self._bubbles:
            b.y -= b.speed
            if b.y < -15:
                b.y = BUTTON_SIZE + random.uniform(5, 15)
                b.x = random.uniform(6, BUTTON_SIZE - 6)
                b.speed = random.uniform(0.3, 0.8)
                b.radius = random.uniform(0.6, 2.2)
                
        for c in self._creatures:
            c.update()
            
        self._next_spawn -= 1
        if self._next_spawn <= 0:
            # Pick a tier using weighted random
            tier = random.choices(
                list(TIER_WEIGHTS.keys()),
                weights=list(TIER_WEIGHTS.values()),
                k=1
            )[0]
            candidates = [c for c in self._creatures if not c.active and c.tier == tier]
            if not candidates:
                # Fallback: try any inactive creature
                candidates = [c for c in self._creatures if not c.active]
            if candidates:
                random.choice(candidates).spawn()
            self._next_spawn = self._pick_next_interval()

        if self._highlight_ready:
            # During morph we need to repaint both the old and new button areas
            all_ys = [self._highlight_y, self._morph_start_y, self._morph_end_y, self._target_hover_y]
            min_y = min(all_ys) - 30
            max_y = max(all_ys) + BUTTON_SIZE + 30
            rect_to_update = QRectF(0, min_y, self.width(), max_y - min_y).toRect()
            self.update(rect_to_update)

    def _handle_tool_hover(self, button: QPushButton, is_hovered: bool) -> None:
        if is_hovered:
            if not button.isChecked():
                self._target_hover_y = float(button.y())
                self._water_hover_animation.stop()
                self._water_hover_animation.setStartValue(self._water_hover_progress)
                self._water_hover_animation.setEndValue(1.0)
                self._water_hover_animation.start()
        else:
            if self._target_hover_y == float(button.y()):
                self._water_hover_animation.stop()
                self._water_hover_animation.setStartValue(self._water_hover_progress)
                self._water_hover_animation.setEndValue(0.0)
                self._water_hover_animation.start()

    def current_tool(self) -> tuple[str, str]:
        checked = self.button_group.checkedButton()
        if checked is None:
            return ("hand", "Mão")
        return (str(checked.property("toolId")), checked.accessibleName())

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if not self._highlight_ready:
            self._highlight_ready = True
            checked = self.button_group.checkedButton()
            if checked:
                self._highlight_y = float(checked.y())
                self._morph_start_y = self._highlight_y
                self._morph_end_y = self._highlight_y
                self.update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self._highlight_ready:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        x = float((self.width() - BUTTON_SIZE) / 2)

        # --- Determine which buttons get water and how much ---
        buttons_to_draw: dict[float, float] = {}
        
        # Calculate smooth active states for the outer aura
        active_y_smooth = self._highlight_y
        active_fill_smooth = 1.0

        if self._morph_progress < 1.0:
            # Smoothly transition from the exact current physical fill state
            ease = max(0.0, min(1.0, self._morph_progress))
            
            drain = self._morph_start_fill * (1.0 - ease)
            fill_new = self._morph_end_fill + (1.0 - self._morph_end_fill) * ease
            
            if drain > 0.005:
                buttons_to_draw[self._morph_start_y] = drain
            if fill_new > 0.005:
                buttons_to_draw[self._morph_end_y] = fill_new
                
            # Interpolate the aura position and intensity during morph
            active_y_smooth = self._morph_start_y + (self._morph_end_y - self._morph_start_y) * ease
            # The aura should pulsate down slightly during transfer
            active_fill_smooth = max(drain, fill_new)
        else:
            # Stable state
            hover_fill = 0.0

            if self._water_hover_progress > 0.0 and self._target_hover_y != self._highlight_y:
                t = max(0.0, min(1.0, self._water_hover_progress))
                hover_fill = 0.45 * t
                active_fill_smooth = 1.0 - hover_fill

            buttons_to_draw[self._highlight_y] = active_fill_smooth
            if hover_fill > 0.005:
                buttons_to_draw[self._target_hover_y] = hover_fill

        # Draw a glowing blue aura behind each button with water, tied to its fill level
        from PySide6.QtGui import QRadialGradient
        glow_size = BUTTON_SIZE * 1.8
        for btn_y, fill in buttons_to_draw.items():
            if fill < 0.05:
                continue
            glow_rect = QRectF(x - (glow_size - BUTTON_SIZE)/2, btn_y - (glow_size - BUTTON_SIZE)/2, glow_size, glow_size)
            aura = QRadialGradient(glow_rect.center(), glow_size / 2)
            aura.setColorAt(0.0, QColor(0, 180, 255, int(80 * fill)))
            aura.setColorAt(1.0, QColor(0, 180, 255, 0))
            painter.setBrush(aura)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(glow_rect)

        # --- Draw each water body ---
        active_y = self._highlight_y
        if self._morph_progress < 1.0:
            ease = max(0.0, min(1.0, self._morph_progress))
            drain = self._morph_start_fill * (1.0 - ease)
            fill_new = self._morph_end_fill + (1.0 - self._morph_end_fill) * ease
            active_y = self._morph_end_y if fill_new >= drain else self._morph_start_y

        active_front_path = QPainterPath()
        active_rect = QRectF()

        for btn_y, fill in buttons_to_draw.items():
            if fill <= 0.005:
                continue
            front_path, rect = self._draw_water_at(painter, x, btn_y, fill)
            if btn_y == active_y:
                active_front_path = front_path
                active_rect = rect

        # --- Draw bubbles & creatures clipped to the active button's water ---
        if not active_front_path.isEmpty():
            painter.save()
            painter.setClipPath(active_front_path)
            painter.setPen(Qt.PenStyle.NoPen)

            for b in self._bubbles:
                bx = active_rect.x() + b.x + math.sin(self._water_angle1 * b.wobble_speed + b.wobble_offset) * 3
                by = active_rect.y() + b.y
                fade = min(1.0, max(0.0, (by - active_rect.y() - 5) / 20.0))
                alpha = int(b.alpha * fade * 0.4)
                if alpha > 0:
                    painter.setBrush(QColor(255, 255, 255, alpha))
                    painter.drawEllipse(QPointF(bx, by), b.radius, b.radius)

            for creature in self._creatures:
                creature.draw(painter, active_rect)

            painter.restore()

    def _draw_water_at(self, painter: QPainter, x: float, y: float, fill_level: float) -> tuple[QPainterPath, QRectF]:
        """Draw one water-filled button at position (x, y) with fill_level in [0..1]."""
        fluid_rect = QRectF(x, y, BUTTON_SIZE, BUTTON_SIZE)
        fluid_path = QPainterPath()
        fluid_path.addRoundedRect(fluid_rect, BUTTON_RADIUS, BUTTON_RADIUS)

        # Water surface goes from fully visible (y+12) to fully hidden (y + SIZE + 15)
        water_mask_size = BUTTON_SIZE * 2.5
        full_surface = y + 12.0
        empty_surface = y + BUTTON_SIZE + 15.0

        # Add physical slosh (bouncing surface) during rapid fill/drain
        slosh = 0.0
        if self._morph_progress < 1.0:
            slosh = math.sin(fill_level * math.pi) * 6.0
        elif fill_level < 1.0:
            slosh = math.sin(self._water_hover_progress * math.pi * 2.0) * 2.0

        water_surface_y = empty_surface + (full_surface - empty_surface) * fill_level - slosh

        center_y = water_surface_y - water_mask_size / 2.0
        center_x = x + BUTTON_SIZE / 2.0

        mask_rect = QRectF(-water_mask_size / 2, -water_mask_size / 2, water_mask_size, water_mask_size)

        # Back wave mask
        mask2_path = QPainterPath()
        mask2_path.addRoundedRect(mask_rect, water_mask_size * 0.46, water_mask_size * 0.46)
        t2 = QTransform()
        t2.translate(center_x, center_y - 5.0)
        t2.rotate(self._water_angle2)
        mask2_path = t2.map(mask2_path)

        # Front wave mask
        mask1_path = QPainterPath()
        mask1_path.addRoundedRect(mask_rect, water_mask_size * 0.38, water_mask_size * 0.38)
        t1 = QTransform()
        t1.translate(center_x, center_y)
        t1.rotate(self._water_angle1)
        mask1_path = t1.map(mask1_path)

        back_wave_path = fluid_path.subtracted(mask2_path)
        front_wave_path = fluid_path.subtracted(mask1_path)

        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)

        # Deep ocean background tint instead of flat gray
        painter.setBrush(QColor(18, 30, 48, int(255 * min(fill_level * 3.0, 1.0))))
        painter.drawPath(fluid_path)

        painter.setBrush(QColor(37, 66, 138))
        painter.drawPath(back_wave_path)

        # Slightly transparent front wave for glassy depth
        painter.setBrush(QColor(40, 85, 205, 235))
        painter.drawPath(front_wave_path)

        painter.restore()

        return front_wave_path, fluid_rect

    def _handle_tool_clicked(self, button: QPushButton) -> None:
        self._move_highlight_to_button(button)
        self.activeToolChanged.emit(str(button.property("toolId")), button.accessibleName())

    def _move_highlight_to_button(self, button: QPushButton) -> None:
        if not button:
            return

        if not self._highlight_ready:
            self._highlight_ready = True
            self._highlight_y = float(button.y())
            self._morph_start_y = self._highlight_y
            self._morph_end_y = self._highlight_y
            self._morph_start_fill = 1.0
            self._morph_end_fill = 0.0
            self._morph_progress = 1.0
            self.update()
            return

        target_y = float(button.y())
        if abs(target_y - self._highlight_y) < 0.5 and self._morph_progress >= 1.0:
            return

        # Calculate current physical fills before interrupting
        current_active_fill = 1.0
        current_hover_fill = 0.0
        if self._water_hover_progress > 0.0 and self._target_hover_y != self._highlight_y:
            t = max(0.0, min(1.0, self._water_hover_progress))
            ease = t * t * (3.0 - 2.0 * t)
            current_hover_fill = 0.45 * ease
            current_active_fill = 1.0 - current_hover_fill

        # Now that we've captured the physics, clear the hover state
        self._water_hover_animation.stop()
        self._water_hover_progress = 0.0

        self._morph_animation.stop()
        
        if self._morph_progress < 1.0:
            # We interrupted a morph. Calculate exact current fill states.
            ease = max(0.0, min(1.0, self._morph_progress))
            actual_end_fill = self._morph_end_fill + (1.0 - self._morph_end_fill) * ease
            
            self._morph_start_y = self._morph_end_y
            self._morph_start_fill = actual_end_fill
        else:
            self._morph_start_y = self._highlight_y
            self._morph_start_fill = current_active_fill

        self._morph_end_y = target_y
        self._morph_end_fill = current_hover_fill if abs(target_y - self._target_hover_y) < 0.5 else 0.0
        
        self._highlight_y = target_y
        self._morph_progress = 0.0
        self._morph_animation.setStartValue(0.0)
        self._morph_animation.setEndValue(1.0)
        self._morph_animation.start()

    def _current_visual_y(self) -> float:
        return self._morph_start_y + (self._morph_end_y - self._morph_start_y) * self._morph_progress

    def _finish_morph(self) -> None:
        self._highlight_y = self._morph_end_y
        self._morph_start_y = self._highlight_y
        self._morph_progress = 1.0
        self.update()

    def get_highlight_y(self) -> float:
        return self._highlight_y

    def set_highlight_y(self, value: float) -> None:
        self._highlight_y = value
        self.update()

    def get_morph_progress(self) -> float:
        return self._morph_progress

    def set_morph_progress(self, value: float) -> None:
        self._morph_progress = value
        self.update()

    def get_water_hover_progress(self) -> float:
        return self._water_hover_progress

    def set_water_hover_progress(self, value: float) -> None:
        self._water_hover_progress = value
        self.update()

    morphProgress = Property(float, get_morph_progress, set_morph_progress)
    waterHoverProgress = Property(float, get_water_hover_progress, set_water_hover_progress)
