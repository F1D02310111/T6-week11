"""
Nama: Fairuza Luthfiana
NIM: F1D02310111
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QScrollArea, QHBoxLayout, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from models.post import Post


class DetailPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        self.setMinimumWidth(320)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header bar
        header_bar = QFrame()
        header_bar.setStyleSheet("background: #1a1a2e; border-radius: 0px;")
        header_bar.setFixedHeight(48)
        header_layout = QHBoxLayout(header_bar)
        header_layout.setContentsMargins(16, 0, 16, 0)

        self.lbl_header = QLabel("Detail Post")
        self.lbl_header.setFont(QFont("Arial", 12, QFont.Bold))
        self.lbl_header.setStyleSheet("color: white;")
        header_layout.addWidget(self.lbl_header)
        layout.addWidget(header_bar)

        # Scrollable 
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: #f8f9fa; }
            QScrollBar:vertical { width: 8px; background: #eee; border-radius: 4px; }
            QScrollBar::handle:vertical { background: #bbb; border-radius: 4px; }
        """)

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: #f8f9fa;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(16, 16, 16, 16)
        self.content_layout.setSpacing(12)

        self.lbl_empty = QLabel("Pilih post dari tabel\nuntuk melihat detail.")
        self.lbl_empty.setAlignment(Qt.AlignCenter)
        self.lbl_empty.setStyleSheet("color: #aaa; font-size: 13px; padding: 40px;")
        self.content_layout.addWidget(self.lbl_empty)
        self.content_layout.addStretch()

        scroll.setWidget(self.content_widget)
        layout.addWidget(scroll)

    def show_post(self, post: Post):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Status 
        status_color = "#2dc653" if post.status == "published" else "#f4a261"
        status_label = QLabel(post.status.upper())
        status_label.setFixedWidth(90)
        status_label.setAlignment(Qt.AlignCenter)
        status_label.setStyleSheet(f"""
            background: {status_color};
            color: white;
            font-size: 11px;
            font-weight: bold;
            border-radius: 10px;
            padding: 3px 10px;
        """)

        # Title
        lbl_title = QLabel(post.title)
        lbl_title.setFont(QFont("Arial", 14, QFont.Bold))
        lbl_title.setStyleSheet("color: #1a1a2e;")
        lbl_title.setWordWrap(True)

        self.content_layout.addWidget(status_label)
        self.content_layout.addWidget(lbl_title)

        # Meta info
        self._add_meta_row("ID", str(post.id))
        self._add_meta_row("Penulis", post.author)
        self._add_meta_row("Slug", post.slug)
        if post.created_at:
            self._add_meta_row("Dibuat", post.created_at[:10] if len(post.created_at) > 10 else post.created_at)

        self.content_layout.addWidget(self._make_divider())

        # Body
        lbl_body_title = QLabel("Konten")
        lbl_body_title.setFont(QFont("Arial", 11, QFont.Bold))
        lbl_body_title.setStyleSheet("color: #555;")
        self.content_layout.addWidget(lbl_body_title)

        lbl_body = QLabel(post.body)
        lbl_body.setWordWrap(True)
        lbl_body.setStyleSheet("color: #333; font-size: 13px; line-height: 1.6;")
        lbl_body.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.content_layout.addWidget(lbl_body)

        # Comments 
        self.content_layout.addWidget(self._make_divider())

        comment_count = len(post.comments)
        lbl_comment_title = QLabel(f"Komentar ({comment_count})")
        lbl_comment_title.setFont(QFont("Arial", 11, QFont.Bold))
        lbl_comment_title.setStyleSheet("color: #555;")
        self.content_layout.addWidget(lbl_comment_title)

        if not post.comments:
            lbl_no_comment = QLabel("Belum ada komentar.")
            lbl_no_comment.setStyleSheet("color: #aaa; font-size: 12px; font-style: italic;")
            self.content_layout.addWidget(lbl_no_comment)
        else:
            for comment in post.comments:
                self.content_layout.addWidget(self._make_comment_card(comment))

        self.content_layout.addStretch()

    def show_loading(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        lbl = QLabel("⏳ Memuat detail...")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color: #888; font-size: 13px; padding: 40px;")
        self.content_layout.addWidget(lbl)
        self.content_layout.addStretch()

    def clear(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.lbl_empty = QLabel("Pilih post dari tabel\nuntuk melihat detail.")
        self.lbl_empty.setAlignment(Qt.AlignCenter)
        self.lbl_empty.setStyleSheet("color: #aaa; font-size: 13px; padding: 40px;")
        self.content_layout.addWidget(self.lbl_empty)
        self.content_layout.addStretch()

    def _add_meta_row(self, key: str, value: str):
        row = QHBoxLayout()
        lbl_key = QLabel(f"{key}:")
        lbl_key.setFixedWidth(70)
        lbl_key.setStyleSheet("color: #888; font-size: 12px; font-weight: 600;")
        lbl_val = QLabel(value)
        lbl_val.setStyleSheet("color: #333; font-size: 12px;")
        lbl_val.setWordWrap(True)
        row.addWidget(lbl_key)
        row.addWidget(lbl_val, 1)
        container = QWidget()
        container.setLayout(row)
        self.content_layout.addWidget(container)

    def _make_divider(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #ddd; margin: 4px 0;")
        return line

    def _make_comment_card(self, comment) -> QWidget:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #e8e8e8;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        lbl_author = QLabel(f"👤 {comment.author}")
        lbl_author.setStyleSheet("font-weight: bold; font-size: 12px; color: #4361ee;")

        lbl_body = QLabel(comment.body)
        lbl_body.setWordWrap(True)
        lbl_body.setStyleSheet("font-size: 12px; color: #444;")

        layout.addWidget(lbl_author)
        layout.addWidget(lbl_body)
        return card
