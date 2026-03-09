# -*- coding: utf-8 -*-
"""
VB 到 Python 转换器核心模块

功能：将 Visual Basic (VB6/VBA) 源代码逐行解析并转换为等价的 Python 语法。
支持常见 VB 语法：Dim、If/Then/Else、For/Next、Do/Loop、Sub/Function、
字符串、注释、运算符、常用函数映射等。

实现思路：以行为单位进行正则匹配与替换，保持缩进层级，对多行结构
（如 If...End If）进行块级处理以保证正确嵌套。
"""

import re


def convert_vb_to_python(vb_code: str) -> str:
    """
    将 VB 源代码字符串转换为 Python 源代码字符串。

    参数:
        vb_code: 完整的 VB 源代码（可包含多行）

    返回:
        转换后的 Python 源代码字符串。若输入为空则返回空字符串。
    """
    if not vb_code or not vb_code.strip():
        return ""

    lines = vb_code.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    python_lines = []
    i = 0
    base_indent = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # 跳过空行，保留到输出以维持可读性
        if not stripped:
            python_lines.append("")
            i += 1
            continue

        # 获取当前行缩进（用于保持层级）
        indent = _get_indent(line)
        indent_str = " " * (indent + base_indent)

        # 单行注释 '
        if stripped.startswith("'"):
            python_lines.append(indent_str + "# " + stripped[1:].strip())
            i += 1
            continue

        # Rem 注释
        rem_match = re.match(r"^\s*[Rr]em\b", line, re.IGNORECASE)
        if rem_match:
            comment_start = rem_match.end()
            python_lines.append(indent_str + "# " + line[comment_start:].strip())
            i += 1
            continue

        # End Sub / End Function -> 缩进减少一级，不写 pass（由下一行结构决定）
        if re.match(r"^\s*End\s+Sub\s*$", stripped, re.IGNORECASE):
            python_lines.append("")
            i += 1
            continue
        if re.match(r"^\s*End\s+Function\s*$", stripped, re.IGNORECASE):
            python_lines.append("")
            i += 1
            continue

        # Sub Name(...) -> def name(...): 并收集到 End Sub 为止的语句作为函数体
        sub_match = re.match(
            r"^\s*Sub\s+(\w+)\s*\((.*?)\)\s*$", stripped, re.IGNORECASE | re.DOTALL
        )
        if sub_match:
            name, args = sub_match.group(1), sub_match.group(2)
            py_args = _convert_sub_function_args(args)
            body_lines, consumed = _collect_sub_function_body(lines[i + 1 :], "Sub")
            python_lines.append(indent_str + f"def {_to_snake(name)}({py_args}):")
            for bl in body_lines:
                python_lines.append(indent_str + bl if bl.strip() else "")
            if not body_lines or not any(l.strip() for l in body_lines):
                python_lines.append(indent_str + "    pass")
            i += 1 + consumed
            continue

        # Function Name(...) As Type -> def name(...): 同上，收集到 End Function
        func_match = re.match(
            r"^\s*Function\s+(\w+)\s*\((.*?)\)(?:\s+As\s+\w+)?\s*$",
            stripped,
            re.IGNORECASE | re.DOTALL,
        )
        if func_match:
            name, args = func_match.group(1), func_match.group(2)
            py_args = _convert_sub_function_args(args)
            body_lines, consumed = _collect_sub_function_body(lines[i + 1 :], "Function")
            python_lines.append(indent_str + f"def {_to_snake(name)}({py_args}):")
            for bl in body_lines:
                python_lines.append(indent_str + bl if bl.strip() else "")
            if not body_lines or not any(l.strip() for l in body_lines):
                python_lines.append(indent_str + "    pass  # TODO: return 返回值")
            i += 1 + consumed
            continue

        # Dim x As Type / Dim x, y As Type
        dim_match = re.match(
            r"^\s*Dim\s+(.+?)\s*$", stripped, re.IGNORECASE | re.DOTALL
        )
        if dim_match:
            decls = _parse_dim_declarations(dim_match.group(1))
            for decl in decls:
                python_lines.append(indent_str + decl)
            i += 1
            continue

        # If ... Then ... Else ... End If 块
        if re.match(r"^\s*If\s+", stripped, re.IGNORECASE):
            block, consumed = _convert_if_block(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # For ... To ... Step ... Next
        for_match = re.match(
            r"^\s*For\s+(\w+)\s*=\s*(.+?)\s+To\s+(.+?)(?:\s+Step\s+(.+?))?\s*$",
            stripped,
            re.IGNORECASE,
        )
        if for_match:
            block, consumed = _convert_for_loop(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # For Each ... In ... Next
        for_each_match = re.match(
            r"^\s*For\s+Each\s+(\w+)\s+In\s+(.+?)\s*$", stripped, re.IGNORECASE
        )
        if for_each_match:
            block, consumed = _convert_for_each_loop(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # Do While ... Loop / Do Until ... Loop
        do_match = re.match(
            r"^\s*Do\s+(?:While|Until)\s+(.+?)\s*$", stripped, re.IGNORECASE
        )
        if do_match:
            block, consumed = _convert_do_loop(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # Do ... Loop While/Until
        do_loop_match = re.match(r"^\s*Do\s*$", stripped, re.IGNORECASE)
        if do_loop_match:
            block, consumed = _convert_do_loop_tail(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # While ... Wend
        while_match = re.match(r"^\s*While\s+(.+?)\s*$", stripped, re.IGNORECASE)
        if while_match:
            block, consumed = _convert_while_wend(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # Select Case ... End Select
        select_match = re.match(r"^\s*Select\s+Case\s+(.+?)\s*$", stripped, re.IGNORECASE)
        if select_match:
            block, consumed = _convert_select_case(lines[i:], base_indent + indent)
            python_lines.extend(block)
            i += consumed
            continue

        # 单行赋值与表达式：转成 Python 语法（& -> +，= 保持，And/Or/Not 等）
        python_lines.append(indent_str + _convert_vb_expression_to_python(stripped))
        i += 1

    return "\n".join(python_lines)


def _get_indent(line: str) -> int:
    """返回行首空格数（缩进级别）。"""
    count = 0
    for c in line:
        if c == " ":
            count += 1
        elif c == "\t":
            count += 4
        else:
            break
    return count


def _to_snake(name: str) -> str:
    """将 VB 风格名称转为小写蛇形（可选：后续可增强为真正 snake_case）。"""
    return name.lower()


def _collect_sub_function_body(lines: list, end_kind: str) -> tuple:
    """
    从 Sub/Function 下一行开始收集到 End Sub/End Function（不包含该行）。
    返回 (转换后的 Python 语句行列表, 消耗的行数含 End 行)。
    """
    end_marker = f"End {end_kind}"
    end_idx = -1
    for j, ln in enumerate(lines):
        if re.match(r"^\s*End\s+" + end_kind + r"\s*$", ln.strip(), re.IGNORECASE):
            end_idx = j
            break
    if end_idx < 0:
        return ["pass  # 未找到 " + end_marker], len(lines)
    body_lines = lines[:end_idx]
    # 去掉 body 行首最小缩进，让转换器按顶层缩进 0 输出，再由本处统一加一层
    if body_lines:
        min_indent = min(
            (len(l) - len(l.lstrip()) for l in body_lines if l.strip()), default=0
        )
        body_lines = [l[min_indent:] if len(l) > min_indent else l for l in body_lines]
    body_str = "\n".join(body_lines)
    if not body_str.strip():
        return [], end_idx + 1
    converted = convert_vb_to_python(body_str)
    out = []
    for raw in converted.split("\n"):
        out.append("    " + raw if raw.strip() else "")
    return out, end_idx + 1


def _convert_sub_function_args(args_str: str) -> str:
    """
    将 Sub/Function 的参数列表转为 Python 参数。
    例如 "ByVal x As Long, ByRef y" -> "x, y"
    """
    if not args_str.strip():
        return ""
    parts = []
    for part in args_str.split(","):
        part = part.strip()
        # 去掉 ByVal/ByRef 和 As Type
        part = re.sub(r"^\s*(?:ByVal|ByRef)\s+", "", part, flags=re.IGNORECASE)
        part = re.sub(r"\s+As\s+\w+$", "", part, flags=re.IGNORECASE)
        part = part.strip()
        if part:
            parts.append(part)
    return ", ".join(parts)


def _parse_dim_declarations(dim_body: str) -> list:
    """
    解析 Dim 后面的多个声明，如 "x As Long", "a, b As String"。
    返回 Python 赋值列表，如 ["x = None  # Long", "a = None  # String", "b = None  # String"]。
    """
    result = []
    # 按逗号分，但要考虑 "a As String, b As Long" 这种
    # 简单策略：按 ", " 分割后，每组可能是 "var As Type" 或 "v1, v2 As Type"
    segments = re.split(r"\s*,\s*", dim_body)
    i = 0
    while i < len(segments):
        seg = segments[i].strip()
        if " As " in seg or " as " in seg:
            # 最后一个变量名 + As Type
            match = re.match(r"^(.+?)\s+[Aa][s]\s+(\w+)\s*$", seg)
            if match:
                left, type_name = match.group(1).strip(), match.group(2)
                vars_in_left = [v.strip() for v in left.split(",")]
                for v in vars_in_left:
                    if v:
                        result.append(f"{v} = None  # {type_name}")
        else:
            # 仅变量名，无类型
            result.append(f"{seg} = None")
        i += 1
    return result if result else ["# (无有效声明)"]


def _convert_vb_expression_to_python(line: str) -> str:
    """
    将单行 VB 表达式/语句转为 Python。
    处理：& 连接字符串、And/Or/Not、= 赋值、<> -> !=、常用函数名等。
    """
    # 字符串连接 & -> +
    # 注意：避免把 && 等误替换，只替换 & 作为运算符（两侧有空格或字符串）
    line = re.sub(r"\s+&\s+", " + ", line)
    # <> -> !=
    line = re.sub(r"<>", "!=", line, flags=re.IGNORECASE)
    # And -> and, Or -> or, Not -> not（注意保留在字符串内的情况，这里简单处理）
    line = re.sub(r"\bAnd\b", "and", line, flags=re.IGNORECASE)
    line = re.sub(r"\bOr\b", "or", line, flags=re.IGNORECASE)
    line = re.sub(r"\bNot\b", "not", line, flags=re.IGNORECASE)
    # Mod -> %
    line = re.sub(r"\bMod\b", "%", line, flags=re.IGNORECASE)
    # 常用函数映射
    line = _map_vb_functions_to_python(line)
    return line


def _map_vb_functions_to_python(line: str) -> str:
    """将 VB 内置函数名映射为 Python 等价调用。"""
    # Mid(s, start, length) -> s[start-1:start-1+length]
    # Left(s, n) -> s[:n]
    # Right(s, n) -> s[-n:]
    # Len(s) -> len(s)
    # UCase / LCase -> .upper() / .lower()
    # Trim -> .strip()
    # Replace -> .replace()
    # InStr -> .find() 或 index
    # Str -> str()
    # Val -> int()/float()
    # MsgBox -> 可映射为 print 或 tkinter.messagebox（此处用 print）
    line = re.sub(r"\bLen\s*\(", "len(", line, flags=re.IGNORECASE)
    line = re.sub(r"\bTrim\s*\(\s*([^)]+)\s*\)", r"\1.strip()", line, flags=re.IGNORECASE)
    line = re.sub(r"\bUCase\s*\(\s*([^)]+)\s*\)", r"\1.upper()", line, flags=re.IGNORECASE)
    line = re.sub(r"\bLCase\s*\(\s*([^)]+)\s*\)", r"\1.lower()", line, flags=re.IGNORECASE)
    line = re.sub(r"\bStr\s*\(", "str(", line, flags=re.IGNORECASE)
    line = re.sub(r"\bVal\s*\(", "float(", line, flags=re.IGNORECASE)
    line = re.sub(r"\bMsgBox\s*\((.+)\)", r"print(\1)", line, flags=re.IGNORECASE)
    # MsgBox "xxx" 无括号形式
    line = re.sub(r'\bMsgBox\s+"([^"]*)"', r'print("\1")', line, flags=re.IGNORECASE)
    line = re.sub(r"\bMsgBox\s+'([^']*)'", r"print('\1')", line, flags=re.IGNORECASE)
    # Left(s, n) -> s[:n]
    line = re.sub(
        r"\bLeft\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)",
        r"(\1)[:int(\2)]",
        line,
        flags=re.IGNORECASE,
    )
    line = re.sub(
        r"\bRight\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)",
        r"(\1)[-int(\2):]",
        line,
        flags=re.IGNORECASE,
    )
    # Mid(s, start[, length]) -> (s)[start-1:start-1+length] 或 [start-1:]
    line = re.sub(
        r"\bMid\s*\(\s*([^,]+)\s*,\s*([^,)]+)\s*,\s*([^)]+)\s*\)",
        r"(\1)[int(\2)-1:int(\2)-1+int(\3)]",
        line,
        flags=re.IGNORECASE,
    )
    line = re.sub(
        r"\bMid\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)",
        r"(\1)[int(\2)-1:]",
        line,
        flags=re.IGNORECASE,
    )
    return line


def _convert_if_block(lines: list, base_indent: int) -> tuple:
    """
    从当前 If 行开始解析整个 If...ElseIf...Else...End If 块。
    返回 (python_lines, 消耗行数)。
    """
    python_lines = []
    i = 0
    indent_str = " " * base_indent
    # 第一行: If cond Then
    first = lines[i].strip()
    i += 1
    cond_match = re.match(r"^\s*If\s+(.+?)\s+Then\s*$", first, re.IGNORECASE | re.DOTALL)
    if not cond_match:
        python_lines.append(indent_str + "# 无法解析: " + first)
        return python_lines, 1
    cond = _convert_vb_expression_to_python(cond_match.group(1).strip())
    python_lines.append(indent_str + f"if {cond}:")
    # 收集 Then 后的单行语句（若有）
    then_inline = re.search(r"\s+Then\s+(.+)$", first, re.IGNORECASE)
    if then_inline and then_inline.group(1).strip():
        python_lines.append(indent_str + "    " + _convert_vb_expression_to_python(then_inline.group(1).strip()))
    # 否则取下一行直到 ElseIf / Else / End If
    block_indent = base_indent + 4
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*ElseIf\s+", st, re.IGNORECASE):
            elif_match = re.match(r"^\s*ElseIf\s+(.+?)\s+Then\s*$", st, re.IGNORECASE | re.DOTALL)
            if elif_match:
                cond = _convert_vb_expression_to_python(elif_match.group(1).strip())
                python_lines.append(indent_str + f"elif {cond}:")
                python_lines.append(block_indent * " " + "pass  # TODO")
            i += 1
            continue
        if re.match(r"^\s*Else\s*$", st, re.IGNORECASE):
            python_lines.append(indent_str + "else:")
            python_lines.append(block_indent * " " + "pass  # TODO")
            i += 1
            continue
        if re.match(r"^\s*End\s+If\s*$", st, re.IGNORECASE):
            i += 1
            break
        # 块内语句
        if st and not st.startswith("'"):
            python_lines.append(block_indent * " " + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i


def _convert_for_loop(lines: list, base_indent: int) -> tuple:
    """解析 For var = start To end [Step step] ... Next [var]"""
    python_lines = []
    i = 0
    first = lines[i].strip()
    i += 1
    m = re.match(
        r"^\s*For\s+(\w+)\s*=\s*(.+?)\s+To\s+(.+?)(?:\s+Step\s+(.+?))?\s*$",
        first,
        re.IGNORECASE,
    )
    if not m:
        python_lines.append(" " * base_indent + "# " + first)
        return python_lines, 1
    var, start, end, step_part = m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4)
    step_val = step_part.strip() if step_part else "1"
    start_py = _convert_vb_expression_to_python(start)
    end_py = _convert_vb_expression_to_python(end)
    step_py = _convert_vb_expression_to_python(step_val)
    indent = " " * base_indent
    python_lines.append(indent + f"for {var} in range(int({start_py}), int({end_py}) + 1, int({step_py})):")
    # 收集到 Next 之前的所有行
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*Next\s*", st, re.IGNORECASE):
            i += 1
            break
        if st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i


def _convert_for_each_loop(lines: list, base_indent: int) -> tuple:
    """For Each var In collection ... Next"""
    python_lines = []
    i = 0
    first = lines[i].strip()
    i += 1
    m = re.match(r"^\s*For\s+Each\s+(\w+)\s+In\s+(.+?)\s*$", first, re.IGNORECASE)
    if not m:
        python_lines.append(" " * base_indent + "# " + first)
        return python_lines, 1
    var, coll = m.group(1), _convert_vb_expression_to_python(m.group(2).strip())
    indent = " " * base_indent
    python_lines.append(indent + f"for {var} in {coll}:")
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*Next\s*", st, re.IGNORECASE):
            i += 1
            break
        if st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i


def _convert_do_loop(lines: list, base_indent: int) -> tuple:
    """Do While/Until cond ... Loop"""
    python_lines = []
    i = 0
    first = lines[i].strip()
    i += 1
    m = re.match(r"^\s*Do\s+(While|Until)\s+(.+?)\s*$", first, re.IGNORECASE)
    if not m:
        python_lines.append(" " * base_indent + "# " + first)
        return python_lines, 1
    kind, cond = m.group(1), _convert_vb_expression_to_python(m.group(2).strip())
    indent = " " * base_indent
    if kind.lower() == "until":
        cond = f"not ({cond})"
    python_lines.append(indent + f"while {cond}:")
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*Loop\s*$", st, re.IGNORECASE):
            i += 1
            break
        if st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i


def _convert_do_loop_tail(lines: list, base_indent: int) -> tuple:
    """Do ... Loop While/Until cond"""
    python_lines = []
    i = 0
    i += 1  # Do
    body = []
    loop_line_idx = -1
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*Loop\s+(While|Until)", st, re.IGNORECASE):
            loop_line_idx = i
            break
        body.append((line, st))
        i += 1
    if loop_line_idx < 0:
        python_lines.append(" " * base_indent + "while True:  # TODO: Do...Loop")
        return python_lines, 1
    m = re.match(r"^\s*Loop\s+(While|Until)\s+(.+?)\s*$", lines[loop_line_idx].strip(), re.IGNORECASE)
    indent = " " * base_indent
    cond = _convert_vb_expression_to_python(m.group(2).strip())
    if m.group(1).lower() == "until":
        cond = f"not ({cond})"
    python_lines.append(indent + f"while True:")
    for _, st in body:
        if st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
    python_lines.append(indent + f"    if not ({cond}):")
    python_lines.append(indent + "        break")
    return python_lines, loop_line_idx + 1


def _convert_while_wend(lines: list, base_indent: int) -> tuple:
    """While cond ... Wend"""
    python_lines = []
    i = 0
    first = lines[i].strip()
    i += 1
    m = re.match(r"^\s*While\s+(.+?)\s*$", first, re.IGNORECASE)
    if not m:
        python_lines.append(" " * base_indent + "# " + first)
        return python_lines, 1
    cond = _convert_vb_expression_to_python(m.group(1).strip())
    indent = " " * base_indent
    python_lines.append(indent + f"while {cond}:")
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*Wend\s*$", st, re.IGNORECASE):
            i += 1
            break
        if st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i


def _convert_select_case(lines: list, base_indent: int) -> tuple:
    """Select Case expr ... Case ... ... End Select"""
    python_lines = []
    i = 0
    first = lines[i].strip()
    i += 1
    m = re.match(r"^\s*Select\s+Case\s+(.+?)\s*$", first, re.IGNORECASE)
    if not m:
        python_lines.append(" " * base_indent + "# " + first)
        return python_lines, 1
    expr = _convert_vb_expression_to_python(m.group(1).strip())
    indent = " " * base_indent
    python_lines.append(indent + f"_select_var = {expr}")
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if re.match(r"^\s*End\s+Select\s*$", st, re.IGNORECASE):
            i += 1
            break
        case_match = re.match(r"^\s*Case\s+(.+?)\s*$", st, re.IGNORECASE)
        if case_match:
            case_expr = case_match.group(1).strip()
            # Case 1, 2, 3 或 Case Is > 5
            case_expr = _convert_vb_expression_to_python(case_expr)
            python_lines.append(indent + f"if _select_var == {case_expr} or _select_var in ({case_expr}):")
            python_lines.append(" " * (base_indent + 4) + "pass  # TODO")
        elif st and not st.startswith("'"):
            python_lines.append(" " * (base_indent + 4) + _convert_vb_expression_to_python(st))
        elif not st:
            python_lines.append("")
        i += 1
    return python_lines, i
