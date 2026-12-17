# 墨隐 Mo-Inktrace

![license](https://img.shields.io/github/license/Nanyin520/Mo-Inktrace)
![release](https://img.shields.io/github/v/release/Nanyin520/Mo-Inktrace?include_prereleases)
![platform](https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-0ea5a4)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)

给 PNG / JPEG 图片嵌入**隐形盲水印**的 Windows 桌面工具，面向原创作者、摄影师、设计与内容团队的自证溯源场景：**一人一码**、台账自动记录、截图/裁剪/旋转/镜像/局部遮挡后仍可定位并恢复水印编号，一键导出中英文《电子数据取证报告》PDF。

> **By Nanyin** · GitHub: [@Nanyin520](https://github.com/Nanyin520) · 本工具输出的是技术材料，不构成法律意见。

## 界面截图

![嵌入水印](docs/screenshot-embed.png)
![溯源取证](docs/screenshot-trace.png)
![台账](docs/screenshot-ledger.png)

## 功能特性

- **隐形水印嵌入**：拖拽批量处理 PNG / JPEG；默认保持原格式，也可 PNG ⇄ JPEG 互转；保留 EXIF / ICC 与 RGBA 透明通道；JPEG 自动按质量阶梯（95→85）选择能通过自检且体积不超预算的最高质量。
- **多人分发一人一码**：为每个接收人生成唯一水印编号并写入台账，泄露图可追溯回具体接收人。
- **抗截图与二次处理溯源**：
  - 整图直接提取，自动识别 90° / 180° / 270° 旋转、水平/垂直镜像与转置；
  - 用原图模板做多尺度 NCC 定位，支持**只截一半、窗口截屏、放大/缩小后截图**；
  - 每个水印位按块取中位数投票，**画笔涂抹、马赛克局部遮挡**不超过约一半画面仍可恢复；
  - 命中后自动写入溯源日志。
- **轻量引擎**：水印与配准均为纯 `numpy + Pillow` 实现，不依赖 OpenCV / blind-watermark；界面采用浅色现代风格（左侧深色侧边栏 + 青蓝点缀）。
- **本地台账**：SQLite 存储编号、接收人、渠道、原图/输出 SHA-256、时间与签名；哈希链 + Ed25519 签名，支持完整性校验、CSV 导出、打开数据目录。
  - 记录支持多选：**归档隐藏**（不改哈希链）与**彻底删除**（重建剩余记录哈希链，二次确认并明确警告）；
  - 双击记录打开带水印输出文件，右键可打开输出文件 / 原图 / 所在文件夹。
- **取证报告**：`reportlab` 生成 PDF，包含原图/可疑图、哈希、命中编号、接收人、恢复方式（定位相似度百分比）、签名校验结果与时间局限性声明；导出可选**中文版**或 **English PDF**。
- **双语界面**：默认中文，右上角一键切换 English。
- **完整内置教程**：关于/说明页包含上手指引、删除机制说明、能力边界与已知局限。

## 下载安装

前往 [Releases](https://github.com/Nanyin520/Mo-Inktrace/releases/latest) 下载最新安装包：

- `Mo-Inktrace-Setup-0.1.0.exe`（约 37 MB，Windows 10/11 x64）
- 安装向导支持中文 / English，安装后开始菜单创建「墨隐 Mo-Inktrace」
- 也可下载源码后运行 `run_dev.bat`（需要本机 Python 与依赖）

## 快速使用

1. **嵌入水印**：打开「嵌入水印」页 → 拖入或添加图片 → 填写接收人（如 `XX公司-张三`）、渠道、备注 → 点击「开始嵌入」。输出默认在原图旁的 `watermarked` 文件夹，台账自动新增一行。
2. **溯源取证**：打开「溯源取证」页 → 选择可疑图片 → 点击「开始溯源」。命中后显示水印编号、接收人、原始图片、嵌入登记时间、恢复方式与相似度；可点击右下角导出中英文 PDF 报告。
3. **台账管理**：在「台账」页搜索、校验完整性、导出 CSV、打开台账位置；选中记录后可归档隐藏或彻底删除；双击记录打开输出文件。
4. **切换语言**：点击右上角 `EN` / `中文`。

> 数据默认保存在 `%LOCALAPPDATA%\Inktrace\ledger.db`，可用环境变量 `INKTRACE_DATA_DIR` 覆盖。每台电脑的 `master.key` 与签名私钥由 Windows DPAPI 保护，仅当前 Windows 用户可解密；**迁移或重装系统前请先备份数据目录**。

### 删除记录说明

| 方式 | 行为 | 影响 |
|------|------|------|
| 归档隐藏 | 记录标记 `archived=1`，列表与溯源不再显示 | 哈希链不变，可恢复；用于清理不想再看到的记录 |
| 彻底删除 | 物理删除记录并重建剩余记录哈希链与签名 | 不可恢复；旧报告中的该编号记录将无法再在台账中核验，仅保留输出图片内的盲水印 |

**为什么不建议随意彻底删除？** 台账使用哈希链 + 数字签名保证"记录不可悄悄篡改"：删除中间一条记录会使后续链断裂，因此程序只能重建剩余记录的链。频繁彻底删除也会削弱台账作为取证材料的可信度。日常隐藏请优先使用「归档隐藏」。

## 编号规则

`XXXX-XXX`：6 位随机字符 + 1 位校验位（排除易混字符 `0 O 1 I L`），嵌入时只写入 7 位载荷以提高鲁棒性，台账负责映射到接收人。

## 技术原理

- **水印引擎 v2（`inktrace/wm.py`）**：将图片转为 YCbCr / 灰度，按 `8×8` 分块做 DCT，修改 `(2,1)` 与 `(1,2)` 系数的符号关系嵌入 56 bits（7 字符）载荷；采用冗余重复 + 每水印位按块中位数投票，抵抗局部涂抹、马赛克与压缩。
- **多尺度定位（`inktrace/locate.py`）**：在可疑图中用归一化互相关（NCC）搜索原图水印块，定位截图区域并局部解码；支持局部截图、放大截图、旋转与镜像方向还原。
- **台账（`inktrace/core.py`）**：SQLite + SHA-256 哈希链 + Ed25519 签名，私钥本地加密保存；溯源结果与中英文 PDF 报告由同一套 `format_method` 文案生成。

## 从源码运行

```powershell
git clone https://github.com/Nanyin520/Mo-Inktrace.git
cd Mo-Inktrace
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

或双击 `run_dev.bat` 启动界面，`run_dev_debug.bat` 查看控制台输出。

### 自测与回归

```powershell
python -m inktrace.gui --self-test  # 自检
python tests\test_formats.py        # 格式 / EXIF / 台账
python tests\test_gui.py            # 无界面 GUI 冒烟
python tests\test_screenshot.py     # 局部截图 / 放大截图回归
python tests\test_robustness.py     # 旋转 / 镜像 / 涂抹 / 马赛克回归
python tests\test_ledger_ops.py     # 台账归档/彻底删除、方法文案、双语 PDF
```

回归测试默认使用 `tests/sample_utils.py` 生成的合成图；如需用自己的样本，可设置环境变量 `INKTRACE_TEST_SAMPLE=图片路径`。

### 打包 Windows 安装包

需要 Python 依赖 + [Inno Setup 6](https://jrsoftware.org/isinfo.php)：

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1
```

脚本会先用 PyInstaller 生成目录版程序并裁剪未使用的 Qt 组件，再调用 Inno Setup 生成 `installer/Mo-Inktrace-Setup-0.1.0.exe`。

## 已知限制

- 截图只剩很小一块（远小于半幅）、涂抹或马赛克等遮挡覆盖超过约一半画面、缩到 100px 级或整图重绘可能摧毁水印；水印被毁时仅能给出 pHash 相似度线索，不能单独作为同一性证据。
- 本工具不提供联网存证或可信时间戳；内置时间为本机时间，如用于诉讼，建议结合公证或可信时间戳机构补强时间证据。
- 仅支持 Windows 10/11 x64。
- 安装包未附带任何台账、密钥或测试图片；首次运行时才会在本机生成数据目录。

## 致谢与许可

- 作者：**By Nanyin** · [github.com/Nanyin520](https://github.com/Nanyin520)
- 许可：[MIT License](LICENSE) · Copyright (c) 2026 Nanyin
- 版本记录见 [CHANGELOG.md](CHANGELOG.md)