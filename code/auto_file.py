"""Inbox 自动归档：把带标签且超过 N 天的速记移动到对应资源目录。

用法：python auto_file.py [--days 7] [--dry-run]
建议配合定时任务每周运行一次。移动前请先用 --dry-run 预览。
"""
import argparse
import re
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
import os

load_dotenv()
VAULT = Path(os.environ.get("VAULT_PATH", ".")).resolve()
INBOX = VAULT / "00_Inbox"
RESOURCES = VAULT / "03_Resources"


def parse_tags(text: str) -> list[str]:
    """从 YAML frontmatter 的 tags 字段提取标签。"""
    m = re.search(r"^tags:\s*\[?([^\]\n]*)\]?", text, re.MULTILINE)
    if not m:
        return []
    return [t.strip().lstrip("#") for t in m.group(1).split(",") if t.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7, help="超过多少天才归档")
    ap.add_argument("--dry-run", action="store_true", help="只预览不移动")
    args = ap.parse_args()

    cutoff = datetime.now() - timedelta(days=args.days)
    moved = 0
    for note in INBOX.glob("*.md"):
        ctime = datetime.fromtimestamp(note.stat().st_ctime)
        if ctime > cutoff:
            continue
        tags = parse_tags(note.read_text(encoding="utf-8", errors="ignore"))
        if not tags:
            continue  # 未打标签的不动
        target_dir = RESOURCES / tags[0].replace("/", "_")
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / note.name
        if args.dry_run:
            print(f"[预览] {note.relative_to(VAULT)} -> {target.relative_to(VAULT)}")
        else:
            shutil.move(str(note), str(target))
            print(f"[已移动] {note.relative_to(VAULT)} -> {target.relative_to(VAULT)}")
        moved += 1
    print(f"共 {moved} 篇符合条件。")


if __name__ == "__main__":
    main()
