@echo off
chcp 65001 >nul
echo 正在打包 VB 转 Python 转换器为 exe ...
cd /d "%~dp0"
if not exist "venv" (
    echo 未检测到 venv，使用当前 Python。
    python -m pip install pyinstaller -q
) else (
    call venv\Scripts\activate
    pip install pyinstaller -q
)
python -m PyInstaller build_exe.spec --noconfirm
if %ERRORLEVEL% equ 0 (
    echo.
    echo 打包完成。exe 位于: dist\VB转Python转换器.exe
) else (
    echo 打包失败。
    exit /b 1
)
