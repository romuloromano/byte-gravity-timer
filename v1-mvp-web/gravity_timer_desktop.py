from pathlib import Path
import webview

class Api:
    def __init__(self):
        self._window = None

    def set_window(self, window):
        self._window = window

    def close(self):
        if self._window:
            self._window.destroy()

html_path = Path(__file__).resolve().parent / "temporizador-gravidade-byte.html"

if not html_path.exists():
    raise FileNotFoundError(f"Arquivo não encontrado: {html_path}")

api = Api()
window = webview.create_window(
    "Byte Gravity Timer",
    url=html_path.as_uri(),
    width=380,
    height=560,
    frameless=True,
    easy_drag=False,
    on_top=True,
    js_api=api,
)
api.set_window(window)

webview.start(debug=False)