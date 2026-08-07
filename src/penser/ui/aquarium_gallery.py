import math
from PySide6.QtCore import QTimer, Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QColor, QTransform
from PySide6.QtWidgets import QWidget, QGridLayout, QLabel, QVBoxLayout, QScrollArea
from penser.ui.sidebar import BUTTON_SIZE, BUTTON_RADIUS, CuteFish, Shark, SharkPair, Dolphin, DolphinPod, Jellyfish, Megalodon, FISH_PALETTES, SHARK_PALETTES

class AquariumWidget(QWidget):
    def __init__(self, creature_class, palette=None, parent=None):
        super().__init__(parent)
        self.setFixedSize(180, 180)
        
        if palette:
            self.creature = creature_class(palette)
        else:
            self.creature = creature_class()
            
        self.creature.spawn()
        self.creature.active = True
        
        # Override to ensure they are visible and centered nicely
        self.creature.opacity = 1.0
        self.creature.scale = 0.5
        self.creature.y = 24.0
        
        if isinstance(self.creature, Megalodon):
            self.creature.scale = 0.7
            self.creature.speed = 0.5
        elif isinstance(self.creature, Jellyfish):
            self.creature.scale = 0.5
        
        self.water_angle1 = 0.0
        self.water_angle2 = 0.0
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_aquarium)
        self.timer.start(30)
        
    def update_aquarium(self):
        self.water_angle1 = (self.water_angle1 + 1.8) % 360.0
        self.water_angle2 = (self.water_angle2 + 1.8) % 360.0
        
        self.creature.x += self.creature.speed * self.creature.direction
        self.creature.phase += self.creature.speed * 0.3
        
        # Wrap around logic
        margin = 40
        if self.creature.direction == 1 and self.creature.x > BUTTON_SIZE + margin:
            self.creature.x = -margin
        elif self.creature.direction == -1 and self.creature.x < -margin:
            self.creature.x = BUTTON_SIZE + margin
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Scale the 48x48 pill coordinate system up to 180x180
        scale_x = self.width() / BUTTON_SIZE
        scale_y = self.height() / BUTTON_SIZE
        painter.scale(scale_x, scale_y)
        
        base_rect = QRectF(0, 0, BUTTON_SIZE, BUTTON_SIZE)
        
        fluid_path = QPainterPath()
        fluid_path.addRoundedRect(base_rect, BUTTON_RADIUS, BUTTON_RADIUS)
        
        water_mask_size = BUTTON_SIZE * 2.5
        center_x = base_rect.center().x()
        water_level_y = 12
        center_y = water_level_y - water_mask_size / 2
        
        mask_rect = QRectF(-water_mask_size/2, -water_mask_size/2, water_mask_size, water_mask_size)
        
        mask2_path = QPainterPath()
        mask2_path.addRoundedRect(mask_rect, water_mask_size * 0.46, water_mask_size * 0.46)
        t2 = QTransform()
        t2.translate(center_x, center_y - 5)
        t2.rotate(self.water_angle2)
        mask2_path = t2.map(mask2_path)
        
        mask1_path = QPainterPath()
        mask1_path.addRoundedRect(mask_rect, water_mask_size * 0.38, water_mask_size * 0.38)
        t1 = QTransform()
        t1.translate(center_x, center_y)
        t1.rotate(self.water_angle1)
        mask1_path = t1.map(mask1_path)
        
        back_wave_path = fluid_path.subtracted(mask2_path)
        front_wave_path = fluid_path.subtracted(mask1_path)
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(24, 24, 24))
        painter.drawPath(fluid_path)
        painter.setBrush(QColor(37, 66, 138))
        painter.drawPath(back_wave_path)
        painter.setBrush(QColor(40, 85, 205))
        painter.drawPath(front_wave_path)
        
        painter.setClipPath(front_wave_path)
        
        self.creature.active = True
        self.creature.draw(painter, base_rect)


class AquariumGallery(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        title = QLabel("Galeria de Criaturas Marítimas")
        title.setStyleSheet("color: white; font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        grid = QGridLayout(content)
        grid.setSpacing(40)
        grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        creatures = [
            ("🐠 Koi Orange\n(Comum)", CuteFish, FISH_PALETTES[0]),
            ("🐟 Neon Pink Fish\n(Comum)", CuteFish, FISH_PALETTES[2]),
            ("🐡 Betta Blue\n(Comum)", CuteFish, FISH_PALETTES[9]),
            ("🦈 Great White Shark\n(Incomum)", Shark, SHARK_PALETTES[0]),
            ("🦈 Shark Pair\n(Incomum)", SharkPair, SHARK_PALETTES[1]),
            ("🐬 Dolphin\n(Incomum)", Dolphin, None),
            ("🐬 Dolphin Pod\n(Incomum)", DolphinPod, None),
            ("🐙 Jellyfish (Pink)\n(Lendário)", Jellyfish, None),
            ("🦑 Jellyfish (Cyan)\n(Lendário)", Jellyfish, None),
            ("🦖 THE MEGALODON\n(Lendário)", Megalodon, None),
        ]
        
        col = 0
        row = 0
        for name, cls, pal in creatures:
            item_layout = QVBoxLayout()
            item_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            label = QLabel(name)
            label.setStyleSheet("color: rgba(255, 255, 255, 0.8); font-size: 14px; margin-top: 10px;")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            aq = AquariumWidget(cls, pal)
            item_layout.addWidget(aq, alignment=Qt.AlignmentFlag.AlignCenter)
            item_layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignCenter)
            
            w = QWidget()
            w.setLayout(item_layout)
            grid.addWidget(w, row, col)
            
            col += 1
            if col > 2:  # 3 columns
                col = 0
                row += 1
                
        scroll.setWidget(content)
        layout.addWidget(scroll)
