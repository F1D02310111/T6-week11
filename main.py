"""
Nama: Fairuza Luthfiana
NIM: F1D02310111
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Post Manager")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PostManager")

    app.setStyle("Fusion")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
