# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置：生成单个 exe
# 用法: pyinstaller build_exe.spec（需在项目根目录执行）

import os
block_cipher = None

# 将本地 vb_to_python 包加入打包（Tree 会复制该目录下所有文件）
spec_dir = os.path.dirname(os.path.abspath(SPEC))
vb_pkg = os.path.join(spec_dir, 'vb_to_python')
from PyInstaller.building.datastruct import Tree
datas = Tree(vb_pkg, prefix='vb_to_python') if os.path.isdir(vb_pkg) else []
# 确保打包后能作为包被导入：把 vb_to_python 放到运行时路径
hiddenimports = ['vb_to_python', 'vb_to_python.converter']

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VB转Python转换器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可指定 .ico 路径
)
