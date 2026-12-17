# -*- coding: utf-8 -*-
"""Mo-Inktrace 墨隐 — PySide6 desktop UI (light modern theme, bilingual zh/en)."""
from __future__ import annotations

import os
import subprocess
import sys
import traceback

from PySide6.QtCore import QSettings, Qt, QThread, QSize, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QListWidget, QMainWindow, QMenu, QMessageBox,
    QProgressBar, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem,
    QTextBrowser, QVBoxLayout, QWidget,
)

from . import core
from .i18n import t

IMG_EXTS = (".png", ".jpg", ".jpeg")


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, rel)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel)


APP_QSS = """
* { font-family: "Microsoft YaHei UI", "Segoe UI", "PingFang SC", sans-serif; font-size: 13px; color: #1F2D35; }
QMainWindow, QWidget#root { background: #F2F6F8; }
QFrame#sidebar { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0C2131, stop:0.55 #103B4A, stop:1 #13545C); border: none; }
QLabel#brandTitle { color: #FFFFFF; font-size: 21px; font-weight: 700; }
QLabel#brandEn { color: #7EDCD3; font-size: 13px; font-weight: 600; }
QLabel#brandBy { color: #9DBAC4; font-size: 11px; }
QPushButton#nav { text-align: left; padding: 0 18px; border: none; border-radius: 10px; color: #D3E4E9; font-size: 14px; background: transparent; height: 44px; }
QPushButton#nav:hover { background: rgba(255, 255, 255, 0.08); color: #FFFFFF; }
QPushButton#nav:checked { background: rgba(86, 214, 205, 0.20); color: #8BECE1; font-weight: 700; }
QLabel#sideFoot { color: #86A6B2; font-size: 11px; }
QLabel#sideLink { color: #7EDCD3; font-size: 11px; }
QFrame#header { background: #FFFFFF; border: none; border-bottom: 1px solid #E2ECEF; }
QLabel#pageTitle { font-size: 20px; font-weight: 700; color: #122B39; }
QLabel#pageSub { font-size: 12px; color: #7B8F99; }
QPushButton#langBtn { background: #EDF7F7; color: #167E86; border: 1px solid #C9E6E4; border-radius: 16px; padding: 6px 16px; font-weight: 600; }
QPushButton#langBtn:hover { background: #DFF2F1; }
QPushButton#headerBtn { background: #F4F9F9; color: #1C6F77; border: 1px solid #D3E7E6; border-radius: 16px; padding: 6px 14px; font-weight: 600; }
QPushButton#headerBtn:hover { background: #E4F3F2; }
QPushButton#danger { background: #FDF1F1; color: #B23A3A; border: 1px solid #EFCDCD; border-radius: 8px; padding: 7px 14px; }
QPushButton#danger:hover { background: #FBE4E4; border-color: #E4B4B4; }
QPushButton#danger:pressed { background: #F7D8D8; }
QFrame#card { background: #FFFFFF; border: 1px solid #E0EAEE; border-radius: 14px; }
QLabel#cardTitle { font-size: 14px; font-weight: 700; color: #173441; }
QLabel#fieldLabel { font-size: 12px; color: #6C818B; font-weight: 600; }
QLabel#hint { color: #8EA2AB; font-size: 12px; }
QLineEdit, QComboBox { background: #F8FBFC; border: 1px solid #D7E4E9; border-radius: 8px; padding: 7px 10px; min-height: 20px; selection-background-color: #2BA8A0; selection-color: #FFFFFF; }
QLineEdit:focus, QComboBox:focus { border: 1.5px solid #2BA8A0; background: #FFFFFF; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView { background: #FFFFFF; border: 1px solid #D7E4E9; border-radius: 6px; selection-background-color: #E5F4F3; selection-color: #12777F; outline: none; }
QPushButton { background: #EFF5F7; color: #24414F; border: 1px solid #D3E2E7; border-radius: 8px; padding: 7px 14px; }
QPushButton:hover { background: #E3F0F2; border-color: #BFD9DE; }
QPushButton:pressed { background: #D7E9EC; }
QPushButton:disabled { color: #A8B8BF; background: #F3F6F7; border-color: #E6EDF0; }
QPushButton#primary { background: #188A92; color: #FFFFFF; border: none; font-size: 15px; font-weight: 700; padding: 10px 22px; border-radius: 10px; }
QPushButton#primary:hover { background: #147B83; }
QPushButton#primary:pressed { background: #106A71; }
QPushButton#primary:disabled { background: #A9CED1; color: #F3FBFB; }
QListWidget#dropList { background: #F8FCFC; border: 1.5px dashed #B7D4D6; border-radius: 12px; padding: 6px; color: #37525E; font-size: 12px; }
QListWidget#dropList::item { padding: 5px 4px; border-radius: 5px; }
QListWidget#dropList::item:selected { background: #DDF1F0; color: #124247; }
QTextBrowser { background: #F8FBFC; border: 1px solid #E1EAEE; border-radius: 10px; padding: 6px; }
QProgressBar { background: #E7EFF1; border: none; border-radius: 4px; max-height: 8px; min-height: 8px; text-align: center; color: transparent; }
QProgressBar::chunk { background: #2BA8A0; border-radius: 4px; }
QTableWidget { background: #FFFFFF; border: none; gridline-color: #EEF3F5; alternate-background-color: #F7FAFB; selection-background-color: #E1F3F2; selection-color: #113A40; outline: none; }
QTableWidget::item { padding: 6px 8px; }
QHeaderView::section { background: #F0F7F8; color: #45606D; padding: 9px 8px; border: none; border-bottom: 1px solid #D9E7EB; font-weight: 700; }
QTableCornerButton::section { background: #F0F7F8; border: none; }
QScrollBar:vertical { background: transparent; width: 9px; margin: 2px; }
QScrollBar::handle:vertical { background: #C7DADF; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QStatusBar { background: #FFFFFF; color: #7B8F99; border-top: 1px solid #E2ECEF; }
"""


class DropList(QListWidget):
    filesDropped = Signal(list)

    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setSelectionMode(QListWidget.ExtendedSelection)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        paths = [u.toLocalFile() for u in e.mimeData().urls()]
        self.filesDropped.emit(paths)


class EmbedWorker(QThread):
    progress = Signal(int, int)
    line = Signal(str)
    done = Signal(int, int)

    def __init__(self, files, opts):
        super().__init__()
        self.files = files
        self.opts = opts

    def run(self):
        ok = fail = 0
        total = len(self.files)
        lang = self.opts["lang"]
        for i, f in enumerate(self.files):
            name = os.path.basename(f)
            try:
                res = core.embed_image(
                    f, recipient=self.opts["recipient"], channel=self.opts["channel"],
                    note=self.opts["note"], out_format=self.opts["format"],
                    out_dir=self.opts["out_dir"] or None,
                )
                ok += 1
                if res.quality:
                    self.line.emit(t(lang, "embed_line_jpg").format(
                        name=name, out=os.path.basename(res.output_path),
                        src=res.source_size / 1024, dst=res.output_size / 1024,
                        q=res.quality, code=res.code))
                else:
                    self.line.emit(t(lang, "embed_line").format(
                        name=name, out=os.path.basename(res.output_path),
                        src=res.source_size / 1024, dst=res.output_size / 1024,
                        code=res.code))
                if res.warning == "size_over_budget":
                    self.line.emit(t(lang, "embed_warn").format(
                        name=name, src=res.source_size / 1024, dst=res.output_size / 1024))
            except Exception as e:
                fail += 1
                self.line.emit(t(lang, "embed_err").format(name=name, err=str(e)))
            self.progress.emit(i + 1, total)
        self.done.emit(ok, fail)


class TraceWorker(QThread):
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, path):
        super().__init__()
        self.path = path

    def run(self):
        try:
            self.done.emit(core.trace_image(self.path))
        except Exception as e:
            self.failed.emit("%s\n%s" % (e, traceback.format_exc(limit=3)))


class MainWindow(QMainWindow):
    def __init__(self, lang: str = "zh"):
        super().__init__()
        self.lang = lang
        self.settings = QSettings("Inktrace", "Inktrace")
        self.last_trace = None
        self.worker = None
        self.trace_worker = None
        self.resize(1160, 840)
        self.setMinimumSize(1040, 800)
        self.setWindowTitle(t(lang, "app_title"))
        icon = resource_path(os.path.join("assets", "icon.ico"))
        if os.path.exists(icon):
            self.setWindowIcon(QIcon(icon))
        self.setStyleSheet(APP_QSS)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        root_lay = QHBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        # ---------------- sidebar ----------------
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(232)
        s_lay = QVBoxLayout(side)
        s_lay.setContentsMargins(0, 24, 0, 16)
        s_lay.setSpacing(4)

        brand = QHBoxLayout()
        brand.setContentsMargins(18, 0, 8, 6)
        logo = QLabel()
        png = resource_path(os.path.join("assets", "icon.png"))
        if os.path.exists(png):
            pm = QPixmap(png).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo.setPixmap(pm)
        brand.addWidget(logo)
        btxt = QVBoxLayout()
        btxt.setSpacing(1)
        l1 = QLabel("墨隐")
        l1.setObjectName("brandTitle")
        l2 = QLabel("Mo-Inktrace")
        l2.setObjectName("brandEn")
        btxt.addWidget(l1)
        btxt.addWidget(l2)
        brand.addLayout(btxt)
        brand.addStretch(1)
        s_lay.addLayout(brand)
        by = QLabel("By Nanyin")
        by.setObjectName("brandBy")
        by.setContentsMargins(20, 0, 0, 16)
        s_lay.addWidget(by)

        self.nav_btns = []
        nav_specs = [self._build_embed_page, self._build_trace_page,
                     self._build_ledger_page, self._build_about_page]
        self.pages = []
        self.page_meta = [
            (t(lang, "tab_embed"), t(lang, "page_embed_sub")),
            (t(lang, "tab_trace"), t(lang, "page_trace_sub")),
            (t(lang, "tab_ledger"), t(lang, "page_ledger_sub")),
            (t(lang, "tab_about"), t(lang, "page_about_sub")),
        ]
        for i, (title, _sub) in enumerate(self.page_meta):
            b = QPushButton(title)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda checked=False, idx=i: self.set_page(idx))
            s_lay.addWidget(b)
            self.nav_btns.append(b)
        s_lay.addStretch(1)
        gh = QLabel('<a href="https://github.com/Nanyin520" style="color:#7EDCD3;text-decoration:none;">github.com/Nanyin520</a>')
        gh.setObjectName("sideLink")
        gh.setOpenExternalLinks(True)
        gh.setContentsMargins(20, 0, 0, 2)
        s_lay.addWidget(gh)
        ver = QLabel("v%s" % core.VERSION)
        ver.setObjectName("sideFoot")
        ver.setContentsMargins(20, 0, 0, 0)
        s_lay.addWidget(ver)
        root_lay.addWidget(side)

        # ---------------- right area ----------------
        right = QWidget()
        r_lay = QVBoxLayout(right)
        r_lay.setContentsMargins(0, 0, 0, 0)
        r_lay.setSpacing(0)

        header = QFrame()
        header.setObjectName("header")
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(28, 16, 24, 14)
        h_lay.setSpacing(12)
        self.page_title = QLabel(self.page_meta[0][0])
        self.page_title.setObjectName("pageTitle")
        self.page_sub = QLabel(self.page_meta[0][1])
        self.page_sub.setObjectName("pageSub")
        tl = QVBoxLayout()
        tl.setSpacing(2)
        tl.addWidget(self.page_title)
        tl.addWidget(self.page_sub)
        h_lay.addLayout(tl)
        h_lay.addStretch(1)
        self.open_ledger_btn = QPushButton(t(lang, "open_ledger"))
        self.open_ledger_btn.setObjectName("headerBtn")
        self.open_ledger_btn.setCursor(Qt.PointingHandCursor)
        self.open_ledger_btn.clicked.connect(self.open_ledger_folder)
        self.open_ledger_btn.setVisible(False)
        h_lay.addWidget(self.open_ledger_btn)
        self.lang_btn = QPushButton(t(lang, "lang_switch"))
        self.lang_btn.setObjectName("langBtn")
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.clicked.connect(lambda: self.switch_language("en" if self.lang == "zh" else "zh"))
        h_lay.addWidget(self.lang_btn)
        r_lay.addWidget(header)

        self.stack = QStackedWidget()
        for builder in nav_specs:
            self.pages.append(builder())
            self.stack.addWidget(self.pages[-1])
        r_lay.addWidget(self.stack, 1)
        root_lay.addWidget(right, 1)
        self.statusBar().showMessage(t(lang, "app_sub"))

        self.set_page(0)
        self.refresh_ledger()

    # ---------------- navigation / language ----------------
    def set_page(self, idx: int):
        self.stack.setCurrentIndex(idx)
        for i, b in enumerate(self.nav_btns):
            b.setChecked(i == idx)
        title, sub = self.page_meta[idx]
        self.page_title.setText(title)
        self.page_sub.setText(sub)
        if hasattr(self, "open_ledger_btn"):
            self.open_ledger_btn.setVisible(idx == 2)

    def switch_language(self, code: str):
        if code == self.lang:
            return
        self.settings.setValue("lang", code)
        app = QApplication.instance()
        app.setQuitOnLastWindowClosed(False)
        win = MainWindow(code)
        win.show()
        self.close()
        app.setQuitOnLastWindowClosed(True)

    # ---------------- helpers ----------------
    def _card(self, title_key: str = None):
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 14, 18, 16)
        lay.setSpacing(10)
        if title_key:
            lab = QLabel(t(self.lang, title_key))
            lab.setObjectName("cardTitle")
            lay.addWidget(lab)
        return card, lay

    def _field(self, text: str, widget: QWidget):
        box = QVBoxLayout()
        box.setSpacing(4)
        lab = QLabel(text)
        lab.setObjectName("fieldLabel")
        box.addWidget(lab)
        if isinstance(widget, QVBoxLayout) or isinstance(widget, QHBoxLayout) or not isinstance(widget, QWidget):
            box.addLayout(widget)
        else:
            box.addWidget(widget)
        return box

    # ---------------- embed page ----------------
    def _build_embed_page(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(24, 18, 24, 16)
        outer.setSpacing(14)

        # files card
        card, lay = self._card("card_files")
        self.drop_list = DropList()
        self.drop_list.setObjectName("dropList")
        self.drop_list.setMinimumHeight(76)
        self.drop_list.filesDropped.connect(self.add_paths)
        hint = QLabel(t(self.lang, "drop_hint"))
        hint.setObjectName("hint")
        hint.setAlignment(Qt.AlignCenter)
        lay.addWidget(hint)
        lay.addWidget(self.drop_list, 1)
        row = QHBoxLayout()
        row.setSpacing(8)
        b1 = QPushButton(t(self.lang, "add_files"))
        b2 = QPushButton(t(self.lang, "add_folder"))
        b3 = QPushButton(t(self.lang, "clear"))
        b1.clicked.connect(self.pick_files)
        b2.clicked.connect(self.pick_folder)
        b3.clicked.connect(self.drop_list.clear)
        row.addWidget(b1)
        row.addWidget(b2)
        row.addWidget(b3)
        row.addStretch(1)
        lay.addLayout(row)
        outer.addWidget(card, 3)

        # info card
        card2, lay2 = self._card("card_info")
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(10)
        self.recipient = QComboBox()
        self.recipient.setEditable(True)
        self.recipient.addItems(core.list_recipients())
        self.recipient.lineEdit().setPlaceholderText(t(self.lang, "recipient_ph"))
        self.channel_edit = QLineEdit()
        self.channel_edit.setPlaceholderText(t(self.lang, "channel_ph"))
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText(t(self.lang, "note_ph"))
        self.format_combo = QComboBox()
        self.format_combo.addItem(t(self.lang, "fmt_same"), "same")
        self.format_combo.addItem(t(self.lang, "fmt_png"), "png")
        self.format_combo.addItem(t(self.lang, "fmt_jpeg"), "jpeg")
        grid.addLayout(self._field(t(self.lang, "recipient"), self.recipient), 0, 0)
        grid.addLayout(self._field(t(self.lang, "channel"), self.channel_edit), 0, 1)
        grid.addLayout(self._field(t(self.lang, "note"), self.note_edit), 1, 0)
        grid.addLayout(self._field(t(self.lang, "out_format"), self.format_combo), 1, 1)
        outrow = QHBoxLayout()
        outrow.setSpacing(8)
        self.out_dir_edit = QLineEdit()
        self.out_dir_edit.setPlaceholderText(t(self.lang, "out_dir_ph"))
        b4 = QPushButton(t(self.lang, "choose"))
        b4.clicked.connect(self.pick_out_dir)
        outrow.addWidget(self.out_dir_edit, 1)
        outrow.addWidget(b4)
        grid.addLayout(self._field(t(self.lang, "out_dir"), outrow), 2, 0, 1, 2)
        lay2.addLayout(grid)
        outer.addWidget(card2)

        # action
        act = QHBoxLayout()
        act.setSpacing(14)
        self.embed_btn = QPushButton(t(self.lang, "embed_start"))
        self.embed_btn.setObjectName("primary")
        self.embed_btn.setMinimumHeight(44)
        self.embed_btn.setCursor(Qt.PointingHandCursor)
        self.embed_btn.clicked.connect(self.start_embed)
        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setFixedWidth(180)
        act.addWidget(self.embed_btn, 1)
        act.addWidget(self.progress)
        outer.addLayout(act)

        # log card
        card3, lay3 = self._card("card_log")
        self.embed_log = QTextBrowser()
        self.embed_log.setMinimumHeight(76)
        lay3.addWidget(self.embed_log)
        outer.addWidget(card3, 2)
        return page

    def pick_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, t(self.lang, "add_files"), "",
                                                "Images (*.png *.jpg *.jpeg)")
        self.add_paths(files)

    def pick_folder(self):
        d = QFileDialog.getExistingDirectory(self, t(self.lang, "add_folder"))
        if d:
            self.add_paths([d])

    def pick_out_dir(self):
        d = QFileDialog.getExistingDirectory(self, t(self.lang, "out_dir"))
        if d:
            self.out_dir_edit.setText(d)

    def add_paths(self, paths):
        existing = {self.drop_list.item(i).text() for i in range(self.drop_list.count())}
        added = set()
        for p in paths:
            if os.path.isdir(p):
                for root, _, names in os.walk(p):
                    for n in names:
                        if os.path.splitext(n)[1].lower() in IMG_EXTS:
                            added.add(os.path.abspath(os.path.join(root, n)))
            elif os.path.isfile(p) and os.path.splitext(p)[1].lower() in IMG_EXTS:
                added.add(os.path.abspath(p))
        for p in sorted(added):
            if p not in existing:
                self.drop_list.addItem(p)

    def start_embed(self):
        if self.worker and self.worker.isRunning():
            return
        files = [self.drop_list.item(i).text() for i in range(self.drop_list.count())]
        if not files:
            QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "need_files"))
            return
        recipient = self.recipient.currentText().strip()
        if not recipient:
            QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "need_recipient"))
            return
        self.embed_log.clear()
        self.progress.setValue(0)
        self.embed_log.append(t(self.lang, "embedding"))
        self.embed_btn.setEnabled(False)
        opts = {"recipient": recipient, "channel": self.channel_edit.text().strip(),
                "note": self.note_edit.text().strip(), "format": self.format_combo.currentData(),
                "out_dir": self.out_dir_edit.text().strip(), "lang": self.lang}
        self.worker = EmbedWorker(files, opts)
        self.worker.line.connect(lambda s: self.embed_log.append(s))
        self.worker.progress.connect(lambda i, n: self.progress.setValue(int(i * 100 / max(1, n))))
        self.worker.done.connect(self._embed_finished)
        self.worker.start()

    def _embed_finished(self, ok, fail):
        self.embed_btn.setEnabled(True)
        self.embed_log.append("<b>%s</b>" % t(self.lang, "embed_done").format(ok=ok, fail=fail))
        self.embed_log.append(t(self.lang, "ledger_auto"))
        self.statusBar().showMessage(t(self.lang, "embed_done").format(ok=ok, fail=fail))
        cur = self.recipient.currentText()
        self.recipient.blockSignals(True)
        self.recipient.clear()
        self.recipient.addItems(core.list_recipients())
        self.recipient.setEditText(cur)
        self.recipient.blockSignals(False)
        self.refresh_ledger()

    # ---------------- trace page ----------------
    def _build_trace_page(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(24, 18, 24, 16)
        outer.setSpacing(14)

        card, lay = self._card("card_trace_input")
        row = QHBoxLayout()
        row.setSpacing(8)
        self.trace_path = QLineEdit()
        self.trace_path.setPlaceholderText(t(self.lang, "pick_ph"))
        b = QPushButton(t(self.lang, "pick"))
        b.clicked.connect(self.pick_suspect)
        row.addWidget(self.trace_path, 1)
        row.addWidget(b)
        lay.addLayout(row)
        th = QLabel(t(self.lang, "trace_hint"))
        th.setObjectName("hint")
        lay.addWidget(th)
        outer.addWidget(card)

        self.trace_btn = QPushButton(t(self.lang, "trace_start"))
        self.trace_btn.setObjectName("primary")
        self.trace_btn.setMinimumHeight(44)
        self.trace_btn.setCursor(Qt.PointingHandCursor)
        self.trace_btn.clicked.connect(self.start_trace)
        outer.addWidget(self.trace_btn)

        card2, lay2 = self._card("card_result")
        self.trace_result = QTextBrowser()
        self.trace_result.setStyleSheet("QTextBrowser { background: #FFFFFF; border: none; padding: 2px; }")
        lay2.addWidget(self.trace_result, 1)
        self.export_btn = QPushButton(t(self.lang, "export_pdf"))
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self.export_report)
        lay2.addWidget(self.export_btn, 0, Qt.AlignRight)
        outer.addWidget(card2, 1)
        return page

    def pick_suspect(self):
        f, _ = QFileDialog.getOpenFileName(self, t(self.lang, "pick"), "",
                                           "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff)")
        if f:
            self.trace_path.setText(f)
            self.trace_result.clear()
            self.last_trace = None
            self.export_btn.setEnabled(False)

    def start_trace(self):
        if self.trace_worker and self.trace_worker.isRunning():
            return
        path = self.trace_path.text().strip()
        if not path or not os.path.isfile(path):
            QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "trace_first"))
            return
        self.trace_result.setPlainText(t(self.lang, "tracing"))
        self.trace_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.trace_worker = TraceWorker(path)
        self.trace_worker.done.connect(self._trace_done)
        self.trace_worker.failed.connect(self._trace_failed)
        self.trace_worker.start()

    def _trace_failed(self, msg):
        self.trace_btn.setEnabled(True)
        self.trace_result.setPlainText("%s\n%s" % (t(self.lang, "error"), msg))

    def _format_method(self, m: str) -> str:
        return core.format_method(m, self.lang)

    def _trace_done(self, res):
        self.trace_btn.setEnabled(True)
        self.last_trace = res
        hit = res.get("hit")
        sus = res.get("suspect", {})
        if hit:
            method = self._format_method(res.get("method", ""))
            html = [
                "<div style='font-family:Microsoft YaHei UI;'>",
                "<h2 style='color:#127A82; margin:4px 0 12px 0;'>%s</h2>" % t(self.lang, "trace_hit").format(code=hit["code"]),
                "<table cellspacing='0' cellpadding='6' style='font-size:13px;'>",
                "<tr><td style='color:#6C818B;'><b>%s</b></td><td>%s</td></tr>" % (t(self.lang, "trace_field_recipient"), hit.get("recipient", "")),
                "<tr><td style='color:#6C818B;'><b>%s</b></td><td>%s</td></tr>" % (t(self.lang, "trace_field_original"), hit.get("source_path", "")),
                "<tr><td style='color:#6C818B;'><b>%s</b></td><td>%s</td></tr>" % (t(self.lang, "trace_field_time"), hit.get("created_at", "")),
                "<tr><td style='color:#6C818B;'><b>%s</b></td><td>%s</td></tr>" % (t(self.lang, "trace_field_method"), method),
                "<tr><td style='color:#6C818B;'><b>%s</b></td><td style='font-size:11px;color:#4B616C;'>%s</td></tr>" % (t(self.lang, "trace_field_sha"), sus.get("sha256", "")),
                "</table></div>",
            ]
            self.trace_result.setHtml("".join(html))
            self.export_btn.setEnabled(True)
        else:
            parts = ["<div style='font-family:Microsoft YaHei UI;'>",
                     "<h2 style='color:#C0504D; margin:4px 0 10px 0;'>%s</h2>" % t(self.lang, "trace_nohit"),
                     "<p style='color:#394E59;'>%s</p>" % t(self.lang, "trace_nohit_tip")]
            cands = res.get("phash_candidates") or []
            if cands:
                parts.append("<p style='color:#6C818B; margin-top:14px;'><b>%s</b></p>" % t(self.lang, "trace_phash"))
                for c in cands:
                    parts.append("<p style='color:#4B616C;'>%s</p>" % t(self.lang, "trace_phash_line").format(
                        code=c["code"], recipient=c.get("recipient", ""),
                        dist=c["distance"], src=c.get("source_path", "")))
            parts.append("</div>")
            self.trace_result.setHtml("".join(parts))
            self.export_btn.setEnabled(True)

    def export_report(self):
        if not self.last_trace:
            return
        # Let the user pick Chinese or English regardless of the UI language.
        box = QMessageBox(self)
        box.setWindowTitle(t(self.lang, "export_choose_lang"))
        box.setText(t(self.lang, "export_choose_text"))
        zh_btn = box.addButton(t(self.lang, "export_btn_zh"), QMessageBox.AcceptRole)
        en_btn = box.addButton(t(self.lang, "export_btn_en"), QMessageBox.AcceptRole)
        box.addButton(t(self.lang, "cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(zh_btn if self.lang == "zh" else en_btn)
        box.exec()
        clicked = box.clickedButton()
        if clicked is zh_btn:
            rep_lang = "zh"
        elif clicked is en_btn:
            rep_lang = "en"
        else:
            return
        hit = self.last_trace.get("hit") or {}
        suffix = "zh" if rep_lang == "zh" else "en"
        default = "Mo-Inktrace-Evidence-%s-%s-%s.pdf" % (
            hit.get("code") or "nohit", suffix, core.dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
        path, _ = QFileDialog.getSaveFileName(self, t(self.lang, "export_pdf"), default, "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        try:
            core.export_evidence_report(self.last_trace, path, rep_lang)
            QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "exported").format(path=path))
        except Exception as e:
            QMessageBox.warning(self, t(self.lang, "error"), str(e))

    # ---------------- file / folder helpers ----------------
    def open_ledger_folder(self):
        try:
            core.db().close()  # make sure ledger.db + data dir exist
            lp = core.ledger_path()
            if os.path.exists(lp):
                subprocess.Popen('explorer /select,"%s"' % os.path.normpath(lp))
            else:
                os.startfile(core.data_dir())
        except Exception as e:
            QMessageBox.warning(self, t(self.lang, "error"), str(e))

    def _open_file(self, path: str):
        if not path or not os.path.exists(path):
            QMessageBox.information(self, t(self.lang, "info"),
                                    t(self.lang, "file_missing").format(path=path or "?"))
            return
        try:
            os.startfile(path)
        except Exception as e:
            QMessageBox.warning(self, t(self.lang, "error"), str(e))

    def _open_folder_of(self, path: str):
        folder = os.path.dirname(path) if path else ""
        if not folder or not os.path.isdir(folder):
            QMessageBox.information(self, t(self.lang, "info"),
                                    t(self.lang, "file_missing").format(path=path or "?"))
            return
        try:
            os.startfile(folder)
        except Exception as e:
            QMessageBox.warning(self, t(self.lang, "error"), str(e))

    # ---------------- ledger page ----------------
    def _build_ledger_page(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(24, 18, 24, 16)
        outer.setSpacing(14)

        row = QHBoxLayout()
        row.setSpacing(8)
        self.ledger_search = QLineEdit()
        self.ledger_search.setPlaceholderText(t(self.lang, "ledger_search_ph"))
        self.ledger_search.textChanged.connect(self.filter_ledger)
        b1 = QPushButton(t(self.lang, "ledger_refresh"))
        b2 = QPushButton(t(self.lang, "ledger_export"))
        b_del = QPushButton(t(self.lang, "ledger_delete"))
        b_del.setObjectName("danger")
        b3 = QPushButton(t(self.lang, "ledger_verify"))
        b3.setObjectName("primary")
        b1.clicked.connect(self.refresh_ledger)
        b2.clicked.connect(self.export_csv)
        b_del.clicked.connect(self.delete_selected_records)
        b3.clicked.connect(self.verify_ledger_ui)
        row.addWidget(self.ledger_search, 1)
        row.addWidget(b1)
        row.addWidget(b2)
        row.addWidget(b_del)
        row.addWidget(b3)
        outer.addLayout(row)

        card, lay = self._card()
        lay.setContentsMargins(6, 6, 6, 6)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([t(self.lang, k) for k in
                                              ("col_code", "col_recipient", "col_source", "col_output", "col_time")])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.ExtendedSelection)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.doubleClicked.connect(self.open_ledger_output)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_ledger_menu)
        lay.addWidget(self.table)
        outer.addWidget(card, 1)

        self.ledger_status = QLabel("")
        self.ledger_status.setObjectName("hint")
        outer.addWidget(self.ledger_status)
        return page

    def refresh_ledger(self):
        rows = core.list_records()
        self._ledger_rows = rows
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            vals = [r["code"], r.get("recipient", ""), os.path.basename(r.get("source_path", "")),
                    os.path.basename(r.get("output_path", "")), r.get("created_at", "")]
            tips = [r["code"], r.get("recipient", ""), r.get("source_path", ""),
                    r.get("output_path", ""), r.get("created_at", "")]
            for j, (v, tip) in enumerate(zip(vals, tips)):
                it = QTableWidgetItem(v)
                it.setToolTip(tip)
                if j == 0:
                    it.setForeground(Qt.darkCyan)
                self.table.setItem(i, j, it)
        if not rows:
            self.ledger_status.setText(t(self.lang, "ledger_empty"))
        else:
            self.ledger_status.setText(t(self.lang, "ledger_load_hint").format(n=len(rows)))

    def _row_record(self, row: int):
        if not hasattr(self, "_ledger_rows"):
            return None
        if row < 0 or row >= len(self._ledger_rows):
            return None
        return self._ledger_rows[row]

    def open_ledger_output(self, index):
        r = self._row_record(index.row())
        if r:
            self._open_file(r.get("output_path", ""))

    def show_ledger_menu(self, pos):
        idx = self.table.indexAt(pos)
        if not idx.isValid():
            return
        row = idx.row()
        r = self._row_record(row)
        if not r:
            return
        self.table.selectRow(row)
        menu = QMenu(self)
        a_out = menu.addAction(t(self.lang, "ctx_open_output"))
        a_src = menu.addAction(t(self.lang, "ctx_open_source"))
        a_dir = menu.addAction(t(self.lang, "ctx_open_folder"))
        chosen = menu.exec(self.table.viewport().mapToGlobal(pos))
        if chosen is a_out:
            self._open_file(r.get("output_path", ""))
        elif chosen is a_src:
            self._open_file(r.get("source_path", ""))
        elif chosen is a_dir:
            self._open_folder_of(r.get("output_path", ""))

    def delete_selected_records(self):
        sel_rows = sorted({idx.row() for idx in self.table.selectionModel().selectedRows()})
        if not sel_rows:
            QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "del_select_first"))
            return
        recs = [self._row_record(i) for i in sel_rows]
        recs = [r for r in recs if r]
        if not recs:
            return
        ids = [int(r["id"]) for r in recs]
        box = QMessageBox(self)
        box.setWindowTitle(t(self.lang, "del_title"))
        box.setText(t(self.lang, "del_body").format(n=len(ids)))
        archive_btn = box.addButton(t(self.lang, "del_archive"), QMessageBox.AcceptRole)
        perm_btn = box.addButton(t(self.lang, "del_permanent"), QMessageBox.DestructiveRole)
        box.addButton(t(self.lang, "cancel"), QMessageBox.RejectRole)
        box.setDefaultButton(archive_btn)
        box.exec()
        clicked = box.clickedButton()
        if clicked is archive_btn:
            n = core.archive_records(ids)
            self.statusBar().showMessage(t(self.lang, "del_archived_ok").format(n=n))
            self.refresh_ledger()
        elif clicked is perm_btn:
            box2 = QMessageBox(self)
            box2.setIcon(QMessageBox.Warning)
            box2.setWindowTitle(t(self.lang, "del_perm_title"))
            box2.setText(t(self.lang, "del_perm_body").format(n=len(ids)))
            confirm_btn = box2.addButton(t(self.lang, "del_permanent"), QMessageBox.DestructiveRole)
            box2.addButton(t(self.lang, "cancel"), QMessageBox.RejectRole)
            box2.setDefaultButton(box2.buttons()[-1])
            box2.exec()
            if box2.clickedButton() is confirm_btn:
                n = core.delete_records_permanent(ids)
                self.statusBar().showMessage(t(self.lang, "del_deleted_ok").format(n=n))
                self.refresh_ledger()
                cur = self.recipient.currentText()
                self.recipient.blockSignals(True)
                self.recipient.clear()
                self.recipient.addItems(core.list_recipients())
                self.recipient.setEditText(cur)
                self.recipient.blockSignals(False)

    def filter_ledger(self, text):
        text = text.strip().lower()
        for i in range(self.table.rowCount()):
            show = True
            if text:
                show = any(text in (self.table.item(i, j).text().lower())
                           for j in range(self.table.columnCount()) if self.table.item(i, j))
            self.table.setRowHidden(i, not show)

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, t(self.lang, "ledger_export"),
                                              "Mo-Inktrace-ledger.csv", "CSV (*.csv)")
        if not path:
            return
        import csv
        rows = core.list_records()
        fields = ["id", "code", "recipient", "channel", "note", "source_path", "source_sha256",
                  "source_size", "output_path", "output_sha256", "output_size", "output_format",
                  "width", "height", "wm_bit_len", "created_at", "prev_hash", "record_hash",
                  "sig", "engine"]
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            wr.writeheader()
            wr.writerows(rows)
        QMessageBox.information(self, t(self.lang, "info"), t(self.lang, "ledger_saved").format(path=path))

    def verify_ledger_ui(self):
        v = core.verify_ledger()
        if v["ok"]:
            QMessageBox.information(self, t(self.lang, "info"),
                                    t(self.lang, "ledger_ok").format(n=v["count"]))
        else:
            QMessageBox.warning(self, t(self.lang, "error"),
                                t(self.lang, "ledger_bad").format(err="; ".join(v["errors"][:5])))

    # ---------------- about page ----------------
    def _build_about_page(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(24, 18, 24, 16)
        card, lay = self._card()
        tb = QTextBrowser()
        tb.setOpenExternalLinks(True)
        tb.setStyleSheet("QTextBrowser { background: #FFFFFF; border: none; padding: 4px; font-size: 13px; }")
        html = t(self.lang, "about_text").format(ver=core.VERSION)
        html = html.replace("<h3>", "<h3 style='color:#122B39;'>")
        tb.setHtml(html)
        lay.addWidget(tb)
        outer.addWidget(card, 1)
        return page


def run_self_test() -> int:
    """Headless end-to-end check of the core (used by the packaged exe)."""
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="inktrace_selftest_")
    os.environ["INKTRACE_DATA_DIR"] = os.path.join(tmp, "data")
    try:
        rng = __import__("numpy").random.default_rng(7)
        arr = (rng.random((360, 640, 3)) * 255).astype("uint8")
        src = os.path.join(tmp, "src.png")
        from PIL import Image
        Image.fromarray(arr).save(src)
        r1 = core.embed_image(src, recipient="Alice", channel="wechat", note="selftest",
                              out_format="same", out_dir=os.path.join(tmp, "桌面输出"))
        assert os.path.exists(r1.output_path), "png output missing"
        t1 = core.trace_image(r1.output_path)
        assert t1["hit"] and t1["hit"]["code"] == r1.code, "png trace failed"
        r2 = core.embed_image(src, recipient="Bob", out_format="jpeg", out_dir=os.path.join(tmp, "out"))
        assert r2.output_path.lower().endswith(".jpg"), "jpeg output missing"
        t2 = core.trace_image(r2.output_path)
        assert t2["hit"] and t2["hit"]["code"] == r2.code, "jpeg trace failed"
        # crop + scale screenshot style trace
        from PIL import Image as _I
        im = _I.open(r2.output_path)
        w, h = im.size
        crop = os.path.join(tmp, "crop.jpg")
        im.crop((w // 5, h // 5, w * 4 // 5, h * 4 // 5)).save(crop, "JPEG", quality=80)
        t3 = core.trace_image(crop)
        assert t3["hit"] and t3["hit"]["code"] == r2.code, "crop trace failed"
        pdf = os.path.join(tmp, "report.pdf")
        core.export_evidence_report(t2, pdf, "zh")
        assert os.path.exists(pdf) and os.path.getsize(pdf) > 1000, "pdf failed"
        print("SELFTEST OK", r1.code, r2.code, os.path.getsize(pdf))
        return 0
    except Exception as e:
        print("SELFTEST FAILED:", e)
        traceback.print_exc()
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if "--self-test" in sys.argv:
        sys.exit(run_self_test())
    app = QApplication(sys.argv)
    app.setApplicationName("Mo-Inktrace")
    app.setOrganizationName("Inktrace")
    settings = QSettings("Inktrace", "Inktrace")
    lang = settings.value("lang", "zh")
    if lang not in ("zh", "en"):
        lang = "zh"
    win = MainWindow(lang)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()