# VB 转 Python 转换器

将 Visual Basic (VB6/VBA) 代码转换为 Python 的桌面工具，可打包为 Windows 单文件 exe。

## 功能

- **语法转换**：Dim、If/Then/Else、For/Next、Do/Loop、Sub/Function、Select Case、While/Wend 等
- **函数映射**：Len、Trim、Left/Right/Mid、UCase/LCase、MsgBox → print 等
- **界面**：左侧输入 VB 代码，右侧输出 Python；支持打开 .vb/.bas/.frm 和保存 .py

## 本地运行（不打包）

```bash
# 建议使用虚拟环境
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

pip install -r requirements.txt   # 仅打包时需要 PyInstaller，运行可不装
python app.py
```

## 打包成 exe（在 Windows 下进行）

1. 安装 Python 3.8+，进入项目目录。
2. 双击运行 `build_exe.bat`，或在命令行执行：
   ```cmd
   build_exe.bat
   ```
   或手动：
   ```cmd
   pip install pyinstaller
   pyinstaller build_exe.spec --noconfirm
   ```
3. 生成的 exe 路径：`dist\VB转Python转换器.exe`。

将 `dist\VB转Python转换器.exe` 分发给用户即可，无需安装 Python。

## 做成分步安装包（可选）

若需要“安装向导”形式的安装包（下一步、选择目录、创建快捷方式等），可在生成 exe 后使用：

- **Inno Setup**：编写 `.iss` 脚本，将 `VB转Python转换器.exe` 打包成 `VB转Python转换器_Setup.exe`。
- **NSIS**：类似，用 NSIS 脚本制作安装程序。

本仓库已提供单文件 exe 的生成方式；安装包为可选增强。

## 项目结构

```
.
├── app.py              # 图形界面入口
├── vb_to_python/       # 转换核心
│   ├── __init__.py
│   └── converter.py
├── requirements.txt
├── build_exe.spec      # PyInstaller 配置
├── build_exe.bat       # Windows 一键打包
├── build_exe.sh        # macOS/Linux 提示脚本
└── README.md
```

## 说明

- 转换结果为机械映射，复杂逻辑、API 调用、第三方控件等需人工核对与补全。
- exe 仅在 Windows 下可运行；在 macOS/Linux 下请直接使用 `python app.py`。
