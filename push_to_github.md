# 将代码同步到 GitHub

本地已完成：`git init`、首次提交（分支 `main`）。

## 方式一：用 GitHub CLI（推荐）

1. **登录 GitHub**（未登录时在终端执行一次）：
   ```bash
   gh auth login
   ```
   按提示选择 GitHub.com → HTTPS 或 SSH → 登录/授权。

2. **在项目目录下创建仓库并推送**：
   ```bash
   cd "/Users/kaolabao/vb to python chajian"
   gh repo create vb-to-python --public --source=. --remote=origin --push
   ```
   若仓库名要改成别的，把 `vb-to-python` 换成你想要的名称（例如 `vb2python`）。

3. 完成后在浏览器打开：
   ```bash
   gh repo view --web
   ```

## 方式二：在网页上先建仓库再推送

1. 打开 https://github.com/new  
2. 仓库名填 `vb-to-python`（或任意），不要勾选 “Add a README”  
3. 创建后，在项目目录执行（把 `你的用户名` 换成你的 GitHub 用户名）：
   ```bash
   cd "/Users/kaolabao/vb to python chajian"
   git remote add origin https://github.com/你的用户名/vb-to-python.git
   git push -u origin main
   ```
   若使用 SSH：
   ```bash
   git remote add origin git@github.com:你的用户名/vb-to-python.git
   git push -u origin main
   ```

## 之后更新代码

修改代码后执行：
```bash
git add .
git commit -m "你的提交说明"
git push
```
