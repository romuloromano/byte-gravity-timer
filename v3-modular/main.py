import sys
from PySide6.QtWidgets import QApplication
from widget import GravityCubeWidget

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = GravityCubeWidget()
    w.show()
    sys.exit(app.exec())