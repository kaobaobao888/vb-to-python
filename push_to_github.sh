#!/bin/sh
# 在项目目录执行: sh push_to_github.sh
# 若已登录 gh，会创建 GitHub 仓库并推送；否则只提示登录与手动步骤。

set -e
cd "$(dirname "$0")"

if gh auth status 2>/dev/null; then
    echo "正在创建 GitHub 仓库并推送..."
    gh repo create vb-to-python --public --source=. --remote=origin --push
    echo "完成。查看: gh repo view --web"
else
    echo "未检测到 GitHub 登录。请先执行: gh auth login"
    echo "登录后重新运行本脚本，或按 push_to_github.md 中的方式二手动添加 remote 并 push。"
    exit 1
fi
