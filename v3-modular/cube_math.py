import math
from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainterPath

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

CUBE_FACES = [
    [4, 5, 6, 7],  # Frente (5 min)
    [5, 1, 2, 6],  # Direita (10 min)
    [1, 0, 3, 2],  # Trás (15 min)
    [0, 4, 7, 3],  # Esquerda (30 min)
    [0, 1, 5, 4],  # Topo (45 min)
    [7, 6, 2, 3],  # Base (60 min)
]


def project_vertex(v, rot_x: float, rot_y: float, scale: float, cx: float, cy: float, fov: float = 4.6):
    x, y, z = v
    rx = math.radians(rot_x)
    ry = math.radians(rot_y)

    cos_y, sin_y = math.cos(ry), math.sin(ry)
    x1 = x * cos_y + z * sin_y
    z1 = -x * sin_y + z * cos_y

    cos_x, sin_x = math.cos(rx), math.sin(rx)
    y2 = y * cos_x - z1 * sin_x
    z2 = y * sin_x + z1 * cos_x

    factor = fov / (fov - z2)
    return (cx + x1 * scale * factor, cy + y2 * scale * factor, z2)


def get_visible_faces(proj_verts):
    """Retorna apenas as faces voltadas para a câmera, ordenadas do fundo para a frente."""
    visible = []
    for idx, v_indices in enumerate(CUBE_FACES):
        p0 = proj_verts[v_indices[0]]
        p1 = proj_verts[v_indices[1]]
        p2 = proj_verts[v_indices[2]]
        cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        if cross > 0:
            avg_z = sum(proj_verts[i][2] for i in v_indices) / 4.0
            visible.append((avg_z, idx, v_indices))
    visible.sort(key=lambda item: item[0])
    return visible


def find_nearest_face(rot_x: float, rot_y: float) -> int:
    best_idx = 0
    best_dist = float("inf")
    ny = ((rot_y % 360.0) + 540.0) % 360.0 - 180.0
    nx = ((rot_x % 360.0) + 540.0) % 360.0 - 180.0
    for i, (_, fx, fy) in enumerate(FACES):
        dy = ((fy - ny + 540.0) % 360.0) - 180.0
        dx = ((fx - nx + 540.0) % 360.0) - 180.0
        dist = dx * dx + dy * dy
        if dist < best_dist:
            best_dist = dist
            best_idx = i
    return best_idx


def polygon_path(pts: list[QPointF], radius: float) -> QPainterPath:
    path = QPainterPath()
    n = len(pts)
    if radius <= 0.5:
        path.moveTo(pts[0])
        for p in pts[1:]:
            path.lineTo(p)
        path.closeSubpath()
        return path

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