import io
import math
import struct
import threading
import wave

try:
    import winsound
except ImportError:
    winsound = None


def _build_wav(notes: list[tuple[float, float, float, str, float]]) -> bytes:
    """
    Gera um arquivo WAV mono em memória.
    Cada nota é uma tupla: (freq_inicial, freq_final, duracao_s, onda, volume)
    onda: 'sine' | 'square' | 'triangle'
    """
    sample_rate = 22050
    frames = bytearray()

    for f_start, f_end, dur, waveform, vol in notes:
        total_samples = int(sample_rate * dur)
        phase = 0.0
        for i in range(total_samples):
            t = i / total_samples
            freq = f_start + (f_end - f_start) * t
            phase += 2.0 * math.pi * freq / sample_rate

            if waveform == "square":
                sample = 1.0 if math.sin(phase) >= 0 else -1.0
            elif waveform == "triangle":
                sample = 2.0 / math.pi * math.asin(math.sin(phase))
            else:  # sine
                sample = math.sin(phase)

            # Envelope suave (fade-in rápido + fade-out para não dar estalo)
            env = 1.0
            if t < 0.06:
                env = t / 0.06
            elif t > 0.7:
                env = (1.0 - t) / 0.3

            val = int(max(-1.0, min(1.0, sample * env * vol)) * 32767)
            frames.extend(struct.pack("<h", val))

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))
    return buf.getvalue()


# Perfis sonoros por tema (mesmas chaves de themes.py)
_THEME_SOUNDS = {
    "byte": {
        "click": [(520, 180, 0.045, "triangle", 0.30)],
        "done": [
            (523.25, 523.25, 0.12, "sine", 0.25),
            (659.25, 659.25, 0.12, "sine", 0.25),
            (783.99, 783.99, 0.26, "sine", 0.28),
        ],
    },
    "office": {
        "click": [(900, 620, 0.025, "sine", 0.16)],
        "done": [
            (880.0, 880.0, 0.14, "sine", 0.18),
            (880.0, 880.0, 0.18, "sine", 0.18),
        ],
    },
    "retro": {
        "click": [(640, 640, 0.03, "square", 0.14)],
        "done": [
            (587.33, 587.33, 0.10, "square", 0.14),
            (440.00, 440.00, 0.10, "square", 0.14),
            (880.00, 880.00, 0.22, "square", 0.16),
        ],
    },
    "pixel": {
        "click": [
            (520, 780, 0.035, "square", 0.15),
        ],
        "done": [
            (987.77, 987.77, 0.07, "square", 0.16),
            (1318.51, 1318.51, 0.26, "square", 0.18),
        ],
    },
    "gamer": {
        "click": [(300, 920, 0.05, "triangle", 0.26)],
        "done": [
            (440, 880, 0.10, "triangle", 0.24),
            (660, 1320, 0.12, "triangle", 0.26),
            (880, 1760, 0.22, "sine", 0.28),
        ],
    },
}

# Cache pré-compilado em memória
_WAV_CACHE: dict[tuple[str, str], bytes] = {
    (theme, event): _build_wav(notes)
    for theme, events in _THEME_SOUNDS.items()
    for event, notes in events.items()
}


class SoundEngine:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    def play(self, theme_key: str, event: str = "click"):
        if not self.enabled or winsound is None:
            return
        data = _WAV_CACHE.get((theme_key, event)) or _WAV_CACHE.get(("byte", event))
        if not data:
            return

        # Dispara em thread daemon para nunca travar o loop de 60 FPS do cubo
        threading.Thread(
            target=lambda: winsound.PlaySound(data, winsound.SND_MEMORY),
            daemon=True,
        ).start()