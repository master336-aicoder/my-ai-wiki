#!/usr/bin/env bash
# 异地备份：把 vault 打包加密后归档到本地之外的目录。
# 用法：修改 VAULT 与 BACKUP_ROOT 后 chmod +x backup.sh。
set -euo pipefail

VAULT="${VAULT_PATH:-$HOME/vault}"
BACKUP_ROOT="${BACKUP_ROOT:-/mnt/nas/pkb-backups}"
KEEP=12   # 保留最近 12 份
STAMP="$(date '+%Y%m%d_%H%M%S')"

if [ ! -d "$VAULT" ]; then
  echo "找不到 vault：$VAULT" >&2
  exit 1
fi
mkdir -p "$BACKUP_ROOT"

ARCHIVE="$BACKUP_ROOT/vault_${STAMP}.tar.gz"
tar -czf "$ARCHIVE" -C "$(dirname "$VAULT")" "$(basename "$VAULT")"
echo "已备份到：$ARCHIVE"

# 可选：GPG 加密后删除明文（取消注释即可，需事先配置 gpg 密钥）
# gpg --encrypt --recipient you@example.com "$ARCHIVE" && rm -f "$ARCHIVE"

# 轮转：删除超出保留数量的旧备份（按修改时间）
ls -1t "$BACKUP_ROOT"/vault_*.tar.gz 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do
  echo "删除旧备份：$old"
  rm -f "$old"
done
echo "备份完成。"
