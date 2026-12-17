# -*- coding: utf-8 -*-
"""Ledger archive/delete, method formatting and bilingual PDF export."""
import os, sys, tempfile
os.environ["INKTRACE_DATA_DIR"] = tempfile.mkdtemp(prefix="inktrace_ops_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from inktrace import core

tmp = tempfile.mkdtemp(prefix="ops_")
codes = []
for i in range(3):
    src = os.path.join(tmp, "src%d.png" % i)
    arr = (np.random.default_rng(100 + i).random((240, 360, 3)) * 255).astype("uint8")
    Image.fromarray(arr).save(src)
    res = core.embed_image(src, recipient="R%d" % i, out_format="png", out_dir=tmp)
    codes.append(res.code)

recs = core.list_records()
assert len(recs) == 3
assert core.verify_ledger()["ok"]

# archive middle record: hidden from list/recipients/trace, chain stays valid
mid = [r for r in recs if r["code"] == codes[1]][0]
n = core.archive_records([mid["id"]])
assert n == 1
active_codes = [r["code"] for r in core.list_records()]
assert codes[1] not in active_codes and len(active_codes) == 2
assert "R1" not in core.list_recipients()
v = core.verify_ledger()
assert v["ok"] and v["count"] == 3, v
# archived record must not be traceable
r = core.trace_image(os.path.join(tmp, "src1_wm.png"))
assert r["hit"] is None, "archived record was still traced"

# permanent delete: physically removed, remaining chain rebuilt and valid
last_rec = core.list_records()[0]
n = core.delete_records_permanent([last_rec["id"]])
assert n == 1
remaining = core.list_records(include_archived=True)
assert len(remaining) == 2
assert all(x["code"] != last_rec["code"] for x in remaining)
v = core.verify_ledger()
assert v["ok"] and v["count"] == 2, v

# method formatting: similarity shown as percentage
zh = core.format_method("locate:B:117:167:843:1049:0.994", "zh")
en = core.format_method("locate:B:117:167:843:1049:0.994", "en")
assert "99.4%" in zh and "0.994" not in zh, zh
assert "99.4%" in en and "location similarity" in en, en
assert "旋转 180°" in core.format_method("orient:rot180", "zh")
assert "rotated 180°" in core.format_method("orient:rot180", "en")
assert core.format_method("direct", "zh") == "原样直接提取"

# bilingual PDF reports
tr = {
    "hit": {"code": codes[0], "recipient": "R0", "channel": "ch", "note": "n",
            "source_path": os.path.join(tmp, "src0.png"), "source_sha256": "a" * 64,
            "created_at": "2026-12-17 21:00:00"},
    "method": "locate:B:117:167:843:1049:0.994",
    "suspect": {"suspect": os.path.join(tmp, "src0_wm.png"), "sha256": "b" * 64,
                "size": os.path.getsize(os.path.join(tmp, "src0_wm.png")),
                "width": 360, "height": 240},
    "phash_candidates": [],
}
p_zh = os.path.join(tmp, "report_zh.pdf")
p_en = os.path.join(tmp, "report_en.pdf")
core.export_evidence_report(tr, p_zh, "zh")
core.export_evidence_report(tr, p_en, "en")
for p in (p_zh, p_en):
    assert os.path.exists(p) and os.path.getsize(p) > 2000, p
print("LEDGER OPS TEST OK", v, os.path.getsize(p_zh), os.path.getsize(p_en))