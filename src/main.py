import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from PySide6.QtWidgets import QApplication
from ui import ManuscriptApp


def main() -> int:
    app = QApplication(sys.argv)
    window = ManuscriptApp()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
