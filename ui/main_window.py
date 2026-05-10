"""
Nama: Fairuza Luthfiana
NIM: F1D02310111
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton,
    QLabel, QFrame, QMessageBox, QHeaderView,
    QStatusBar, QSplitter, QSizePolicy
)
from PySide6.QtCore import Qt, QThreadPool
from PySide6.QtGui import QFont, QColor, QBrush

from api.client import PostApiClient, ApiError
from models.post import Post
from utils.worker import Worker
from ui.post_dialog import PostDialog
from ui.detail_panel import DetailPanel


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.api = PostApiClient()
        self.thread_pool = QThreadPool()
        self.posts: list[Post] = []
        self.selected_post: Post | None = None
        self._init_ui()
        self._load_posts()

    # UI Setup
    def _init_ui(self):
        self.setWindowTitle("Post Manager")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 700)

        # Global stylesheet
        self.setStyleSheet("""
            QMainWindow { background: #f0f2f5; }
            QTableWidget {
                background: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                gridline-color: #f0f0f0;
                font-size: 13px;
                selection-background-color: #eef0ff;
                selection-color: #1a1a2e;
            }
            QTableWidget::item { padding: 10px 8px; }
            QHeaderView::section {
                background: #1a1a2e;
                color: white;
                font-weight: bold;
                font-size: 12px;
                padding: 10px 8px;
                border: none;
                border-right: 1px solid #2d2d4e;
            }
            QStatusBar { background: #1a1a2e; color: white; font-size: 12px; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self._make_topbar())
        main_layout.addWidget(self._make_toolbar())

        body_wrapper = QWidget()
        body_wrapper.setStyleSheet("background: #f0f2f5;")
        body_layout = QHBoxLayout(body_wrapper)
        body_layout.setContentsMargins(16, 12, 16, 16)
        body_layout.setSpacing(12)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(6)
        splitter.setStyleSheet("QSplitter::handle { background: #e0e0e0; border-radius: 3px; }")

        # Table section
        table_container = QWidget()
        table_container.setStyleSheet("background: transparent;")
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(8)

        # Loading
        self.lbl_status = QLabel("")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #888; font-size: 13px;")
        self.lbl_status.hide()
        table_layout.addWidget(self.lbl_status)

        self.table = self._make_table()
        table_layout.addWidget(self.table)

        splitter.addWidget(table_container)

        # Detail panel
        self.detail_panel = DetailPanel()
        splitter.addWidget(self.detail_panel)
        splitter.setSizes([700, 350])

        body_layout.addWidget(splitter)
        main_layout.addWidget(body_wrapper, 1)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Siap")

    def _make_topbar(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet("background: #1a1a2e;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 20, 0)

        icon = QLabel("📋")
        icon.setFont(QFont("Arial", 18))
        lbl = QLabel("Post Manager")
        lbl.setFont(QFont("Arial", 16, QFont.Bold))
        lbl.setStyleSheet("color: white;")

        layout.addWidget(icon)
        layout.addWidget(lbl)
        layout.addStretch()

        sub = QLabel("Fairuza Luthfiana - F1D02310111")
        sub.setStyleSheet("color: #7a7aaa; font-size: 11px;")
        layout.addWidget(sub)
        return bar

    def _make_toolbar(self) -> QWidget:
        bar = QFrame()
        bar.setFixedHeight(52)
        bar.setStyleSheet("background: white; border-bottom: 1px solid #e8e8e8;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(8)

        self.btn_refresh = self._make_btn("🔄 Refresh", "#262d4d", self._load_posts)
        self.btn_add = self._make_btn("➕ Tambah Post", "#477452", self._on_add)
        self.btn_edit = self._make_btn("✏ Edit", "#d48544", self._on_edit)
        self.btn_delete = self._make_btn("🗑 Hapus", "#79171f", self._on_delete)

        self.btn_edit.setEnabled(False)
        self.btn_delete.setEnabled(False)

        layout.addWidget(self.btn_refresh)
        layout.addWidget(self.btn_add)
        layout.addWidget(self.btn_edit)
        layout.addWidget(self.btn_delete)
        layout.addStretch()

        # Loading 
        self.lbl_loading = QLabel("")
        self.lbl_loading.setStyleSheet("color: #4361ee; font-size: 12px;")
        layout.addWidget(self.lbl_loading)
        return bar

    def _make_btn(self, text: str, color: str, slot) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedHeight(34)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 0 16px;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{ opacity: 0.85; }}
            QPushButton:disabled {{
                background: #ccc;
                color: #888;
            }}
        """)
        btn.clicked.connect(slot)
        return btn

    def _make_table(self) -> QTableWidget:
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["ID", "Judul", "Penulis", "Status"])
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setShowGrid(True)
        table.setStyleSheet(table.styleSheet() + """
            QTableWidget { alternate-background-color: #f7f8ff; }
        """)
        table.itemSelectionChanged.connect(self._on_selection_changed)
        table.cellDoubleClicked.connect(self._on_row_double_clicked)
        return table

    def _load_posts(self):
        self._set_loading(True, "Memuat daftar post...")
        self.table.setRowCount(0)
        self.detail_panel.clear()
        self._set_action_buttons(False)

        worker = Worker(self.api.get_all_posts)
        worker.signals.result.connect(self._on_posts_loaded)
        worker.signals.error.connect(self._on_load_error)
        worker.signals.finished.connect(lambda: self._set_loading(False))
        self.thread_pool.start(worker)

    def _on_posts_loaded(self, posts: list[Post]):
        self._set_loading(False)

        self.posts = posts
        self.table.setRowCount(0)

        for post in posts:
            self._add_table_row(post)

        count = len(posts)
        self.status_bar.showMessage(f"Total {count} post ditemukan.")

        if count == 0:
            self._show_table_message(
                "Tidak ada post. Klik 'Tambah Post' untuk membuat yang pertama."
            )

    def _on_load_error(self, error_msg: str):
        self._show_table_message(f"❌ Gagal memuat data:\n{error_msg}")
        self.status_bar.showMessage("Gagal memuat posts.")

    def _add_table_row(self, post: Post):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setRowHeight(row, 44)

        items = [
            QTableWidgetItem(str(post.id)),
            QTableWidgetItem(post.title),
            QTableWidgetItem(post.author),
            QTableWidgetItem(post.status.upper()),
        ]
        items[0].setTextAlignment(Qt.AlignCenter)
        items[3].setTextAlignment(Qt.AlignCenter)

        # Status color
        status_color = QColor("#2dc653") if post.status == "published" else QColor("#f4a261")
        items[3].setForeground(QBrush(status_color))
        font = QFont()
        font.setBold(True)
        items[3].setFont(font)

        for col, item in enumerate(items):
            self.table.setItem(row, col, item)

    def _on_selection_changed(self):
        rows = self.table.selectedItems()
        has_selection = len(rows) > 0
        self._set_action_buttons(has_selection)
        if has_selection:
            row = self.table.currentRow()
            post_id = int(self.table.item(row, 0).text())
            post = next((p for p in self.posts if p.id == post_id), None)
            if post:
                self.selected_post = post
                self._load_post_detail(post_id)

    def _on_row_double_clicked(self, row, _col):
        self._on_edit()

    def _load_post_detail(self, post_id: int):
        self.detail_panel.show_loading()
        worker = Worker(self.api.get_post, post_id)
        worker.signals.result.connect(self._on_detail_loaded)
        worker.signals.error.connect(lambda e: self.detail_panel.clear())
        self.thread_pool.start(worker)

    def _on_detail_loaded(self, post: Post):
        self.selected_post = post
        self.detail_panel.show_post(post)

    # CRUD Actions
    def _on_add(self):
        dialog = PostDialog(self)
        if dialog.exec() != PostDialog.Accepted:
            return
        data = dialog.get_data()
        self._set_loading(True, "Menyimpan post baru...")

        worker = Worker(self.api.create_post, data)
        worker.signals.result.connect(self._on_create_success)
        worker.signals.error.connect(self._on_create_error)
        worker.signals.finished.connect(lambda: self._set_loading(False))
        self._pending_dialog = dialog
        self.thread_pool.start(worker)

    def _on_create_success(self, post: Post):
        self._load_posts()
        QMessageBox.information(
            self, "Berhasil",
            f"Post berhasil ditambahkan!\nID: {post.id}\nJudul: {post.title}"
        )

    def _on_create_error(self, error_msg: str):
        if hasattr(self, "_pending_dialog") and self._pending_dialog:
            self._pending_dialog.show_server_error(error_msg)
            self._pending_dialog.exec()
        else:
            QMessageBox.critical(self, "Gagal Menyimpan", error_msg)

    def _on_edit(self):
        if not self.selected_post:
            return
        dialog = PostDialog(self, post=self.selected_post)
        if dialog.exec() != PostDialog.Accepted:
            return
        data = dialog.get_data()
        self._set_loading(True, "Menyimpan perubahan...")
        post_id = self.selected_post.id
        self._pending_dialog = dialog

        worker = Worker(self.api.update_post, post_id, data)
        worker.signals.result.connect(self._on_update_success)
        worker.signals.error.connect(self._on_edit_error)
        worker.signals.finished.connect(lambda: self._set_loading(False))
        self.thread_pool.start(worker)

    def _on_update_success(self, post: Post):
        self._load_posts()
        QMessageBox.information(self, "Berhasil", f"Post '{post.title}' berhasil diperbarui.")

    def _on_edit_error(self, error_msg: str):
        QMessageBox.critical(self, "Gagal Edit", error_msg)

    def _on_delete(self):
        if not self.selected_post:
            return
        post = self.selected_post
        reply = QMessageBox.question(
            self,
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus post:\n\n\"{post.title}\"\n\n"
            f"⚠ Semua komentar pada post ini juga akan ikut terhapus (cascade delete).",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self._set_loading(True, "Menghapus post...")

        worker = Worker(self.api.delete_post, post.id)
        worker.signals.result.connect(lambda _: self._on_delete_success(post.title))
        worker.signals.error.connect(lambda e: QMessageBox.critical(self, "Gagal Hapus", e))
        worker.signals.finished.connect(lambda: self._set_loading(False))
        self.thread_pool.start(worker)

    def _on_delete_success(self, title: str):
        self.selected_post = None
        self.detail_panel.clear()
        self._load_posts()
        self.status_bar.showMessage(f"Post '{title}' berhasil dihapus.")

    # UI Helpers
    def _set_loading(self, is_loading: bool, msg: str = ""):
        self.btn_refresh.setEnabled(not is_loading)
        self.btn_add.setEnabled(not is_loading)
        if is_loading:
            self.lbl_loading.setText(f"⏳ {msg}")
            self.status_bar.showMessage(msg)
        else:
            self.lbl_loading.setText("")

    def _set_action_buttons(self, enabled: bool):
        self.btn_edit.setEnabled(enabled)
        self.btn_delete.setEnabled(enabled)

    def _show_table_message(self, msg: str):
        self.lbl_status.setText(msg)
        self.lbl_status.show()
