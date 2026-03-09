# -*- coding: utf-8 -*-
"""
VB 转 Python 桌面应用入口

使用 tkinter 实现图形界面，支持：
- 文本框输入 VB 代码并一键转换为 Python
- 从文件加载 VB 代码
- 将转换结果保存为 .py 文件
- 打包为 exe 时无需额外 GUI 依赖（tkinter 随 Python 内置）
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import os

# 兼容直接运行与 PyInstaller 打包后运行
import sys
import os
if getattr(sys, "frozen", False):
    _base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    _base = os.path.dirname(os.path.abspath(__file__))
if _base not in sys.path:
    sys.path.insert(0, _base)
from vb_to_python import convert_vb_to_python


def do_convert():
    """从上方文本框读取 VB 代码，转换后写入下方文本框。"""
    vb_code = text_vb.get("1.0", tk.END)
    try:
        python_code = convert_vb_to_python(vb_code)
        text_python.delete("1.0", tk.END)
        text_python.insert("1.0", python_code)
    except Exception as e:
        messagebox.showerror("转换错误", str(e))


def load_file():
    """打开文件选择对话框，将选中文件内容加载到 VB 文本框。"""
    path = filedialog.askopenfilename(
        title="选择 VB 源文件",
        filetypes=[("VB/文本", "*.vb;*.bas;*.frm;*.txt"), ("所有文件", "*.*")],
    )
    if not path:
        return
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        text_vb.delete("1.0", tk.END)
        text_vb.insert("1.0", content)
    except Exception as e:
        messagebox.showerror("打开失败", str(e))


def save_file():
    """将下方 Python 文本框内容保存为 .py 文件。"""
    path = filedialog.asksaveasfilename(
        title="保存 Python 文件",
        defaultextension=".py",
        filetypes=[("Python", "*.py"), ("所有文件", "*.*")],
    )
    if not path:
        return
    try:
        content = text_python.get("1.0", tk.END)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("保存成功", f"已保存到:\n{path}")
    except Exception as e:
        messagebox.showerror("保存失败", str(e))


def build_ui(root):
    """构建主窗口布局与控件。"""
    root.title("VB 转 Python 转换器")
    root.geometry("900x700")
    root.minsize(600, 400)

    # 顶部工具栏
    toolbar = ttk.Frame(root, padding=4)
    toolbar.pack(fill=tk.X)
    ttk.Button(toolbar, text="打开 VB 文件", command=load_file).pack(side=tk.LEFT, padx=2)
    ttk.Button(toolbar, text="转换为 Python", command=do_convert).pack(side=tk.LEFT, padx=2)
    ttk.Button(toolbar, text="保存 Python 文件", command=save_file).pack(side=tk.LEFT, padx=2)

    # 左右分栏
    paned = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
    paned.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    # 左侧：VB 代码
    left = ttk.LabelFrame(paned, text="VB 源代码", padding=4)
    paned.add(left, weight=1)
    text_vb = scrolledtext.ScrolledText(left, wrap=tk.WORD, font=("Consolas", 10), undo=True)
    text_vb.pack(fill=tk.BOTH, expand=True)

    # 右侧：Python 代码
    right = ttk.LabelFrame(paned, text="Python 输出", padding=4)
    paned.add(right, weight=1)
    text_python = scrolledtext.ScrolledText(right, wrap=tk.WORD, font=("Consolas", 10), undo=True)
    text_python.pack(fill=tk.BOTH, expand=True)

    # 底部提示
    tip = ttk.Label(root, text="支持 .vb / .bas / .frm 等 VB 源文件；转换结果需人工核对与补全。", font=("", 9))
    tip.pack(fill=tk.X, pady=2)
    return text_vb, text_python


def main():
    root = tk.Tk()
    global text_vb, text_python
    text_vb, text_python = build_ui(root)
    root.mainloop()


if __name__ == "__main__":
    main()
