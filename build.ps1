# Build Mo-Inktrace (PyInstaller onedir) + Windows installer (Inno Setup)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Modules not used by the app (keeps the bundle lean: no OpenCV / blind_watermark / extra Qt modules)
$excludes = @(
  "cv2", "blind_watermark", "pywt", "scipy", "matplotlib", "tkinter", "unittest", "pydoc",
  "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickWidgets",
  "PySide6.QtQuick3D", "PySide6.QtSql", "PySide6.QtOpenGL", "PySide6.QtOpenGLWidgets",
  "PySide6.QtSvg", "PySide6.QtSvgWidgets", "PySide6.QtTest", "PySide6.QtDBus",
  "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets", "PySide6.QtWebEngineCore",
  "PySide6.QtWebEngineWidgets", "PySide6.QtPrintSupport", "PySide6.QtXml",
  "PySide6.QtUiTools", "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtCharts"
)
$exArgs = @()
foreach ($m in $excludes) { $exArgs += "--exclude-module"; $exArgs += $m }

Write-Host "[1/2] PyInstaller build..."
python -m PyInstaller --noconfirm --clean --windowed --onedir --name Mo-Inktrace `
  --icon assets\icon.ico --add-data "assets;assets" `
  @exArgs main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

# PySide6 hook copies every Qt module; drop what a pure QtWidgets app never loads.
$d = Join-Path $PSScriptRoot "dist\Mo-Inktrace"
$py = Join-Path $d "_internal\PySide6"
foreach ($f in @("opengl32sw.dll", "Qt6Network.dll", "Qt6OpenGL.dll", "Qt6Pdf.dll",
                 "Qt6Qml.dll", "Qt6QmlMeta.dll", "Qt6QmlModels.dll", "Qt6QmlWorkerScript.dll",
                 "Qt6Quick.dll", "Qt6Svg.dll", "Qt6VirtualKeyboard.dll")) {
  Remove-Item -LiteralPath (Join-Path $py $f) -Force -ErrorAction SilentlyContinue
}
foreach ($sub in @("translations", "platforminputcontexts")) {
  Remove-Item -Recurse -Force (Join-Path $py $sub) -ErrorAction SilentlyContinue
}
foreach ($rel in @("plugins\platforms\qdirect2d.dll", "plugins\platforms\qminimal.dll",
                   "plugins\platforms\qoffscreen.dll", "plugins\iconengines\qsvgicon.dll",
                   "plugins\generic\qtuiotouchplugin.dll", "plugins\imageformats\qpdf.dll",
                   "plugins\imageformats\qsvg.dll", "plugins\imageformats\qtga.dll",
                   "plugins\imageformats\qicns.dll", "plugins\imageformats\qwbmp.dll")) {
  Remove-Item -Force (Join-Path $py $rel) -ErrorAction SilentlyContinue
}

Write-Host "[2/2] Inno Setup build..."
$isccCandidates = @(
  (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
  (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe"),
  "E:\InnoSetup\ISCC.exe"
)
$iscc = $isccCandidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $iscc) {
  $cmd = Get-Command iscc -ErrorAction SilentlyContinue
  if ($cmd) { $iscc = $cmd.Source }
}
if (-not $iscc) { throw "ISCC.exe not found. Install Inno Setup first." }
& $iscc installer.iss
if ($LASTEXITCODE -ne 0) { throw "ISCC failed" }
Write-Host "Done: $PSScriptRoot\installer\Mo-Inktrace-Setup-0.1.0.exe"