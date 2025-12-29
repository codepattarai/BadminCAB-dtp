# -*- mode: python ; coding: utf-8 -*-
####################################################################################################################################
#   Version Date            Prod.Own    Code    Description
####################################################################################################################################
#   27      21-Dec-2025     S.K.Sami    Claude  Updated for PyInstaller 6.17.0 - uses _internal instead of bin
####################################################################################################################################

import sys
import os

block_cipher = None

# Determine icon path
icon_path = 'static/BadminPorul.ico'

a = Analysis(
    ['wsgi.py'],
    pathex=[],
    binaries=[],
    datas=[
        # PyInstaller 6.x automatically places these in _internal/
        ('templates', 'templates'),
        ('static', 'static'),
    ],
    hiddenimports=[
        'jwt',
        'cryptography',
        'requests',
        'waitress',
        'license_manager',
        'report_manager',
        'accounts_manager',
        'accounts_import_export',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['pyi_rth_badmincab.py'],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='BadminCAB',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Set to True for debug console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='BadminPorul.ico' if os.path.exists('BadminPorul.ico') else None
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='BadminCAB',
)