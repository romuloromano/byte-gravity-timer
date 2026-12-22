import math
import sys
from PySide6.QtCore import Qt, QTimer, QPoint, QPointF, QRectF
from PySide6.QtGui import (
    QPainter,
    QPainterPath,
    QColor,
    QPen,
    QFont,
    QLinearGradient,
    QRadialGradient,
    QAction,
    QActionGroup,
)
from PySide6.QtWidgets import QApplication, QWidget, QMenu

# 6 faces do cubo: (minutos, rot_x_alvo, rot_y_alvo)
FACES = [
    (5, 0.0, 0.0),      # Frente
    (10, 0.0, -90.0),   # Direita
    (15, 0.0, -180.0),  # Trás
    (30, 0.0, 90.0),    # Esquerda
    (45, -90.0, 0.0),   # Topo
    (60, 90.0, 0.0),    # Base
]

CUBE_VERTS = [
    (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
    (-1, -1, 1),  (1, -1, 1),  (1, 1, 1),  (-1, 1, 1),
]

# Ordem anti-horária (CCW) vista de fora para back-face culling exato
CUBE_FACES = [
    [4, 5, 6, 7],  # Frente (5 min)
    [5, 1, 2, 6],  # Direita (10 min)
    [1, 0, 3, 2],  # Trás (15 min)
    [0, 4, 7, 3],  # Esquerda (30 min)
    [0, 1, 5, 4],  # Topo (45 min)
    [7, 6, 2, 3],  # Base (60 min)
]


def color_by_ratio(remaining_ratio: float) -> QColor:
    """Verde (100%) -> Amarelo -> Laranja -> Vermelho claro -> Vermelho escuro (0%)."""
    r = max(0.0, min(1.0, remaining_ratio))
    hue = r * 138.0 / 360.0
    sat = 0.82
    light = (0.32 + (r / 0.2) * 0.18) if r < 0.2 else 0.50
    return QColor.fromHslF(hue, sat, light)


def format_time(sec: int) -> str:
    sec = max(0, sec)
    m, s = divmod(sec, 60)
    return f"{m:02d}:{s:02d}"


def rounded_polygon_path(pts: list[QPointF], radius: float = 18.0) -> QPainterPath:
    """Transforma um quadrilátero projetado em um caminho com cantos arredondados."""
    path = QPainterPath()
    n = len(pts)
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]

        v1 = p_prev - p_curr
        v2 = p_next - p_curr
        len1 = math.hypot(v1.x(), v1.y())
        len2 = math.hypot(v2.x(), v2.y())
        if len1 == 0 or len2 == 0:
            continue

        r = min(radius, len1 * 0.28, len2 * 0.28)
        start = QPointF(p_curr.x() + v1.x() * r / len1, p_curr.y() + v1.y() * r / len1)
        end = QPointF(p_curr.x() + v2.x() * r / len2, p_curr.y() + v2.y() * r / len2)

        if i == 0:
            path.moveTo(start)
        else:
            path.lineTo(start)
        path.quadTo(p_curr, end)

    path.closeSubpath()
    return path


class GravityCubeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Byte Gravity Cube")
        self.setFixedSize(230, 230)
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowOpacity(0.95)

        # Estado do timer
        self.active_face_idx = 3  # 30 min
        self.mode = "down"        # "down" | "up"
        self.total_sec = FACES[self.active_face_idx][0] * 60
        self.remaining_sec = self.total_sec
        self.elapsed_sec = 0
        self.running = False
        self.finished = False
        self.auto_start = False

        # Física 3D
        self.rot_x = FACES[self.active_face_idx][1]
        self.rot_y = FACES[self.active_face_idx][2]
        self.target_x = self.rot_x
        self.target_y = self.rot_y
        self.vel_x = 0.0
        self.vel_y = 0.0

        # Controle de mouse
        self.dragging_mode = None
        self.drag_start_pos = QPoint()
        self.last_mouse_pos = QPoint()

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_physics)
        self.anim_timer.start(16)

        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self.on_tick)

    def reset_timer(self):
        self.running = False
        self.finished = False
        self.tick_timer.stop()
        self.total_sec = FACES[self.active_face_idx][0] * 60
        self.remaining_sec = self.total_sec
        self.elapsed_sec = 0
        self.update()

    def toggle_start_pause(self):
        if self.finished:
            self.reset_timer()
        if self.running:
            self.running = False
            self.tick_timer.stop()
        else:
            self.running = True
            self.tick_timer.start(1000)
        self.update()

    def on_tick(self):
        if self.mode == "down":
            self.remaining_sec -= 1
            if self.remaining_sec <= 0:
                self.remaining_sec = 0
                self.finished = True
                self.running = False
                self.tick_timer.stop()
                QApplication.beep()
        else:
            self.elapsed_sec += 1
            if self.elapsed_sec >= self.total_sec:
                self.elapsed_sec = self.total_sec
                self.finished = True
                self.running = False
                self.tick_timer.stop()
                QApplication.beep()
        self.update()

    def select_face(self, idx: int, trigger_auto: bool = False):
        self.active_face_idx = idx % len(FACES)
        _, self.target_x, self.target_y = FACES[self.active_face_idx]
        self.reset_timer()
        if trigger_auto and self.auto_start:
            self.toggle_start_pause()

    def snap_to_nearest(self):
        best_idx = 0
        best_dist = float("inf")
        ny = ((self.rot_y % 360.0) + 540.0) % 360.0 - 180.0
        nx = ((self.rot_x % 360.0) + 540.0) % 360.0 - 180.0
        for i, (_, fx, fy) in enumerate(FACES):
            dy = ((fy - ny + 540.0) % 360.0) - 180.0
            dx = ((fx - nx + 540.0) % 360.0) - 180.0
            dist = dx * dx + dy * dy
            if dist < best_dist:
                best_dist = dist
                best_idx = i
        self.select_face(best_idx, trigger_auto=True)

    def update_physics(self):
        if self.dragging_mode != "rotate":
            self.rot_x += (self.target_x - self.rot_x) * 0.14 + self.vel_x
            self.rot_y += (self.target_y - self.rot_y) * 0.14 + self.vel_y
            self.vel_x *= 0.85
            self.vel_y *= 0.85
        self.update()

    def project(self, v, scale: float, cx: float, cy: float):
        x, y, z = v
        rx = math.radians(self.rot_x)
        ry = math.radians(self.rot_y)

        cos_y, sin_y = math.cos(ry), math.sin(ry)
        x1 = x * cos_y + z * sin_y
        z1 = -x * sin_y + z * cos_y

        cos_x, sin_x = math.cos(rx), math.sin(rx)
        y2 = y * cos_x - z1 * sin_x
        z2 = y * sin_x + z1 * cos_x

        fov = 4.6
        factor = fov / (fov - z2)
        return (cx + x1 * scale * factor, cy + y2 * scale * factor, z2)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        cx, cy = self.width() / 2.0, self.height() / 2.0 - 16.0
        scale = 54.0

        if self.mode == "down":
            display_sec = self.remaining_sec
            ratio_left = (self.remaining_sec / self.total_sec) if self.total_sec else 0.0
            ring_ratio = ratio_left
        else:
            display_sec = self.elapsed_sec
            done_ratio = (self.elapsed_sec / self.total_sec) if self.total_sec else 0.0
            ratio_left = 1.0 - done_ratio
            ring_ratio = done_ratio

        accent = color_by_ratio(ratio_left)

        # Glow suave ao redor do cubo (igual ao shadow do MVP)
        glow_grad = QRadialGradient(cx, cy, 88)
        g_color = QColor(accent)
        g_color.setAlpha(75)
        glow_grad.setColorAt(0.0, g_color)
        glow_grad.setColorAt(0.65, QColor(accent.red(), accent.green(), accent.blue(), 18))
        glow_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(glow_grad)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(cx - 90, cy - 90, 180, 180))

        proj_verts = [self.project(v, scale, cx, cy) for v in CUBE_VERTS]

        # Back-face culling usando produto vetorial 2D (esconde faces traseiras)
        visible_faces = []
        for idx, v_indices in enumerate(CUBE_FACES):
            p0 = proj_verts[v_indices[0]]
            p1 = proj_verts[v_indices[1]]
            p2 = proj_verts[v_indices[2]]
            cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
            if cross > 0:  # Virada para a câmera
                avg_z = sum(proj_verts[i][2] for i in v_indices) / 4.0
                visible_faces.append((avg_z, idx, v_indices))

        visible_faces.sort(key=lambda item: item[0])

        for avg_z, idx, v_indices in visible_faces:
            pts = [QPointF(proj_verts[i][0], proj_verts[i][1]) for i in v_indices]
            face_path = rounded_polygon_path(pts, radius=20.0)

            # Gradiente fosco escuro estilo Byte/MVP
            grad = QLinearGradient(pts[0], pts[2])
            grad.setColorAt(0.0, QColor("#182030"))
            grad.setColorAt(1.0, QColor("#0d121a"))
            painter.setBrush(grad)

            # Glow nas bordas (3 camadas suaves)
            is_active = idx == self.active_face_idx
            for w, a in [(7.0, 26), (4.0, 58), (2.0, 235 if is_active else 130)]:
                pen_color = QColor(accent)
                pen_color.setAlpha(a)
                painter.setPen(QPen(pen_color, w))
                painter.drawPath(face_path)

            # Calcula o centro e o tamanho aproximado da face
            fcx = sum(p.x() for p in pts) / 4.0
            fcy = sum(p.y() for p in pts) / 4.0
            face_w = math.hypot(pts[1].x() - pts[0].x(), pts[1].y() - pts[0].y())
            face_h = math.hypot(pts[2].x() - pts[1].x(), pts[2].y() - pts[1].y())

            # Anel de progresso DENTRO da face ativa (igual ao MVP)
            if is_active and min(face_w, face_h) > 60:
                ring_size = min(face_w, face_h) * 0.72
                ring_rect = QRectF(fcx - ring_size / 2, fcy - ring_size / 2, ring_size, ring_size)

                painter.setBrush(Qt.NoBrush)
                painter.setPen(QPen(QColor(255, 255, 255, 28), 5.0))
                painter.drawEllipse(ring_rect)

                ring_pen = QPen(accent, 5.0)
                ring_pen.setCapStyle(Qt.RoundCap)
                painter.setPen(ring_pen)
                painter.drawArc(ring_rect, 90 * 16, int(-ring_ratio * 360 * 16))

            # Número e "MIN" centralizados dentro da face
            font_sz = max(10, int(min(face_w, face_h) * 0.24))
            painter.setPen(accent if is_active else QColor(200, 210, 225, 190))
            painter.setFont(QFont("Segoe UI", font_sz, QFont.Bold))
            painter.drawText(QRectF(fcx - 40, fcy - font_sz - 2, 80, font_sz * 1.4), Qt.AlignCenter, str(FACES[idx][0]))

            painter.setPen(QColor(150, 160, 175, 190))
            painter.setFont(QFont("Segoe UI", max(6, int(font_sz * 0.34)), QFont.Bold))
            painter.drawText(QRectF(fcx - 40, fcy + int(font_sz * 0.35), 80, 16), Qt.AlignCenter, "MIN")

        # Pílula de tempo digital discreta abaixo do cubo
        pill_rect = QRectF(cx - 48, cy + 88, 96, 28)
        painter.setBrush(QColor(12, 16, 24, 220))
        painter.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), 190), 1.4))
        painter.drawRoundedRect(pill_rect, 14, 14)

        painter.setPen(accent)
        painter.setFont(QFont("Consolas", 13, QFont.Bold))
        painter.drawText(pill_rect, Qt.AlignCenter, format_time(display_sec))

    # ---------- Interação ----------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if event.modifiers() & Qt.ShiftModifier:
                self.dragging_mode = "rotate"
            else:
                self.dragging_mode = "move"
                self.drag_start_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.last_mouse_pos = event.globalPosition().toPoint()
        elif event.button() == Qt.MiddleButton:
            self.dragging_mode = "rotate"
            self.last_mouse_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        curr = event.globalPosition().toPoint()
        if self.dragging_mode == "move":
            self.move(curr - self.drag_start_pos)
        elif self.dragging_mode == "rotate":
            dx = curr.x() - self.last_mouse_pos.x()
            dy = curr.y() - self.last_mouse_pos.y()
            self.rot_y += dx * 0.8
            self.rot_x -= dy * 0.8
            self.vel_y = dx * 0.2
            self.vel_x = -dy * 0.2
            self.last_mouse_pos = curr

    def mouseReleaseEvent(self, event):
        if self.dragging_mode == "rotate":
            self.snap_to_nearest()
        self.dragging_mode = None

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_start_pause()

    def wheelEvent(self, event):
        delta = 1 if event.angleDelta().y() < 0 else -1
        self.select_face(self.active_face_idx + delta, trigger_auto=True)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #141923;
                color: #e6edf3;
                border: 1px solid #2b3444;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #243044;
            }
        """)

        start_act = menu.addAction("⏸ Pausar" if self.running else "▶ Iniciar")
        start_act.triggered.connect(self.toggle_start_pause)

        reset_act = menu.addAction("↻ Zerar")
        reset_act.triggered.connect(self.reset_timer)

        menu.addSeparator()

        mode_group = QActionGroup(self)
        down_act = QAction("↓ Regressivo", self, checkable=True)
        down_act.setChecked(self.mode == "down")
        down_act.triggered.connect(lambda: self._set_mode("down"))
        up_act = QAction("↑ Progressivo", self, checkable=True)
        up_act.setChecked(self.mode == "up")
        up_act.triggered.connect(lambda: self._set_mode("up"))
        mode_group.addAction(down_act)
        mode_group.addAction(up_act)
        menu.addAction(down_act)
        menu.addAction(up_act)

        auto_act = QAction("⚡ Auto-iniciar ao girar", self, checkable=True)
        auto_act.setChecked(self.auto_start)
        auto_act.triggered.connect(lambda checked: setattr(self, "auto_start", checked))
        menu.addAction(auto_act)

        menu.addSeparator()

        op_menu = menu.addMenu("Opacidade")
        for label, val in [("100%", 1.0), ("85%", 0.85), ("70%", 0.70), ("50%", 0.50), ("35%", 0.35)]:
            act = op_menu.addAction(label)
            act.triggered.connect(lambda _, v=val: self.setWindowOpacity(v))

        menu.addSeparator()
        quit_act = menu.addAction("× Fechar")
        quit_act.triggered.connect(QApplication.quit)

        menu.exec(event.globalPos())

    def _set_mode(self, mode: str):
        self.mode = mode
        self.reset_timer()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = GravityCubeWidget()
    w.show()
    sys.exit(app.exec())