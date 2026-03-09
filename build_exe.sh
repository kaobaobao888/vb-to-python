#!/bin/sh
# 在 Windows 上交叉打包 exe 需使用 wine + pyinstaller 或 CI；本脚本在 macOS/Linux 下仅做检查与说明
set -e
cd "$(dirname "$0")"
echo "当前环境: $(uname). 生成 exe 请在 Windows 上运行 build_exe.bat 或: pyinstaller build_exe.spec"
pip install -q pyinstaller
python -m PyInstaller build_exe.spec --noconfirm 2>/dev/null || true
if [ -f "dist/VB转Python转换器.exe" ]; then
  echo "已生成: dist/VB转Python转换器.exe"
else
  echo "在非 Windows 下无法生成 .exe，请到 Windows 下执行 build_exe.bat"
fi
