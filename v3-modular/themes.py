from dataclasses import dataclass
from PySide6.QtGui import QColor


@dataclass(frozen=True)
class Theme:
    name: str
    bg_top: str
    bg_bottom: str
    font_family: str
    mono_font: str
    corner_radius: float
    glow_layers: tuple  # ((espessura, alpha), ...)
    ring_width: float
    ring_track_alpha: int
    ambient_glow_alpha: int
    use_fluid_color: bool = True
    fixed_accent: str = "#22c55e"


THEMES: dict[str, Theme] = {
    "byte": Theme(
        name="Byte (Padrão)",
        bg_top="#182030",
        bg_bottom="#0d121a",
        font_family="Segoe UI",
        mono_font="Consolas",
        corner_radius=20.0,
        glow_layers=((7.0, 26), (4.0, 58), (2.0, 235)),
        ring_width=5.0,
        ring_track_alpha=28,
        ambient_glow_alpha=75,
        use_fluid_color=True,
    ),
    "office": Theme(
        name="Escritório",
        bg_top="#252930",
        bg_bottom="#1e2127",
        font_family="Segoe UI",
        mono_font="Segoe UI",
        corner_radius=14.0,
        glow_layers=((1.5, 190),),
        ring_width=3.5,
        ring_track_alpha=35,
        ambient_glow_alpha=0,
        use_fluid_color=False,
        fixed_accent="#e5e7eb",
    ),
    "retro": Theme(
        name="Retrô (Win 1.0)",
        bg_top="#030a05",
        bg_bottom="#000000",
        font_family="Consolas",
        mono_font="Consolas",
        corner_radius=2.0,
        glow_layers=((6.0, 28), (2.2, 235)),
        ring_width=3.5,
        ring_track_alpha=30,
        ambient_glow_alpha=65,
        use_fluid_color=False,
        fixed_accent="#4dff88",
    ),
    "pixel": Theme(
        name="Pixel (8-bit)",
        bg_top="#1b1429",
        bg_bottom="#120d1c",
        font_family="Courier New",
        mono_font="Courier New",
        corner_radius=0.0,
        glow_layers=((3.5, 240),),
        ring_width=6.0,
        ring_track_alpha=45,
        ambient_glow_alpha=40,
        use_fluid_color=True,
    ),
    "gamer": Theme(
        name="Gamer (Neon)",
        bg_top="#0b0f1c",
        bg_bottom="#05070e",
        font_family="Segoe UI",
        mono_font="Consolas",
        corner_radius=18.0,
        glow_layers=((10.0, 28), (6.0, 62), (3.0, 120), (1.8, 255)),
        ring_width=5.5,
        ring_track_alpha=35,
        ambient_glow_alpha=110,
        use_fluid_color=True,
    ),
}


def resolve_accent(theme: Theme, remaining_ratio: float) -> QColor:
    """Retorna a cor de destaque do tema (fluida verde->vermelho ou fixa)."""
    if not theme.use_fluid_color:
        return QColor(theme.fixed_accent)

    r = max(0.0, min(1.0, remaining_ratio))
    hue = r * 138.0 / 360.0  # 138° (verde) até 0° (vermelho)
    sat = 0.85
    light = (0.32 + (r / 0.2) * 0.18) if r < 0.2 else 0.50
    return QColor.fromHslF(hue, sat, light)