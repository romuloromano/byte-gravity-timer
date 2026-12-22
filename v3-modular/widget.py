import math
from sound import SoundEngine
from PySide6.QtCore import Qt, QTimer, QPoint, QPointF, QRectF
from PySide6.QtGui import (
    QPainter,
    QColor,
    QPen,
    QFont,
    QLinearGradient,
    QRadialGradient,
    QAction,
    QActionGroup,
)
from PySide6.QtWidgets import QApplication, QWidget, QMenu

from cube_math import (
    FACES,
    CUBE_VERTS,
    project_vertex,
    get_visible_faces,
    find_nearest_face,
    polygon_path,
)
from themes import THEMES, resolve_accent
from timer_core import TimerCore, format_mmss
from sound import SoundEngine

class GravityCubeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Byte Gravity Cube v3")
        self.setFixedSize(210, 210)
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowOpacity(0.95)

        self.core = TimerCore(initial_face_idx=3)
        self.theme_key = "byte"
        self.auto_start = False
        self.sound = SoundEngine(enabled=True)
        
        # Física 3D
        _, self.rot_x, self.rot_y = FACES[self.core.active_face_idx]
        self.target_x, self.target_y = self.rot_x, self.rot_y
        self.vel_x, self.vel_y = 0.0, 0.0

        # Interação
        self.dragging_mode = None
        self.drag_start_pos = QPoint()
        self.last_mouse_pos = QPoint()

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._update_physics)
        self.anim_timer.start(16)

        self.tick_timer = QTimer(self)
        self.tick_timer.timeout.connect(self._on_tick)

    def _toggle_start_pause(self):
        if self.core.finished:
            self.core.reset()
        if self.core.running:
            self.core.running = False
            self.tick_timer.stop()
        else:
            self.core.running = True
            self.tick_timer.start(1000)
        self.update()

    def _reset(self):
        self.core.reset()
        self.tick_timer.stop()
        self.update()

    def _on_tick(self):
        if self.core.tick():
            self.tick_timer.stop()
            self.sound.play(self.theme_key, "done")
        self.update()

    def _select_face(self, idx: int, trigger_auto: bool = False):
        old_idx = self.core.active_face_idx
        self.core.set_face(idx)
        if self.core.active_face_idx != old_idx:
            self.sound.play(self.theme_key, "click")
        self.tick_timer.stop()
        _, self.target_x, self.target_y = FACES[self.core.active_face_idx]
        if trigger_auto and self.auto_start:
            self._toggle_start_pause()
        self.update()

    def _update_physics(self):
        if self.dragging_mode != "rotate":
            self.rot_x += (self.target_x - self.rot_x) * 0.14 + self.vel_x
            self.rot_y += (self.target_y - self.rot_y) * 0.14 + self.vel_y
            self.vel_x *= 0.85
            self.vel_y *= 0.85
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        theme = THEMES[self.theme_key]
        display_sec, ratio_left, ring_ratio = self.core.display_state()
        accent = resolve_accent(theme, ratio_left)

        cx, cy = self.width() / 2.0, self.height() / 2.0
        scale = 58.0

        # Glow ambiente suave atrás do cubo
        if theme.ambient_glow_alpha > 0:
            glow_grad = QRadialGradient(cx, cy, 94)
            g_color = QColor(accent)
            g_color.setAlpha(theme.ambient_glow_alpha)
            glow_grad.setColorAt(0.0, g_color)
            glow_grad.setColorAt(0.65, QColor(accent.red(), accent.green(), accent.blue(), 18))
            glow_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.setBrush(glow_grad)
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QRectF(cx - 96, cy - 96, 192, 192))

        proj_verts = [
            project_vertex(v, self.rot_x, self.rot_y, scale, cx, cy)
            for v in CUBE_VERTS
        ]
        visible_faces = get_visible_faces(proj_verts)

        for _, idx, v_indices in visible_faces:
            pts = [QPointF(proj_verts[i][0], proj_verts[i][1]) for i in v_indices]
            face_path = polygon_path(pts, theme.corner_radius)

            # Fundo da face
            grad = QLinearGradient(pts[0], pts[2])
            grad.setColorAt(0.0, QColor(theme.bg_top))
            grad.setColorAt(1.0, QColor(theme.bg_bottom))
            painter.setBrush(grad)

            # Camadas de borda/glow conforme o tema
            is_active = idx == self.core.active_face_idx
            for w, a in theme.glow_layers:
                pen_color = QColor(accent)
                pen_color.setAlpha(a if is_active else int(a * 0.55))
                painter.setPen(QPen(pen_color, w))
                painter.drawPath(face_path)

            # Centro e tamanho da face projetada
            fcx = sum(p.x() for p in pts) / 4.0
            fcy = sum(p.y() for p in pts) / 4.0
            face_w = math.hypot(pts[1].x() - pts[0].x(), pts[1].y() - pts[0].y())
            face_h = math.hypot(pts[2].x() - pts[1].x(), pts[2].y() - pts[1].y())
            min_dim = min(face_w, face_h)

            # Anel de progresso interno
            if is_active and min_dim > 60:
                ring_size = min_dim * 0.74
                ring_rect = QRectF(fcx - ring_size / 2, fcy - ring_size / 2, ring_size, ring_size)

                painter.setBrush(Qt.NoBrush)
                painter.setPen(QPen(QColor(255, 255, 255, theme.ring_track_alpha), theme.ring_width))
                painter.drawEllipse(ring_rect)

                ring_pen = QPen(accent, theme.ring_width)
                ring_pen.setCapStyle(Qt.FlatCap if theme.corner_radius == 0 else Qt.RoundCap)
                painter.setPen(ring_pen)
                painter.drawArc(ring_rect, 90 * 16, int(-ring_ratio * 360 * 16))

            # Opção A: quando rodando ou pausado no meio, mostra MM:SS direto na face
            in_progress = self.core.running or (
                (self.core.mode == "down" and self.core.remaining_sec < self.core.total_sec)
                or (self.core.mode == "up" and self.core.elapsed_sec > 0)
            )

            if is_active and in_progress:
                font_sz = max(10, int(min_dim * 0.175))
                painter.setPen(accent)
                painter.setFont(QFont(theme.mono_font, font_sz, QFont.Bold))
                painter.drawText(
                    QRectF(fcx - 52, fcy - font_sz * 0.85, 104, font_sz * 1.7),
                    Qt.AlignCenter,
                    format_mmss(display_sec),
                )
            else:
                font_sz = max(10, int(min_dim * 0.25))
                painter.setPen(accent if is_active else QColor(200, 210, 225, 190))
                painter.setFont(QFont(theme.font_family, font_sz, QFont.Bold))
                painter.drawText(
                    QRectF(fcx - 42, fcy - font_sz - 2, 84, font_sz * 1.4),
                    Qt.AlignCenter,
                    str(FACES[idx][0]),
                )

                painter.setPen(QColor(160, 170, 185, 195))
                painter.setFont(QFont(theme.font_family, max(6, int(font_sz * 0.34)), QFont.Bold))
                painter.drawText(
                    QRectF(fcx - 42, fcy + int(font_sz * 0.38), 84, 16),
                    Qt.AlignCenter,
                    "MIN",
                )

    # ---------- Eventos de mouse ----------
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
            nearest = find_nearest_face(self.rot_x, self.rot_y)
            self._select_face(nearest, trigger_auto=True)
        self.dragging_mode = None

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._toggle_start_pause()

    def wheelEvent(self, event):
        delta = 1 if event.angleDelta().y() < 0 else -1
        self._select_face(self.core.active_face_idx + delta, trigger_auto=True)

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

        start_act = menu.addAction("⏸ Pausar" if self.core.running else "▶ Iniciar")
        start_act.triggered.connect(self._toggle_start_pause)

        reset_act = menu.addAction("↻ Zerar")
        reset_act.triggered.connect(self._reset)
        
        time_menu = menu.addMenu("Tempo")
        time_group = QActionGroup(self)
        for idx, (minutes, _, _) in enumerate(FACES):
            act = QAction(f"{minutes} min", self, checkable=True)
            act.setChecked(self.core.active_face_idx == idx)
            act.triggered.connect(lambda _, i=idx: self._select_face(i, trigger_auto=True))
            time_group.addAction(act)
            time_menu.addAction(act)

        menu.addSeparator()

        mode_group = QActionGroup(self)
        for label, mode_val in [("↓ Regressivo", "down"), ("↑ Progressivo", "up")]:
            act = QAction(label, self, checkable=True)
            act.setChecked(self.core.mode == mode_val)
            act.triggered.connect(lambda _, m=mode_val: (self.core.set_mode(m), self.tick_timer.stop(), self.update()))
            mode_group.addAction(act)
            menu.addAction(act)

        auto_act = QAction("⚡ Auto-iniciar ao girar", self, checkable=True)
        auto_act.setChecked(self.auto_start)
        auto_act.triggered.connect(lambda checked: setattr(self, "auto_start", checked))
        menu.addAction(auto_act)

        menu.addSeparator()
        
        sound_act = QAction("🔊 Som ligado", self, checkable=True)
        sound_act.setChecked(self.sound.enabled)
        sound_act.triggered.connect(lambda checked: setattr(self.sound, "enabled", checked))
        menu.addAction(sound_act)

        theme_menu = menu.addMenu("Tema")
        theme_group = QActionGroup(self)
        for key, t in THEMES.items():
            act = QAction(t.name, self, checkable=True)
            act.setChecked(self.theme_key == key)
            act.triggered.connect(lambda _, k=key: (setattr(self, "theme_key", k), self.update()))
            theme_group.addAction(act)
            theme_menu.addAction(act)

        op_menu = menu.addMenu("Opacidade")
        for label, val in [("100%", 1.0), ("85%", 0.85), ("70%", 0.70), ("50%", 0.50), ("35%", 0.35)]:
            act = op_menu.addAction(label)
            act.triggered.connect(lambda _, v=val: self.setWindowOpacity(v))

        menu.addSeparator()
        quit_act = menu.addAction("× Fechar")
        quit_act.triggered.connect(QApplication.quit)

        menu.exec(event.globalPos())