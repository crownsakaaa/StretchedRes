# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ['src/stretchdesk/main.py'],
    pathex=['src'],
    binaries=[],
    datas=[],
    hiddenimports=[
        'stretchdesk',
        'stretchdesk.models',
        'stretchdesk.models.display_mode',
        'stretchdesk.services',
        'stretchdesk.services.windows_api',
        'stretchdesk.services.display_service',
        'stretchdesk.services.gpu_detection',
        'stretchdesk.services.recovery_service',
        'stretchdesk.services.scaling_guide',
        'stretchdesk.storage',
        'stretchdesk.storage.settings_store',
        'stretchdesk.ui',
        'stretchdesk.ui.styles',
        'stretchdesk.ui.revert_dialog',
        'stretchdesk.ui.scaling_guide_dialog',
        'stretchdesk.ui.settings_dialog',
        'stretchdesk.ui.display_panel',
        'stretchdesk.ui.main_window',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'unittest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='StretchDesk',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
