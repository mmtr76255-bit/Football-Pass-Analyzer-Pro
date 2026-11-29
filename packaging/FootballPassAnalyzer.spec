
# PyInstaller spec; run from repository root on Windows x64.
from PyInstaller.utils.hooks import collect_all
from pathlib import Path

root = Path(SPECPATH).parent
app = root / 'Football_Pass_Analyzer_Pro_v26_9.py'
model = root / 'yolov8n.pt'
logo = root / 'Coach_Evolution_Logo.png'

datas = [(str(model), '.')]
if logo.exists():
    datas.append((str(logo), '.'))

binaries = []
hiddenimports = [
    'cv2',
    'numpy',
    'openpyxl',
    'reportlab',
    'arabic_reshaper',
    'bidi',
    'bidi.algorithm',
    'ultralytics',
    'ultralytics.nn',
    'ultralytics.models',
    'ultralytics.trackers',
    'torch',
    'torchvision',
    'PIL',
    'yaml',
    'requests',
    'tqdm',
    'scipy',
    'backports',
    'backports.tarfile',
]

packages = [
    'ultralytics',
    'torch',
    'torchvision',
    'cv2',
    'numpy',
    'openpyxl',
    'reportlab',
    'arabic_reshaper',
    'bidi',
    'PIL',
    'yaml',
    'requests',
    'tqdm',
    'scipy',
    'backports.tarfile',
]

for package in packages:
    try:
        d, b, h = collect_all(package)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception as exc:
        print(f'WARNING: collect_all({package}) skipped: {exc}')

a = Analysis(
    [str(app)],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'PyQt5',
        'PyQt6',
        'PySide2',
        'PySide6',
        'matplotlib',
        'jupyter',
        'notebook',
    ],
    noarchive=False,
    optimize=1,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='FootballPassAnalyzerPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='FootballPassAnalyzerPro',
)
