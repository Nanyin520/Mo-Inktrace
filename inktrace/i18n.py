# -*- coding: utf-8 -*-
"""UI strings (zh / en)."""

TEXT = {
    "zh": {
        "app_title": "墨隐 Mo-Inktrace — By Nanyin",
        "app_sub": "给图片加一道看不见的印记 · 可溯源 · 本地离线 · By Nanyin",
        "tab_embed": "嵌入水印",
        "tab_trace": "溯源取证",
        "tab_ledger": "台账",
        "tab_about": "关于 / 说明",
        "lang_menu": "语言 Language",
        "lang_switch": "EN",
        "page_embed_sub": "给图片写入看不见的编号，按接收人自动登记台账",
        "page_trace_sub": "拿可疑截图或局部图片比对原图，找回水印编号",
        "page_ledger_sub": "每次分发都有据可查，哈希链 + 数字签名防篡改",
        "page_about_sub": "使用说明、局限声明与开源信息",
        "card_files": "选择图片",
        "card_info": "登记信息",
        "card_log": "处理日志",
        "card_trace_input": "可疑图片",
        "card_result": "溯源结果",
        "trace_hint": "支持完整图、压缩图、屏幕截图、放大截图、裁剪一半的截图，以及旋转/镜像翻转、局部涂抹或马赛克遮挡后的图片",

        "drop_hint": "把 PNG / JPEG 图片或文件夹拖到这里，或点下方按钮添加",
        "add_files": "添加图片…",
        "add_folder": "添加文件夹…",
        "clear": "清空列表",
        "recipient": "接收人",
        "recipient_ph": "选或填：这张图发给谁（一人一码）",
        "channel": "渠道",
        "channel_ph": "例如：微信 / 客户A / 合作方",
        "note": "备注",
        "note_ph": "可选，记录用途或订单号",
        "out_format": "输出格式",
        "fmt_same": "与原图相同（推荐）",
        "fmt_png": "PNG（无损）",
        "fmt_jpeg": "JPEG（有损，自动控制体积）",
        "out_dir": "输出文件夹",
        "out_dir_ph": "留空 = 原图旁边的 watermarked 文件夹",
        "choose": "选择…",
        "embed_start": "开始嵌入",
        "embedding": "正在嵌入…",
        "embed_done": "完成：{ok} 张成功，{fail} 张失败",
        "embed_line": "✓ {name} → {out}（{src:.0f} KB → {dst:.0f} KB，编号 {code}）",
        "embed_line_jpg": "✓ {name} → {out}（{src:.0f} KB → {dst:.0f} KB，JPEG q{q}，编号 {code}）",
        "embed_warn": "⚠ {name} 输出体积超出预算（{src:.0f} KB → {dst:.0f} KB），已尽量控制",
        "embed_err": "✗ {name}：{err}",
        "need_files": "请先添加图片。",
        "need_recipient": "请填写接收人（一人一码，台账要记录发给谁）。",
        "ledger_auto": "台账已自动更新",

        "pick": "选择可疑图片…",
        "pick_ph": "支持 PNG / JPEG，或任何常见图片",
        "trace_start": "开始溯源",
        "tracing": "正在比对台账、尝试提取…",
        "trace_hit": "命中水印编号：{code}",
        "trace_field_recipient": "接收人",
        "trace_field_original": "原始图片",
        "trace_field_time": "嵌入登记时间",
        "trace_field_method": "恢复方式",
        "trace_field_sha": "可疑图 SHA-256",
        "trace_method_direct": "原样直接提取",
        "trace_method_resize": "按原始尺寸缩放还原",
        "trace_method_locate": "多尺度定位截图区域 + 局部按块提取（定位相似度 {score}）",
        "trace_method_orient": "旋转 / 镜像校正后提取（{detail}）",
        "trace_nohit": "未能提取到水印。",
        "trace_nohit_tip": "可能整张图被重度处理（全图马赛克、极小缩略图），或者这张图没有嵌入过水印。",
        "trace_phash": "感知指纹线索（仅供参考，不能单独作为维权证据）：",
        "trace_phash_line": "· {code}  接收人：{recipient}  指纹距离：{dist}  原图：{src}",
        "export_pdf": "导出取证报告 PDF…",
        "exported": "报告已保存：{path}",
        "export_choose_lang": "选择报告语言",
        "export_choose_text": "要导出中文版还是英文版《电子数据取证报告》？",
        "export_btn_zh": "中文版 PDF",
        "export_btn_en": "English PDF",
        "cancel": "取消",
        "trace_first": "先选一张可疑图片。",

        "ledger_refresh": "刷新",
        "open_ledger": "打开台账位置",
        "ledger_delete": "删除记录",
        "ledger_load_hint": "{n} 条记录 · 双击打开输出文件 · 右键更多操作",
        "ledger_search_ph": "搜索编号 / 接收人 / 文件名…",
        "ledger_export": "导出 CSV…",
        "ledger_verify": "校验台账完整性",
        "ledger_ok": "台账完整：{n} 条记录，哈希链与签名校验通过。",
        "ledger_bad": "台账校验未通过：{err}",
        "ledger_empty": "台账还是空的。嵌入一张图会自动记录。",
        "ledger_saved": "已导出：{path}",
        "del_title": "删除台账记录",
        "del_body": "已选择 {n} 条记录。\n\n• 归档隐藏（推荐）：记录不再显示、不参与搜索和溯源，但仍保留在数据库中，不破坏哈希链与签名，完整性校验照常通过。\n• 彻底删除（不推荐）：从数据库物理删除并重算后续记录的哈希链和签名，不可恢复；之前导出的报告或校验结果可能对不上。\n\n两种方式都不会删除原图和输出图片。请选择处理方式：",
        "del_archive": "归档隐藏（推荐）",
        "del_permanent": "彻底删除（不推荐）",
        "del_perm_title": "确认彻底删除",
        "del_perm_body": "彻底删除 {n} 条记录后会重写剩余记录的哈希链和签名，旧报告中的签名校验可能失效，且无法恢复。\n\n不会删除原图和输出图片。确定继续吗？",
        "del_select_first": "请先在台账中选择要删除的记录（可按住 Ctrl / Shift 多选）。",
        "del_archived_ok": "已归档隐藏 {n} 条记录（不参与列表与溯源，哈希链保持完整）。",
        "del_deleted_ok": "已彻底删除 {n} 条记录，并重建剩余台账的哈希链与签名。",
        "file_missing": "文件不存在：\n{path}\n可能已被移动或删除。",
        "ctx_open_output": "打开输出文件",
        "ctx_open_source": "打开原图",
        "ctx_open_folder": "打开输出文件所在文件夹",
        "col_code": "水印编号",
        "col_recipient": "接收人",
        "col_source": "原图",
        "col_output": "输出文件",
        "col_time": "嵌入时间",

        "about_text": (
            "<h3>墨隐 Mo-Inktrace {ver}</h3>"
            "<p><b>作者：</b>By Nanyin　｜　<b>GitHub：</b><a href='https://github.com/Nanyin520'>https://github.com/Nanyin520</a></p>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>一、使用教程</h4>"
            "<ol>"
            "<li><b>嵌入水印：</b>进入“嵌入水印”，把 PNG / JPEG 图片或文件夹拖进虚线框（也可点“添加图片… / 添加文件夹…”）。填写<b>接收人</b>（一人一码，例如“XX公司-张三”），渠道和备注可选；输出格式默认“与原图相同”，也支持 PNG 与 JPEG 互转；输出文件夹留空时会在原图旁生成 watermarked 文件夹。点击“开始嵌入”，原图不会被修改，台账会自动新增记录。</li>"
            "<li><b>溯源取证：</b>进入“溯源取证”，选择可疑图片（完整图、压缩图、截图、放大/裁剪图、旋转或镜像图、局部涂抹或马赛克图都可以），点击“开始溯源”。命中后会显示水印编号、接收人、原图路径、嵌入时间和恢复方式；点击“导出取证报告 PDF…”可选择导出中文版或英文版（English PDF）报告。</li>"
            "<li><b>管理台账：</b>进入“台账”，可搜索、导出 CSV、校验台账完整性。双击一行会打开该记录对应的带水印输出文件；右键一行可打开原图或输出文件所在文件夹；右上角“打开台账位置”会打开本机数据目录（ledger.db、密钥等），建议定期备份整个目录。</li>"
            "<li><b>删除记录：</b>在台账选中一行或多行（Ctrl / Shift 多选），点击“删除记录”，选择“归档隐藏”或“彻底删除”。</li>"
            "</ol>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>二、为什么不能随便删除记录？</h4>"
            "<p>台账不是普通表格：每条记录都把上一条记录的哈希值写进自己体内，形成<b>哈希链</b>，并用本机私钥签名防篡改。如果直接从数据库删掉中间一条，后面所有记录的链都会断开，“校验台账完整性”会失败，也难以自证台账没有被改过。</p>"
            "<p><b>归档隐藏（推荐）：</b>记录不再显示、不参与搜索和溯源，但原件仍留在数据库里，哈希链和签名保持完整，校验照常通过；适合清理用不到但不想破坏台账的记录。</p>"
            "<p><b>彻底删除（不推荐）：</b>记录从数据库物理删除且<b>不可恢复</b>；程序会重算剩余记录的哈希链和签名，因此之前导出过的报告或校验结果可能对不上，台账的历史可验证性会受影响。仅建议删除测试记录或确认不再用于举证的记录。两种删除都<b>不会</b>删除原图和输出图片。</p>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>三、它做什么与能力边界</h4>"
            "<p><b>它做什么：</b>给 PNG / JPEG 图片嵌入看不见的盲水印，并把每次分发自动记入本机台账。图片经局部截图（保留约一半及以上画面）、窗口截屏、放大或缩小后截图、转发压缩、裁剪、90°/180°/270° 旋转、镜像翻转，以及局部涂抹、马赛克遮挡后，仍可在持有原图的前提下找回编号，定位到具体接收人。</p>"
            "<p><b>一人一码：</b>每张图发给每个人，都会生成独立编号；台账自动记录接收人、原图哈希、输出哈希和嵌入时间。<b>本地离线：</b>不联网、不上传，台账存放在本机用户目录，密钥由 Windows 账户保护。</p>"
            "<p><b style='color:#C0504D'>必须如实告知你的局限性：</b></p>"
            "<ul>"
            "<li><b>时间：</b>本工具的嵌入时间是本机时间，没有接入可信时间戳或第三方存证，单独用它无法向法庭证明“我几点嵌入的”。建议同时保留首次发布记录，必要时自行到公证处或可信时间戳机构做存证。</li>"
            "<li><b>破坏边界：</b>截图只剩很小一块（远小于半幅）、涂抹或马赛克等遮挡覆盖超过约一半画面、缩到极小尺寸（如 100 像素）、整图重绘会摧毁水印；</li>"
            "<li>水印被毁时，程序会给出“感知指纹线索”，它只能提示可能同源，<b>不能</b>单独作为同一性证据。</li>"
            "<li>本工具产出的是技术材料，不构成法律意见；正式维权请咨询专业律师。</li>"
            "</ul>"
            "<p><b>开源协议：</b>MIT。源码与算法公开，安全性依赖每台电脑独立的随机密钥，而不是隐藏算法。</p>"
        ),
        "ok": "好",
        "error": "出错了",
        "info": "提示",
        "yes": "是",
        "no": "否",
    },
    "en": {
        "app_title": "Mo-Inktrace — By Nanyin",
        "app_sub": "An invisible mark on your images · traceable · fully offline · By Nanyin",
        "tab_embed": "Embed",
        "tab_trace": "Trace",
        "tab_ledger": "Ledger",
        "tab_about": "About",
        "lang_menu": "Language",
        "lang_switch": "中文",
        "page_embed_sub": "Write an invisible code into images and log each recipient automatically",
        "page_trace_sub": "Match a suspect screenshot or crop against the original and recover the code",
        "page_ledger_sub": "Every distribution on record, protected by a hash chain and signatures",
        "page_about_sub": "Usage notes, limitations and open-source info",
        "card_files": "Select images",
        "card_info": "Distribution details",
        "card_log": "Activity log",
        "card_trace_input": "Suspect image",
        "card_result": "Result",
        "trace_hint": "Supports full images, compressed copies, screenshots, zoomed screenshots, half-cropped screenshots, rotated or mirrored images, and images with partial brush strokes or mosaic",

        "drop_hint": "Drop PNG / JPEG files or a folder here, or use the buttons below",
        "add_files": "Add images…",
        "add_folder": "Add folder…",
        "clear": "Clear list",
        "recipient": "Recipient",
        "recipient_ph": "Pick or type who receives this image (unique code per person)",
        "channel": "Channel",
        "channel_ph": "e.g. WeChat / Client A / Partner",
        "note": "Note",
        "note_ph": "Optional: purpose or order number",
        "out_format": "Output format",
        "fmt_same": "Same as source (recommended)",
        "fmt_png": "PNG (lossless)",
        "fmt_jpeg": "JPEG (lossy, size-controlled)",
        "out_dir": "Output folder",
        "out_dir_ph": "Empty = 'watermarked' folder next to the source",
        "choose": "Choose…",
        "embed_start": "Start embedding",
        "embedding": "Embedding…",
        "embed_done": "Done: {ok} succeeded, {fail} failed",
        "embed_line": "✓ {name} → {out} ({src:.0f} KB → {dst:.0f} KB, code {code})",
        "embed_line_jpg": "✓ {name} → {out} ({src:.0f} KB → {dst:.0f} KB, JPEG q{q}, code {code})",
        "embed_warn": "⚠ {name}: output exceeds size budget ({src:.0f} KB → {dst:.0f} KB)",
        "embed_err": "✗ {name}: {err}",
        "need_files": "Add some images first.",
        "need_recipient": "Enter a recipient (unique code per person must be recorded in the ledger).",
        "ledger_auto": "Ledger updated automatically",

        "pick": "Choose suspect image…",
        "pick_ph": "PNG / JPEG or any common image",
        "trace_start": "Run trace",
        "tracing": "Checking ledger and extracting…",
        "trace_hit": "Matched watermark code: {code}",
        "trace_field_recipient": "Recipient",
        "trace_field_original": "Original image",
        "trace_field_time": "Registered at",
        "trace_field_method": "Recovery method",
        "trace_field_sha": "Suspect SHA-256",
        "trace_method_direct": "Extracted as-is",
        "trace_method_resize": "Restored to original size, then extracted",
        "trace_method_locate": "Multi-scale screenshot registration + partial block decoding (location similarity {score})",
        "trace_method_orient": "Extracted after rotation / mirror correction ({detail})",
        "trace_nohit": "No watermark could be extracted.",
        "trace_nohit_tip": "The image may have been heavily destroyed (full mosaic, tiny thumbnail), or it never carried a mark.",
        "trace_phash": "Perceptual-hash leads (a lead only, NOT standalone evidence):",
        "trace_phash_line": "· {code}  recipient: {recipient}  distance: {dist}  source: {src}",
        "export_pdf": "Export evidence report (PDF)…",
        "exported": "Report saved: {path}",
        "export_choose_lang": "Choose report language",
        "export_choose_text": "Export the Digital Evidence Report in Chinese or English?",
        "export_btn_zh": "中文版 PDF",
        "export_btn_en": "English PDF",
        "cancel": "Cancel",
        "trace_first": "Choose a suspect image first.",

        "ledger_refresh": "Refresh",
        "open_ledger": "Open ledger folder",
        "ledger_delete": "Delete records",
        "ledger_load_hint": "{n} records · double-click to open output · right-click for more",
        "ledger_search_ph": "Search code / recipient / filename…",
        "ledger_export": "Export CSV…",
        "ledger_verify": "Verify ledger integrity",
        "ledger_ok": "Ledger intact: {n} records, hash chain and signatures verified.",
        "ledger_bad": "Ledger verification FAILED: {err}",
        "ledger_empty": "The ledger is empty. Embedding an image records it here automatically.",
        "ledger_saved": "Exported: {path}",
        "del_title": "Delete ledger records",
        "del_body": "{n} record(s) selected.\n\n• Archive (recommended): hidden from the list, search and tracing, but kept in the database — the hash chain and signatures stay intact and verification still passes.\n• Delete permanently (not recommended): physically removed and the hash chain + signatures of later records are rebuilt; irreversible, and previously exported reports or verification results may no longer match.\n\nNeither option deletes original or output image files. Choose how to proceed:",
        "del_archive": "Archive (recommended)",
        "del_permanent": "Delete permanently (not recommended)",
        "del_perm_title": "Confirm permanent deletion",
        "del_perm_body": "Permanently deleting {n} record(s) will rewrite the hash chain and signatures of the remaining ledger. Old reports may no longer verify, and deletion cannot be undone.\n\nOriginal and output image files are not deleted. Continue?",
        "del_select_first": "Select the record(s) to delete first (Ctrl / Shift for multiple selection).",
        "del_archived_ok": "Archived {n} record(s) (hidden from list and tracing; hash chain intact).",
        "del_deleted_ok": "Permanently deleted {n} record(s) and rebuilt the remaining hash chain and signatures.",
        "file_missing": "File not found:\n{path}\nIt may have been moved or deleted.",
        "ctx_open_output": "Open output file",
        "ctx_open_source": "Open original image",
        "ctx_open_folder": "Open output folder",
        "col_code": "Code",
        "col_recipient": "Recipient",
        "col_source": "Source",
        "col_output": "Output",
        "col_time": "Embedded at",

        "about_text": (
            "<h3>Mo-Inktrace {ver}</h3>"
            "<p><b>Author:</b> By Nanyin &nbsp;|&nbsp; <b>GitHub:</b> <a href='https://github.com/Nanyin520'>https://github.com/Nanyin520</a></p>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>1. Quick start guide</h4>"
            "<ol>"
            "<li><b>Embed:</b> open <i>Embed</i>, drag PNG / JPEG files or a folder into the dashed area (or use <i>Add images… / Add folder…</i>). Fill in the <b>recipient</b> (one code per person, e.g. “Acme-John”); channel and note are optional. Output format defaults to <i>Same as source</i> and also supports PNG ⇄ JPEG conversion; leave the output folder empty to create a <i>watermarked</i> folder beside the source. Click <i>Start embedding</i> — original files are untouched and the ledger is updated automatically.</li>"
            "<li><b>Trace:</b> open <i>Trace</i>, choose a suspect image (full image, compressed copy, screenshot, zoomed/cropped screenshot, rotated or mirrored image, partially brushed or mosaicked image all work) and click <i>Run trace</i>. On a hit you will see the code, recipient, original path, registration time and recovery method. Click <i>Export evidence report (PDF)…</i> to export either a Chinese or English report.</li>"
            "<li><b>Ledger:</b> open <i>Ledger</i> to search, export CSV or verify integrity. Double-click a row to open the watermarked output file; right-click a row to open the original image or the output folder; <i>Open ledger folder</i> in the top-right opens the local data folder (ledger.db, keys, etc.) — back it up regularly.</li>"
            "<li><b>Deleting records:</b> select one or more rows in the ledger (Ctrl / Shift), click <i>Delete records</i> and choose <i>Archive</i> or <i>Delete permanently</i>.</li>"
            "</ol>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>2. Why can't ledger records just be deleted?</h4>"
            "<p>The ledger is not a plain table: every record embeds the previous record's hash (a <b>hash chain</b>) and is signed with this machine's private key to detect tampering. Physically removing a middle record would break the chain for every later record, so <i>Verify ledger integrity</i> would fail and the ledger could no longer prove it was not altered.</p>"
            "<p><b>Archive (recommended):</b> hides the record from the list, search and tracing while keeping the row in the database; the hash chain and signatures stay intact and verification still passes.</p>"
            "<p><b>Delete permanently (not recommended):</b> physically removes the record and is <b>irreversible</b>; the app rebuilds the hash chain and signatures of the remaining records, so previously exported reports or verification results may no longer match and the historical verifiability of the ledger is reduced. Use it only for test records or records you are sure you will never use as evidence. Neither option deletes original or output image files.</p>"
            "<h4 style='color:#127A82; margin-bottom:2px;'>3. What it does & limits</h4>"
            "<p><b>What it does:</b> embeds an invisible blind watermark into PNG / JPEG images and automatically records each distribution in a local ledger. After a partial screenshot (about half or more of the frame kept), window capture, enlarged or reduced screenshot, recompression, crop, 90°/180°/270° rotation, mirror flip, or partial brush/mosaic covering, the app can recover the code — with the original file at hand — to identify the recipient.</p>"
            "<p><b>One person, one code:</b> each image sent to each recipient gets its own code; the ledger stores recipient, source hash, output hash and time automatically. <b>Offline:</b> no network, no upload. The ledger lives in your local user folder; keys are protected by your Windows account.</p>"
            "<p><b style='color:#C0504D'>Limitations you must be told about:</b></p>"
            "<ul>"
            "<li><b>Time:</b> the registration time is local system time. No trusted timestamp or third-party notarization is built in, so this tool alone cannot prove to a court when you embedded the mark. Keep your first-publication records and, if needed, obtain a trusted timestamp or notarization yourself.</li>"
            "<li><b>Destruction boundary:</b> a screenshot with only a tiny fragment left (far less than half), brush/mosaic covering over about half of the frame, extreme thumbnails (e.g. 100 px) or repainting can destroy the watermark.</li>"
            "<li>When the mark is destroyed, the app shows perceptual-hash leads — a lead only, <b>not</b> standalone evidence of identity.</li>"
            "<li>The output is technical material, not legal advice. Consult a lawyer for formal enforcement.</li>"
            "</ul>"
            "<p><b>License:</b> MIT. Source and algorithm are public; security rests on a per-machine random key, not on hiding the algorithm.</p>"
        ),
        "ok": "OK",
        "error": "Error",
        "info": "Notice",
        "yes": "Yes",
        "no": "No",
    },
}


def t(lang: str, key: str) -> str:
    return TEXT.get(lang, TEXT["zh"]).get(key, TEXT["zh"].get(key, key))