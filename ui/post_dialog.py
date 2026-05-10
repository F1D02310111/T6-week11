"""
Nama: Fairuza Luthfiana
NIM: F1D02310111
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QComboBox, QPushButton,
    QLabel, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from models.post import Post


class PostDialog(QDialog):
    def __init__(self, parent=None, post: Post = None):
        super().__init__(parent)
        self.post = post
        self.is_edit = post is not None
        self._init_ui()
        if self.is_edit:
            self._populate_fields()

    def _init_ui(self):
        self.setWindowTitle("Edit Post" if self.is_edit else "Tambah Post Baru")
        self.setMinimumWidth(500)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header = QLabel("Edit Post" if self.is_edit else "Tambah Post Baru")
        header.setFont(QFont("Arial", 14, QFont.Bold))
        header.setStyleSheet("color: #1a1a2e; margin-bottom: 8px;")
        layout.addWidget(header)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #e0e0e0;")
        layout.addWidget(line)

        # Form
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        style_input = """
            QLineEdit, QTextEdit, QComboBox {
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                padding: 8px 10px;
                font-size: 13px;
                background: #fafafa;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 1.5px solid #4361ee;
                background: white;
            }
        """
        self.setStyleSheet(self.styleSheet() + style_input)

        label_style = "font-size: 13px; font-weight: 600; color: #333;"

        # Title
        lbl_title = QLabel("Judul *")
        lbl_title.setStyleSheet(label_style)
        self.input_title = QLineEdit()
        self.input_title.setPlaceholderText("Masukkan judul post...")
        form.addRow(lbl_title, self.input_title)

        # Author
        lbl_author = QLabel("Penulis *")
        lbl_author.setStyleSheet(label_style)
        self.input_author = QLineEdit()
        self.input_author.setPlaceholderText("Nama penulis...")
        form.addRow(lbl_author, self.input_author)

        # Slug
        lbl_slug = QLabel("Slug *")
        lbl_slug.setStyleSheet(label_style)
        self.input_slug = QLineEdit()
        self.input_slug.setPlaceholderText("url-friendly-slug (harus unik)...")
        form.addRow(lbl_slug, self.input_slug)

        # Status
        lbl_status = QLabel("Status *")
        lbl_status.setStyleSheet(label_style)
        self.combo_status = QComboBox()
        self.combo_status.addItems(["published", "draft"])
        self.combo_status.setFixedHeight(36)
        form.addRow(lbl_status, self.combo_status)

        # Body
        lbl_body = QLabel("Konten *")
        lbl_body.setStyleSheet(label_style)
        self.input_body = QTextEdit()
        self.input_body.setPlaceholderText("Isi konten post...")
        self.input_body.setMinimumHeight(120)
        form.addRow(lbl_body, self.input_body)

        layout.addLayout(form)

        # Error label
        self.lbl_error = QLabel("")
        self.lbl_error.setStyleSheet("color: #e63946; font-size: 12px; padding: 4px;")
        self.lbl_error.setWordWrap(True)
        self.lbl_error.hide()
        layout.addWidget(self.lbl_error)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_cancel = QPushButton("Batal")
        self.btn_cancel.setFixedHeight(36)
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                border: 1px solid #aaa;
                border-radius: 6px;
                padding: 0 20px;
                font-size: 13px;
                color: #555;
                background: white;
            }
            QPushButton:hover { background: #f0f0f0; }
        """)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Simpan")
        self.btn_save.setFixedHeight(36)
        self.btn_save.setDefault(True)
        self.btn_save.setStyleSheet("""
            QPushButton {
                border: none;
                border-radius: 6px;
                padding: 0 24px;
                font-size: 13px;
                font-weight: 600;
                color: white;
                background: #4361ee;
            }
            QPushButton:hover { background: #3a56d4; }
            QPushButton:pressed { background: #2f45a8; }
        """)
        self.btn_save.clicked.connect(self._on_save)

        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

    def _populate_fields(self):
        self.input_title.setText(self.post.title)
        self.input_author.setText(self.post.author)
        self.input_slug.setText(self.post.slug)
        self.input_body.setPlainText(self.post.body)
        idx = self.combo_status.findText(self.post.status)
        if idx >= 0:
            self.combo_status.setCurrentIndex(idx)

    def _on_save(self):
        title = self.input_title.text().strip()
        author = self.input_author.text().strip()
        slug = self.input_slug.text().strip()
        body = self.input_body.toPlainText().strip()

        if not title:
            self._show_error("Judul wajib diisi.")
            return
        if not author:
            self._show_error("Nama penulis wajib diisi.")
            return
        if not slug:
            self._show_error("Slug wajib diisi.")
            return
        if " " in slug:
            self._show_error("Slug tidak boleh mengandung spasi. Gunakan tanda hubung (-) sebagai pengganti.")
            return
        if not body:
            self._show_error("Konten post wajib diisi.")
            return

        self.lbl_error.hide()
        self.accept()

    def _show_error(self, msg: str):
        self.lbl_error.setText(f"⚠ {msg}")
        self.lbl_error.show()

    def show_server_error(self, msg: str):
        self._show_error(msg)

    def get_data(self) -> dict:
        return {
            "title": self.input_title.text().strip(),
            "author": self.input_author.text().strip(),
            "slug": self.input_slug.text().strip(),
            "body": self.input_body.toPlainText().strip(),
            "status": self.combo_status.currentText(),
        }
