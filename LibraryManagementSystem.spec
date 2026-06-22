# -*- mode: python ; coding: utf-8 -*-
#
# PyInstaller spec file for Library Management System
#
# Build command:
#   pyinstaller LibraryManagementSystem.spec
#
# This produces a single self-contained .exe in the dist/ folder.

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[],
    hiddenimports=[
        'database',
        'database.db_manager',
        'logic',
        'logic.auth',
        'logic.book_manager',
        'logic.member_manager',
        'logic.transaction_manager',
        'logic.report_manager',
        'gui',
        'gui.dashboard',
        'gui.book_screen',
        'gui.member_screen',
        'gui.issue_return_screen',
        'gui.reports_screen',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher,
)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='LibraryManagementSystem',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,        # <-- hides the black CMD window
    icon=None,            # set to 'icon.ico' if you add one
)
