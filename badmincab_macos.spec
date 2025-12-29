# -*- mode: python ; coding: utf-8 -*-
####################################################################################################################################
#   BadminCAB macOS Build Spec
#   Creates a macOS .app bundle
####################################################################################################################################

import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all necessary data files
datas = [
    ('templates', 'templates'),
    ('static', 'static'),
    ('Players.csv', '.'),
    ('Teams.csv', '.'),
]

# Hidden imports needed for the app
hiddenimports = [
    'jwt',
    'cryptography',
    'cryptography.hazmat.backends',
    'cryptography.hazmat.backends.openssl',
    'requests',
    'waitress',
    'license_manager',
    'report_manager',
    'flask',
    'flask.json',
    'jinja2',
    'werkzeug',
    'click',
    'itsdangerous',
]

# Analysis
a = Analysis(
    ['wsgi.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['pyi_rth_badmincab.py'],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
    ],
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
    console=False,  # No console window on macOS
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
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

app = BUNDLE(
    coll,
    name='BadminCAB.app',
    icon='static/icon.icns',  # macOS requires .icns format
    bundle_identifier='com.badmiporul.badmincab',
    version='1.0.0',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSHighResolutionCapable': 'True',
        'LSMinimumSystemVersion': '10.13',
        'CFBundleDisplayName': 'BadminCAB',
        'CFBundleName': 'BadminCAB',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleVersion': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2025 BadmiPorul. All rights reserved.',
        'LSApplicationCategoryType': 'public.app-category.sports',
        'NSAppleEventsUsageDescription': 'BadminCAB needs to open web browser for the interface.',
        'NSAppTransportSecurity': {
            'NSAllowsArbitraryLoads': True,
            'NSAllowsLocalNetworking': True,
        },
    },
)
