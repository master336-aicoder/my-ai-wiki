#!/usr/bin/env bash
# Git 多端同步脚本：提交本地变更 → rebase 拉取 → 推送。
# 用法：放入 vault 根目录，chmod +x sync_vault.sh，然后在各设备上运行。
set -euo pipefail
cd "$(dirname "$0")"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "当前目录不是 Git 仓库。请先运行：git init && git remote add origin <你的仓库地址>"
  exit 1
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"

git add -A
if git diff --cached --quiet; then
  echo "没有本地变更，直接拉取远端。"
else
  git commit -m "vault sync: $(date '+%Y-%m-%d %H:%M')"
fi

# rebase 保持线性历史；autostash 自动暂存未提交内容
git pull --rebase --autostash origin "$BRANCH"
git push origin "$BRANCH"
echo "同步完成。"
