import math
import random
from PyQt5.QtCore import Qt, QTimer, QPointF, pyqtSignal
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont, QRadialGradient
from PyQt5.QtWidgets import QWidget, QDesktopWidget

class Particle3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.base_size = random.uniform(2.5, 5.0)
        self.color_choice = random.choice([QColor(0, 255, 255, 230), QColor(255, 150, 0, 220), QColor(0, 180, 255, 200)])

class DottedParticleSplash(QWidget):
    """
    Futuristic 3D Dotted Particle / Neural Wave Splash Screen for Avexia AirTouch AI.
    Appears transparently on screen during Startup or App Launch, animates a rotating 3D neural sphere,
    and fades away after indicating that the background AI engine is active.
    """
    finished = pyqtSignal()

    def __init__(self, duration_ms=3500, parent=None):
        super().__init__(parent)
        self.duration_ms = duration_ms
        self.elapsed_ms = 0
        self.opacity_val = 1.0
        
        # Frameless, transparent, always on top
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.SubWindow)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        
        # Size and center on screen
        self.width_px = 520
        self.height_px = 340
        self.resize(self.width_px, self.height_px)
        self._center_on_screen()

        # Generate 3D Dotted Neural Sphere Particles
        self.particles = []
        num_particles = 140
        radius = 110.0
        for _ in range(num_particles):
            # Uniform distribution on sphere surface + wave
            theta = random.uniform(0, 2 * math.pi)
            phi = random.uniform(0, math.pi)
            r = radius * random.uniform(0.7, 1.05)
            x = r * math.sin(phi) * math.cos(theta)
            y = r * math.sin(phi) * math.sin(theta)
            z = r * math.cos(phi)
            self.particles.append(Particle3D(x, y, z))

        self.angle_y = 0.0
        self.angle_x = 0.3

        # Animation timer (~60 FPS)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate_frame)
        self.timer.start(16)

    def _center_on_screen(self):
        screen = QDesktopWidget().screenGeometry()
        x = (screen.width() - self.width_px) // 2
        y = (screen.height() - self.height_px) // 2
        self.move(x, y)

    def _animate_frame(self):
        self.elapsed_ms += 16
        self.angle_y += 0.025
        self.angle_x = 0.3 * math.sin(self.elapsed_ms * 0.001)

        # Handle smooth fade out during last 800ms
        fade_duration = 800
        if self.elapsed_ms > (self.duration_ms - fade_duration):
            remaining = self.duration_ms - self.elapsed_ms
            self.opacity_val = max(0.0, remaining / float(fade_duration))
        
        if self.elapsed_ms >= self.duration_ms:
            self.timer.stop()
            self.finished.emit()
            self.close()
            return
            
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setOpacity(self.opacity_val)

        # 1. Draw Sleek Glassmorphic Background Panel
        bg_rect = self.rect().adjusted(10, 10, -10, -10)
        grad = QRadialGradient(bg_rect.center(), 250)
        grad.setColorAt(0, QColor(10, 20, 35, 230))
        grad.setColorAt(1, QColor(5, 10, 18, 200))
        painter.setBrush(QBrush(grad))
        painter.setPen(QPen(QColor(0, 255, 255, 120), 1.5))
        painter.drawRoundedRect(bg_rect, 20, 20)

        # 2. Project & Render 3D Dotted Particles
        center_x = self.width_px / 2.0
        center_y = self.height_px / 2.0 - 20
        fov = 300.0

        projected = []
        cos_y, sin_y = math.cos(self.angle_y), math.sin(self.angle_y)
        cos_x, sin_x = math.cos(self.angle_x), math.sin(self.angle_x)

        for p in self.particles:
            # Rotate Y
            rx = p.x * cos_y - p.z * sin_y
            rz = p.x * sin_y + p.z * cos_y
            # Rotate X
            ry = p.y * cos_x - rz * sin_x
            rz2 = p.y * sin_x + rz * cos_x

            scale = fov / (fov + rz2 + 200.0)
            px = center_x + rx * scale
            py = center_y + ry * scale
            projected.append((px, py, rz2, p.base_size * scale, p.color_choice))

        # Sort by depth (Z) painter's algorithm
        projected.sort(key=lambda item: item[2], reverse=True)

        # Draw Neural Connection Lines between nearby particles in 2D projection
        painter.setPen(QPen(QColor(0, 255, 255, 35), 1))
        for i in range(len(projected)):
            px1, py1, z1, _, _ = projected[i]
            for j in range(i + 1, min(i + 6, len(projected))):
                px2, py2, z2, _, _ = projected[j]
                dist = math.hypot(px2 - px1, py2 - py1)
                if dist < 42:
                    painter.drawLine(QPointF(px1, py1), QPointF(px2, py2))

        # Draw Dotted Particle Nodes with Outer Glow
        for px, py, rz, size, col in projected:
            # Outer glow
            glow_col = QColor(col)
            glow_col.setAlpha(int(glow_col.alpha() * 0.35))
            painter.setBrush(QBrush(glow_col))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(px, py), size * 1.8, size * 1.8)
            
            # Inner bright dot
            painter.setBrush(QBrush(col))
            painter.drawEllipse(QPointF(px, py), size, size)

        # 3. Draw Futuristic Branding & Text
        painter.setPen(QColor(0, 255, 255, 240))
        font = QFont("Segoe UI", 13, QFont.Bold)
        painter.setFont(font)
        painter.drawText(self.rect().adjusted(0, 0, 0, -35), Qt.AlignBottom | Qt.AlignHCenter,
                         "AVEXIA AIRTOUCH AI")
        
        sub_font = QFont("Segoe UI", 9)
        painter.setFont(sub_font)
        painter.setPen(QColor(180, 220, 255, 200))
        painter.drawText(self.rect().adjusted(0, 0, 0, -15), Qt.AlignBottom | Qt.AlignHCenter,
                         "NEURAL VISION BACKGROUND ENGINE ACTIVE")
