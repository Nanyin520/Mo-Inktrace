import os, sys, tempfile, time
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["INKTRACE_DATA_DIR"] = tempfile.mkdtemp(prefix="inktrace_gui_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from PySide6.QtWidgets import QApplication
from inktrace.gui import MainWindow

app = QApplication(sys.argv)
tmp = tempfile.mkdtemp()
src = os.path.join(tmp, "photo.png")
arr = (np.random.default_rng(3).random((300, 500, 3)) * 255).astype("uint8")
Image.fromarray(arr).save(src)

for lang in ("zh", "en"):
    w = MainWindow(lang)
    w.show()
    app.processEvents()
    nav = [b.text() for b in w.nav_btns]
    titles = [m[0] for m in w.page_meta]
    print("LANG", lang, "NAV", nav, "PAGES", w.stack.count(), "TITLE0", w.page_title.text())
    assert w.stack.count() == 4 and len(nav) == 4
    w.set_page(1)
    app.processEvents()
    assert w.stack.currentIndex() == 1 and w.page_title.text() == titles[1]
    w.close()

w = MainWindow("zh")
w.show()
w.add_paths([src])
w.recipient.setEditText("客户A")
w.format_combo.setCurrentIndex(0)
w.start_embed()
t0 = time.time()
while w.worker.isRunning() and time.time() - t0 < 120:
    app.processEvents()
    time.sleep(0.05)
app.processEvents()
print("EMBED LOG:", w.embed_log.toPlainText().replace("\n", " | "))
print("LEDGER ROWS:", w.table.rowCount())
assert w.table.rowCount() == 1
w.close()
print("GUI TEST OK")