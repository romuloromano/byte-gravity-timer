from cube_math import FACES


def format_mmss(sec: int) -> str:
    sec = max(0, sec)
    m, s = divmod(sec, 60)
    return f"{m:02d}:{s:02d}"


class TimerCore:
    def __init__(self, initial_face_idx: int = 3):
        self.active_face_idx = initial_face_idx  # 30 min
        self.mode = "down"  # "down" (regressivo) | "up" (progressivo)
        self.total_sec = FACES[self.active_face_idx][0] * 60
        self.remaining_sec = self.total_sec
        self.elapsed_sec = 0
        self.running = False
        self.finished = False

    @property
    def active_minutes(self) -> int:
        return FACES[self.active_face_idx][0]

    def set_face(self, idx: int):
        self.active_face_idx = idx % len(FACES)
        self.reset()

    def set_mode(self, mode: str):
        self.mode = mode
        self.reset()

    def reset(self):
        self.running = False
        self.finished = False
        self.total_sec = self.active_minutes * 60
        self.remaining_sec = self.total_sec
        self.elapsed_sec = 0

    def tick(self) -> bool:
        """Avança 1 segundo. Retorna True se o timer concluiu agora."""
        if not self.running:
            return False

        if self.mode == "down":
            self.remaining_sec -= 1
            if self.remaining_sec <= 0:
                self.remaining_sec = 0
                self.finished = True
                self.running = False
                return True
        else:
            self.elapsed_sec += 1
            if self.elapsed_sec >= self.total_sec:
                self.elapsed_sec = self.total_sec
                self.finished = True
                self.running = False
                return True
        return False

    def display_state(self):
        """Retorna (segundos_exibidos, ratio_restante_cor, ratio_anel)."""
        if self.mode == "down":
            ratio_left = (self.remaining_sec / self.total_sec) if self.total_sec else 0.0
            return self.remaining_sec, ratio_left, ratio_left

        done_ratio = (self.elapsed_sec / self.total_sec) if self.total_sec else 0.0
        return self.elapsed_sec, 1.0 - done_ratio, done_ratio